"""Data adapter for AKShare data source"""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

import akshare as ak
import pandas as pd
import yaml


class DataAdapter:
    """Adapter for fetching and caching stock/index data from AKShare"""

    # Column name mapping from AKShare to standardized names
    COLUMN_MAPPING = {
        "日期": "date",
        "开盘": "open",
        "收盘": "close",
        "最高": "high",
        "最低": "low",
        "成交量": "volume",
        "成交额": "amount",
        "振幅": "amplitude",
        "涨跌幅": "change_pct",
        "涨跌额": "change",
        "换手率": "turnover",
    }

    def __init__(self, config_path: Optional[str] = None):
        """Initialize data adapter with configuration

        Args:
            config_path: Path to config.yaml. If None, uses default config.
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"

        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.cache_dir = Path(self.config["data"]["cache_dir"])
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.adjust = self.config["data"].get("adjust", "qfq")

    def _get_cache_path(self, symbol: str, start_date: str, end_date: str) -> Path:
        """Generate cache file path for a symbol and date range"""
        cache_key = f"{symbol}_{start_date}_{end_date}_{self.adjust}.parquet"
        return self.cache_dir / cache_key

    def _load_from_cache(self, cache_path: Path) -> Optional[pd.DataFrame]:
        """Load data from local cache if exists"""
        if cache_path.exists():
            try:
                df = pd.read_parquet(cache_path)
                df.index = pd.to_datetime(df.index)
                return df
            except Exception:
                return None
        return None

    def _save_to_cache(self, df: pd.DataFrame, cache_path: Path) -> None:
        """Save data to local cache"""
        try:
            df.to_parquet(cache_path)
        except Exception as e:
            print(f"Warning: Failed to save cache: {e}")

    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize column names to English"""
        df = df.rename(columns=self.COLUMN_MAPPING)

        # Ensure required columns exist
        required_cols = ["open", "high", "low", "close", "volume"]
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Required column '{col}' not found in data")

        return df

    def _set_date_index(self, df: pd.DataFrame) -> pd.DataFrame:
        """Set date column as index"""
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            df = df.set_index("date")
        elif df.index.name == "date" or isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        else:
            raise ValueError("No date column found in data")

        df = df.sort_index()
        return df

    def get_stock_data(
        self,
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """Fetch stock data from AKShare

        Args:
            symbol: Stock code (e.g., "000001" for 平安银行)
            start_date: Start date in format "YYYYMMDD" or "YYYY-MM-DD"
            end_date: End date in format "YYYYMMDD" or "YYYY-MM-DD"
            use_cache: Whether to use local cache

        Returns:
            DataFrame with standardized columns (open, high, low, close, volume)
        """
        # Default dates from config
        if start_date is None:
            start_date = self.config["data"]["default_start_date"]
        if end_date is None:
            end_date = self.config["data"]["default_end_date"]

        # Normalize date format
        start_date = start_date.replace("-", "")
        end_date = end_date.replace("-", "")

        # Check cache
        cache_path = self._get_cache_path(symbol, start_date, end_date)
        if use_cache:
            cached_df = self._load_from_cache(cache_path)
            if cached_df is not None:
                return cached_df

        # Fetch from AKShare
        try:
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust=self.adjust,
            )
        except Exception as e:
            raise RuntimeError(f"Failed to fetch stock data for {symbol}: {e}")

        if df is None or df.empty:
            raise ValueError(f"No data returned for symbol {symbol}")

        # Preprocess
        df = self._standardize_columns(df)
        df = self._set_date_index(df)

        # Save to cache
        if use_cache:
            self._save_to_cache(df, cache_path)

        return df

    def get_index_data(
        self,
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """Fetch index data from AKShare

        Args:
            symbol: Index code (e.g., "000001" for 上证指数)
            start_date: Start date in format "YYYYMMDD" or "YYYY-MM-DD"
            end_date: End date in format "YYYYMMDD" or "YYYY-MM-DD"
            use_cache: Whether to use local cache

        Returns:
            DataFrame with standardized columns (open, high, low, close, volume)
        """
        # Default dates from config
        if start_date is None:
            start_date = self.config["data"]["default_start_date"]
        if end_date is None:
            end_date = self.config["data"]["default_end_date"]

        # Normalize date format
        start_date = start_date.replace("-", "")
        end_date = end_date.replace("-", "")

        # Check cache
        cache_path = self._get_cache_path(f"idx_{symbol}", start_date, end_date)
        if use_cache:
            cached_df = self._load_from_cache(cache_path)
            if cached_df is not None:
                return cached_df

        # Fetch from AKShare
        try:
            df = ak.index_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date,
                end_date=end_date,
            )
        except Exception as e:
            raise RuntimeError(f"Failed to fetch index data for {symbol}: {e}")

        if df is None or df.empty:
            raise ValueError(f"No data returned for index {symbol}")

        # Preprocess
        df = self._standardize_columns(df)
        df = self._set_date_index(df)

        # Save to cache
        if use_cache:
            self._save_to_cache(df, cache_path)

        return df

    def clear_cache(self, symbol: Optional[str] = None) -> None:
        """Clear cached data

        Args:
            symbol: If provided, only clear cache for this symbol.
                   If None, clear all cache.
        """
        if symbol:
            for cache_file in self.cache_dir.glob(f"{symbol}_*.parquet"):
                cache_file.unlink()
        else:
            for cache_file in self.cache_dir.glob("*.parquet"):
                cache_file.unlink()
