## 1. Project Setup

- [x] 1.1 Initialize Next.js frontend with pnpm: `cd frontend && pnpm create next-app@latest . --typescript --tailwind --eslint --app --src-dir=false --import-alias="@/*"`
- [x] 1.2 Initialize shadcn/ui in frontend: `pnpm dlx shadcn@latest init` (select neutral base color)
- [x] 1.3 Install frontend dependencies: `pnpm add recharts plotly.js react-plotly.js` and `pnpm add -D @types/react-plotly.js`
- [x] 1.4 Install shadcn/ui components: `pnpm dlx shadcn@latest add button card input table tabs dialog select`
- [x] 1.5 Set up FastAPI backend structure in `api/` directory
- [x] 1.6 Install backend dependencies: `uv add fastapi uvicorn[standard] websockets python-multipart`
- [x] 1.7 Configure development environment with hot reload for both frontend and backend
- [x] 1.8 Add proxy configuration for API requests during development (next.config.js)

## 2. Backend API - Data Module

- [x] 2.1 Create `/api/data/stock/{symbol}` endpoint for fetching stock data
- [x] 2.2 Create `/api/data/index/{symbol}` endpoint for fetching index data
- [x] 2.3 Create `/api/features/calculate` endpoint for technical indicators
- [x] 2.4 Implement request/response models with Pydantic
- [x] 2.5 Add error handling middleware

## 3. Backend API - Model Module

- [x] 3.1 Create `/api/model/train` endpoint for GMM model training
- [x] 3.2 Create `/api/models` endpoint for listing saved models
- [x] 3.3 Create `/api/model/{model_id}` GET endpoint for loading model details
- [x] 3.4 Create `/api/model/{model_id}` DELETE endpoint for deleting models
- [x] 3.5 Create `/api/predict/state` endpoint for market state prediction
- [x] 3.6 Implement model serialization/deserialization

## 4. Backend API - Backtest Module

- [x] 4.1 Create `/api/backtest/run` endpoint for submitting backtest tasks
- [x] 4.2 Create `/api/backtest/{task_id}/status` endpoint for status queries
- [x] 4.3 Create `/api/backtest/{task_id}/results` endpoint for result retrieval
- [x] 4.4 Create `/api/backtest/{task_id}/cancel` endpoint for task cancellation
- [x] 4.5 Implement in-memory task queue with execution limit
- [x] 4.6 Implement task progress tracking and reporting
- [x] 4.7 Implement automatic task cleanup after retention period

## 5. Backend - WebSocket Support

- [x] 5.1 Set up WebSocket endpoint at `/ws`
- [x] 5.2 Implement market state streaming channel
- [x] 5.3 Implement backtest progress streaming channel
- [x] 5.4 Add connection management and heartbeat

## 6. Frontend - Layout and Navigation

- [x] 6.1 Create main dashboard layout with sidebar navigation
- [x] 6.2 Implement responsive layout components
- [x] 6.3 Create navigation menu items (Dashboard, Data, Models, Backtest, Results)
- [x] 6.4 Set up React Router (Next.js App Router)

## 7. Frontend - Data Query Page

- [x] 7.1 Create stock symbol input component with validation
- [x] 7.2 Create date range picker component
- [x] 7.3 Create data table component for displaying OHLCV data
- [x] 7.4 Integrate K-line chart using Plotly.js
- [x] 7.5 Connect to backend data API

## 8. Frontend - Model Management Page

- [x] 8.1 Create model list component with load/delete actions
- [x] 8.2 Create model training form with parameter inputs
- [x] 8.3 Create model detail view showing state labels and parameters
- [x] 8.4 Connect to backend model API
- [x] 8.5 Add training progress indicator

## 9. Frontend - Backtest Page

- [x] 9.1 Create backtest configuration form (symbol, dates, cash, commission)
- [x] 9.2 Create strategy parameter configuration component
- [x] 9.3 Implement backtest submission with validation
- [x] 9.4 Create progress indicator for running backtests
- [x] 9.5 Connect to backend backtest API

## 10. Frontend - Results and Visualization

- [x] 10.1 Create metrics display component (return, Sharpe, max drawdown, etc.)
- [x] 10.2 Implement equity curve chart using Recharts
- [x] 10.3 Implement position changes area chart
- [x] 10.4 Implement state probability heatmap using Plotly.js
- [x] 10.5 Create trade history table with sorting
- [x] 10.6 Create feature distribution scatter plot

## 11. Frontend - Real-time Features

- [x] 11.1 Implement WebSocket client connection
- [x] 11.2 Create market state display component with real-time updates
- [x] 11.3 Add backtest progress notifications
- [x] 11.4 Implement connection status indicator

## 12. Integration and Testing

- [x] 12.1 Test end-to-end data flow from frontend to backend
- [x] 12.2 Test backtest execution and result display
- [x] 12.3 Test WebSocket real-time updates
- [x] 12.4 Test error handling and user feedback
- [x] 12.5 Verify existing CLI still works correctly

## 13. Documentation

- [x] 13.1 Write development setup documentation
- [x] 13.2 Document API endpoints with examples
- [x] 13.3 Add frontend component documentation
- [x] 13.4 Create deployment guide
