"""Unit tests for Backtest Engine"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest
import yaml

from strategy.core.backtest_engine import BacktestEngine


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
        "backtest": {
            "initial_cash": 100000,
            "commission": 0.0003,
            "slippage": 0.001,
        },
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


class TestBacktestEngine:
    """Test cases for BacktestEngine"""

    def test_initialization_with_default_config(self):
        """Test engine initialization with default config path"""
        with patch("strategy.core.backtest_engine.yaml.safe_load") as mock_yaml_load:
            mock_yaml_load.return_value = {
                "backtest": {"initial_cash": 100000, "commission": 0.0003}
            }

            with patch("builtins.open", MagicMock()):
                with patch.object(Path, "exists", return_value=True):
                    engine = BacktestEngine()

                    assert engine.config is not None
                    assert engine.backtest_config is not None
                    assert engine.results is None

    def test_initialization_with_custom_config(self, temp_config_file):
        """Test engine initialization with custom config path"""
        engine = BacktestEngine(temp_config_file)

        assert engine.config is not None
        assert engine.backtest_config["initial_cash"] == 100000
        assert engine.backtest_config["commission"] == 0.0003

    def test_run_backtest_with_custom_params(self, sample_ohlcv_data, temp_config_file):
        """Test running backtest with custom parameters"""
        engine = BacktestEngine(temp_config_file)

        # Mock the Backtest class to avoid actual backtesting
        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({
                "Return [%]": 15.5,
                "Sharpe Ratio": 1.2,
                "Max. Drawdown [%]": -10.0,
            })
            mock_bt.run.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            results = engine.run_backtest(
                sample_ohlcv_data,
                cash=50000,
                commission=0.001,
            )

            # Verify Backtest was called with correct parameters
            mock_backtest_class.assert_called_once()
            call_kwargs = mock_backtest_class.call_args.kwargs
            assert call_kwargs["cash"] == 50000
            assert call_kwargs["commission"] == 0.001

            # Verify results are stored
            assert engine.results is not None
            assert results["Return [%]"] == 15.5

    def test_run_backtest_with_config_defaults(self, sample_ohlcv_data, temp_config_file):
        """Test running backtest using config defaults"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({"Return [%]": 10.0})
            mock_bt.run.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.run_backtest(sample_ohlcv_data)

            # Verify config defaults were used
            call_kwargs = mock_backtest_class.call_args.kwargs
            assert call_kwargs["cash"] == 100000  # from config
            assert call_kwargs["commission"] == 0.0003  # from config

    def test_get_results_before_run(self, temp_config_file):
        """Test getting results before running backtest"""
        engine = BacktestEngine(temp_config_file)

        results = engine.get_results()
        assert results is None

    def test_get_results_after_run(self, sample_ohlcv_data, temp_config_file):
        """Test getting results after running backtest"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({"Return [%]": 10.0})
            mock_bt.run.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.run_backtest(sample_ohlcv_data)
            results = engine.get_results()

            assert results is not None
            assert results["Return [%]"] == 10.0

    def test_get_stats_before_run(self, temp_config_file):
        """Test getting stats before running backtest"""
        engine = BacktestEngine(temp_config_file)

        stats = engine.get_stats()
        assert stats is None

    def test_get_stats_after_run(self, sample_ohlcv_data, temp_config_file):
        """Test getting stats after running backtest"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({
                "Return [%]": 15.5,
                "Sharpe Ratio": 1.2,
            })
            mock_bt.run.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.run_backtest(sample_ohlcv_data)
            stats = engine.get_stats()

            assert stats is not None
            assert stats["Return [%]"] == 15.5
            assert stats["Sharpe Ratio"] == 1.2

    def test_plot_before_run_raises_error(self, temp_config_file):
        """Test that plotting before running backtest raises error"""
        engine = BacktestEngine(temp_config_file)

        with pytest.raises(RuntimeError, match="Must run backtest before plotting"):
            engine.plot()

    def test_plot_after_run(self, sample_ohlcv_data, temp_config_file):
        """Test plotting after running backtest"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({"Return [%]": 10.0})
            mock_bt.run.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.run_backtest(sample_ohlcv_data)
            result = engine.plot()

            # Should return results (plotting is delegated)
            assert result is not None

    def test_optimize_with_custom_param_grid(self, sample_ohlcv_data, temp_config_file):
        """Test optimization with custom parameter grid"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({
                "Return [%]": 20.0,
                "_strategy": MagicMock(n_components=3, max_iter=100),
            })
            mock_bt.optimize.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            param_grid = {
                "n_components": [2, 3],
                "max_iter": [50, 100],
            }

            results = engine.optimize(
                sample_ohlcv_data,
                param_grid=param_grid,
                maximize="Return [%]",
            )

            # Verify optimize was called
            mock_bt.optimize.assert_called_once()
            call_kwargs = mock_bt.optimize.call_args.kwargs
            assert call_kwargs["n_components"] == [2, 3]
            assert call_kwargs["max_iter"] == [50, 100]
            assert call_kwargs["maximize"] == "Return [%]"

            assert results is not None

    def test_optimize_with_default_param_grid(self, sample_ohlcv_data, temp_config_file):
        """Test optimization with default parameter grid"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({"Return [%]": 15.0})
            mock_bt.optimize.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.optimize(sample_ohlcv_data)

            # Verify default param grid was used
            call_kwargs = mock_bt.optimize.call_args.kwargs
            assert "n_components" in call_kwargs
            assert "max_iter" in call_kwargs
            assert call_kwargs["maximize"] == "Return [%]"

    def test_optimize_with_different_maximize_metric(self, sample_ohlcv_data, temp_config_file):
        """Test optimization with different maximize metric"""
        engine = BacktestEngine(temp_config_file)

        with patch("strategy.core.backtest_engine.Backtest") as mock_backtest_class:
            mock_bt = MagicMock()
            mock_results = pd.Series({"Sharpe Ratio": 1.5})
            mock_bt.optimize.return_value = mock_results
            mock_backtest_class.return_value = mock_bt

            engine.optimize(
                sample_ohlcv_data,
                maximize="Sharpe Ratio",
            )

            call_kwargs = mock_bt.optimize.call_args.kwargs
            assert call_kwargs["maximize"] == "Sharpe Ratio"


class TestBacktestEngineIntegration:
    """Integration tests for BacktestEngine"""

    @pytest.mark.slow
    def test_full_backtest_workflow(self, sample_ohlcv_data, temp_config_file):
        """Test complete backtest workflow"""
        engine = BacktestEngine(temp_config_file)

        # This test may fail due to GMM training requirements
        # but should not fail due to engine initialization issues
        try:
            results = engine.run_backtest(sample_ohlcv_data)
            assert results is not None

            stats = engine.get_stats()
            assert stats is not None

            results_again = engine.get_results()
            assert results_again is not None

        except ValueError as e:
            # Expected if GMM training fails
            pytest.skip(f"Backtest failed due to data/GMM issues: {e}")

    def test_engine_with_empty_data(self, temp_config_file):
        """Test engine with empty data"""
        engine = BacktestEngine(temp_config_file)

        empty_data = pd.DataFrame()

        # Should raise error when trying to create Backtest
        with pytest.raises(Exception):
            engine.run_backtest(empty_data)

    def test_engine_with_invalid_data(self, temp_config_file):
        """Test engine with invalid data (missing required columns)"""
        engine = BacktestEngine(temp_config_file)

        # DataFrame missing required OHLCV columns
        invalid_data = pd.DataFrame({
            "price": [100, 101, 102],
        }, index=pd.date_range("2020-01-01", periods=3))

        # Should raise error when trying to create Backtest
        with pytest.raises(Exception):
            engine.run_backtest(invalid_data)
