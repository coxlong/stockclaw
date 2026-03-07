"""Trading Rule Engine for different market states"""

from enum import Enum
from typing import Dict, Optional

import numpy as np
import pandas as pd

from strategy.core.gmm_detector import GMMStateDetector


class Signal(Enum):
    """Trading signals"""
    BUY = 1
    SELL = -1
    HOLD = 0


class TrendFollowingStrategy:
    """Trend following strategy for trending markets"""

    def __init__(
        self,
        fast_ma: int = 10,
        slow_ma: int = 30,
    ):
        """Initialize trend following strategy

        Args:
            fast_ma: Fast moving average period
            slow_ma: Slow moving average period
        """
        self.fast_ma = fast_ma
        self.slow_ma = slow_ma

    def generate_signal(
        self,
        df: pd.DataFrame,
        current_idx: int,
    ) -> Signal:
        """Generate trading signal based on trend following logic

        Args:
            df: DataFrame with OHLCV data
            current_idx: Current index position

        Returns:
            Trading signal (BUY, SELL, or HOLD)
        """
        if current_idx < self.slow_ma:
            return Signal.HOLD

        # Calculate moving averages
        close = df["close"].iloc[:current_idx + 1]
        fast_sma = close.rolling(window=self.fast_ma).mean().iloc[-1]
        slow_sma = close.rolling(window=self.slow_ma).mean().iloc[-1]

        # Previous values for crossover detection
        prev_fast = close.rolling(window=self.fast_ma).mean().iloc[-2]
        prev_slow = close.rolling(window=self.slow_ma).mean().iloc[-2]

        # Golden cross (fast crosses above slow)
        if prev_fast <= prev_slow and fast_sma > slow_sma:
            return Signal.BUY

        # Death cross (fast crosses below slow)
        if prev_fast >= prev_slow and fast_sma < slow_sma:
            return Signal.SELL

        return Signal.HOLD

    def get_indicators(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Get strategy indicators for visualization

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dictionary of indicator Series
        """
        return {
            f"SMA_{self.fast_ma}": df["close"].rolling(window=self.fast_ma).mean(),
            f"SMA_{self.slow_ma}": df["close"].rolling(window=self.slow_ma).mean(),
        }


class MeanReversionStrategy:
    """Mean reversion strategy for oscillating markets"""

    def __init__(
        self,
        bbands_length: int = 20,
        bbands_std: float = 2.0,
        threshold: float = 0.05,
    ):
        """Initialize mean reversion strategy

        Args:
            bbands_length: Bollinger Bands period
            bbands_std: Bollinger Bands standard deviation
            threshold: Threshold for band touch detection (0-1)
        """
        self.bbands_length = bbands_length
        self.bbands_std = bbands_std
        self.threshold = threshold

    def generate_signal(
        self,
        df: pd.DataFrame,
        current_idx: int,
    ) -> Signal:
        """Generate trading signal based on mean reversion logic

        Args:
            df: DataFrame with OHLCV data
            current_idx: Current index position

        Returns:
            Trading signal (BUY, SELL, or HOLD)
        """
        if current_idx < self.bbands_length:
            return Signal.HOLD

        # Get current data slice
        close = df["close"].iloc[:current_idx + 1]
        current_close = close.iloc[-1]

        # Calculate Bollinger Bands
        sma = close.rolling(window=self.bbands_length).mean().iloc[-1]
        std = close.rolling(window=self.bbands_length).std().iloc[-1]

        upper_band = sma + self.bbands_std * std
        lower_band = sma - self.bbands_std * std

        # Band width for threshold calculation
        band_width = upper_band - lower_band

        # Buy when price touches lower band (oversold)
        if current_close <= lower_band + band_width * self.threshold:
            return Signal.BUY

        # Sell when price touches upper band (overbought)
        if current_close >= upper_band - band_width * self.threshold:
            return Signal.SELL

        return Signal.HOLD

    def get_indicators(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Get strategy indicators for visualization

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dictionary of indicator Series
        """
        sma = df["close"].rolling(window=self.bbands_length).mean()
        std = df["close"].rolling(window=self.bbands_length).std()

        return {
            "BB_upper": sma + self.bbands_std * std,
            "BB_middle": sma,
            "BB_lower": sma - self.bbands_std * std,
        }


class RiskAversionStrategy:
    """Risk aversion strategy for high-risk markets"""

    def __init__(
        self,
        stop_trading: bool = True,
    ):
        """Initialize risk aversion strategy

        Args:
            stop_trading: If True, close all positions and stop trading
        """
        self.stop_trading = stop_trading

    def generate_signal(
        self,
        df: pd.DataFrame,
        current_idx: int,
        current_position: float = 0.0,
    ) -> Signal:
        """Generate trading signal based on risk aversion logic

        Args:
            df: DataFrame with OHLCV data
            current_idx: Current index position
            current_position: Current position size (0-1)

        Returns:
            Trading signal (BUY, SELL, or HOLD)
        """
        if not self.stop_trading:
            return Signal.HOLD

        # If we have a position, sell to close it
        if current_position > 0:
            return Signal.SELL

        # Otherwise, hold (don't open new positions)
        return Signal.HOLD

    def get_indicators(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Get strategy indicators for visualization

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dictionary of indicator Series
        """
        return {}


class TradingRuleEngine:
    """Trading rule engine that routes to appropriate strategy based on market state"""

    def __init__(
        self,
        config: Optional[Dict] = None,
    ):
        """Initialize trading rule engine

        Args:
            config: Configuration dictionary with strategy parameters
        """
        self.config = config or {}

        # Initialize strategies
        trend_config = self.config.get("trend_following", {})
        self.trend_strategy = TrendFollowingStrategy(
            fast_ma=trend_config.get("fast_ma", 10),
            slow_ma=trend_config.get("slow_ma", 30),
        )

        reversion_config = self.config.get("mean_reversion", {})
        self.reversion_strategy = MeanReversionStrategy(
            bbands_length=reversion_config.get("bbands_length", 20),
            bbands_std=reversion_config.get("bbands_std", 2.0),
            threshold=reversion_config.get("threshold", 0.05),
        )

        risk_config = self.config.get("risk_aversion", {})
        self.risk_strategy = RiskAversionStrategy(
            stop_trading=risk_config.get("stop_trading", True),
        )

    def get_signal(
        self,
        market_state: str,
        df: pd.DataFrame,
        current_idx: int,
        current_position: float = 0.0,
    ) -> Signal:
        """Get trading signal based on market state

        Args:
            market_state: Current market state label
            df: DataFrame with OHLCV data
            current_idx: Current index position
            current_position: Current position size (0-1)

        Returns:
            Trading signal
        """
        if market_state == GMMStateDetector.STATE_TREND:
            return self.trend_strategy.generate_signal(df, current_idx)

        elif market_state == GMMStateDetector.STATE_OSCILLATION:
            return self.reversion_strategy.generate_signal(df, current_idx)

        elif market_state == GMMStateDetector.STATE_RISK:
            return self.risk_strategy.generate_signal(df, current_idx, current_position)

        else:
            return Signal.HOLD

    def get_indicators(
        self,
        market_state: str,
        df: pd.DataFrame,
    ) -> Dict[str, pd.Series]:
        """Get indicators for the active strategy

        Args:
            market_state: Current market state label
            df: DataFrame with OHLCV data

        Returns:
            Dictionary of indicator Series
        """
        if market_state == GMMStateDetector.STATE_TREND:
            return self.trend_strategy.get_indicators(df)

        elif market_state == GMMStateDetector.STATE_OSCILLATION:
            return self.reversion_strategy.get_indicators(df)

        elif market_state == GMMStateDetector.STATE_RISK:
            return self.risk_strategy.get_indicators(df)

        else:
            return {}

    def get_all_indicators(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """Get all indicators from all strategies

        Args:
            df: DataFrame with OHLCV data

        Returns:
            Dictionary of all indicator Series
        """
        indicators = {}
        indicators.update(self.trend_strategy.get_indicators(df))
        indicators.update(self.reversion_strategy.get_indicators(df))
        indicators.update(self.risk_strategy.get_indicators(df))
        return indicators
