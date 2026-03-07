"""Backtest execution endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from datetime import datetime

import sys
from pathlib import Path

# Add strategy to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from api.models.schemas import (
    BacktestRequest, BacktestResponse, TaskStatusResponse,
    BacktestResult, TaskStatus, TradeRecord
)
from api.tasks.backtest_queue import backtest_queue

router = APIRouter()


@router.post("/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """Submit a backtest task."""
    try:
        task = await backtest_queue.submit(
            symbol=request.symbol,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_cash=request.initial_cash,
            commission=request.commission,
            model_id=request.model_id,
            strategy_params=request.strategy_params,
        )

        return BacktestResponse(
            task_id=task.task_id,
            status=TaskStatus(task.status.value),
            message=f"Backtest task submitted successfully. Task ID: {task.task_id}",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit backtest: {e}")


@router.get("/{task_id}/status", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Get backtest task status."""
    task = backtest_queue.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    return TaskStatusResponse(
        task_id=task.task_id,
        status=TaskStatus(task.status.value),
        progress=task.progress,
        current_operation=task.current_operation,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
    )


@router.get("/{task_id}/results", response_model=BacktestResult)
async def get_task_results(task_id: str):
    """Get backtest results."""
    task = backtest_queue.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    if task.status != TaskStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Task {task_id} is not completed. Current status: {task.status.value}"
        )

    if not task.result:
        raise HTTPException(status_code=500, detail="Task completed but no results found")

    result = task.result

    # Convert trades to TradeRecord objects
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

    return BacktestResult(
        task_id=result["task_id"],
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


@router.post("/{task_id}/cancel")
async def cancel_task(task_id: str):
    """Cancel a backtest task."""
    task = backtest_queue.get_task(task_id)

    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    if task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED]:
        raise HTTPException(
            status_code=400,
            detail=f"Task {task_id} cannot be cancelled. Current status: {task.status.value}"
        )

    success = backtest_queue.cancel_task(task_id)

    if success:
        return {"message": f"Task {task_id} cancelled successfully"}
    else:
        raise HTTPException(status_code=500, detail=f"Failed to cancel task {task_id}")
