# GMM Trading Strategy - Web Dashboard

A modern web interface for the GMM Adaptive Trading Strategy.

## Features

- **Data Query**: Fetch and visualize stock/index historical data with K-line charts
- **Model Management**: Train, save, load, and delete GMM models
- **Backtest Runner**: Run asynchronous backtests with real-time progress
- **Results Visualization**: View equity curves, trade history, and performance metrics
- **Real-time Status**: WebSocket-based market state monitoring

## Architecture

### Frontend (Next.js + TypeScript)

- **Framework**: Next.js 16 with App Router
- **Styling**: Tailwind CSS + shadcn/ui components
- **Charts**: Plotly.js (K-line), Recharts (equity curves)
- **State**: React hooks for local state management

### Backend (FastAPI)

- **Framework**: FastAPI with async support
- **Data**: AKShare for Chinese stock market data
- **ML**: scikit-learn for GMM models
- **Backtesting**: Backtesting.py for strategy simulation

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- pnpm

### Installation

1. **Install Python dependencies**:
   ```bash
   uv sync
   ```

2. **Install frontend dependencies**:
   ```bash
   cd frontend
   pnpm install
   ```

3. **Start development servers**:
   ```bash
   ./scripts/dev.sh
   ```

   Or manually:
   ```bash
   # Terminal 1: Start API server
   uv run uvicorn api.main:app --reload --port 8000

   # Terminal 2: Start frontend
   cd frontend && pnpm dev
   ```

4. **Open the application**:
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs

## API Endpoints

### Data
- `GET /api/data/stock/{symbol}` - Fetch stock data
- `GET /api/data/index/{symbol}` - Fetch index data

### Features
- `POST /api/features/calculate` - Calculate technical indicators

### Models
- `GET /api/models` - List saved models
- `GET /api/model/{model_id}` - Get model details
- `POST /api/model/train` - Train new model
- `DELETE /api/model/{model_id}` - Delete model
- `POST /api/predict/state` - Predict market state

### Backtest
- `POST /api/backtest/run` - Submit backtest
- `GET /api/backtest/{task_id}/status` - Get task status
- `GET /api/backtest/{task_id}/results` - Get results
- `POST /api/backtest/{task_id}/cancel` - Cancel task

### WebSocket
- `WS /ws` - Real-time updates

## Usage Guide

### 1. Query Stock Data

1. Navigate to **Data** page
2. Enter stock symbol (e.g., `000001` for 平安银行)
3. Select date range
4. Click "Fetch Data" to view K-line chart and data table

### 2. Train a GMM Model

1. Navigate to **Models** page
2. Click "Train New Model"
3. Enter symbol and date range for training data
4. Select number of components (default: 3)
5. Click "Train Model"

### 3. Run a Backtest

1. Navigate to **Backtest** page
2. Configure parameters:
   - Symbol: Stock to backtest
   - Date range: Test period
   - Initial cash: Starting capital
   - Commission: Trading fee
   - Model: Select trained model or auto-train
3. Click "Run Backtest"
4. Monitor progress in real-time

### 4. View Results

1. Navigate to **Results** page
2. Enter task ID or click from backtest completion
3. View:
   - Performance metrics (return, Sharpe, drawdown)
   - Equity curve chart
   - Trade history table

### 5. Check Market Status

1. Navigate to **Status** page
2. Enter symbol and model ID
3. Click "Get Prediction" to see current market state

## Development

### Project Structure

```
stockclaw/
├── frontend/          # Next.js frontend
│   ├── app/          # App router pages
│   ├── components/   # React components
│   ├── lib/          # Utilities and API client
│   └── public/       # Static assets
├── api/              # FastAPI backend
│   ├── main.py       # Application entry
│   ├── routers/      # API endpoints
│   ├── models/       # Pydantic schemas
│   └── tasks/        # Async task queue
├── strategy/         # Core strategy logic
└── models/           # Saved GMM models
```

### Adding New Features

1. **Backend**: Add endpoint in `api/routers/`
2. **Frontend**: Create page in `frontend/app/`
3. **API Client**: Update `frontend/lib/api.ts`
4. **Components**: Use shadcn/ui or create custom

## Deployment

### Production Build

1. **Build frontend**:
   ```bash
   cd frontend
   pnpm build
   ```

2. **Run production server**:
   ```bash
   uv run uvicorn api.main:app --host 0.0.0.0 --port 8000
   ```

### Docker (Optional)

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv sync

# Copy code
COPY . .

# Build frontend
RUN cd frontend && npm install && npm run build

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Troubleshooting

### Frontend can't connect to API
- Check if API server is running on port 8000
- Verify `next.config.ts` proxy settings
- Check browser console for CORS errors

### Model training fails
- Ensure sufficient data points (minimum 50)
- Check AKShare data availability for symbol
- Verify date range is valid

### WebSocket disconnected
- Check network connection
- Verify WebSocket URL in status page
- Refresh page to reconnect

## License

MIT License - See LICENSE file for details
