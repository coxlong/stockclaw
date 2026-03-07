"""Unit tests for data adapter"""

import os
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import pytest
import yaml

from strategy.adapters.data_adapter import DataAdapter


@pytest.fixture
def temp_config():
    """Create temporary config file for testing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = {
            "data": {
                "cache_dir": os.path.join(tmpdir, "cache"),
                "default_start_date": "2023-01-01",
                "default_end_date": "2023-12-31",
                "adjust": "qfq",
            }
        }
        config_path = os.path.join(tmpdir, "config.yaml")
        with open(config_path, "w", encoding="utf-8") as f:
            yaml.dump(config, f)

        yield config_path, tmpdir


@pytest.fixture
def sample_stock_df():
    """Create sample stock data DataFrame"""
    dates = pd.date_range(start="2023-01-01", end="2023-01-10", freq="D")
    df = pd.DataFrame({
        "日期": dates,
        "开盘": [10.0] * len(dates),
        "收盘": [11.0] * len(dates),
        "最高": [12.0] * len(dates),
        "最低": [9.0] * len(dates),
        "成交量": [100000] * len(dates),
    })
    return df


class TestDataAdapter:
    """Test cases for DataAdapter"""

    def test_initialization(self, temp_config):
        """Test adapter initialization"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        assert adapter.adjust == "qfq"
        assert adapter.cache_dir.exists()

    def test_standardize_columns(self, temp_config, sample_stock_df):
        """Test column standardization"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        df = adapter._standardize_columns(sample_stock_df)

        assert "open" in df.columns
        assert "high" in df.columns
        assert "low" in df.columns
        assert "close" in df.columns
        assert "volume" in df.columns
        assert "日期" not in df.columns

    def test_set_date_index(self, temp_config):
        """Test date index setting"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        df = pd.DataFrame({
            "date": ["2023-01-01", "2023-01-02", "2023-01-03"],
            "open": [10.0, 11.0, 12.0],
            "close": [11.0, 12.0, 13.0],
        })

        df = adapter._set_date_index(df)

        assert isinstance(df.index, pd.DatetimeIndex)
        assert df.index.name == "date"

    def test_cache_operations(self, temp_config):
        """Test cache save and load"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        # Create test data
        dates = pd.date_range(start="2023-01-01", periods=5, freq="D")
        df = pd.DataFrame({
            "open": [10.0] * 5,
            "high": [12.0] * 5,
            "low": [9.0] * 5,
            "close": [11.0] * 5,
            "volume": [100000] * 5,
        }, index=dates)
        df.index.name = "date"

        # Save to cache
        cache_path = adapter._get_cache_path("000001", "20230101", "20230105")
        adapter._save_to_cache(df, cache_path)

        # Load from cache
        loaded_df = adapter._load_from_cache(cache_path)

        assert loaded_df is not None
        assert len(loaded_df) == 5
        assert list(loaded_df.columns) == list(df.columns)

    def test_clear_cache(self, temp_config):
        """Test cache clearing"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        # Create test cache files
        cache_path1 = adapter._get_cache_path("000001", "20230101", "20230105")
        cache_path2 = adapter._get_cache_path("000002", "20230101", "20230105")

        df = pd.DataFrame({"open": [10.0]})
        adapter._save_to_cache(df, cache_path1)
        adapter._save_to_cache(df, cache_path2)

        # Clear specific symbol cache
        adapter.clear_cache("000001")
        assert not cache_path1.exists()
        assert cache_path2.exists()

        # Clear all cache
        adapter.clear_cache()
        assert not cache_path2.exists()

    def test_column_mapping_complete(self, temp_config):
        """Test that all required columns are mapped"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        required_cols = ["open", "high", "low", "close", "volume"]
        chinese_cols = ["开盘", "最高", "最低", "收盘", "成交量"]

        df = pd.DataFrame({col: [1.0] for col in chinese_cols})
        df = adapter._standardize_columns(df)

        for col in required_cols:
            assert col in df.columns

    def test_missing_required_column(self, temp_config):
        """Test error when required column is missing"""
        config_path, tmpdir = temp_config
        adapter = DataAdapter(config_path)

        df = pd.DataFrame({
            "开盘": [10.0],
            "收盘": [11.0],
            # Missing high, low, volume
        })

        with pytest.raises(ValueError, match="Required column 'high' not found"):
            adapter._standardize_columns(df)
