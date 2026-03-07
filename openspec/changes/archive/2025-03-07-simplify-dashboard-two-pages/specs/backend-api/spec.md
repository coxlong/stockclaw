## ADDED Requirements

### Requirement: Combined Analyze API
The system SHALL provide a single API endpoint that returns stock data along with market state analysis.

#### Scenario: Analyze stock with market state
- **WHEN** client sends POST request to `/api/analyze` with symbol and date range
- **THEN** the system returns stock OHLCV data, current market state, state probabilities, and recommended position

#### Scenario: Auto-train model if not exists
- **WHEN** analyzing a stock without existing model
- **THEN** the system automatically trains a GMM model before returning analysis

#### Scenario: Use existing model
- **WHEN** analyzing a stock with existing model
- **THEN** the system loads and uses the existing model

### Requirement: Combined Strategy Run API
The system SHALL provide a single API endpoint that trains a model and runs backtest in sequence.

#### Scenario: Train and backtest in one call
- **WHEN** client sends POST request to `/api/strategy/run` with full configuration
- **THEN** the system creates a task that first trains the model, then runs backtest

#### Scenario: Get strategy task status
- **WHEN** client sends GET request to `/api/strategy/{task_id}/status`
- **THEN** the system returns current status including which phase is running (training/backtest)

#### Scenario: Get strategy results
- **WHEN** client sends GET request to `/api/strategy/{task_id}/results`
- **THEN** the system returns complete results including model info and backtest metrics

### Requirement: Strategy History API
The system SHALL provide API endpoints for managing strategy execution history.

#### Scenario: List strategy history
- **WHEN** client sends GET request to `/api/strategy/history`
- **THEN** the system returns list of executed strategies with summary metrics

#### Scenario: Delete strategy from history
- **WHEN** client sends DELETE request to `/api/strategy/history/{strategy_id}`
- **THEN** the system removes the strategy from history

## MODIFIED Requirements

### Requirement: Stock Data API
No changes - existing endpoints remain functional

### Requirement: GMM Model Training API
**DEPRECATED** - Use `/api/strategy/run` instead for new workflows

### Requirement: Backtest Execution API
**DEPRECATED** - Use `/api/strategy/run` instead for new workflows

### Requirement: Market State Prediction API
**DEPRECATED** - Use `/api/analyze` instead for new workflows
