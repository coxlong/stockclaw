# web-frontend Specification

## Purpose
Web frontend for the GMM adaptive trading strategy platform, providing market insight and strategy validation capabilities.

## Requirements

### Requirement: Dashboard Layout
The system SHALL provide a simplified layout with top navigation for two main pages.

#### Scenario: User views dashboard
- **WHEN** user opens the application root URL
- **THEN** the page displays with top navigation bar containing "市场洞察" and "策略实验室" tabs

#### Scenario: Navigate between pages
- **WHEN** user clicks a navigation tab
- **THEN** the system navigates to the selected page without page reload

### Requirement: Market Insight Page
The system SHALL provide the Market Insight page as the default landing page.

#### Scenario: Default page
- **WHEN** user accesses the root URL /
- **THEN** the system redirects to /insight (Market Insight page)

#### Scenario: Search and analyze stock
- **WHEN** user enters a stock symbol and selects time range
- **THEN** the system displays stock data, market state, and recommended position

### Requirement: Strategy Lab Page
The system SHALL provide the Strategy Lab page at /lab URL.

#### Scenario: Access strategy lab
- **WHEN** user navigates to /lab
- **THEN** the system displays the Strategy Lab page

#### Scenario: Configure and run strategy
- **WHEN** user configures training and backtest parameters
- **THEN** the system trains a model and runs backtest in sequence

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

