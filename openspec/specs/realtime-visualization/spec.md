# realtime-visualization Specification

## Purpose
TBD - created by archiving change add-web-dashboard. Update Purpose after archive.
## Requirements
### Requirement: WebSocket Connection
The system SHALL support WebSocket connections for real-time data streaming.

#### Scenario: Client connects
- **WHEN** client establishes WebSocket connection to `/ws`
- **THEN** the system accepts the connection and maintains it for bidirectional communication

### Requirement: Market State Streaming
The system SHALL stream market state updates to connected clients.

#### Scenario: Receive state updates
- **WHEN** a client is subscribed to market state channel
- **THEN** the system pushes state probability updates at regular intervals

### Requirement: Backtest Progress Streaming
The system SHALL stream backtest execution progress to clients.

#### Scenario: Monitor backtest progress
- **WHEN** a backtest task is running and client is subscribed to its channel
- **THEN** the system pushes progress updates (percentage, current step, estimated time)

### Requirement: K-line Chart Visualization
The system SHALL display interactive K-line (candlestick) charts for stock data.

#### Scenario: View K-line chart
- **WHEN** user selects a stock and time range
- **THEN** the system displays a zoomable and pannable K-line chart with volume

### Requirement: State Probability Heatmap
The system SHALL display market state probabilities as a heatmap over time.

#### Scenario: View state heatmap
- **WHEN** backtest results include state history
- **THEN** the system displays a heatmap showing state probabilities for each time point

### Requirement: Equity Curve Chart
The system SHALL display equity curve comparing strategy performance against buy-and-hold.

#### Scenario: View equity curve
- **WHEN** backtest results are available
- **THEN** the system displays a line chart showing equity changes over time

### Requirement: Position Changes Chart
The system SHALL display position size changes over time.

#### Scenario: View position history
- **WHEN** backtest results include position history
- **THEN** the system displays position size changes as an area chart

### Requirement: Feature Distribution Visualization
The system SHALL display feature distributions colored by market state.

#### Scenario: View feature scatter plot
- **WHEN** model is trained and features are available
- **THEN** the system displays a scatter plot of features (e.g., RSI vs MACD) with points colored by state

### Requirement: Trade History Table
The system SHALL display a sortable table of all trades executed during backtest.

#### Scenario: View trade history
- **WHEN** backtest results include trade list
- **THEN** the system displays trades with entry/exit dates, prices, P&L, and return percentage

