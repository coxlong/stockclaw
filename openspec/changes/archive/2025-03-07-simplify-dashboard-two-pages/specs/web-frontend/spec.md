## MODIFIED Requirements

### Requirement: Dashboard Layout
The system SHALL provide a simplified layout with top navigation for two main pages.

#### Scenario: User views dashboard
- **WHEN** user opens the application root URL
- **THEN** the page displays with top navigation bar containing "市场洞察" and "策略实验室" tabs

#### Scenario: Navigate between pages
- **WHEN** user clicks a navigation tab
- **THEN** the system navigates to the selected page without page reload

### Requirement: Stock Data Query Page
**REMOVED** - Functionality merged into Market Insight page

### Requirement: Model Management Page
**REMOVED** - Functionality merged into Strategy Lab page

### Requirement: Backtest Configuration Page
**REMOVED** - Functionality merged into Strategy Lab page

### Requirement: Backtest Results Display
**REMOVED** - Functionality merged into Strategy Lab page

### Requirement: Real-time Status Display
**REMOVED** - Functionality merged into Market Insight page

## ADDED Requirements

### Requirement: Market Insight Page
The system SHALL provide the Market Insight page as the default landing page.

#### Scenario: Default page
- **WHEN** user accesses the root URL /
- **THEN** the system redirects to /insight (Market Insight page)

### Requirement: Strategy Lab Page
The system SHALL provide the Strategy Lab page at /lab URL.

#### Scenario: Access strategy lab
- **WHEN** user navigates to /lab
- **THEN** the system displays the Strategy Lab page

### Requirement: Responsive Design Update
The system SHALL maintain desktop-first responsive design with minimum width of 1280px.

#### Scenario: Two-column layout on insight page
- **WHEN** user views market insight page
- **THEN** stats cards display in 4-column grid on large screens, 2-column on medium

#### Scenario: Strategy lab layout
- **WHEN** user views strategy lab page
- **THEN** configuration form displays above results, history list on the side
