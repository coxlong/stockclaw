"""End-to-end integration tests for GMM Adaptive Trading Strategy"""

import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

# Import all main components
from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.backtest_engine import BacktestEngine
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.position_manager import PositionManager
from strategy.core.trading_rules import Signal, TradingRuleEngine
from strategy.utils.visualization import (
    create_dashboard,
    plot_backtest_results,
    plot_feature_distribution,
    plot_position_changes,
    plot_state_probabilities,
)


@pytest.fixture
def sample_ohlcv_data():
    """Create sample OHLCV data for testing"""
    np.random.seed(42)
    n = 300  # Need enough data for GMM training
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    # Generate realistic price data with different market regimes
    base_price = 100
    prices = [base_price]

    for i in range(1, n):
        # Simulate different market conditions
        if i < n // 3:
            # Trending up
            change = np.random.normal(0.002, 0.015)
        elif i < 2 * n // 3:
            # Oscillating
            change = np.random.normal(0, 0.025)
        else:
            # High volatility
            change = np.random.normal(-0.001, 0.035)

        prices.append(prices[-1] * (1 + change))

    df = pd.DataFrame({
        "open": np.array(prices) * (1 + np.random.normal(0, 0.001, n)),
        "high": np.array(prices) * (1 + np.abs(np.random.normal(0, 0.012, n))),
        "low": np.array(prices) * (1 - np.abs(np.random.normal(0, 0.012, n))),
        "close": prices,
        "volume": np.random.randint(1000000, 10000000, n),
    }, index=dates)

    return df


@pytest.fixture
def mock_akshare_data():
    """Create mock AKShare data format"""
    np.random.seed(42)
    n = 300
    dates = pd.date_range(start="2020-01-01", periods=n, freq="D")

    return pd.DataFrame({
        "日期": dates,
        "开盘": np.random.uniform(90, 110, n),
        "最高": np.random.uniform(95, 115, n),
        "最低": np.random.uniform(85, 105, n),
        "收盘": np.random.uniform(90, 110, n),
        "成交量": np.random.randint(1000000, 10000000, n),
    })


class TestDataToFeaturesPipeline:
    """Integration tests for data download to features pipeline"""

    @patch("strategy.adapters.data_adapter.ak")
    def test_data_adapter_integration(self, mock_ak, mock_akshare_data):
        """Test data adapter can fetch and process data"""
        mock_ak.stock_zh_a_hist.return_value = mock_akshare_data

        adapter = DataAdapter()

        # Mock the cache to avoid file operations
        with patch.object(adapter, "_get_cache_path", return_value=None):
            df = adapter.get_stock_data(
                symbol="000001",
                start_date="2020-01-01",
                end_date="2020-12-31",
            )

            assert df is not None
            assert len(df) > 0
            assert "open" in df.columns
            assert "close" in df.columns

    def test_indicator_adapter_integration(self, sample_ohlcv_data):
        """Test indicator adapter can calculate features"""
        adapter = IndicatorAdapter()

        features_df = adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        assert features_df is not None
        assert len(features_df) > 0
        assert len(features_df.columns) > 0

        # Check that we have expected feature columns
        expected_cols = ["rsi", "macd_hist", "bb_width", "price_deviation"]
        for col in expected_cols:
            assert col in features_df.columns, f"Missing column: {col}"

    def test_data_to_features_pipeline(self, sample_ohlcv_data):
        """Test complete data to features pipeline"""
        # Step 1: Get data (using sample data)
        raw_data = sample_ohlcv_data

        # Step 2: Calculate features
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            raw_data,
            standardize=True,
            dropna=True,
        )

        # Verify pipeline
        assert len(features_df) < len(raw_data)  # Some rows dropped due to NaN
        assert not features_df.isnull().any().any()  # No NaN values


class TestGMMTrainingPipeline:
    """Integration tests for GMM training pipeline"""

    def test_gmm_training_and_prediction(self, sample_ohlcv_data):
        """Test GMM can be trained and make predictions"""
        # Prepare features
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        # Train GMM
        detector = GMMStateDetector(
            n_components=3,
            max_iter=100,
            random_state=42,
        )
        detector.fit(features_df)

        assert detector.is_fitted
        assert detector.gmm.converged_

        # Make predictions
        state_probs = detector.get_state_probabilities(features_df)
        labels = detector.predict_state_labels(features_df)

        assert len(state_probs) == 3  # Three states
        assert len(labels) == len(features_df)

        # Check state labels are valid
        valid_states = {
            GMMStateDetector.STATE_TREND,
            GMMStateDetector.STATE_OSCILLATION,
            GMMStateDetector.STATE_RISK,
        }
        assert all(label in valid_states for label in labels)

    def test_gmm_save_and_load(self, sample_ohlcv_data):
        """Test GMM model can be saved and loaded"""
        # Prepare features
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        # Train and save
        detector1 = GMMStateDetector(n_components=3, random_state=42)
        detector1.fit(features_df)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as f:
            model_path = f.name

        try:
            detector1.save(model_path)

            # Load and verify
            detector2 = GMMStateDetector()
            detector2.load(model_path)

            assert detector2.is_fitted

            # Predictions should match
            probs1 = detector1.predict_proba(features_df)
            probs2 = detector2.predict_proba(features_df)
            assert np.allclose(probs1, probs2)

        finally:
            if os.path.exists(model_path):
                os.unlink(model_path)


class TestPositionManagementPipeline:
    """Integration tests for position management pipeline"""

    def test_position_manager_with_gmm(self, sample_ohlcv_data):
        """Test position manager with GMM predictions"""
        # Prepare features and train GMM
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        detector = GMMStateDetector(n_components=3, random_state=42)
        detector.fit(features_df)

        # Get state probabilities
        state_probs = detector.get_state_probabilities(features_df)

        # Test position manager
        position_manager = PositionManager(
            base_positions={
                GMMStateDetector.STATE_TREND: 0.7,
                GMMStateDetector.STATE_OSCILLATION: 0.3,
                GMMStateDetector.STATE_RISK: 0.1,
            },
            max_change_per_day=0.2,
            smoothing=True,
        )

        # Calculate positions for each day
        positions = []
        for i in range(len(features_df)):
            daily_probs = {
                state: probs[i]
                for state, probs in state_probs.items()
            }
            position = position_manager.get_position_for_state_probs(daily_probs)
            positions.append(position)

        # Verify positions
        assert len(positions) == len(features_df)
        assert all(0 <= p <= 1 for p in positions)

        # Positions should change gradually due to smoothing
        position_changes = [abs(positions[i] - positions[i-1]) for i in range(1, len(positions))]
        assert max(position_changes) <= 0.2 + 0.01  # max_change_per_day with tolerance


class TestTradingRulesPipeline:
    """Integration tests for trading rules pipeline"""

    def test_trading_rules_with_states(self, sample_ohlcv_data):
        """Test trading rules engine with different states"""
        engine = TradingRuleEngine()

        # Test signals for different states
        for state in [
            GMMStateDetector.STATE_TREND,
            GMMStateDetector.STATE_OSCILLATION,
            GMMStateDetector.STATE_RISK,
        ]:
            signal = engine.get_signal(
                state,
                sample_ohlcv_data,
                current_idx=len(sample_ohlcv_data) - 1,
            )

            assert isinstance(signal, Signal)
            assert signal in [Signal.BUY, Signal.SELL, Signal.HOLD]


class TestBacktestPipeline:
    """Integration tests for backtest pipeline"""

    @pytest.mark.slow
    def test_backtest_engine_integration(self, sample_ohlcv_data):
        """Test complete backtest workflow"""
        # Prepare data in Backtesting.py format
        bt_data = sample_ohlcv_data.rename(columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        })

        engine = BacktestEngine()

        try:
            results = engine.run_backtest(bt_data, GMMStrategy)

            assert results is not None
            assert "Return [%]" in results.index or hasattr(results, "get")

        except ValueError as e:
            # May fail due to GMM training requirements
            if "Insufficient data" in str(e):
                pytest.skip(f"Insufficient data for GMM training: {e}")
            raise

    def test_backtest_with_custom_params(self, sample_ohlcv_data):
        """Test backtest with custom parameters"""
        bt_data = sample_ohlcv_data.rename(columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        })

        engine = BacktestEngine()

        try:
            results = engine.run_backtest(
                bt_data,
                GMMStrategy,
                cash=50000,
                commission=0.001,
            )

            assert results is not None

        except ValueError as e:
            if "Insufficient data" in str(e):
                pytest.skip(f"Insufficient data: {e}")
            raise


class TestVisualizationPipeline:
    """Integration tests for visualization pipeline"""

    def test_visualization_with_gmm_results(self, sample_ohlcv_data):
        """Test visualization with GMM results"""
        # Prepare features and train GMM
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        detector = GMMStateDetector(n_components=3, random_state=42)
        detector.fit(features_df)

        # Get predictions
        state_probs = detector.get_state_probabilities(features_df)
        labels = detector.predict_state_labels(features_df)

        # Create state history DataFrame
        state_history = pd.DataFrame({
            "date": features_df.index,
            "state": labels,
            "state_prob": [max(state_probs[s][i] for s in state_probs) for i in range(len(features_df))],
            **state_probs,
        })

        # Create visualizations
        fig1 = plot_state_probabilities(state_history, sample_ohlcv_data["close"])
        fig2 = plot_feature_distribution(features_df, labels)

        assert fig1 is not None
        assert fig2 is not None

    def test_dashboard_creation(self, sample_ohlcv_data):
        """Test dashboard creation with all components"""
        # Prepare data
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            sample_ohlcv_data,
            standardize=True,
            dropna=True,
        )

        detector = GMMStateDetector(n_components=3, random_state=42)
        detector.fit(features_df)

        state_probs = detector.get_state_probabilities(features_df)
        labels = detector.predict_state_labels(features_df)

        state_history = pd.DataFrame({
            "date": features_df.index,
            "state": labels,
            "state_prob": [max(state_probs[s][i] for s in state_probs) for i in range(len(features_df))],
            **state_probs,
        })

        # Simulate position history
        position_history = [0.5] * len(features_df)

        # Simulate equity curve
        equity_curve = pd.Series(
            100000 * np.cumprod(1 + np.random.normal(0.001, 0.02, len(features_df))),
            index=features_df.index,
        )

        # Create dashboard
        fig = create_dashboard(
            state_history=state_history,
            position_history=position_history,
            features_df=features_df,
            equity_curve=equity_curve,
            price_data=sample_ohlcv_data["close"].loc[features_df.index],
        )

        assert fig is not None
        assert fig.layout.title.text == "GMM Strategy Dashboard"


class TestEndToEndWorkflow:
    """Complete end-to-end workflow tests"""

    @pytest.mark.slow
    def test_complete_workflow(self, sample_ohlcv_data):
        """Test complete workflow from data to visualization"""

        # Step 1: Prepare data
        print("\n1. Preparing data...")
        raw_data = sample_ohlcv_data
        assert len(raw_data) > 0

        # Step 2: Calculate features
        print("2. Calculating features...")
        indicator_adapter = IndicatorAdapter()
        features_df = indicator_adapter.extract_features(
            raw_data,
            standardize=True,
            dropna=True,
        )
        assert len(features_df) > 0
        assert not features_df.isnull().any().any()

        # Step 3: Train GMM
        print("3. Training GMM...")
        detector = GMMStateDetector(n_components=3, random_state=42)
        detector.fit(features_df)
        assert detector.is_fitted

        # Step 4: Get predictions
        print("4. Making predictions...")
        state_probs = detector.get_state_probabilities(features_df)
        labels = detector.predict_state_labels(features_df)
        assert len(labels) == len(features_df)

        # Step 5: Position management
        print("5. Calculating positions...")
        position_manager = PositionManager(
            base_positions={
                GMMStateDetector.STATE_TREND: 0.7,
                GMMStateDetector.STATE_OSCILLATION: 0.3,
                GMMStateDetector.STATE_RISK: 0.1,
            },
        )

        positions = []
        for i in range(len(features_df)):
            daily_probs = {state: probs[i] for state, probs in state_probs.items()}
            position = position_manager.get_position_for_state_probs(daily_probs)
            positions.append(position)

        # Step 6: Trading signals
        print("6. Generating signals...")
        trading_engine = TradingRuleEngine()
        for state in [GMMStateDetector.STATE_TREND, GMMStateDetector.STATE_OSCILLATION, GMMStateDetector.STATE_RISK]:
            signal = trading_engine.get_signal(state, raw_data, current_idx=len(raw_data) - 1)
            assert isinstance(signal, Signal)

        # Step 7: Create visualizations
        print("7. Creating visualizations...")
        state_history = pd.DataFrame({
            "date": features_df.index,
            "state": labels,
            "state_prob": [max(state_probs[s][i] for s in state_probs) for i in range(len(features_df))],
            **state_probs,
        })

        fig1 = plot_state_probabilities(state_history)
        fig2 = plot_feature_distribution(features_df, labels)
        fig3 = plot_position_changes(positions, dates=features_df.index)

        assert fig1 is not None
        assert fig2 is not None
        assert fig3 is not None

        # Step 8: Save model
        print("8. Saving model...")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as f:
            model_path = f.name

        try:
            detector.save(model_path)
            assert os.path.exists(model_path)

            # Verify model can be loaded
            detector2 = GMMStateDetector()
            detector2.load(model_path)
            assert detector2.is_fitted

        finally:
            if os.path.exists(model_path):
                os.unlink(model_path)

        print("\n✓ Complete workflow test passed!")

    def test_error_handling_workflow(self):
        """Test error handling in workflow"""

        # Test with empty data
        empty_df = pd.DataFrame()
        indicator_adapter = IndicatorAdapter()

        with pytest.raises(Exception):
            indicator_adapter.extract_features(empty_df)

        # Test GMM with insufficient data
        small_df = pd.DataFrame({
            "rsi": [50],
            "macd_hist": [0],
        })

        detector = GMMStateDetector()
        with pytest.raises(Exception):
            detector.fit(small_df)

        # Test prediction without fitting
        detector2 = GMMStateDetector()
        with pytest.raises(RuntimeError, match="Model must be fitted"):
            detector2.predict(small_df)
