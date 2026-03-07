"""Pydantic schemas for API request/response models."""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


# ============ Data Module Schemas ============

class OHLCVData(BaseModel):
    """OHLCV data model."""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class StockDataResponse(BaseModel):
    """Stock data response."""
    symbol: str
    start_date: str
    end_date: str
    data: List[OHLCVData]


# ============ Features Module Schemas ============

class OHLCVItem(BaseModel):
    """OHLCV data item for feature calculation."""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class FeatureItem(BaseModel):
    """Feature data item with date."""
    date: str
    rsi: Optional[float] = None
    macd_hist: Optional[float] = None
    bb_width: Optional[float] = None
    price_deviation: Optional[float] = None
    atr_norm: Optional[float] = None
    stoch_k: Optional[float] = None
    obv_slope: Optional[float] = None
    volume_change: Optional[float] = None


class FeatureRequest(BaseModel):
    """Feature calculation request."""
    data: List[OHLCVItem] = Field(..., description="OHLCV data for calculation")
    indicators: List[str] = Field(
        default=["rsi", "macd", "bbands", "atr", "stoch", "obv", "volume_change"],
        description="List of indicators to calculate"
    )
    standardize: bool = Field(default=True, description="Apply Z-Score standardization")


class FeatureResponse(BaseModel):
    """Feature calculation response."""
    features: List[FeatureItem]
    indicators: List[str]
    count: int


# ============ Model Module Schemas ============

class TrainRequest(BaseModel):
    """Model training request."""
    symbol: str
    start_date: str
    end_date: str
    n_components: int = 3
    features: List[str] = ["rsi", "macd"]


class TrainResponse(BaseModel):
    """Model training response."""
    model_id: str
    symbol: str
    n_components: int
    state_labels: List[str]
    created_at: str


class ModelInfo(BaseModel):
    """Model information."""
    model_id: str
    symbol: str
    n_components: int
    state_labels: List[str]
    created_at: str


class ModelDetail(BaseModel):
    """Model detail response."""
    model_id: str
    symbol: str
    n_components: int
    state_labels: List[str]
    parameters: Dict[str, Any]
    feature_names: List[str]
    created_at: str


class PredictRequest(BaseModel):
    """Market state prediction request."""
    model_id: str
    recent_data: List[Dict[str, Any]]


class PredictResponse(BaseModel):
    """Market state prediction response."""
    state_probabilities: Dict[str, float]
    dominant_state: str
    confidence: float


# ============ Backtest Module Schemas ============

class TaskStatus(str, Enum):
    """Task status enum."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class BacktestRequest(BaseModel):
    """Backtest execution request."""
    symbol: str
    start_date: str
    end_date: str
    initial_cash: float = 100000.0
    commission: float = 0.001
    model_id: Optional[str] = None
    strategy_params: Optional[Dict[str, Any]] = None


class BacktestResponse(BaseModel):
    """Backtest submission response."""
    task_id: str
    status: TaskStatus
    message: str


class TaskStatusResponse(BaseModel):
    """Task status response."""
    task_id: str
    status: TaskStatus
    progress: float
    current_operation: Optional[str] = None
    created_at: str
    updated_at: str


class TradeRecord(BaseModel):
    """Trade record."""
    entry_date: str
    exit_date: Optional[str]
    entry_price: float
    exit_price: Optional[float]
    size: float
    pnl: Optional[float]
    return_pct: Optional[float]


class BacktestResult(BaseModel):
    """Backtest result."""
    task_id: str
    symbol: str
    start_date: str
    end_date: str
    initial_cash: float
    final_equity: float
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    trades: List[TradeRecord]
    equity_curve: List[Dict[str, Any]]
    state_history: Optional[List[Dict[str, Any]]] = None


# ============ Analysis Module Schemas ============

class AnalyzeRequest(BaseModel):
    """Market analysis request."""
    symbol: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class AnalyzeResponse(BaseModel):
    """Market analysis response with data and state."""
    symbol: str
    start_date: str
    end_date: str
    data: List[OHLCVData]
    state_probabilities: Dict[str, float]
    dominant_state: str
    confidence: float
    recommended_position: int  # 0-100 percentage
    stats: Dict[str, Any]


# ============ Strategy Module Schemas ============

class StrategyRunRequest(BaseModel):
    """Strategy run request (train + backtest)."""
    symbol: str
    train_start_date: str
    train_end_date: str
    backtest_start_date: str
    backtest_end_date: str
    initial_cash: float = 100000.0
    commission: float = 0.001
    n_components: int = 3


class StrategyTaskStatus(BaseModel):
    """Strategy task status with phase."""
    task_id: str
    status: TaskStatus
    progress: float
    phase: str  # "training" | "backtest" | "completed"
    current_operation: Optional[str] = None
    created_at: str
    updated_at: str


class StrategySummary(BaseModel):
    """Strategy summary for history list."""
    strategy_id: str
    symbol: str
    train_period: str
    backtest_period: str
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    created_at: str


class StrategyResult(BacktestResult):
    """Strategy result extends backtest result with model info."""
    model_id: str
    model_state_labels: List[str]


# ============ Error Schemas ============

class ErrorResponse(BaseModel):
    """Error response."""
    detail: str
    error_code: Optional[str] = None
