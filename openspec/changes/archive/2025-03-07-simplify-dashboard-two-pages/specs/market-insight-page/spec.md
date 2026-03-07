## ADDED Requirements

### Requirement: Stock Search and Data Display
The system SHALL provide a search interface for stock symbols and display OHLCV data with K-line chart.

#### Scenario: User searches for a stock
- **WHEN** user enters a stock symbol in the search box
- **THEN** the system fetches and displays the stock data in a K-line chart

#### Scenario: User selects time range
- **WHEN** user clicks a time range button (1月/3月/6月/1年/3年/5年)
- **THEN** the system updates the chart with the selected date range

### Requirement: Market State Analysis Display
The system SHALL analyze and display the current market state using GMM model.

#### Scenario: Display market state for searched stock
- **WHEN** stock data is loaded
- **THEN** the system automatically trains/loads a GMM model and displays the current market state

#### Scenario: Show state probabilities
- **WHEN** market state analysis is complete
- **THEN** the system displays state probabilities as percentages (e.g., 上升趋势 85%, 震荡 10%, 下降 5%)

### Requirement: Position Recommendation Display
The system SHALL display a recommended position size based on the current market state.

#### Scenario: Show recommended position
- **WHEN** dominant market state is determined
- **THEN** the system displays recommended position size (e.g., 80% for uptrend, 30% for range-bound, 0% for downtrend)

#### Scenario: Position recommendation with color coding
- **WHEN** displaying the recommendation
- **THEN** uptrend shows green, range-bound shows yellow, downtrend shows red

### Requirement: Quick Stats Overview
The system SHALL display key statistics in card format above the chart.

#### Scenario: Display price stats
- **WHEN** stock data is loaded
- **THEN** the system displays: latest price, price change percentage, volume, high/low prices

#### Scenario: Display volatility
- **WHEN** stock data is loaded
- **THEN** the system displays annualized volatility percentage

### Requirement: State History Timeline
The system SHALL display a timeline showing historical market state changes.

#### Scenario: Show state history
- **WHEN** user views the insight page
- **THEN** the system displays a horizontal timeline showing state changes over the selected period
