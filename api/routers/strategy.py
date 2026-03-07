"""Strategy endpoints for combined train + backtest workflow."""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import uuid
import json
import asyncio

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from api.models.schemas import (
    StrategyRunRequest, StrategyTaskStatus, StrategySummary,
    StrategyResult, TaskStatus
)
from api.tasks.backtest_queue import backtest_queue, TaskStatus as QueueTaskStatus

router = APIRouter()

# Strategy history storage
STRATEGY_HISTORY_FILE = Path(__file__).parent.parent.parent / "data" / "strategy_history.json"
STRATEGY_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)

# In-memory strategy results storage
strategy_results: Dict[str, Dict] = {}


def _load_history() -> List[Dict]:
    """Load strategy history from file."""
    if not STRATEGY_HISTORY_FILE.exists():
        return []
    try:
        with open(STRATEGY_HISTORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def _save_history(history: List[Dict]):
    """Save strategy history to file."""
    try:
        with open(STRATEGY_HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Failed to save strategy history: {e}")


def _add_to_history(result: Dict):
    """Add strategy result to history."""
    history = _load_history()

    summary = {
        "strategy_id": result["task_id"],
        "symbol": result["symbol"],
        "train_period": f"{result.get('train_start_date', '')} to {result.get('train_end_date', '')}",
        "backtest_period": f"{result['start_date']} to {result['end_date']}",
        "total_return": result.get("total_return", 0),
        "sharpe_ratio": result.get("sharpe_ratio", 0),
        "max_drawdown": result.get("max_drawdown", 0),
        "created_at": datetime.now().isoformat(),
    }

    history.insert(0, summary)

    # Keep only last 20 strategies
    if len(history) > 20:
        history = history[:20]

    _save_history(history)


class StrategyTask:
    """Strategy task with phase tracking."""

    def __init__(self, task_id: str, request: StrategyRunRequest):
        self.task_id = task_id
        self.request = request
        self.status = TaskStatus.PENDING
        self.progress = 0.0
        self.phase = "pending"  # pending, training, backtest, completed
        self.current_operation = "Waiting to start"
        self.result: Optional[Dict] = None
        self.error: Optional[str] = None
        self.model_id: Optional[str] = None
        self.created_at = datetime.now()
        self.updated_at = datetime.now()


# In-memory strategy tasks storage
strategy_tasks: Dict[str, StrategyTask] = {}


@router.post("/strategy/run", response_model=StrategyTaskStatus)
async def run_strategy(request: StrategyRunRequest):
    """Submit a strategy task (train model + run backtest)."""
    try:
        task_id = str(uuid.uuid4())[:8]

        # Create strategy task
        task = StrategyTask(task_id=task_id, request=request)
        strategy_tasks[task_id] = task

        # Start execution in background
        asyncio.create_task(_execute_strategy(task))

        return StrategyTaskStatus(
            task_id=task_id,
            status=TaskStatus.RUNNING,
            progress=0.0,
            phase="training",
            current_operation="Starting strategy execution",
            created_at=task.created_at.isoformat(),
            updated_at=task.updated_at.isoformat(),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit strategy: {e}")


async def _execute_strategy(task: StrategyTask):
    """Execute strategy: train model then run backtest."""
    try:
        from strategy.adapters.data_adapter import DataAdapter
        from strategy.adapters.indicator_adapter import IndicatorAdapter
        from strategy.core.gmm_detector import GMMStateDetector
        from strategy.core.backtest_engine import BacktestEngine
        from strategy.core.gmm_strategy import GMMStrategy
        from api.routers.models import _get_model_path, _get_model_meta_path, MODELS_DIR

        req = task.request

        # Phase 1: Training
        task.status = TaskStatus.RUNNING
        task.phase = "training"
        task.progress = 10
        task.current_operation = "Fetching training data"
        task.updated_at = datetime.now()

        data_adapter = DataAdapter()
        train_df = data_adapter.get_stock_data(req.symbol, req.train_start_date, req.train_end_date)

        if len(train_df) < 50:
            raise ValueError("Insufficient training data (minimum 50 required)")

        task.progress = 20
        task.current_operation = "Calculating features for training"

        indicator_adapter = IndicatorAdapter()
        train_features = indicator_adapter.extract_features(train_df, standardize=True, dropna=True)

        if len(train_features) < 30:
            raise ValueError("Insufficient data after feature calculation")

        task.progress = 40
        task.current_operation = "Training GMM model"

        detector = GMMStateDetector(n_components=req.n_components)
        detector.fit(train_features)

        # Save model
        model_id = str(uuid.uuid4())[:8]
        task.model_id = model_id
        model_path = _get_model_path(model_id)
        detector.save(str(model_path))

        # Save metadata
        meta_path = _get_model_meta_path(model_id)
        metadata = {
            "model_id": model_id,
            "symbol": req.symbol,
            "start_date": req.train_start_date,
            "end_date": req.train_end_date,
            "n_components": req.n_components,
            "feature_names": detector.feature_names,
            "state_labels": detector.state_labels,
            "created_at": datetime.now().isoformat(),
        }
        with open(meta_path, "w") as f:
            json.dump(metadata, f, indent=2)

        # Phase 2: Backtest
        task.phase = "backtest"
        task.progress = 50
        task.current_operation = "Fetching backtest data"
        task.updated_at = datetime.now()

        backtest_df = data_adapter.get_stock_data(req.symbol, req.backtest_start_date, req.backtest_end_date)

        task.progress = 60
        task.current_operation = "Running backtest"

        # Create configured strategy
        class ConfiguredGMMStrategy(GMMStrategy):
            def init(self):
                super().init()
                self.model = detector

        engine = BacktestEngine()
        results = engine.run_backtest(
            data=backtest_df,
            strategy_class=ConfiguredGMMStrategy,
            cash=req.initial_cash,
            commission=req.commission,
        )

        task.progress = 90
        task.current_operation = "Processing results"

        # Process results
        result_dict = _process_strategy_results(results, backtest_df, task, detector)
        task.result = result_dict
        strategy_results[task.task_id] = result_dict

        # Add to history
        _add_to_history(result_dict)

        task.status = TaskStatus.COMPLETED
        task.phase = "completed"
        task.progress = 100.0
        task.current_operation = "Completed"
        task.updated_at = datetime.now()

    except Exception as e:
        task.status = TaskStatus.FAILED
        task.error = str(e)
        task.current_operation = f"Failed: {e}"
        task.updated_at = datetime.now()


def _process_strategy_results(results, df, task: StrategyTask, detector) -> Dict:
    """Process strategy results."""
    req = task.request

    # Extract trades
    trades = []
    if hasattr(results, '_trades') and results._trades is not None:
        for trade in results._trades:
            trades.append({
                "entry_date": str(trade.EntryTime) if hasattr(trade, 'EntryTime') else "",
                "exit_date": str(trade.ExitTime) if hasattr(trade, 'ExitTime') else None,
                "entry_price": float(trade.EntryPrice) if hasattr(trade, 'EntryPrice') else 0,
                "exit_price": float(trade.ExitPrice) if hasattr(trade, 'ExitPrice') else None,
                "size": float(trade.Size) if hasattr(trade, 'Size') else 0,
                "pnl": float(trade.PnL) if hasattr(trade, 'PnL') else None,
                "return_pct": float(trade.ReturnPct) if hasattr(trade, 'ReturnPct') else None,
            })

    # Extract equity curve
    equity_curve = []
    if hasattr(results, '_equity_curve') and results._equity_curve is not None:
        for date, value in results._equity_curve.items():
            equity_curve.append({
                "date": str(date),
                "equity": float(value),
            })

    return {
        "task_id": task.task_id,
        "model_id": task.model_id,
        "model_state_labels": [detector.state_labels.get(i, f"state_{i}") for i in range(detector.n_components)],
        "symbol": req.symbol,
        "train_start_date": req.train_start_date,
        "train_end_date": req.train_end_date,
        "start_date": req.backtest_start_date,
        "end_date": req.backtest_end_date,
        "initial_cash": req.initial_cash,
        "final_equity": float(results.get("Equity Final [$]", 0)),
        "total_return": float(results.get("Return [%]", 0)),
        "sharpe_ratio": float(results.get("Sharpe Ratio", 0)),
        "max_drawdown": float(results.get("Max. Drawdown [%]", 0)),
        "trades": trades,
        "equity_curve": equity_curve,
        "state_history": [],
        "created_at": datetime.now().isoformat(),
    }


@router.get("/strategy/{task_id}/status", response_model=StrategyTaskStatus)
async def get_strategy_status(task_id: str):
    """Get strategy task status."""
    task = strategy_tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Strategy task {task_id} not found")

    return StrategyTaskStatus(
        task_id=task.task_id,
        status=task.status,
        progress=task.progress,
        phase=task.phase,
        current_operation=task.current_operation,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


@router.get("/strategy/{task_id}/results", response_model=StrategyResult)
async def get_strategy_results(task_id: str):
    """Get strategy results."""
    task = strategy_tasks.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Strategy task {task_id} not found")

    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Strategy task {task_id} is not completed. Current status: {task.status.value}"
        )

    if not task.result:
        raise HTTPException(status_code=500, detail="Task completed but no results found")

    result = task.result

    from api.models.schemas import TradeRecord
    trades = [
        TradeRecord(
            entry_date=trade.get("entry_date", ""),
            exit_date=trade.get("exit_date"),
            entry_price=trade.get("entry_price", 0),
            exit_price=trade.get("exit_price"),
            size=trade.get("size", 0),
            pnl=trade.get("pnl"),
            return_pct=trade.get("return_pct"),
        )
        for trade in result.get("trades", [])
    ]

    return StrategyResult(
        task_id=result["task_id"],
        model_id=result["model_id"],
        model_state_labels=result["model_state_labels"],
        symbol=result["symbol"],
        start_date=result["start_date"],
        end_date=result["end_date"],
        initial_cash=result["initial_cash"],
        final_equity=result["final_equity"],
        total_return=result["total_return"],
        sharpe_ratio=result["sharpe_ratio"],
        max_drawdown=result["max_drawdown"],
        trades=trades,
        equity_curve=result.get("equity_curve", []),
        state_history=result.get("state_history"),
    )


@router.get("/strategy/history", response_model=List[StrategySummary])
async def get_strategy_history():
    """Get strategy execution history."""
    history = _load_history()
    return [
        StrategySummary(
            strategy_id=h["strategy_id"],
            symbol=h["symbol"],
            train_period=h["train_period"],
            backtest_period=h["backtest_period"],
            total_return=h["total_return"],
            sharpe_ratio=h["sharpe_ratio"],
            max_drawdown=h["max_drawdown"],
            created_at=h["created_at"],
        )
        for h in history
    ]


@router.delete("/strategy/history/{strategy_id}")
async def delete_strategy_from_history(strategy_id: str):
    """Delete strategy from history."""
    history = _load_history()
    history = [h for h in history if h["strategy_id"] != strategy_id]
    _save_history(history)
    return {"message": f"Strategy {strategy_id} removed from history"}
