## ADDED Requirements

### Requirement: Unified Strategy Configuration
The system SHALL provide a single form for configuring both model training and backtest parameters.

#### Scenario: Configure strategy parameters
- **WHEN** user opens the strategy lab page
- **THEN** the system displays a form with: stock symbol, training period, backtest period, initial cash, commission rate, GMM components

#### Scenario: Validate configuration
- **WHEN** user submits the form with invalid parameters
- **THEN** the system displays validation errors before starting

### Requirement: One-Click Train and Backtest
The system SHALL execute model training followed by backtest in a single workflow.

#### Scenario: Start strategy execution
- **WHEN** user clicks "Train and Backtest" button
- **THEN** the system first trains a GMM model, then runs backtest using that model

#### Scenario: Display execution progress
- **WHEN** strategy execution is running
- **THEN** the system displays progress bar with current step (Training model... / Running backtest...)

#### Scenario: Handle execution failure
- **WHEN** training or backtest fails
- **THEN** the system displays error message and allows retry

### Requirement: Strategy Results Display
The system SHALL display comprehensive backtest results after execution completes.

#### Scenario: Display performance metrics
- **WHEN** backtest completes successfully
- **THEN** the system displays: total return, Sharpe ratio, max drawdown, number of trades, win rate

#### Scenario: Display equity curve
- **WHEN** results are displayed
- **THEN** the system shows an equity curve chart comparing strategy vs buy-and-hold

#### Scenario: Display trade history
- **WHEN** results are displayed
- **THEN** the system shows a table of all trades with entry/exit dates, prices, P&L

### Requirement: Strategy History List
The system SHALL maintain a list of previously executed strategies for comparison.

#### Scenario: View strategy history
- **WHEN** user opens the strategy lab page
- **THEN** the system displays a list of recent strategies with key metrics

#### Scenario: Load previous strategy results
- **WHEN** user clicks on a strategy in the history list
- **THEN** the system displays the full results for that strategy

#### Scenario: Delete strategy from history
- **WHEN** user clicks delete on a strategy
- **THEN** the system removes it from the history list

#### Scenario: Limit history size
- **WHEN** history reaches 20 strategies
- **THEN** the system automatically removes the oldest strategy when a new one is added

### Requirement: Strategy Comparison
The system SHALL allow comparing multiple strategies side by side.

#### Scenario: Select strategies to compare
- **WHEN** user selects 2-3 strategies from the history
- **THEN** the system displays a comparison table with metrics side by side

#### Scenario: Compare equity curves
- **WHEN** comparing strategies
- **THEN** the system overlays equity curves on the same chart
