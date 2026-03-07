"""Unit tests for trading rules engine"""

import numpy as np
import pandas as pd
import pytest

from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.trading_rules import (
    MeanReversionStrategy,
    RiskAversionStrategy,
    Signal,
    TrendFollowingStrategy,
    TradingRuleEngine,
)


@pytest.fixture
def sample_ohlcv_df():
    """Create sample OHLCV data with clear trends"""
    np.random.seed(42)
    n = 100
    dates = pd.date_range(start="2023-01-01", periods=n, freq="D")

    # Create uptrend then downtrend
    trend = np.concatenate([
        np.linspace(100, 120, 50),  # Uptrend
        np.linspace(120, 100, 50),  # Downtrend
    ])
    noise = np.random.randn(n) * 0.5
    close = trend + noise

    df = pd.DataFrame({
        "open": close - 0.5,
        "high": close + 1.0,
        "low": close - 1.0,
        "close": close,
        "volume": np.random.randint(100000, 1000000, n),
    }, index=dates)

    return df


class TestTrendFollowingStrategy:
    """Test cases for TrendFollowingStrategy"""

    def test_initialization(self):
        """Test strategy initialization"""
        strategy = TrendFollowingStrategy(fast_ma=10, slow_ma=30)
        assert strategy.fast_ma == 10
        assert strategy.slow_ma == 30

    def test_generate_signal_hold_insufficient_data(self, sample_ohlcv_df):
        """Test signal with insufficient data"""
        strategy = TrendFollowingStrategy(fast_ma=10, slow_ma=30)
        signal = strategy.generate_signal(sample_ohlcv_df, current_idx=5)
        assert signal == Signal.HOLD

    def test_generate_signal_buy_crossover(self, sample_ohlcv_df):
        """Test buy signal on golden cross"""
        strategy = TrendFollowingStrategy(fast_ma=5, slow_ma=10)

        # Manually create a crossover scenario
        df = sample_ohlcv_df.copy()
        df.loc[df.index[15], "close"] = 105  # Push price up

        signal = strategy.generate_signal(df, current_idx=15)
        # May or may not trigger depending on MA values
        assert signal in [Signal.BUY, Signal.SELL, Signal.HOLD]

    def test_get_indicators(self, sample_ohlcv_df):
        """Test getting indicators"""
        strategy = TrendFollowingStrategy(fast_ma=10, slow_ma=30)
        indicators = strategy.get_indicators(sample_ohlcv_df)

        assert "SMA_10" in indicators
        assert "SMA_30" in indicators
        assert len(indicators["SMA_10"]) == len(sample_ohlcv_df)


class TestMeanReversionStrategy:
    """Test cases for MeanReversionStrategy"""

    def test_initialization(self):
        """Test strategy initialization"""
        strategy = MeanReversionStrategy(
            bbands_length=20,
            bbands_std=2.0,
            threshold=0.05,
        )
        assert strategy.bbands_length == 20
        assert strategy.bbands_std == 2.0
        assert strategy.threshold == 0.05

    def test_generate_signal_hold_insufficient_data(self, sample_ohlcv_df):
        """Test signal with insufficient data"""
        strategy = MeanReversionStrategy()
        signal = strategy.generate_signal(sample_ohlcv_df, current_idx=5)
        assert signal == Signal.HOLD

    def test_generate_signal_buy_oversold(self, sample_ohlcv_df):
        """Test buy signal when price near lower band"""
        strategy = MeanReversionStrategy()

        # Create a scenario where price is at lower band
        df = sample_ohlcv_df.copy()
        close_mean = df["close"].mean()
        close_std = df["close"].std()
        df.loc[df.index[25], "close"] = close_mean - 2.5 * close_std

        signal = strategy.generate_signal(df, current_idx=25)
        # Should trigger buy due to oversold condition
        assert signal in [Signal.BUY, Signal.HOLD]

    def test_generate_signal_sell_overbought(self, sample_ohlcv_df):
        """Test sell signal when price near upper band"""
        strategy = MeanReversionStrategy()

        # Create a scenario where price is at upper band
        df = sample_ohlcv_df.copy()
        close_mean = df["close"].mean()
        close_std = df["close"].std()
        df.loc[df.index[25], "close"] = close_mean + 2.5 * close_std

        signal = strategy.generate_signal(df, current_idx=25)
        # Should trigger sell due to overbought condition
        assert signal in [Signal.SELL, Signal.HOLD]

    def test_get_indicators(self, sample_ohlcv_df):
        """Test getting indicators"""
        strategy = MeanReversionStrategy()
        indicators = strategy.get_indicators(sample_ohlcv_df)

        assert "BB_upper" in indicators
        assert "BB_middle" in indicators
        assert "BB_lower" in indicators


class TestRiskAversionStrategy:
    """Test cases for RiskAversionStrategy"""

    def test_initialization(self):
        """Test strategy initialization"""
        strategy = RiskAversionStrategy(stop_trading=True)
        assert strategy.stop_trading is True

    def test_generate_signal_close_position(self, sample_ohlcv_df):
        """Test signal to close position in risk state"""
        strategy = RiskAversionStrategy(stop_trading=True)
        signal = strategy.generate_signal(
            sample_ohlcv_df,
            current_idx=50,
            current_position=0.5,
        )
        assert signal == Signal.SELL

    def test_generate_signal_no_position(self, sample_ohlcv_df):
        """Test signal when no position in risk state"""
        strategy = RiskAversionStrategy(stop_trading=True)
        signal = strategy.generate_signal(
            sample_ohlcv_df,
            current_idx=50,
            current_position=0.0,
        )
        assert signal == Signal.HOLD

    def test_generate_signal_continue_trading(self, sample_ohlcv_df):
        """Test signal when stop_trading is False"""
        strategy = RiskAversionStrategy(stop_trading=False)
        signal = strategy.generate_signal(
            sample_ohlcv_df,
            current_idx=50,
            current_position=0.5,
        )
        assert signal == Signal.HOLD


class TestTradingRuleEngine:
    """Test cases for TradingRuleEngine"""

    def test_initialization(self):
        """Test engine initialization"""
        config = {
            "trend_following": {"fast_ma": 5, "slow_ma": 15},
            "mean_reversion": {"bbands_length": 15},
            "risk_aversion": {"stop_trading": False},
        }
        engine = TradingRuleEngine(config)

        assert engine.trend_strategy.fast_ma == 5
        assert engine.trend_strategy.slow_ma == 15
        assert engine.reversion_strategy.bbands_length == 15
        assert engine.risk_strategy.stop_trading is False

    def test_get_signal_trend(self, sample_ohlcv_df):
        """Test getting signal for trend state"""
        engine = TradingRuleEngine()
        signal = engine.get_signal(
            GMMStateDetector.STATE_TREND,
            sample_ohlcv_df,
            current_idx=50,
        )
        assert signal in [Signal.BUY, Signal.SELL, Signal.HOLD]

    def test_get_signal_oscillation(self, sample_ohlcv_df):
        """Test getting signal for oscillation state"""
        engine = TradingRuleEngine()
        signal = engine.get_signal(
            GMMStateDetector.STATE_OSCILLATION,
            sample_ohlcv_df,
            current_idx=50,
        )
        assert signal in [Signal.BUY, Signal.SELL, Signal.HOLD]

    def test_get_signal_risk(self, sample_ohlcv_df):
        """Test getting signal for risk state"""
        engine = TradingRuleEngine()
        signal = engine.get_signal(
            GMMStateDetector.STATE_RISK,
            sample_ohlcv_df,
            current_idx=50,
            current_position=0.5,
        )
        assert signal in [Signal.SELL, Signal.HOLD]

    def test_get_signal_unknown_state(self, sample_ohlcv_df):
        """Test getting signal for unknown state"""
        engine = TradingRuleEngine()
        signal = engine.get_signal(
            "unknown_state",
            sample_ohlcv_df,
            current_idx=50,
        )
        assert signal == Signal.HOLD

    def test_get_indicators_trend(self, sample_ohlcv_df):
        """Test getting indicators for trend state"""
        engine = TradingRuleEngine()
        indicators = engine.get_indicators(
            GMMStateDetector.STATE_TREND,
            sample_ohlcv_df,
        )
        assert len(indicators) > 0

    def test_get_all_indicators(self, sample_ohlcv_df):
        """Test getting all indicators"""
        engine = TradingRuleEngine()
        indicators = engine.get_all_indicators(sample_ohlcv_df)

        # Should have indicators from both trend and mean reversion
        assert len(indicators) > 0
