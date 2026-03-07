# Examples

This directory contains usage examples for the GMM Adaptive Trading Strategy.

## Files

### basic_usage.py

Basic usage example demonstrating:
- Data download with AKShare
- Technical indicator calculation
- GMM model training
- State prediction
- Position management
- Trading signal generation
- Simple backtest

Run:
```bash
python examples/basic_usage.py
```

### advanced_usage.py

Advanced usage example demonstrating:
- Custom feature engineering
- GMM model optimization (BIC/AIC)
- Comprehensive state analysis
- Multiple visualization types
- Model persistence (save/load)
- Complete workflow automation

Run:
```bash
python examples/advanced_usage.py
```

## Example Output

### Basic Example
```
======================================================================
GMM Adaptive Trading Strategy - Basic Usage Example
======================================================================

1. Downloading data...
   Downloaded 972 rows of data
   Date range: 2020-01-02 00:00:00 to 2023-12-29 00:00:00

2. Calculating technical indicators...
   Calculated 8 features:
     - rsi
     - macd_hist
     - bb_width
     - price_deviation
     - atr_norm
     - stoch_k
     - obv_slope
     - volume_change

3. Training GMM model...
   Model converged: True
   Iterations: 15
   State labels:
     - Component 0: oscillation
     - Component 1: trend
     - Component 2: risk

...
```

### Advanced Example

The advanced example creates the following outputs:
- `output/state_probabilities.html` - Interactive state probability heatmap
- `output/feature_distribution.html` - Feature distribution scatter plot
- `output/position_changes.html` - Position changes over time
- `models/gmm_model_advanced.pkl` - Saved GMM model

## Customization

You can modify the examples to:
- Use different stock symbols
- Adjust date ranges
- Change GMM parameters
- Customize position management rules
- Add new visualizations

## Requirements

All examples require the main package dependencies:
```bash
pip install -e .
```

For visualization features, ensure you have:
```bash
pip install plotly kaleido
```
