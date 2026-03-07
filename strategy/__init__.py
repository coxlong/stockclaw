"""GMM Adaptive Trading Strategy

A trading strategy based on Gaussian Mixture Models (GMM) for market state detection
and adaptive position sizing.
"""

__version__ = "0.1.0"

from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.backtest_engine import BacktestEngine
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.position_manager import PositionManager
from strategy.core.trading_rules import TradingRuleEngine

__all__ = [
    "DataAdapter",
    "IndicatorAdapter",
    "GMMStateDetector",
    "PositionManager",
    "TradingRuleEngine",
    "GMMStrategy",
    "BacktestEngine",
]
