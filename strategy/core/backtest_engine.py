"""Backtest Engine wrapper for Backtesting.py"""

from pathlib import Path
from typing import Dict, Optional

import pandas as pd
import yaml
from backtesting import Backtest

from strategy.core.gmm_strategy import GMMStrategy


class BacktestEngine:
    """Backtest engine wrapper for running strategy backtests"""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize backtest engine

        Args:
            config_path: Path to config.yaml. If None, uses default config.
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"

        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.backtest_config = self.config.get("backtest", {})
        self.results = None

    def _prepare_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare data for backtesting.py by ensuring column names are capitalized.

        Args:
            data: DataFrame with OHLCV data (lowercase columns)

        Returns:
            DataFrame with capitalized column names for backtesting.py
        """
        df = data.copy()

        # Column mapping from lowercase to capitalized (backtesting.py requirement)
        column_map = {
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        }

        # Rename columns if they exist
        for old_name, new_name in column_map.items():
            if old_name in df.columns:
                df = df.rename(columns={old_name: new_name})

        return df

    def run_backtest(
        self,
        data: pd.DataFrame,
        strategy_class=GMMStrategy,
        cash: Optional[float] = None,
        commission: Optional[float] = None,
        **kwargs,
    ) -> Dict:
        """Run backtest with given data and strategy

        Args:
            data: DataFrame with OHLCV data
            strategy_class: Strategy class to use
            cash: Initial cash. If None, uses config value.
            commission: Commission rate. If None, uses config value.
            **kwargs: Additional parameters for Backtest

        Returns:
            Backtest results dictionary
        """
        # Use config defaults if not provided
        cash = cash or self.backtest_config.get("initial_cash", 100000)
        commission = commission or self.backtest_config.get("commission", 0.0003)

        # Prepare data (capitalize column names for backtesting.py)
        prepared_data = self._prepare_data(data)

        # Create backtest
        bt = Backtest(
            prepared_data,
            strategy_class,
            cash=cash,
            commission=commission,
            **kwargs,
        )

        # Run backtest
        self.results = bt.run()

        return self.results

    def optimize(
        self,
        data: pd.DataFrame,
        strategy_class=GMMStrategy,
        param_grid: Optional[Dict] = None,
        maximize: str = "Return [%]",
        **kwargs,
    ) -> Dict:
        """Optimize strategy parameters

        Args:
            data: DataFrame with OHLCV data
            strategy_class: Strategy class to use
            param_grid: Dictionary of parameter ranges to optimize
            maximize: Metric to maximize
            **kwargs: Additional parameters for Backtest.optimize

        Returns:
            Optimization results dictionary
        """
        cash = self.backtest_config.get("initial_cash", 100000)
        commission = self.backtest_config.get("commission", 0.0003)

        # Prepare data (capitalize column names for backtesting.py)
        prepared_data = self._prepare_data(data)

        bt = Backtest(
            prepared_data,
            strategy_class,
            cash=cash,
            commission=commission,
        )

        # Default parameter grid if not provided
        if param_grid is None:
            param_grid = {
                "n_components": [2, 3, 4],
                "max_iter": [50, 100, 200],
            }

        # Run optimization
        self.results = bt.optimize(
            **param_grid,
            maximize=maximize,
            **kwargs,
        )

        return self.results

    def get_results(self) -> Optional[Dict]:
        """Get backtest results

        Returns:
            Backtest results dictionary or None if not run
        """
        return self.results

    def get_stats(self) -> Optional[pd.Series]:
        """Get backtest statistics

        Returns:
            Backtest statistics Series or None if not run
        """
        if self.results is None:
            return None
        return self.results

    def plot(self, filename: Optional[str] = None, **kwargs):
        """Plot backtest results

        Args:
            filename: If provided, save plot to file
            **kwargs: Additional parameters for plot
        """
        if self.results is None:
            raise RuntimeError("Must run backtest before plotting")

        # Get the backtest instance from results
        # Note: This requires storing the bt instance or re-running
        # For now, we'll return the plot data
        return self.results
