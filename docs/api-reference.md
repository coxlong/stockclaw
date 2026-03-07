# API Reference

## Base URL

Development: `http://localhost:8000`

## Authentication

Currently no authentication required (single-user local mode).

## Endpoints

### Health Check

```http
GET /api/health
```

**Response**:
```json
{
  "status": "healthy"
}
```

---

## Data Module

### Get Stock Data

```http
GET /api/data/stock/{symbol}?start_date={start}&end_date={end}
```

**Parameters**:
- `symbol` (path): Stock code (e.g., `000001`)
- `start_date` (query, optional): Start date (YYYY-MM-DD)
- `end_date` (query, optional): End date (YYYY-MM-DD)

**Response**:
```json
{
  "symbol": "000001",
  "start_date": "2024-01-01",
  "end_date": "2024-12-31",
  "data": [
    {
      "date": "2024-01-02",
      "open": 10.5,
      "high": 10.8,
      "low": 10.3,
      "close": 10.6,
      "volume": 1000000
    }
  ]
}
```

### Get Index Data

```http
GET /api/data/index/{symbol}?start_date={start}&end_date={end}
```

Same parameters and response format as stock data.

---

## Features Module

### Calculate Features

```http
POST /api/features/calculate
```

**Request Body**:
```json
{
  "data": [
    {
      "date": "2024-01-02",
      "open": 10.5,
      "high": 10.8,
      "low": 10.3,
      "close": 10.6,
      "volume": 1000000
    }
  ],
  "indicators": ["rsi", "macd", "bbands"],
  "standardize": true
}
```

**Response**:
```json
{
  "features": [
    {
      "date": "2024-01-02",
      "rsi": 65.5,
      "macd_hist": 0.25,
      "bb_width": 0.05
    }
  ],
  "indicators": ["rsi", "macd_hist", "bb_width"],
  "count": 1
}
```

---

## Models Module

### List Models

```http
GET /api/models
```

**Response**:
```json
[
  {
    "model_id": "abc123",
    "symbol": "000001",
    "n_components": 3,
    "state_labels": ["trend", "oscillation", "risk"],
    "created_at": "2024-01-15T10:30:00"
  }
]
```

### Get Model Detail

```http
GET /api/model/{model_id}
```

**Response**:
```json
{
  "model_id": "abc123",
  "symbol": "000001",
  "n_components": 3,
  "state_labels": ["trend", "oscillation", "risk"],
  "parameters": {
    "weights": [0.4, 0.35, 0.25],
    "converged": true,
    "n_iter": 45,
    "log_likelihood": -1234.5
  },
  "feature_names": ["rsi", "macd_hist", "bb_width"],
  "created_at": "2024-01-15T10:30:00"
}
```

### Train Model

```http
POST /api/model/train
```

**Request Body**:
```json
{
  "symbol": "000001",
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "n_components": 3,
  "features": ["rsi", "macd", "bbands"]
}
```

**Response**:
```json
{
  "model_id": "abc123",
  "symbol": "000001",
  "n_components": 3,
  "state_labels": ["trend", "oscillation", "risk"],
  "created_at": "2024-01-15T10:30:00"
}
```

### Delete Model

```http
DELETE /api/model/{model_id}
```

**Response**:
```json
{
  "message": "Model abc123 deleted successfully"
}
```

### Predict State

```http
POST /api/predict/state
```

**Request Body**:
```json
{
  "model_id": "abc123",
  "recent_data": [
    {
      "date": "2024-01-02",
      "open": 10.5,
      "high": 10.8,
      "low": 10.3,
      "close": 10.6,
      "volume": 1000000
    }
  ]
}
```

**Response**:
```json
{
  "state_probabilities": {
    "trend": 0.7,
    "oscillation": 0.2,
    "risk": 0.1
  },
  "dominant_state": "trend",
  "confidence": 0.7
}
```

---

## Backtest Module

### Run Backtest

```http
POST /api/backtest/run
```

**Request Body**:
```json
{
  "symbol": "000001",
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "initial_cash": 100000,
  "commission": 0.001,
  "model_id": "abc123",
  "strategy_params": {
    "n_components": 3
  }
}
```

**Response**:
```json
{
  "task_id": "task456",
  "status": "pending",
  "message": "Backtest task submitted successfully. Task ID: task456"
}
```

### Get Task Status

```http
GET /api/backtest/{task_id}/status
```

**Response**:
```json
{
  "task_id": "task456",
  "status": "running",
  "progress": 45.5,
  "current_operation": "Processing day 150/300",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:31:30"
}
```

### Get Task Results

```http
GET /api/backtest/{task_id}/results
```

**Response**:
```json
{
  "task_id": "task456",
  "symbol": "000001",
  "start_date": "2020-01-01",
  "end_date": "2023-12-31",
  "initial_cash": 100000,
  "final_equity": 145000,
  "total_return": 45.0,
  "sharpe_ratio": 1.25,
  "max_drawdown": -15.5,
  "trades": [
    {
      "entry_date": "2020-01-15",
      "exit_date": "2020-02-15",
      "entry_price": 10.5,
      "exit_price": 11.2,
      "size": 1000,
      "pnl": 700,
      "return_pct": 0.067
    }
  ],
  "equity_curve": [
    {
      "date": "2020-01-02",
      "equity": 100000
    }
  ],
  "state_history": []
}
```

### Cancel Task

```http
POST /api/backtest/{task_id}/cancel
```

**Response**:
```json
{
  "message": "Task task456 cancelled successfully"
}
```

---

## WebSocket

### Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
```

### Messages

**Subscribe to channel**:
```json
{
  "type": "subscribe",
  "channel": "market_state:000001"
}
```

**Unsubscribe from channel**:
```json
{
  "type": "unsubscribe",
  "channel": "market_state:000001"
}
```

**Ping**:
```json
{
  "type": "ping"
}
```

### Server Messages

**Market State Update**:
```json
{
  "type": "market_state_update",
  "channel": "market_state:000001",
  "data": {
    "symbol": "000001",
    "dominant_state": "trend",
    "probabilities": {
      "trend": 0.7,
      "oscillation": 0.2,
      "risk": 0.1
    },
    "timestamp": "2024-01-15T10:30:00"
  }
}
```

**Backtest Progress**:
```json
{
  "type": "backtest_progress",
  "channel": "backtest:task456",
  "data": {
    "task_id": "task456",
    "progress": 45.5,
    "operation": "Processing day 150/300",
    "timestamp": "2024-01-15T10:30:00"
  }
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "status": 422,
    "details": [...]
  }
}
```

Common HTTP status codes:
- `200` - Success
- `400` - Bad Request
- `404` - Not Found
- `422` - Validation Error
- `500` - Internal Server Error
