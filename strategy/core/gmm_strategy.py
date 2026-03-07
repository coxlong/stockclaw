"""GMM-based Adaptive Trading Strategy for Backtesting.py"""

from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
import yaml
from backtesting import Strategy

from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.position_manager import PositionManager
from strategy.core.trading_rules import Signal, TradingRuleEngine


class GMMStrategy(Strategy):
    """GMM-based adaptive trading strategy

    This strategy uses Gaussian Mixture Models to identify market states
    and adjusts trading logic and position sizing accordingly.
    """

    # Strategy parameters (can be optimized)
    n_components = 3
    max_iter = 100
    random_state = 42

    def __init__(self, broker, data, params):
        """Initialize strategy

        Args:
            broker: Backtesting.py broker instance
            data: Backtesting.py data instance
            params: Strategy parameters
        """
        super().__init__(broker, data, params)

        # Load configuration
        config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        # Initialize components
        self.data_adapter = DataAdapter(config_path)
        self.indicator_adapter = IndicatorAdapter(self.config.get("features", {}))

        # GMM detector
        gmm_config = self.config.get("gmm", {})
        self.gmm_detector = GMMStateDetector(
            n_components=gmm_config.get("n_components", self.n_components),
            max_iter=gmm_config.get("max_iter", self.max_iter),
            random_state=gmm_config.get("random_state", self.random_state),
            model_path=gmm_config.get("model_path"),
        )

        # Position manager
        position_config = self.config.get("position", {})
        self.position_manager = PositionManager(
            base_positions=position_config.get("base_positions"),
            max_change_per_day=position_config.get("max_change_per_day", 0.2),
            smoothing=position_config.get("smoothing", True),
        )

        # Trading rule engine
        trading_config = self.config.get("trading", {})
        self.trading_engine = TradingRuleEngine(trading_config)

        # State tracking
        self.features_df: Optional[pd.DataFrame] = None
        self.state_history: List[Dict] = []
        self.position_history: List[float] = []

    def init(self):
        """Initialize strategy - called once before backtesting starts"""
        # Build OHLCV DataFrame from backtesting data
        df = pd.DataFrame({
            "open": self.data.Open,
            "high": self.data.High,
            "low": self.data.Low,
            "close": self.data.Close,
            "volume": self.data.Volume,
        })
        df.index = pd.to_datetime(self.data.index)

        # Calculate features
        self.features_df = self.indicator_adapter.extract_features(
            df,
            standardize=True,
            dropna=True,
        )

        # Train GMM on available feature data
        if len(self.features_df) > 50:  # Need enough data for training
            self.gmm_detector.fit(self.features_df)

            # Save model if path is configured
            if self.gmm_detector.model_path:
                self.gmm_detector.save()
        else:
            raise ValueError("Insufficient data for GMM training")

    def next(self):
        """Execute trading logic for each bar - called for every candle"""
        # Get current date
        current_date = self.data.index[-1]

        # Skip if we don't have features for this date
        if current_date not in self.features_df.index:
            return

        # Get current features
        current_features = self.features_df.loc[[current_date]]

        # Get state probabilities
        state_probs = self.gmm_detector.get_state_probabilities(current_features)

        # Get dominant state
        dominant_state, dominant_prob = self.gmm_detector.get_dominant_state(
            current_features
        )

        # Calculate target position based on state probabilities
        target_position = self.position_manager.get_position_for_state_probs(
            state_probs
        )

        # Get trading signal based on dominant state
        # Build OHLCV DataFrame up to current point
        df = pd.DataFrame({
            "open": self.data.Open,
            "high": self.data.High,
            "low": self.data.Low,
            "close": self.data.Close,
            "volume": self.data.Volume,
        })
        df.index = pd.to_datetime(self.data.index)

        # Calculate current position size (0-1)
        current_position_size = self.position.size / self.equity if self.equity > 0 else 0

        signal = self.trading_engine.get_signal(
            dominant_state,
            df,
            current_idx=len(df) - 1,
            current_position=current_position_size,
        )

        # Execute trades based on signal and target position
        self._execute_trade(signal, target_position)

        # Record history
        self.state_history.append({
            "date": current_date,
            "state": dominant_state,
            "state_prob": dominant_prob,
            **state_probs,
        })
        self.position_history.append(target_position)

    def _execute_trade(self, signal: Signal, target_position: float) -> None:
        """Execute trade based on signal and target position

        Args:
            signal: Trading signal (BUY, SELL, HOLD)
            target_position: Target position size (0-1)
        """
        current_price = self.data.Close[-1]

        # Calculate target shares
        target_shares = int(self.equity * target_position / current_price)

        # Current shares held
        current_shares = self.position.size

        # Calculate trade size
        trade_shares = target_shares - current_shares

        # Apply signal filter - only trade in signal direction
        if signal == Signal.BUY and trade_shares > 0:
            self.buy(size=trade_shares)
        elif signal == Signal.SELL and trade_shares < 0:
            self.sell(size=abs(trade_shares))
        elif signal == Signal.HOLD:
            # For risk state, still adjust position to target
            if trade_shares > 0:
                self.buy(size=trade_shares)
            elif trade_shares < 0:
                self.sell(size=abs(trade_shares))

    def get_state_history(self) -> pd.DataFrame:
        """Get history of market states during backtest

        Returns:
            DataFrame with state history
        """
        return pd.DataFrame(self.state_history)

    def get_position_history(self) -> pd.DataFrame:
        """Get history of target positions during backtest

        Returns:
            DataFrame with position history
        """
        return pd.DataFrame({
            "target_position": self.position_history,
        })
