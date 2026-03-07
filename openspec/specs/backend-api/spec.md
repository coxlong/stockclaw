# backend-api Specification

## Purpose
RESTful API for the GMM adaptive trading strategy platform, providing data access, market analysis, and strategy validation.

## Requirements

### Requirement: Stock Data API
The system SHALL provide an API endpoint to fetch stock or index historical data.

#### Scenario: Fetch stock data
- **WHEN** client sends GET request to `/api/data/stock/{symbol}` with start_date and end_date parameters
- **THEN** the system returns OHLCV data in JSON format

#### Scenario: Fetch index data
- **WHEN** client sends GET request to `/api/data/index/{symbol}` with start_date and end_date parameters
- **THEN** the system returns index OHLCV data in JSON format

### Requirement: Combined Analyze API
The system SHALL provide a single API endpoint that returns stock data along with market state analysis.

#### Scenario: Analyze stock with market state
- **WHEN** client sends POST request to `/api/analyze` with symbol and date range
- **THEN** the system returns stock OHLCV data, current market state, state probabilities, and recommended position

#### Scenario: Auto-train model if not exists
- **WHEN** analyzing a stock without existing model
- **THEN** the system automatically trains a GMM model before returning analysis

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

### Requirement: Legacy Model and Backtest APIs
The system provides legacy endpoints for direct model training and backtest execution.

#### Scenario: Train model directly
- **WHEN** client sends POST request to `/api/model/train`
- **THEN** the system trains and returns model metadata

#### Scenario: Run backtest directly
- **WHEN** client sends POST request to `/api/backtest/run`
- **THEN** the system executes backtest and returns task_id

### Requirement: API Error Handling
The system SHALL return consistent error responses for all API endpoints.

#### Scenario: Invalid request
- **WHEN** client sends a request with invalid parameters
- **THEN** the system returns HTTP 400 with error details

#### Scenario: Resource not found
- **WHEN** client requests a non-existent resource
- **THEN** the system returns HTTP 404 with error message

#### Scenario: Server error
- **WHEN** an internal error occurs
- **THEN** the system returns HTTP 500 with generic error message

