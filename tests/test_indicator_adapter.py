"""Unit tests for indicator adapter"""

import numpy as np
import pandas as pd
import pytest

from strategy.adapters.indicator_adapter import IndicatorAdapter


@pytest.fixture
def sample_ohlcv_df():
    """Create sample OHLCV data"""
    np.random.seed(42)
    n = 100
    dates = pd.date_range(start="2023-01-01", periods=n, freq="D")

    # Generate realistic price data
    close = 100 + np.cumsum(np.random.randn(n) * 0.5)
    high = close + np.abs(np.random.randn(n) * 0.5)
    low = close - np.abs(np.random.randn(n) * 0.5)
    open_price = close + np.random.randn(n) * 0.3
    volume = np.random.randint(100000, 1000000, n)

    df = pd.DataFrame({
        "open": open_price,
        "high": high,
        "low": low,
        "close": close,
        "volume": volume,
    }, index=dates)

    return df


@pytest.fixture
def adapter():
    """Create indicator adapter instance"""
    config = {
        "rsi": {"length": 14},
        "macd": {"fast": 12, "slow": 26, "signal": 9},
        "bbands": {"length": 20, "std": 2},
        "atr": {"length": 14},
        "stoch": {"k": 14, "d": 3},
        "obv": {"length": 20},
    }
    return IndicatorAdapter(config)


class TestIndicatorAdapter:
    """Test cases for IndicatorAdapter"""

    def test_calculate_rsi(self, adapter, sample_ohlcv_df):
        """Test RSI calculation"""
        rsi = adapter.calculate_rsi(sample_ohlcv_df, length=14)

        assert isinstance(rsi, pd.Series)
        assert len(rsi) == len(sample_ohlcv_df)
        # RSI should be between 0 and 100 (with NaN for initial values)
        valid_rsi = rsi.dropna()
        assert (valid_rsi >= 0).all() and (valid_rsi <= 100).all()

    def test_calculate_macd(self, adapter, sample_ohlcv_df):
        """Test MACD calculation"""
        macd_df = adapter.calculate_macd(sample_ohlcv_df, fast=12, slow=26, signal=9)

        assert isinstance(macd_df, pd.DataFrame)
        assert len(macd_df.columns) >= 3  # MACD, signal, histogram

        # Check histogram column exists
        hist_col = "MACDh_12_26_9"
        assert hist_col in macd_df.columns

    def test_calculate_bbands(self, adapter, sample_ohlcv_df):
        """Test Bollinger Bands calculation"""
        bbands_df = adapter.calculate_bbands(sample_ohlcv_df, length=20, std=2)

        assert isinstance(bbands_df, pd.DataFrame)
        assert "bb_width" in bbands_df.columns

        # Bandwidth should be positive
        valid_width = bbands_df["bb_width"].dropna()
        assert (valid_width > 0).all()

    def test_calculate_atr(self, adapter, sample_ohlcv_df):
        """Test ATR calculation"""
        atr = adapter.calculate_atr(sample_ohlcv_df, length=14)

        assert isinstance(atr, pd.Series)
        assert len(atr) == len(sample_ohlcv_df)

        # ATR should be positive
        valid_atr = atr.dropna()
        assert (valid_atr > 0).all()

    def test_calculate_stoch(self, adapter, sample_ohlcv_df):
        """Test Stochastic calculation"""
        stoch_df = adapter.calculate_stoch(sample_ohlcv_df, k=14, d=3)

        assert isinstance(stoch_df, pd.DataFrame)

        # Check K value column exists
        k_col = "STOCHk_14_3_3"
        assert k_col in stoch_df.columns

        # K value should be between 0 and 100
        valid_k = stoch_df[k_col].dropna()
        assert (valid_k >= 0).all() and (valid_k <= 100).all()

    def test_calculate_obv_slope(self, adapter, sample_ohlcv_df):
        """Test OBV slope calculation"""
        obv_slope = adapter.calculate_obv_slope(sample_ohlcv_df, length=20)

        assert isinstance(obv_slope, pd.Series)
        assert len(obv_slope) == len(sample_ohlcv_df)

    def test_calculate_price_deviation(self, adapter, sample_ohlcv_df):
        """Test price deviation calculation"""
        deviation = adapter.calculate_price_deviation(sample_ohlcv_df, length=20)

        assert isinstance(deviation, pd.Series)
        assert len(deviation) == len(sample_ohlcv_df)

    def test_calculate_volume_change(self, adapter, sample_ohlcv_df):
        """Test volume change calculation"""
        vol_change = adapter.calculate_volume_change(sample_ohlcv_df, length=20)

        assert isinstance(vol_change, pd.Series)
        assert len(vol_change) == len(sample_ohlcv_df)

    def test_calculate_all_features(self, adapter, sample_ohlcv_df):
        """Test calculation of all features"""
        features_df = adapter.calculate_all_features(sample_ohlcv_df)

        assert isinstance(features_df, pd.DataFrame)

        # Check all expected features exist
        expected_features = [
            "rsi",
            "macd_hist",
            "bb_width",
            "price_deviation",
            "atr",
            "atr_norm",
            "stoch_k",
            "obv_slope",
            "volume_change",
        ]
        for feat in expected_features:
            assert feat in features_df.columns

    def test_standardize_features(self, adapter, sample_ohlcv_df):
        """Test feature standardization"""
        features_df = adapter.calculate_all_features(sample_ohlcv_df)
        features_df = features_df.dropna()

        standardized = adapter.standardize_features(features_df)

        # Check mean is approximately 0 and std is approximately 1
        for col in standardized.columns:
            assert abs(standardized[col].mean()) < 0.1
            assert abs(standardized[col].std() - 1.0) < 0.1

    def test_extract_features_pipeline(self, adapter, sample_ohlcv_df):
        """Test complete feature extraction pipeline"""
        features_df = adapter.extract_features(
            sample_ohlcv_df,
            standardize=True,
            dropna=True,
        )

        assert isinstance(features_df, pd.DataFrame)
        assert not features_df.isna().any().any()  # No NaN values

        # Check feature names are stored
        feature_names = adapter.get_feature_names()
        assert len(feature_names) > 0
        assert all(name in features_df.columns for name in feature_names)

    def test_extract_features_without_standardization(self, adapter, sample_ohlcv_df):
        """Test feature extraction without standardization"""
        features_df = adapter.extract_features(
            sample_ohlcv_df,
            standardize=False,
            dropna=True,
        )

        assert isinstance(features_df, pd.DataFrame)
        assert not features_df.isna().any().any()

    def test_get_feature_names(self, adapter, sample_ohlcv_df):
        """Test getting feature names"""
        # Before calculation
        names = adapter.get_feature_names()
        assert names == []

        # After calculation
        adapter.calculate_all_features(sample_ohlcv_df)
        names = adapter.get_feature_names()

        assert len(names) > 0
        assert all(isinstance(name, str) for name in names)
