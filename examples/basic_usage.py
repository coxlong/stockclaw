"""Basic usage example for GMM Adaptive Trading Strategy"""

import pandas as pd

from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.backtest_engine import BacktestEngine
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.position_manager import PositionManager
from strategy.core.trading_rules import TradingRuleEngine
from strategy.utils.visualization import create_dashboard


def main():
    """Run basic example"""
    print("=" * 60)
    print("GMM Adaptive Trading Strategy - Basic Usage Example")
    print("=" * 60)

    # 1. Download data
    print("\n1. Downloading data...")
    adapter = DataAdapter()
    df = adapter.get_stock_data(
        symbol="000001",  # 平安银行
        start_date="2020-01-01",
        end_date="2023-12-31",
    )
    print(f"   Downloaded {len(df)} rows of data")
    print(f"   Date range: {df.index[0]} to {df.index[-1]}")

    # 2. Calculate features
    print("\n2. Calculating technical indicators...")
    indicator_adapter = IndicatorAdapter()
    features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)
    print(f"   Calculated {len(features_df.columns)} features:")
    for col in features_df.columns:
        print(f"     - {col}")

    # 3. Train GMM model
    print("\n3. Training GMM model...")
    detector = GMMStateDetector(
        n_components=3,
        max_iter=100,
        random_state=42,
    )
    detector.fit(features_df)
    print(f"   Model converged: {detector.gmm.converged_}")
    print(f"   Iterations: {detector.gmm.n_iter_}")
    print("   State labels:")
    for comp, label in detector.state_labels.items():
        print(f"     - Component {comp}: {label}")

    # 4. Make predictions
    print("\n4. Making predictions...")
    state_probs = detector.get_state_probabilities(features_df)
    labels = detector.predict_state_labels(features_df)
    print(f"   Sample predictions (last 5 days):")
    for i, (date, label) in enumerate(zip(features_df.index[-5:], labels[-5:])):
        print(f"     {date.strftime('%Y-%m-%d')}: {label}")

    # 5. Position management
    print("\n5. Testing position management...")
    position_manager = PositionManager(
        base_positions={
            GMMStateDetector.STATE_TREND: 0.7,
            GMMStateDetector.STATE_OSCILLATION: 0.3,
            GMMStateDetector.STATE_RISK: 0.1,
        },
        max_change_per_day=0.2,
        smoothing=True,
    )

    # Simulate position changes
    positions = []
    for idx in features_df.index[-10:]:
        probs = {
            GMMStateDetector.STATE_TREND: state_probs[GMMStateDetector.STATE_TREND][features_df.index.get_loc(idx)],
            GMMStateDetector.STATE_OSCILLATION: state_probs[GMMStateDetector.STATE_OSCILLATION][features_df.index.get_loc(idx)],
            GMMStateDetector.STATE_RISK: state_probs[GMMStateDetector.STATE_RISK][features_df.index.get_loc(idx)],
        }
        pos = position_manager.get_position_for_state_probs(probs)
        positions.append(pos)

    print("   Last 10 positions:")
    for date, pos in zip(features_df.index[-10:], positions):
        print(f"     {date.strftime('%Y-%m-%d')}: {pos:.2%}")

    # 6. Trading signals
    print("\n6. Testing trading rules...")
    trading_engine = TradingRuleEngine()

    # Get signals for different states
    for state in [GMMStateDetector.STATE_TREND, GMMStateDetector.STATE_OSCILLATION, GMMStateDetector.STATE_RISK]:
        signal = trading_engine.get_signal(state, df, current_idx=len(df) - 1)
        print(f"   {state}: {signal.name}")

    # 7. Run backtest (simplified)
    print("\n7. Running backtest...")
    bt_data = df.rename(columns={
        "open": "Open",
        "high": "High",
        "low": "Low",
        "close": "Close",
        "volume": "Volume",
    })

    engine = BacktestEngine()
    try:
        results = engine.run_backtest(bt_data, GMMStrategy)
        print("   Backtest completed!")
        print(f"   Return: {results.get('Return [%]', 'N/A')}")
        print(f"   Sharpe Ratio: {results.get('Sharpe Ratio', 'N/A')}")
        print(f"   Max Drawdown: {results.get('Max. Drawdown [%]', 'N/A')}")
    except Exception as e:
        print(f"   Backtest error: {e}")
        print("   (This is expected if running without full backtesting.py setup)")

    # 8. Save model
    print("\n8. Saving model...")
    detector.save("./models/gmm_model.pkl")
    print("   Model saved to ./models/gmm_model.pkl")

    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
