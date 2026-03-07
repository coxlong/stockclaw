# backend-api Specification

## Purpose
TBD - created by archiving change add-web-dashboard. Update Purpose after archive.
## Requirements
### Requirement: Stock Data API
The system SHALL provide an API endpoint to fetch stock or index historical data.

#### Scenario: Fetch stock data
- **WHEN** client sends GET request to `/api/data/stock/{symbol}` with start_date and end_date parameters
- **THEN** the system returns OHLCV data in JSON format

#### Scenario: Fetch index data
- **WHEN** client sends GET request to `/api/data/index/{symbol}` with start_date and end_date parameters
- **THEN** the system returns index OHLCV data in JSON format

### Requirement: Features Calculation API
The system SHALL provide an API endpoint to calculate technical indicators for given data.

#### Scenario: Calculate features
- **WHEN** client sends POST request to `/api/features/calculate` with stock data
- **THEN** the system returns calculated features (RSI, MACD, Bollinger Bands, etc.)

### Requirement: GMM Model Training API
The system SHALL provide an API endpoint to train GMM models.

#### Scenario: Train new model
- **WHEN** client sends POST request to `/api/model/train` with symbol, date range, and GMM parameters
- **THEN** the system trains the model and returns model metadata

### Requirement: GMM Model Management API
The system SHALL provide API endpoints to list, load, and delete saved models.

#### Scenario: List saved models
- **WHEN** client sends GET request to `/api/models`
- **THEN** the system returns a list of saved models with metadata

#### Scenario: Load model
- **WHEN** client sends GET request to `/api/model/{model_id}`
- **THEN** the system returns the model details

#### Scenario: Delete model
- **WHEN** client sends DELETE request to `/api/model/{model_id}`
- **THEN** the system removes the model file

### Requirement: Market State Prediction API
The system SHALL provide an API endpoint to predict current market state using a trained model.

#### Scenario: Predict market state
- **WHEN** client sends POST request to `/api/predict/state` with recent data and model_id
- **THEN** the system returns state probabilities and dominant state label

### Requirement: Backtest Execution API
The system SHALL provide an API endpoint to execute backtests asynchronously.

#### Scenario: Start backtest
- **WHEN** client sends POST request to `/api/backtest/run` with strategy parameters
- **THEN** the system creates a backtest task and returns task_id

#### Scenario: Get backtest status
- **WHEN** client sends GET request to `/api/backtest/{task_id}/status`
- **THEN** the system returns current task status and progress

#### Scenario: Get backtest results
- **WHEN** client sends GET request to `/api/backtest/{task_id}/results`
- **THEN** the system returns complete backtest results including metrics and trades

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

