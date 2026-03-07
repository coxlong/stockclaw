"""Unit tests for Visualization module"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

# Skip tests if plotly is not installed
plotly = pytest.importorskip("plotly", reason="plotly not installed")

from strategy.utils.visualization import (
    create_dashboard,
    plot_backtest_results,
    plot_feature_distribution,
    plot_position_changes,
    plot_state_probabilities,
    save_figure,
)


@pytest.fixture
def sample_state_history():
    """Create sample state history data"""
    n = 100
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    # Create state probabilities that sum to 1
    trend_probs = np.random.uniform(0.3, 0.6, n)
    oscillation_probs = np.random.uniform(0.2, 0.4, n)
    risk_probs = 1 - trend_probs - oscillation_probs

    # Ensure non-negative
    risk_probs = np.maximum(risk_probs, 0.1)

    # Normalize to sum to 1
    total = trend_probs + oscillation_probs + risk_probs
    trend_probs /= total
    oscillation_probs /= total
    risk_probs /= total

    df = pd.DataFrame({
        "date": dates,
        "state": np.random.choice(["trend", "oscillation", "risk"], n),
        "state_prob": np.maximum(trend_probs, np.maximum(oscillation_probs, risk_probs)),
        "trend": trend_probs,
        "oscillation": oscillation_probs,
        "risk": risk_probs,
    })

    return df


@pytest.fixture
def sample_features_df():
    """Create sample features DataFrame"""
    np.random.seed(42)
    n = 100
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    df = pd.DataFrame({
        "price_deviation": np.random.randn(n),
        "atr_norm": np.abs(np.random.randn(n)),
        "rsi": np.random.uniform(0, 100, n),
        "macd_hist": np.random.randn(n),
        "bb_width": np.abs(np.random.randn(n)),
    }, index=dates)

    return df


@pytest.fixture
def sample_equity_curve():
    """Create sample equity curve"""
    np.random.seed(42)
    n = 100
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    returns = np.random.normal(0.001, 0.02, n)
    equity = 100000 * np.cumprod(1 + returns)

    return pd.Series(equity, index=dates)


@pytest.fixture
def sample_price_data():
    """Create sample price data"""
    np.random.seed(42)
    n = 100
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    base_price = 100
    prices = [base_price]
    for i in range(1, n):
        change = np.random.normal(0.001, 0.02)
        prices.append(prices[-1] * (1 + change))

    return pd.Series(prices, index=dates)


class TestPlotStateProbabilities:
    """Test cases for plot_state_probabilities"""

    def test_returns_figure(self, sample_state_history):
        """Test that function returns a plotly figure"""
        fig = plot_state_probabilities(sample_state_history)

        assert fig is not None
        assert hasattr(fig, "data")
        assert hasattr(fig, "layout")

    def test_with_price_data(self, sample_state_history, sample_price_data):
        """Test plotting with price data overlay"""
        fig = plot_state_probabilities(
            sample_state_history,
            price_data=sample_price_data,
        )

        assert fig is not None
        # Should have traces for price and state probabilities
        assert len(fig.data) >= 3  # price + at least 2 state probs

    def test_custom_title(self, sample_state_history):
        """Test with custom title"""
        custom_title = "Custom State Probabilities"
        fig = plot_state_probabilities(
            sample_state_history,
            title=custom_title,
        )

        assert fig.layout.title.text == custom_title

    def test_empty_data(self):
        """Test with empty data"""
        empty_df = pd.DataFrame({
            "date": pd.DatetimeIndex([]),
            "state": [],
            "state_prob": [],
            "trend": [],
            "oscillation": [],
            "risk": [],
        })

        fig = plot_state_probabilities(empty_df)
        assert fig is not None


class TestPlotFeatureDistribution:
    """Test cases for plot_feature_distribution"""

    def test_returns_figure(self, sample_features_df):
        """Test that function returns a plotly figure"""
        fig = plot_feature_distribution(sample_features_df)

        assert fig is not None
        assert hasattr(fig, "data")
        assert hasattr(fig, "layout")

    def test_with_labels(self, sample_features_df):
        """Test plotting with state labels"""
        labels = pd.Series(np.random.choice(
            ["trend", "oscillation", "risk"],
            len(sample_features_df),
        ))

        fig = plot_feature_distribution(
            sample_features_df,
            labels=labels,
        )

        assert fig is not None
        # Should have color dimension for labels
        assert len(fig.data) > 0

    def test_custom_features(self, sample_features_df):
        """Test with custom feature columns"""
        fig = plot_feature_distribution(
            sample_features_df,
            feature_x="rsi",
            feature_y="macd_hist",
        )

        assert fig is not None
        # Check axis titles
        assert fig.layout.xaxis.title.text == "rsi"
        assert fig.layout.yaxis.title.text == "macd_hist"

    def test_custom_title(self, sample_features_df):
        """Test with custom title"""
        custom_title = "Custom Feature Distribution"
        fig = plot_feature_distribution(
            sample_features_df,
            title=custom_title,
        )

        assert fig.layout.title.text == custom_title


class TestPlotPositionChanges:
    """Test cases for plot_position_changes"""

    def test_returns_figure(self):
        """Test that function returns a plotly figure"""
        position_history = [0.7, 0.5, 0.3, 0.5, 0.7]

        fig = plot_position_changes(position_history)

        assert fig is not None
        assert hasattr(fig, "data")
        assert hasattr(fig, "layout")

    def test_with_dates(self):
        """Test plotting with dates"""
        position_history = [0.7, 0.5, 0.3, 0.5, 0.7]
        dates = pd.date_range("2020-01-01", periods=5)

        fig = plot_position_changes(position_history, dates=dates)

        assert fig is not None

    def test_with_price_data(self, sample_price_data):
        """Test plotting with price data"""
        position_history = [0.7, 0.5, 0.3] * 33 + [0.7]  # Match length

        fig = plot_position_changes(
            position_history,
            price_data=sample_price_data,
        )

        assert fig is not None
        # Should have traces for price and position
        assert len(fig.data) >= 1

    def test_empty_positions(self):
        """Test with empty position history"""
        fig = plot_position_changes([])

        assert fig is not None


class TestPlotBacktestResults:
    """Test cases for plot_backtest_results"""

    def test_returns_figure(self, sample_equity_curve):
        """Test that function returns a plotly figure"""
        fig = plot_backtest_results(sample_equity_curve)

        assert fig is not None
        assert hasattr(fig, "data")
        assert hasattr(fig, "layout")

    def test_with_trades(self, sample_equity_curve):
        """Test plotting with trade markers"""
        trades = pd.DataFrame({
            "EntryTime": pd.to_datetime(["2020-01-10", "2020-01-20"]),
            "EntryPrice": [105, 110],
            "Size": [100, -100],
        })

        fig = plot_backtest_results(sample_equity_curve, trades=trades)

        assert fig is not None
        # Should have equity curve + buy/sell markers
        assert len(fig.data) >= 1

    def test_empty_trades(self, sample_equity_curve):
        """Test with empty trades DataFrame"""
        empty_trades = pd.DataFrame()

        fig = plot_backtest_results(sample_equity_curve, trades=empty_trades)

        assert fig is not None

    def test_custom_title(self, sample_equity_curve):
        """Test with custom title"""
        custom_title = "Custom Backtest Results"
        fig = plot_backtest_results(
            sample_equity_curve,
            title=custom_title,
        )

        assert fig.layout.title.text == custom_title


class TestSaveFigure:
    """Test cases for save_figure"""

    def test_save_html(self):
        """Test saving figure as HTML"""
        fig = plot_state_probabilities(pd.DataFrame({
            "date": pd.date_range("2020-01-01", periods=5),
            "state": ["trend"] * 5,
            "state_prob": [0.8] * 5,
            "trend": [0.8] * 5,
            "oscillation": [0.1] * 5,
            "risk": [0.1] * 5,
        }))

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.html")
            save_figure(fig, filepath)

            assert os.path.exists(filepath)
            assert os.path.getsize(filepath) > 0

    def test_creates_parent_directory(self):
        """Test that parent directory is created if needed"""
        fig = plot_state_probabilities(pd.DataFrame({
            "date": pd.date_range("2020-01-01", periods=5),
            "state": ["trend"] * 5,
            "state_prob": [0.8] * 5,
            "trend": [0.8] * 5,
            "oscillation": [0.1] * 5,
            "risk": [0.1] * 5,
        }))

        with tempfile.TemporaryDirectory() as tmpdir:
            nested_dir = os.path.join(tmpdir, "nested", "dir")
            filepath = os.path.join(nested_dir, "test.html")
            save_figure(fig, filepath)

            assert os.path.exists(nested_dir)
            assert os.path.exists(filepath)


class TestCreateDashboard:
    """Test cases for create_dashboard"""

    def test_returns_figure(
        self,
        sample_state_history,
        sample_features_df,
        sample_equity_curve,
        sample_price_data,
    ):
        """Test that function returns a plotly figure"""
        position_history = [0.7, 0.5, 0.3] * 33 + [0.7]

        fig = create_dashboard(
            state_history=sample_state_history,
            position_history=position_history,
            features_df=sample_features_df,
            equity_curve=sample_equity_curve,
            price_data=sample_price_data,
        )

        assert fig is not None
        assert hasattr(fig, "data")
        assert hasattr(fig, "layout")

    def test_saves_to_file(
        self,
        sample_state_history,
        sample_features_df,
        sample_equity_curve,
        sample_price_data,
    ):
        """Test saving dashboard to file"""
        position_history = [0.7, 0.5, 0.3] * 33 + [0.7]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "dashboard.html")

            fig = create_dashboard(
                state_history=sample_state_history,
                position_history=position_history,
                features_df=sample_features_df,
                equity_curve=sample_equity_curve,
                price_data=sample_price_data,
                output_path=output_path,
            )

            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0

    def test_dashboard_layout(
        self,
        sample_state_history,
        sample_features_df,
        sample_equity_curve,
        sample_price_data,
    ):
        """Test dashboard has correct layout"""
        position_history = [0.7, 0.5, 0.3] * 33 + [0.7]

        fig = create_dashboard(
            state_history=sample_state_history,
            position_history=position_history,
            features_df=sample_features_df,
            equity_curve=sample_equity_curve,
            price_data=sample_price_data,
        )

        # Check layout properties
        assert fig.layout.title.text == "GMM Strategy Dashboard"
        assert fig.layout.height == 900


class TestVisualizationIntegration:
    """Integration tests for visualization module"""

    def test_complete_visualization_workflow(
        self,
        sample_state_history,
        sample_features_df,
        sample_equity_curve,
        sample_price_data,
    ):
        """Test complete visualization workflow"""
        position_history = [0.7, 0.5, 0.3] * 33 + [0.7]

        # Create all plots
        fig1 = plot_state_probabilities(sample_state_history, sample_price_data)
        fig2 = plot_feature_distribution(sample_features_df)
        fig3 = plot_position_changes(position_history, price_data=sample_price_data)
        fig4 = plot_backtest_results(sample_equity_curve)
        fig5 = create_dashboard(
            sample_state_history,
            position_history,
            sample_features_df,
            sample_equity_curve,
            sample_price_data,
        )

        # All should be valid figures
        for fig in [fig1, fig2, fig3, fig4, fig5]:
            assert fig is not None
            assert hasattr(fig, "data")
            assert hasattr(fig, "layout")

        # Save one figure
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test.html")
            save_figure(fig1, filepath)
            assert os.path.exists(filepath)
