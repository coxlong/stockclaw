"""Command line interface for GMM trading strategy"""

import argparse
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import yaml

from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.backtest_engine import BacktestEngine
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.utils.visualization import (
    create_dashboard,
    plot_feature_distribution,
    plot_position_changes,
    plot_state_probabilities,
    save_figure,
)


def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file"""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def cmd_download(args):
    """Download historical data command"""
    print(f"Downloading data for {args.symbol}...")

    adapter = DataAdapter()

    try:
        if args.type == "stock":
            df = adapter.get_stock_data(
                symbol=args.symbol,
                start_date=args.start,
                end_date=args.end,
                use_cache=not args.no_cache,
            )
        else:
            df = adapter.get_index_data(
                symbol=args.symbol,
                start_date=args.start,
                end_date=args.end,
                use_cache=not args.no_cache,
            )

        print(f"Downloaded {len(df)} rows")
        print(df.head())

        # Save to CSV if requested
        if args.output:
            df.to_csv(args.output)
            print(f"Saved to {args.output}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def cmd_train(args):
    """Train GMM model command"""
    print(f"Training GMM model for {args.symbol}...")

    config = load_config()
    adapter = DataAdapter()

    try:
        # Load data
        if args.type == "stock":
            df = adapter.get_stock_data(args.symbol, args.start, args.end)
        else:
            df = adapter.get_index_data(args.symbol, args.start, args.end)

        # Calculate features
        indicator_adapter = IndicatorAdapter(config.get("features", {}))
        features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

        print(f"Training on {len(features_df)} samples with {len(features_df.columns)} features")

        # Train GMM
        gmm_config = config.get("gmm", {})
        detector = GMMStateDetector(
            n_components=gmm_config.get("n_components", 3),
            max_iter=gmm_config.get("max_iter", 100),
            random_state=gmm_config.get("random_state", 42),
            model_path=args.output or gmm_config.get("model_path"),
        )

        detector.fit(features_df)

        # Print state labels
        print("\nState labels:")
        for comp, label in detector.state_labels.items():
            print(f"  Component {comp}: {label}")

        # Save model
        if detector.model_path:
            detector.save()
            print(f"\nModel saved to {detector.model_path}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def cmd_backtest(args):
    """Run backtest command"""
    print(f"Running backtest for {args.symbol}...")

    config = load_config()
    adapter = DataAdapter()

    try:
        # Load data
        if args.type == "stock":
            df = adapter.get_stock_data(args.symbol, args.start, args.end)
        else:
            df = adapter.get_index_data(args.symbol, args.start, args.end)

        # Prepare data for backtesting.py (needs specific column names)
        bt_data = df.rename(columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        })

        # Run backtest
        engine = BacktestEngine()
        results = engine.run_backtest(bt_data, GMMStrategy)

        # Print results
        print("\nBacktest Results:")
        print("-" * 40)
        for key, value in results.items():
            if isinstance(value, (int, float)):
                print(f"{key}: {value:.4f}" if isinstance(value, float) else f"{key}: {value}")

        # Save results if requested
        if args.output:
            results_df = pd.Series(results)
            results_df.to_csv(args.output)
            print(f"\nResults saved to {args.output}")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def cmd_visualize(args):
    """Generate visualizations command"""
    print(f"Generating visualizations for {args.symbol}...")

    config = load_config()
    adapter = DataAdapter()

    try:
        # Load data
        if args.type == "stock":
            df = adapter.get_stock_data(args.symbol, args.start, args.end)
        else:
            df = adapter.get_index_data(args.symbol, args.start, args.end)

        # Calculate features
        indicator_adapter = IndicatorAdapter(config.get("features", {}))
        features_df = indicator_adapter.extract_features(df, standardize=True, dropna=True)

        # Load or train GMM
        gmm_config = config.get("gmm", {})
        detector = GMMStateDetector(
            n_components=gmm_config.get("n_components", 3),
            max_iter=gmm_config.get("max_iter", 100),
            random_state=gmm_config.get("random_state", 42),
        )

        model_path = args.model or gmm_config.get("model_path")
        if model_path and Path(model_path).exists():
            detector.load(model_path)
            print(f"Loaded model from {model_path}")
        else:
            detector.fit(features_df)
            print("Trained new model")

        # Get predictions
        state_probs = detector.get_state_probabilities(features_df)
        labels = detector.predict_state_labels(features_df)

        # Create state history DataFrame
        state_history = pd.DataFrame({
            "date": features_df.index,
            "state": labels,
            **state_probs,
        })

        # Generate plots
        output_dir = Path(args.output or "./output")
        output_dir.mkdir(parents=True, exist_ok=True)

        # State probabilities
        fig1 = plot_state_probabilities(state_history, df["close"])
        save_figure(fig1, str(output_dir / "state_probabilities.html"))
        print(f"Saved state probabilities to {output_dir / 'state_probabilities.html'}")

        # Feature distribution
        fig2 = plot_feature_distribution(
            features_df,
            pd.Series(labels, index=features_df.index),
        )
        save_figure(fig2, str(output_dir / "feature_distribution.html"))
        print(f"Saved feature distribution to {output_dir / 'feature_distribution.html'}")

        # Position changes (simulated)
        from strategy.core.position_manager import PositionManager
        position_manager = PositionManager(config.get("position", {}).get("base_positions"))
        positions = []
        for _, row in state_history.iterrows():
            probs = {k: v for k, v in row.items() if k not in ["date", "state"]}
            pos = position_manager.get_position_for_state_probs(probs)
            positions.append(pos)

        fig3 = plot_position_changes(positions, state_history["date"].tolist(), df["close"])
        save_figure(fig3, str(output_dir / "position_changes.html"))
        print(f"Saved position changes to {output_dir / 'position_changes.html'}")

        # Dashboard
        equity = pd.Series(100000, index=df.index)  # Placeholder
        fig4 = create_dashboard(
            state_history,
            positions,
            features_df,
            equity,
            df["close"],
            str(output_dir / "dashboard.html"),
        )
        print(f"Saved dashboard to {output_dir / 'dashboard.html'}")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="GMM Adaptive Trading Strategy CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Download command
    download_parser = subparsers.add_parser("download", help="Download historical data")
    download_parser.add_argument("symbol", help="Stock/index symbol")
    download_parser.add_argument("--type", choices=["stock", "index"], default="stock")
    download_parser.add_argument("--start", help="Start date (YYYY-MM-DD)")
    download_parser.add_argument("--end", help="End date (YYYY-MM-DD)")
    download_parser.add_argument("--output", "-o", help="Output CSV file")
    download_parser.add_argument("--no-cache", action="store_true", help="Skip cache")

    # Train command
    train_parser = subparsers.add_parser("train", help="Train GMM model")
    train_parser.add_argument("symbol", help="Stock/index symbol")
    train_parser.add_argument("--type", choices=["stock", "index"], default="stock")
    train_parser.add_argument("--start", help="Start date (YYYY-MM-DD)")
    train_parser.add_argument("--end", help="End date (YYYY-MM-DD)")
    train_parser.add_argument("--output", "-o", help="Output model file")

    # Backtest command
    backtest_parser = subparsers.add_parser("backtest", help="Run backtest")
    backtest_parser.add_argument("symbol", help="Stock/index symbol")
    backtest_parser.add_argument("--type", choices=["stock", "index"], default="stock")
    backtest_parser.add_argument("--start", help="Start date (YYYY-MM-DD)")
    backtest_parser.add_argument("--end", help="End date (YYYY-MM-DD)")
    backtest_parser.add_argument("--output", "-o", help="Output results file")

    # Visualize command
    visualize_parser = subparsers.add_parser("visualize", help="Generate visualizations")
    visualize_parser.add_argument("symbol", help="Stock/index symbol")
    visualize_parser.add_argument("--type", choices=["stock", "index"], default="stock")
    visualize_parser.add_argument("--start", help="Start date (YYYY-MM-DD)")
    visualize_parser.add_argument("--end", help="End date (YYYY-MM-DD)")
    visualize_parser.add_argument("--model", "-m", help="Model file path")
    visualize_parser.add_argument("--output", "-o", help="Output directory")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    # Route to appropriate command
    commands = {
        "download": cmd_download,
        "train": cmd_train,
        "backtest": cmd_backtest,
        "visualize": cmd_visualize,
    }

    commands[args.command](args)


if __name__ == "__main__":
    main()
