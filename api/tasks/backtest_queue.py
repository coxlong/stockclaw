"""In-memory backtest task queue with execution limit."""

import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Callable, Any
from enum import Enum
import threading


class TaskStatus(str, Enum):
    """Task status enum."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BacktestTask:
    """Backtest task representation."""

    def __init__(
        self,
        task_id: str,
        symbol: str,
        start_date: str,
        end_date: str,
        initial_cash: float,
        commission: float,
        model_id: Optional[str] = None,
        strategy_params: Optional[Dict[str, Any]] = None,
    ):
        self.task_id = task_id
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.initial_cash = initial_cash
        self.commission = commission
        self.model_id = model_id
        self.strategy_params = strategy_params or {}

        self.status = TaskStatus.PENDING
        self.progress = 0.0
        self.current_operation = "Waiting in queue"
        self.result: Optional[Dict] = None
        self.error: Optional[str] = None

        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.completed_at: Optional[datetime] = None

        # Cancellation flag
        self._cancelled = False

    def to_dict(self) -> Dict:
        """Convert task to dictionary."""
        return {
            "task_id": self.task_id,
            "status": self.status.value,
            "progress": self.progress,
            "current_operation": self.current_operation,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }

    def update_progress(self, progress: float, operation: str):
        """Update task progress."""
        self.progress = progress
        self.current_operation = operation
        self.updated_at = datetime.now()

    def mark_completed(self, result: Dict):
        """Mark task as completed."""
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.progress = 100.0
        self.current_operation = "Completed"
        self.completed_at = datetime.now()
        self.updated_at = datetime.now()

    def mark_failed(self, error: str):
        """Mark task as failed."""
        self.status = TaskStatus.FAILED
        self.error = error
        self.current_operation = f"Failed: {error}"
        self.completed_at = datetime.now()
        self.updated_at = datetime.now()

    def mark_cancelled(self):
        """Mark task as cancelled."""
        self.status = TaskStatus.CANCELLED
        self._cancelled = True
        self.current_operation = "Cancelled"
        self.updated_at = datetime.now()

    def is_cancelled(self) -> bool:
        """Check if task is cancelled."""
        return self._cancelled


class BacktestQueue:
    """In-memory backtest task queue with concurrent execution limit."""

    def __init__(self, max_concurrent: int = 2, retention_hours: int = 24):
        self.max_concurrent = max_concurrent
        self.retention_hours = retention_hours

        self.tasks: Dict[str, BacktestTask] = {}
        self.pending_queue: asyncio.Queue = asyncio.Queue()
        self.running_tasks: Dict[str, asyncio.Task] = {}

        self._lock = asyncio.Lock()
        self._cleanup_task: Optional[asyncio.Task] = None

    async def start(self):
        """Start the queue processor and cleanup task."""
        self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def stop(self):
        """Stop the queue processor and cleanup task."""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass

        # Cancel all running tasks
        for task in self.running_tasks.values():
            task.cancel()

    async def submit(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        initial_cash: float = 100000.0,
        commission: float = 0.001,
        model_id: Optional[str] = None,
        strategy_params: Optional[Dict[str, Any]] = None,
    ) -> BacktestTask:
        """Submit a backtest task to the queue."""
        task_id = str(uuid.uuid4())[:8]

        task = BacktestTask(
            task_id=task_id,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_cash=initial_cash,
            commission=commission,
            model_id=model_id,
            strategy_params=strategy_params,
        )

        async with self._lock:
            self.tasks[task_id] = task
            await self.pending_queue.put(task)

        # Try to process queue
        asyncio.create_task(self._process_queue())

        return task

    async def _process_queue(self):
        """Process pending tasks."""
        async with self._lock:
            # Check if we can start more tasks
            while (
                len(self.running_tasks) < self.max_concurrent
                and not self.pending_queue.empty()
            ):
                try:
                    task = self.pending_queue.get_nowait()
                    if task.is_cancelled():
                        continue

                    task.status = TaskStatus.RUNNING
                    task.current_operation = "Initializing backtest"
                    task.updated_at = datetime.now()

                    # Start the task
                    asyncio_task = asyncio.create_task(self._run_backtest(task))
                    self.running_tasks[task.task_id] = asyncio_task

                except asyncio.QueueEmpty:
                    break

    async def _run_backtest(self, task: BacktestTask):
        """Run a backtest task."""
        try:
            # Import here to avoid circular imports
            import sys
            from pathlib import Path
            sys.path.insert(0, str(Path(__file__).parent.parent.parent))

            from strategy.adapters.data_adapter import DataAdapter
            from strategy.adapters.indicator_adapter import IndicatorAdapter
            from strategy.core.gmm_detector import GMMStateDetector
            from strategy.core.backtest_engine import BacktestEngine
            from strategy.core.gmm_strategy import GMMStrategy

            # Fetch data
            task.update_progress(10, "Fetching stock data")
            if task.is_cancelled():
                return

            data_adapter = DataAdapter()
            df = data_adapter.get_stock_data(task.symbol, task.start_date, task.end_date)

            # Load model if specified
            model = None
            if task.model_id:
                task.update_progress(20, "Loading GMM model")
                if task.is_cancelled():
                    return

                from api.routers.models import _get_model_path
                model_path = _get_model_path(task.model_id)
                if model_path.exists():
                    model = GMMStateDetector()
                    model.load(str(model_path))

            # Calculate features
            task.update_progress(30, "Calculating features")
            if task.is_cancelled():
                return

            indicator_adapter = IndicatorAdapter()
            features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

            # Train model if not provided
            if model is None:
                task.update_progress(40, "Training GMM model")
                if task.is_cancelled():
                    return

                n_components = task.strategy_params.get("n_components", 3)
                model = GMMStateDetector(n_components=n_components)
                model.fit(features_df)

            # Run backtest
            task.update_progress(50, "Running backtest")
            if task.is_cancelled():
                return

            # Create a custom strategy class with the model
            class ConfiguredGMMStrategy(GMMStrategy):
                def init(self):
                    super().init()
                    self.model = model

            engine = BacktestEngine()
            results = engine.run_backtest(
                data=df,
                strategy_class=ConfiguredGMMStrategy,
                cash=task.initial_cash,
                commission=task.commission,
            )

            # Process results
            task.update_progress(90, "Processing results")
            if task.is_cancelled():
                return

            # Convert results to dictionary
            result_dict = self._process_results(results, df, task)

            task.mark_completed(result_dict)

        except Exception as e:
            task.mark_failed(str(e))
        finally:
            # Remove from running tasks
            async with self._lock:
                self.running_tasks.pop(task.task_id, None)

            # Process more tasks
            asyncio.create_task(self._process_queue())

    def _process_results(self, results, df, task: BacktestTask) -> Dict:
        """Process backtest results into dictionary format."""
        # Extract key metrics
        result_dict = {
            "task_id": task.task_id,
            "symbol": task.symbol,
            "start_date": task.start_date,
            "end_date": task.end_date,
            "initial_cash": task.initial_cash,
            "final_equity": float(results.get("Equity Final [$]", 0)),
            "total_return": float(results.get("Return [%]", 0)),
            "sharpe_ratio": float(results.get("Sharpe Ratio", 0)),
            "max_drawdown": float(results.get("Max. Drawdown [%]", 0)),
            "trades": self._extract_trades(results),
            "equity_curve": self._extract_equity_curve(results),
            "state_history": [],  # TODO: Extract state history from strategy
        }

        return result_dict

    def _extract_trades(self, results) -> List[Dict]:
        """Extract trade records from results."""
        trades = []
        # Access trades from results if available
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
        return trades

    def _extract_equity_curve(self, results) -> List[Dict]:
        """Extract equity curve from results."""
        equity_curve = []
        if hasattr(results, '_equity_curve') and results._equity_curve is not None:
            for date, value in results._equity_curve.items():
                equity_curve.append({
                    "date": str(date),
                    "equity": float(value),
                })
        return equity_curve

    async def _cleanup_loop(self):
        """Periodically clean up old tasks."""
        while True:
            try:
                await asyncio.sleep(3600)  # Run every hour
                await self._cleanup_old_tasks()
            except asyncio.CancelledError:
                break
            except Exception:
                pass

    async def _cleanup_old_tasks(self):
        """Remove tasks older than retention period."""
        cutoff = datetime.now() - timedelta(hours=self.retention_hours)

        async with self._lock:
            to_remove = [
                task_id for task_id, task in self.tasks.items()
                if task.created_at < cutoff
            ]
            for task_id in to_remove:
                del self.tasks[task_id]

    def get_task(self, task_id: str) -> Optional[BacktestTask]:
        """Get task by ID."""
        return self.tasks.get(task_id)

    def cancel_task(self, task_id: str) -> bool:
        """Cancel a task."""
        task = self.tasks.get(task_id)
        if not task:
            return False

        if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
            return False

        task.mark_cancelled()

        # Cancel running asyncio task if present
        if task_id in self.running_tasks:
            self.running_tasks[task_id].cancel()

        return True


# Global queue instance
backtest_queue = BacktestQueue()


async def init_queue():
    """Initialize the backtest queue."""
    await backtest_queue.start()


async def shutdown_queue():
    """Shutdown the backtest queue."""
    await backtest_queue.stop()
