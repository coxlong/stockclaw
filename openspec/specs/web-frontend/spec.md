# web-frontend Specification

## Purpose
TBD - created by archiving change add-web-dashboard. Update Purpose after archive.
## Requirements
### Requirement: Dashboard Layout
The system SHALL provide a main dashboard with navigation to all functional modules.

#### Scenario: User views dashboard
- **WHEN** user opens the application root URL
- **THEN** the dashboard displays with navigation sidebar and main content area

### Requirement: Stock Data Query Page
The system SHALL provide a page for querying and displaying stock historical data.

#### Scenario: User queries stock data
- **WHEN** user enters a stock symbol and date range
- **THEN** the system displays the stock data in a table and K-line chart

### Requirement: Model Management Page
The system SHALL provide a page for managing GMM models including training, loading, and viewing model info.

#### Scenario: User trains a new model
- **WHEN** user selects a stock and clicks "Train Model"
- **THEN** the system trains a GMM model and displays the training results

#### Scenario: User views model details
- **WHEN** user selects a saved model
- **THEN** the system displays model parameters and state labels

### Requirement: Backtest Configuration Page
The system SHALL provide a form for configuring backtest parameters.

#### Scenario: User configures backtest
- **WHEN** user selects stock symbol, date range, initial cash, and commission
- **THEN** the system validates the inputs and enables backtest execution

### Requirement: Backtest Results Display
The system SHALL display backtest results with key metrics and visualizations.

#### Scenario: User views backtest results
- **WHEN** backtest completes
- **THEN** the system displays return metrics, equity curve, and trade history

### Requirement: Real-time Status Display
The system SHALL display current market state probabilities in real-time.

#### Scenario: User views market state
- **WHEN** user navigates to the status page
- **THEN** the system displays the current market state with probability breakdown

### Requirement: Responsive Design
The system SHALL be usable on desktop browsers with minimum width of 1280px.

#### Scenario: User resizes browser
- **WHEN** user resizes the browser window
- **THEN** the layout adapts appropriately without horizontal scrolling

### Requirement: UI Component Library
The system SHALL use shadcn/ui components for consistent design.

#### Scenario: Render UI components
- **WHEN** user interacts with buttons, forms, tables, or dialogs
- **THEN** the components follow shadcn/ui design patterns with neutral base color theme

