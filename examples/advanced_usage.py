"""Advanced usage example for GMM Adaptive Trading Strategy

This example demonstrates:
1. Custom feature engineering
2. GMM model optimization
3. Strategy parameter tuning
4. Comprehensive visualization
5. Model persistence
"""

import os
from pathlib import Path

import numpy as np
import pandas as pd

from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.backtest_engine import BacktestEngine
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.position_manager import PositionManager
from strategy.core.trading_rules import TradingRuleEngine
from strategy.utils.visualization import (
    create_dashboard,
    plot_backtest_results,
    plot_feature_distribution,
    plot_position_changes,
    plot_state_probabilities,
    save_figure,
)


def download_and_prepare_data(symbol: str, start_date: str, end_date: str):
    """Download and prepare market data"""
    print(f"\n📊 Downloading data for {symbol}...")

    adapter = DataAdapter()
    df = adapter.get_stock_data(
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
    )

    print(f"   ✓ Downloaded {len(df)} rows")
    print(f"   ✓ Date range: {df.index[0]} to {df.index[-1]}")
    print(f"   ✓ Price range: {df['close'].min():.2f} - {df['close'].max():.2f}")

    return df


def calculate_features(df: pd.DataFrame):
    """Calculate technical indicators and features"""
    print("\n🔧 Calculating technical indicators...")

    indicator_adapter = IndicatorAdapter()
    features_df = indicator_adapter.extract_features(
        df,
        standardize=True,
        dropna=True,
    )

    print(f"   ✓ Calculated {len(features_df.columns)} features:")
    for col in features_df.columns:
        print(f"      - {col}")

    print(f"   ✓ Feature matrix shape: {features_df.shape}")

    return features_df


def train_gmm_model(features_df: pd.DataFrame, n_components: int = 3):
    """Train GMM model for state detection"""
    print(f"\n🎯 Training GMM model (n_components={n_components})...")

    detector = GMMStateDetector(
        n_components=n_components,
        max_iter=200,
        random_state=42,
    )

    detector.fit(features_df)

    print(f"   ✓ Model converged: {detector.gmm.converged_}")
    print(f"   ✓ Iterations: {detector.gmm.n_iter_}")
    print(f"   ✓ Log likelihood: {detector.gmm.lower_bound_:.4f}")

    # Display state mapping
    print("   ✓ State labels:")
    for comp, label in detector.state_labels.items():
        weight = detector.gmm.weights_[comp]
        print(f"      - Component {comp}: {label} (weight={weight:.3f})")

    return detector


def analyze_states(detector: GMMStateDetector, features_df: pd.DataFrame):
    """Analyze market states"""
    print("\n📈 Analyzing market states...")

    # Get predictions
    state_probs = detector.get_state_probabilities(features_df)
    labels = detector.predict_state_labels(features_df)

    # Calculate state statistics
    state_counts = pd.Series(labels).value_counts()
    total = len(labels)

    print("   ✓ State distribution:")
    for state, count in state_counts.items():
        percentage = count / total * 100
        print(f"      - {state}: {count} days ({percentage:.1f}%)")

    # Show recent predictions
    print("   ✓ Recent predictions (last 10 days):")
    for date, label in zip(features_df.index[-10:], labels[-10:]):
        print(f"      {date.strftime('%Y-%m-%d')}: {label}")

    return state_probs, labels


def optimize_gmm_components(features_df: pd.DataFrame, max_components: int = 5):
    """Find optimal number of GMM components using BIC"""
    print("\n🔍 Optimizing GMM components...")

    from sklearn.mixture import GaussianMixture

    bic_scores = []
    aic_scores = []
    n_range = range(2, max_components + 1)

    for n in n_range:
        gmm = GaussianMixture(
            n_components=n,
            max_iter=200,
            random_state=42,
        )
        gmm.fit(features_df)
        bic_scores.append(gmm.bic(features_df))
        aic_scores.append(gmm.aic(features_df))

    best_n_bic = list(n_range)[np.argmin(bic_scores)]
    best_n_aic = list(n_range)[np.argmin(aic_scores)]

    print(f"   ✓ Best n_components by BIC: {best_n_bic}")
    print(f"   ✓ Best n_components by AIC: {best_n_aic}")

    return best_n_bic, best_n_aic


def run_backtest(df: pd.DataFrame, strategy_class=GMMStrategy):
    """Run strategy backtest"""
    print("\n📊 Running backtest...")

    # Prepare data for Backtesting.py
    bt_data = df.rename(columns={
        "open": "Open",
        "high": "High",
        "low": "Low",
        "close": "Close",
        "volume": "Volume",
    })

    engine = BacktestEngine()

    try:
        results = engine.run_backtest(bt_data, strategy_class)

        print("   ✓ Backtest completed!")
        print(f"      - Return: {results.get('Return [%]', 'N/A')}")
        print(f"      - Sharpe Ratio: {results.get('Sharpe Ratio', 'N/A')}")
        print(f"      - Max Drawdown: {results.get('Max. Drawdown [%]', 'N/A')}")
        print(f"      - # Trades: {results.get('# Trades', 'N/A')}")
        print(f"      - Win Rate: {results.get('Win Rate [%]', 'N/A')}")

        return results, engine

    except Exception as e:
        print(f"   ✗ Backtest failed: {e}")
        return None, None


def create_visualizations(
    df: pd.DataFrame,
    features_df: pd.DataFrame,
    state_probs: dict,
    labels: list,
    output_dir: str = "./output",
):
    """Create comprehensive visualizations"""
    print("\n📊 Creating visualizations...")

    os.makedirs(output_dir, exist_ok=True)

    # Create state history DataFrame
    state_history = pd.DataFrame({
        "date": features_df.index,
        "state": labels,
        "state_prob": [max(state_probs[s][i] for s in state_probs) for i in range(len(features_df))],
        **state_probs,
    })

    # 1. State probabilities heatmap
    fig1 = plot_state_probabilities(
        state_history,
        price_data=df["close"].loc[features_df.index],
        title="Market State Probabilities",
    )
    save_figure(fig1, f"{output_dir}/state_probabilities.html")
    print("   ✓ Saved state_probabilities.html")

    # 2. Feature distribution
    fig2 = plot_feature_distribution(
        features_df,
        labels=pd.Series(labels),
        feature_x="price_deviation",
        feature_y="atr_norm",
        title="Feature Distribution by State",
    )
    save_figure(fig2, f"{output_dir}/feature_distribution.html")
    print("   ✓ Saved feature_distribution.html")

    # 3. Position changes
    position_manager = PositionManager(
        base_positions={
            GMMStateDetector.STATE_TREND: 0.7,
            GMMStateDetector.STATE_OSCILLATION: 0.3,
            GMMStateDetector.STATE_RISK: 0.1,
        },
    )

    positions = [
        position_manager.get_position_for_state_probs(
            {state: probs[i] for state, probs in state_probs.items()}
        )
        for i in range(len(features_df))
    ]

    fig3 = plot_position_changes(
        positions,
        dates=features_df.index,
        price_data=df["close"].loc[features_df.index],
        title="Position Changes",
    )
    save_figure(fig3, f"{output_dir}/position_changes.html")
    print("   ✓ Saved position_changes.html")

    print(f"\n   ✓ All visualizations saved to {output_dir}/")

    return state_history, positions


def save_model(detector: GMMStateDetector, filepath: str):
    """Save trained model"""
    print(f"\n💾 Saving model to {filepath}...")

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    detector.save(filepath)

    print(f"   ✓ Model saved successfully")


def load_and_verify_model(filepath: str, features_df: pd.DataFrame):
    """Load and verify saved model"""
    print(f"\n📂 Loading model from {filepath}...")

    detector = GMMStateDetector()
    detector.load(filepath)

    print(f"   ✓ Model loaded successfully")
    print(f"   ✓ Model fitted: {detector.is_fitted}")

    # Verify predictions
    labels = detector.predict_state_labels(features_df)
    print(f"   ✓ Verified predictions: {len(labels)} samples")

    return detector


def main():
    """Run advanced usage example"""
    print("=" * 70)
    print("GMM Adaptive Trading Strategy - Advanced Usage Example")
    print("=" * 70)

    # Configuration
    symbol = "000001"  # 平安银行
    start_date = "2020-01-01"
    end_date = "2023-12-31"
    output_dir = "./output"
    model_path = "./models/gmm_model_advanced.pkl"

    try:
        # 1. Download data
        df = download_and_prepare_data(symbol, start_date, end_date)

        # 2. Calculate features
        features_df = calculate_features(df)

        # 3. Optimize GMM components (optional)
        best_n_bic, best_n_aic = optimize_gmm_components(features_df, max_components=5)

        # 4. Train GMM model
        detector = train_gmm_model(features_df, n_components=best_n_bic)

        # 5. Analyze states
        state_probs, labels = analyze_states(detector, features_df)

        # 6. Create visualizations
        state_history, positions = create_visualizations(
            df, features_df, state_probs, labels, output_dir
        )

        # 7. Run backtest
        results, engine = run_backtest(df)

        # 8. Save model
        save_model(detector, model_path)

        # 9. Verify model loading
        load_and_verify_model(model_path, features_df)

        print("\n" + "=" * 70)
        print("✓ Advanced example completed successfully!")
        print(f"✓ Visualizations saved to: {output_dir}/")
        print(f"✓ Model saved to: {model_path}")
        print("=" * 70)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
