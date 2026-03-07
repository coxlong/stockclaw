"""Unit tests for GMM Strategy"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest
import yaml

# Skip tests if backtesting is not properly configured
pytest.importorskip("backtesting", reason="backtesting.py not installed")

from backtesting import Strategy

from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.trading_rules import Signal


@pytest.fixture
def sample_ohlcv_data():
    """Create sample OHLCV data for backtesting"""
    np.random.seed(42)
    n = 200
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    # Generate realistic price data
    base_price = 100
    prices = [base_price]
    for i in range(1, n):
        change = np.random.normal(0.001, 0.02)
        prices.append(prices[-1] * (1 + change))

    df = pd.DataFrame({
        "Open": np.array(prices) * (1 + np.random.normal(0, 0.001, n)),
        "High": np.array(prices) * (1 + np.abs(np.random.normal(0, 0.01, n))),
        "Low": np.array(prices) * (1 - np.abs(np.random.normal(0, 0.01, n))),
        "Close": prices,
        "Volume": np.random.randint(1000000, 10000000, n),
    }, index=dates)

    return df


@pytest.fixture
def mock_config():
    """Create mock configuration"""
    return {
        "data": {"cache_dir": "./data/cache", "adjust": "qfq"},
        "features": {
            "rsi": {"length": 14},
            "macd": {"fast": 12, "slow": 26, "signal": 9},
            "bbands": {"length": 20, "std": 2},
        },
        "gmm": {
            "n_components": 3,
            "max_iter": 100,
            "random_state": 42,
            "model_path": None,
        },
        "position": {
            "base_positions": {"trend": 0.7, "oscillation": 0.3, "risk": 0.1},
            "max_change_per_day": 0.2,
            "smoothing": True,
        },
        "trading": {
            "trend": {"rsi_overbought": 70, "rsi_oversold": 30},
            "oscillation": {"bb_threshold": 0.1},
            "risk": {"max_position": 0.1},
        },
        "backtest": {"initial_cash": 100000, "commission": 0.0003},
    }


@pytest.fixture
def temp_config_file(mock_config):
    """Create temporary config file"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        yaml.dump(mock_config, f)
        temp_path = f.name

    yield temp_path

    if os.path.exists(temp_path):
        os.unlink(temp_path)


class TestGMMStrategy:
    """Test cases for GMMStrategy"""

    def test_strategy_class_exists(self):
        """Test that GMMStrategy class exists and inherits from Strategy"""
        assert issubclass(GMMStrategy, Strategy)

    def test_strategy_default_params(self):
        """Test strategy default parameters"""
        assert GMMStrategy.n_components == 3
        assert GMMStrategy.max_iter == 100
        assert GMMStrategy.random_state == 42

    @patch("strategy.core.gmm_strategy.yaml.safe_load")
    @patch("strategy.core.gmm_strategy.open")
    @patch("pathlib.Path.exists")
    def test_strategy_initialization(self, mock_exists, mock_open, mock_yaml_load, mock_config):
        """Test strategy initialization"""
        mock_exists.return_value = True
        mock_yaml_load.return_value = mock_config

        # Create mock broker and data
        mock_broker = MagicMock()
        mock_data = MagicMock()
        mock_data.Open = np.array([100, 101, 102])
        mock_data.High = np.array([101, 102, 103])
        mock_data.Low = np.array([99, 100, 101])
        mock_data.Close = np.array([100, 101, 102])
        mock_data.Volume = np.array([1000, 2000, 3000])
        mock_data.index = pd.date_range("2020-01-01", periods=3)

        strategy = GMMStrategy(mock_broker, mock_data, {})

        assert strategy.data_adapter is not None
        assert strategy.indicator_adapter is not None
        assert strategy.gmm_detector is not None
        assert strategy.position_manager is not None
        assert strategy.trading_engine is not None
        assert strategy.state_history == []
        assert strategy.position_history == []

    def test_get_state_history_empty(self):
        """Test getting state history when empty"""
        mock_broker = MagicMock()
        mock_data = MagicMock()

        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.state_history = []

            history = strategy.get_state_history()
            assert isinstance(history, pd.DataFrame)
            assert len(history) == 0

    def test_get_state_history_with_data(self):
        """Test getting state history with data"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.state_history = [
                {"date": "2020-01-01", "state": "trend", "state_prob": 0.8, "trend": 0.8, "oscillation": 0.1, "risk": 0.1},
                {"date": "2020-01-02", "state": "oscillation", "state_prob": 0.7, "trend": 0.2, "oscillation": 0.7, "risk": 0.1},
            ]

            history = strategy.get_state_history()
            assert isinstance(history, pd.DataFrame)
            assert len(history) == 2
            assert "date" in history.columns
            assert "state" in history.columns
            assert "state_prob" in history.columns

    def test_get_position_history_empty(self):
        """Test getting position history when empty"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.position_history = []

            history = strategy.get_position_history()
            assert isinstance(history, pd.DataFrame)
            assert len(history) == 0

    def test_get_position_history_with_data(self):
        """Test getting position history with data"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.position_history = [0.7, 0.5, 0.3, 0.1]

            history = strategy.get_position_history()
            assert isinstance(history, pd.DataFrame)
            assert len(history) == 4
            assert "target_position" in history.columns
            assert history["target_position"].tolist() == [0.7, 0.5, 0.3, 0.1]

    def test_execute_trade_buy(self):
        """Test executing buy trade"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.equity = 100000
            strategy.position = MagicMock()
            strategy.position.size = 0
            strategy.data = MagicMock()
            strategy.data.Close = pd.Series([100])
            strategy.buy = MagicMock()
            strategy.sell = MagicMock()

            strategy._execute_trade(Signal.BUY, 0.7)

            # Should call buy with calculated shares
            strategy.buy.assert_called_once()
            call_args = strategy.buy.call_args
            assert "size" in call_args.kwargs

    def test_execute_trade_sell(self):
        """Test executing sell trade"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.equity = 100000
            strategy.position = MagicMock()
            strategy.position.size = 700  # Already holding position
            strategy.data = MagicMock()
            strategy.data.Close = pd.Series([100])
            strategy.buy = MagicMock()
            strategy.sell = MagicMock()

            strategy._execute_trade(Signal.SELL, 0.1)

            # Should call sell with calculated shares
            strategy.sell.assert_called_once()
            call_args = strategy.sell.call_args
            assert "size" in call_args.kwargs

    def test_execute_trade_hold(self):
        """Test executing hold signal"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.equity = 100000
            strategy.position = MagicMock()
            strategy.position.size = 0
            strategy.data = MagicMock()
            strategy.data.Close = pd.Series([100])
            strategy.buy = MagicMock()
            strategy.sell = MagicMock()

            strategy._execute_trade(Signal.HOLD, 0.5)

            # Should still adjust position for hold signal
            strategy.buy.assert_called_once()

    def test_execute_trade_no_trade_on_wrong_signal(self):
        """Test that no trade happens when signal doesn't match direction"""
        with patch.object(GMMStrategy, "__init__", lambda s, b, d, p: None):
            strategy = GMMStrategy.__new__(GMMStrategy)
            strategy.equity = 100000
            strategy.position = MagicMock()
            strategy.position.size = 0
            strategy.data = MagicMock()
            strategy.data.Close = pd.Series([100])
            strategy.buy = MagicMock()
            strategy.sell = MagicMock()

            # BUY signal but target < current (should sell) - should not execute
            strategy.position.size = 700
            strategy._execute_trade(Signal.BUY, 0.1)
            strategy.buy.assert_not_called()
            strategy.sell.assert_not_called()


class TestGMMStrategyIntegration:
    """Integration tests for GMMStrategy"""

    @pytest.mark.slow
    def test_strategy_with_backtesting_engine(self, sample_ohlcv_data, temp_config_file):
        """Test strategy integration with backtesting engine"""
        from backtesting import Backtest

        # Create backtest
        bt = Backtest(
            sample_ohlcv_data,
            GMMStrategy,
            cash=100000,
            commission=0.0003,
        )

        # Run backtest - may raise error due to insufficient data or other issues
        # but should not raise import or basic initialization errors
        try:
            results = bt.run()
            assert results is not None
        except ValueError as e:
            # Expected if not enough data for GMM training
            assert "Insufficient data" in str(e) or "empty" in str(e).lower()

    def test_strategy_init_with_insufficient_data(self):
        """Test that strategy raises error with insufficient data"""
        from backtesting import Backtest

        # Create very small dataset
        small_data = pd.DataFrame({
            "Open": [100, 101],
            "High": [101, 102],
            "Low": [99, 100],
            "Close": [100, 101],
            "Volume": [1000, 2000],
        }, index=pd.date_range("2020-01-01", periods=2))

        bt = Backtest(
            small_data,
            GMMStrategy,
            cash=100000,
            commission=0.0003,
        )

        with pytest.raises(ValueError, match="Insufficient data"):
            bt.run()
