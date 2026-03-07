"""Indicator adapter for pandas-ta"""

from typing import Dict, List, Optional

import numpy as np
import pandas as pd
import pandas_ta as ta


class IndicatorAdapter:
    """Adapter for calculating technical indicators using pandas-ta"""

    def __init__(self, config: Optional[Dict] = None):
        """Initialize indicator adapter

        Args:
            config: Configuration dictionary with indicator parameters
        """
        self.config = config or {}
        self.feature_cols: List[str] = []

    def calculate_rsi(self, df: pd.DataFrame, length: int = 14) -> pd.Series:
        """Calculate RSI indicator

        Args:
            df: DataFrame with 'close' column
            length: RSI period

        Returns:
            RSI values as Series
        """
        return df.ta.rsi(close="close", length=length)

    def calculate_macd(
        self,
        df: pd.DataFrame,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
    ) -> pd.DataFrame:
        """Calculate MACD indicator

        Args:
            df: DataFrame with 'close' column
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period

        Returns:
            DataFrame with MACD, histogram, and signal columns
        """
        macd_df = df.ta.macd(
            close="close",
            fast=fast,
            slow=slow,
            signal=signal,
        )
        return macd_df

    def calculate_bbands(
        self,
        df: pd.DataFrame,
        length: int = 20,
        std: float = 2.0,
    ) -> pd.DataFrame:
        """Calculate Bollinger Bands

        Args:
            df: DataFrame with 'close' column
            length: Moving average period
            std: Standard deviation multiplier

        Returns:
            DataFrame with upper, middle, lower bands and bandwidth
        """
        bbands_df = df.ta.bbands(close="close", length=length, std=std)

        # Find the correct column names (pandas-ta uses format like BBU_20_2.0_2.0)
        upper_col = [c for c in bbands_df.columns if c.startswith(f"BBU_{length}_")][0]
        middle_col = [c for c in bbands_df.columns if c.startswith(f"BBM_{length}_")][0]
        lower_col = [c for c in bbands_df.columns if c.startswith(f"BBL_{length}_")][0]

        bbands_df["bb_width"] = (
            (bbands_df[upper_col] - bbands_df[lower_col]) / bbands_df[middle_col]
        )

        return bbands_df

    def calculate_atr(self, df: pd.DataFrame, length: int = 14) -> pd.Series:
        """Calculate ATR (Average True Range)

        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            length: ATR period

        Returns:
            ATR values as Series
        """
        return df.ta.atr(high="high", low="low", close="close", length=length)

    def calculate_stoch(
        self,
        df: pd.DataFrame,
        k: int = 14,
        d: int = 3,
    ) -> pd.DataFrame:
        """Calculate Stochastic Oscillator (KDJ's K value)

        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            k: %K period
            d: %D period

        Returns:
            DataFrame with %K and %D values
        """
        stoch_df = df.ta.stoch(high="high", low="low", close="close", k=k, d=d)
        return stoch_df

    def calculate_obv_slope(self, df: pd.DataFrame, length: int = 20) -> pd.Series:
        """Calculate OBV slope

        Args:
            df: DataFrame with 'close' and 'volume' columns
            length: Period for slope calculation

        Returns:
            OBV slope values as Series
        """
        obv = df.ta.obv(close="close", volume="volume")

        # Calculate slope using linear regression
        obv_slope = obv.rolling(window=length).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0],
            raw=True,
        )
        return obv_slope

    def calculate_price_deviation(
        self,
        df: pd.DataFrame,
        length: int = 20,
    ) -> pd.Series:
        """Calculate price deviation from SMA (乖离率)

        Args:
            df: DataFrame with 'close' column
            length: SMA period

        Returns:
            Price deviation as Series: close/sma - 1
        """
        sma = df["close"].rolling(window=length).mean()
        deviation = df["close"] / sma - 1
        return deviation

    def calculate_volume_change(
        self,
        df: pd.DataFrame,
        length: int = 20,
    ) -> pd.Series:
        """Calculate volume change rate relative to SMA

        Args:
            df: DataFrame with 'volume' column
            length: SMA period for volume

        Returns:
            Volume change rate as Series: volume/sma - 1
        """
        volume_sma = df["volume"].rolling(window=length).mean()
        change_rate = df["volume"] / volume_sma - 1
        return change_rate

    def calculate_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators and assemble feature matrix

        Args:
            df: DataFrame with OHLCV data

        Returns:
            DataFrame with all calculated features
        """
        features_df = pd.DataFrame(index=df.index)

        # Get config values with defaults
        rsi_length = self.config.get("rsi", {}).get("length", 14)
        macd_fast = self.config.get("macd", {}).get("fast", 12)
        macd_slow = self.config.get("macd", {}).get("slow", 26)
        macd_signal = self.config.get("macd", {}).get("signal", 9)
        bbands_length = self.config.get("bbands", {}).get("length", 20)
        bbands_std = self.config.get("bbands", {}).get("std", 2)
        atr_length = self.config.get("atr", {}).get("length", 14)
        stoch_k = self.config.get("stoch", {}).get("k", 14)
        stoch_d = self.config.get("stoch", {}).get("d", 3)
        obv_length = self.config.get("obv", {}).get("length", 20)

        # RSI
        features_df["rsi"] = self.calculate_rsi(df, rsi_length)

        # MACD histogram
        macd_df = self.calculate_macd(df, macd_fast, macd_slow, macd_signal)
        hist_col = f"MACDh_{macd_fast}_{macd_slow}_{macd_signal}"
        features_df["macd_hist"] = macd_df[hist_col]

        # Bollinger Bands width
        bbands_df = self.calculate_bbands(df, bbands_length, bbands_std)
        features_df["bb_width"] = bbands_df["bb_width"]

        # Price deviation from middle band
        middle_col = [c for c in bbands_df.columns if c.startswith(f"BBM_{bbands_length}_")][0]
        features_df["price_deviation"] = df["close"] / bbands_df[middle_col] - 1

        # ATR (normalized by close price)
        features_df["atr"] = self.calculate_atr(df, atr_length)
        features_df["atr_norm"] = features_df["atr"] / df["close"]

        # Stochastic K value
        stoch_df = self.calculate_stoch(df, stoch_k, stoch_d)
        k_col = f"STOCHk_{stoch_k}_{stoch_d}_{stoch_d}"
        features_df["stoch_k"] = stoch_df[k_col]

        # OBV slope
        features_df["obv_slope"] = self.calculate_obv_slope(df, obv_length)

        # Volume change rate
        features_df["volume_change"] = self.calculate_volume_change(df, 20)

        # Store feature column names
        self.feature_cols = [
            "rsi",
            "macd_hist",
            "bb_width",
            "price_deviation",
            "atr_norm",
            "stoch_k",
            "obv_slope",
            "volume_change",
        ]

        return features_df

    def standardize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply Z-Score standardization to features

        Args:
            df: DataFrame with feature columns

        Returns:
            Standardized DataFrame
        """
        standardized = df.copy()

        for col in df.columns:
            mean = df[col].mean()
            std = df[col].std()
            if std != 0:
                standardized[col] = (df[col] - mean) / std
            else:
                standardized[col] = 0

        return standardized

    def extract_features(
        self,
        df: pd.DataFrame,
        standardize: bool = True,
        dropna: bool = True,
    ) -> pd.DataFrame:
        """Complete feature extraction pipeline

        Args:
            df: DataFrame with OHLCV data
            standardize: Whether to apply Z-Score standardization
            dropna: Whether to drop rows with NaN values

        Returns:
            DataFrame with extracted (and optionally standardized) features
        """
        # Calculate all features
        features_df = self.calculate_all_features(df)

        # Drop NaN values
        if dropna:
            features_df = features_df.dropna()

        # Standardize
        if standardize:
            features_df = self.standardize_features(features_df)

        return features_df

    def get_feature_names(self) -> List[str]:
        """Get list of feature column names

        Returns:
            List of feature names
        """
        return self.feature_cols.copy()
