"""Unit tests for GMM state detector"""

import os
import tempfile

import numpy as np
import pandas as pd
import pytest

from strategy.core.gmm_detector import GMMStateDetector


@pytest.fixture
def sample_features_df():
    """Create sample feature data"""
    np.random.seed(42)
    n = 200
    dates = pd.date_range(start="2023-01-01", periods=n, freq="D")

    # Create features that simulate different market states
    df = pd.DataFrame({
        "rsi": np.random.randn(n),
        "macd_hist": np.random.randn(n),
        "bb_width": np.abs(np.random.randn(n)),
        "price_deviation": np.random.randn(n),
        "atr_norm": np.abs(np.random.randn(n)),
        "stoch_k": np.random.uniform(0, 100, n),
        "obv_slope": np.random.randn(n),
        "volume_change": np.random.randn(n),
    }, index=dates)

    return df


@pytest.fixture
def detector():
    """Create GMM detector instance"""
    return GMMStateDetector(
        n_components=3,
        max_iter=100,
        random_state=42,
    )


class TestGMMStateDetector:
    """Test cases for GMMStateDetector"""

    def test_initialization(self, detector):
        """Test detector initialization"""
        assert detector.n_components == 3
        assert detector.max_iter == 100
        assert detector.random_state == 42
        assert not detector.is_fitted
        assert detector.gmm is None

    def test_fit(self, detector, sample_features_df):
        """Test model fitting"""
        detector.fit(sample_features_df)

        assert detector.is_fitted
        assert detector.gmm is not None
        assert detector.gmm.converged_
        assert len(detector.state_labels) == 3
        assert len(detector.feature_names) == len(sample_features_df.columns)

    def test_fit_empty_data(self, detector):
        """Test fitting with empty data"""
        empty_df = pd.DataFrame()

        with pytest.raises(ValueError, match="Feature data is empty"):
            detector.fit(empty_df)

    def test_predict_proba(self, detector, sample_features_df):
        """Test probability prediction"""
        detector.fit(sample_features_df)

        probs = detector.predict_proba(sample_features_df)

        assert probs.shape == (len(sample_features_df), 3)
        # Probabilities should sum to 1
        assert np.allclose(probs.sum(axis=1), 1.0)
        # Probabilities should be non-negative
        assert (probs >= 0).all() and (probs <= 1).all()

    def test_predict(self, detector, sample_features_df):
        """Test hard prediction"""
        detector.fit(sample_features_df)

        labels = detector.predict(sample_features_df)

        assert len(labels) == len(sample_features_df)
        assert labels.min() >= 0
        assert labels.max() < 3

    def test_predict_state_labels(self, detector, sample_features_df):
        """Test state label prediction"""
        detector.fit(sample_features_df)

        labels = detector.predict_state_labels(sample_features_df)

        assert len(labels) == len(sample_features_df)
        # All labels should be valid state names
        valid_states = {
            detector.STATE_TREND,
            detector.STATE_OSCILLATION,
            detector.STATE_RISK,
        }
        assert all(label in valid_states for label in labels)

    def test_get_state_probabilities(self, detector, sample_features_df):
        """Test getting state probabilities with labels"""
        detector.fit(sample_features_df)

        probs = detector.get_state_probabilities(sample_features_df)

        assert isinstance(probs, dict)
        assert len(probs) == 3
        # Check all state labels are present
        assert detector.STATE_TREND in probs
        assert detector.STATE_OSCILLATION in probs
        assert detector.STATE_RISK in probs

    def test_get_dominant_state(self, detector, sample_features_df):
        """Test getting dominant state"""
        detector.fit(sample_features_df)

        # Test with single row
        single_row = sample_features_df.iloc[[0]]
        state, prob = detector.get_dominant_state(single_row)

        assert state in {
            detector.STATE_TREND,
            detector.STATE_OSCILLATION,
            detector.STATE_RISK,
        }
        assert 0 <= prob <= 1

    def test_get_dominant_state_multi_row(self, detector, sample_features_df):
        """Test dominant state with multiple rows raises error"""
        detector.fit(sample_features_df)

        with pytest.raises(ValueError, match="Expected single row of features"):
            detector.get_dominant_state(sample_features_df)

    def test_set_state_labels(self, detector, sample_features_df):
        """Test manual state label setting"""
        detector.fit(sample_features_df)

        custom_labels = {0: "bull", 1: "bear", 2: "sideways"}
        detector.set_state_labels(custom_labels)

        assert detector.state_labels == custom_labels

    def test_save_and_load(self, detector, sample_features_df):
        """Test model save and load"""
        detector.fit(sample_features_df)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as f:
            temp_path = f.name

        try:
            # Save model
            detector.save(temp_path)
            assert os.path.exists(temp_path)

            # Load model in new detector
            new_detector = GMMStateDetector()
            new_detector.load(temp_path)

            assert new_detector.is_fitted
            assert new_detector.n_components == detector.n_components
            assert new_detector.state_labels == detector.state_labels
            assert new_detector.feature_names == detector.feature_names

            # Test predictions match
            probs1 = detector.predict_proba(sample_features_df)
            probs2 = new_detector.predict_proba(sample_features_df)
            assert np.allclose(probs1, probs2)

        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def test_save_not_fitted(self, detector):
        """Test saving unfitted model raises error"""
        with pytest.raises(RuntimeError, match="Model must be fitted before saving"):
            detector.save("/tmp/test.pkl")

    def test_predict_not_fitted(self, detector, sample_features_df):
        """Test prediction without fitting raises error"""
        with pytest.raises(RuntimeError, match="Model must be fitted before prediction"):
            detector.predict(sample_features_df)

    def test_get_model_info(self, detector, sample_features_df):
        """Test getting model info"""
        # Before fitting
        info = detector.get_model_info()
        assert info["n_components"] == 3
        assert not info["is_fitted"]

        # After fitting
        detector.fit(sample_features_df)
        info = detector.get_model_info()

        assert info["is_fitted"]
        assert "converged" in info
        assert "n_iter" in info
        assert "log_likelihood" in info
        assert "weights" in info

    def test_auto_label_states(self, detector, sample_features_df):
        """Test automatic state labeling"""
        detector.fit(sample_features_df)

        # Check all components have labels
        assert len(detector.state_labels) == 3

        # Check labels are valid state names
        valid_states = {
            detector.STATE_TREND,
            detector.STATE_OSCILLATION,
            detector.STATE_RISK,
        }
        assert all(label in valid_states for label in detector.state_labels.values())
