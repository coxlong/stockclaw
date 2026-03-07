/** API client for GMM Trading Strategy backend. */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "";

export interface OHLCVData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface StockDataResponse {
  symbol: string;
  start_date: string;
  end_date: string;
  data: OHLCVData[];
}

export interface FeatureItem {
  date: string;
  rsi?: number;
  macd_hist?: number;
  bb_width?: number;
  price_deviation?: number;
  atr_norm?: number;
  stoch_k?: number;
  obv_slope?: number;
  volume_change?: number;
}

export interface FeatureResponse {
  features: FeatureItem[];
  indicators: string[];
  count: number;
}

export interface ModelInfo {
  model_id: string;
  symbol: string;
  n_components: number;
  state_labels: string[];
  created_at: string;
}

export interface ModelDetail extends ModelInfo {
  parameters: Record<string, unknown>;
  feature_names: string[];
}

export interface TrainRequest {
  symbol: string;
  start_date: string;
  end_date: string;
  n_components: number;
  features: string[];
}

export interface TrainResponse {
  model_id: string;
  symbol: string;
  n_components: number;
  state_labels: string[];
  created_at: string;
}

export interface PredictRequest {
  model_id: string;
  recent_data: OHLCVData[];
}

export interface PredictResponse {
  state_probabilities: Record<string, number>;
  dominant_state: string;
  confidence: number;
}

export interface BacktestRequest {
  symbol: string;
  start_date: string;
  end_date: string;
  initial_cash: number;
  commission: number;
  model_id?: string;
  strategy_params?: Record<string, unknown>;
}

export interface BacktestResponse {
  task_id: string;
  status: string;
  message: string;
}

export interface TaskStatusResponse {
  task_id: string;
  status: string;
  progress: number;
  current_operation?: string;
  created_at: string;
  updated_at: string;
}

export interface TradeRecord {
  entry_date: string;
  exit_date?: string;
  entry_price: number;
  exit_price?: number;
  size: number;
  pnl?: number;
  return_pct?: number;
}

export interface BacktestResult {
  task_id: string;
  symbol: string;
  start_date: string;
  end_date: string;
  initial_cash: number;
  final_equity: number;
  total_return: number;
  sharpe_ratio: number;
  max_drawdown: number;
  trades: TradeRecord[];
  equity_curve: Array<{ date: string; equity: number }>;
  state_history?: Array<Record<string, unknown>>;
}

// Analysis interfaces
export interface AnalyzeRequest {
  symbol: string;
  start_date?: string;
  end_date?: string;
}

export interface AnalyzeResponse {
  symbol: string;
  start_date: string;
  end_date: string;
  data: OHLCVData[];
  state_probabilities: Record<string, number>;
  dominant_state: string;
  confidence: number;
  recommended_position: number;
  stats: {
    latest_price?: number;
    change?: number;
    change_percent?: number;
    high?: number;
    low?: number;
    avg_volume?: number;
    volatility?: number;
  };
}

// Strategy interfaces
export interface StrategyRunRequest {
  symbol: string;
  train_start_date: string;
  train_end_date: string;
  backtest_start_date: string;
  backtest_end_date: string;
  initial_cash: number;
  commission: number;
  n_components: number;
}

export interface StrategyTaskStatus {
  task_id: string;
  status: string;
  progress: number;
  phase: string;
  current_operation?: string;
  created_at: string;
  updated_at: string;
}

export interface StrategySummary {
  strategy_id: string;
  symbol: string;
  train_period: string;
  backtest_period: string;
  total_return: number;
  sharpe_ratio: number;
  max_drawdown: number;
  created_at: string;
}

export interface StrategyResult extends BacktestResult {
  model_id: string;
  model_state_labels: string[];
}

// API client
export const api = {
  // Data endpoints
  async getStockData(symbol: string, startDate?: string, endDate?: string): Promise<StockDataResponse> {
    const params = new URLSearchParams();
    if (startDate) params.append("start_date", startDate);
    if (endDate) params.append("end_date", endDate);
    const query = params.toString() ? `?${params.toString()}` : "";

    const response = await fetch(`${API_BASE_URL}/api/data/stock/${symbol}${query}`);
    if (!response.ok) throw new Error(`Failed to fetch stock data: ${response.statusText}`);
    return response.json();
  },

  async getIndexData(symbol: string, startDate?: string, endDate?: string): Promise<StockDataResponse> {
    const params = new URLSearchParams();
    if (startDate) params.append("start_date", startDate);
    if (endDate) params.append("end_date", endDate);
    const query = params.toString() ? `?${params.toString()}` : "";

    const response = await fetch(`${API_BASE_URL}/api/data/index/${symbol}${query}`);
    if (!response.ok) throw new Error(`Failed to fetch index data: ${response.statusText}`);
    return response.json();
  },

  // Features endpoints
  async calculateFeatures(data: OHLCVData[], standardize = true): Promise<FeatureResponse> {
    const response = await fetch(`${API_BASE_URL}/api/features/calculate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ data, standardize }),
    });
    if (!response.ok) throw new Error(`Failed to calculate features: ${response.statusText}`);
    return response.json();
  },

  // Model endpoints
  async listModels(): Promise<ModelInfo[]> {
    const response = await fetch(`${API_BASE_URL}/api/models`);
    if (!response.ok) throw new Error(`Failed to list models: ${response.statusText}`);
    return response.json();
  },

  async getModel(modelId: string): Promise<ModelDetail> {
    const response = await fetch(`${API_BASE_URL}/api/model/${modelId}`);
    if (!response.ok) throw new Error(`Failed to get model: ${response.statusText}`);
    return response.json();
  },

  async trainModel(request: TrainRequest): Promise<TrainResponse> {
    const response = await fetch(`${API_BASE_URL}/api/model/train`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Failed to train model: ${response.statusText}`);
    return response.json();
  },

  async deleteModel(modelId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/model/${modelId}`, {
      method: "DELETE",
    });
    if (!response.ok) throw new Error(`Failed to delete model: ${response.statusText}`);
  },

  async predictState(request: PredictRequest): Promise<PredictResponse> {
    const response = await fetch(`${API_BASE_URL}/api/predict/state`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Failed to predict state: ${response.statusText}`);
    return response.json();
  },

  // Backtest endpoints
  async runBacktest(request: BacktestRequest): Promise<BacktestResponse> {
    const response = await fetch(`${API_BASE_URL}/api/backtest/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Failed to run backtest: ${response.statusText}`);
    return response.json();
  },

  async getTaskStatus(taskId: string): Promise<TaskStatusResponse> {
    const response = await fetch(`${API_BASE_URL}/api/backtest/${taskId}/status`);
    if (!response.ok) throw new Error(`Failed to get task status: ${response.statusText}`);
    return response.json();
  },

  async getTaskResults(taskId: string): Promise<BacktestResult> {
    const response = await fetch(`${API_BASE_URL}/api/backtest/${taskId}/results`);
    if (!response.ok) throw new Error(`Failed to get task results: ${response.statusText}`);
    return response.json();
  },

  async cancelTask(taskId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/backtest/${taskId}/cancel`, {
      method: "POST",
    });
    if (!response.ok) throw new Error(`Failed to cancel task: ${response.statusText}`);
  },

  // Analysis endpoints
  async analyzeStock(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Failed to analyze stock: ${response.statusText}`);
    return response.json();
  },

  // Strategy endpoints
  async runStrategy(request: StrategyRunRequest): Promise<StrategyTaskStatus> {
    const response = await fetch(`${API_BASE_URL}/api/strategy/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    if (!response.ok) throw new Error(`Failed to run strategy: ${response.statusText}`);
    return response.json();
  },

  async getStrategyStatus(taskId: string): Promise<StrategyTaskStatus> {
    const response = await fetch(`${API_BASE_URL}/api/strategy/${taskId}/status`);
    if (!response.ok) throw new Error(`Failed to get strategy status: ${response.statusText}`);
    return response.json();
  },

  async getStrategyResults(taskId: string): Promise<StrategyResult> {
    const response = await fetch(`${API_BASE_URL}/api/strategy/${taskId}/results`);
    if (!response.ok) throw new Error(`Failed to get strategy results: ${response.statusText}`);
    return response.json();
  },

  async getStrategyHistory(): Promise<StrategySummary[]> {
    const response = await fetch(`${API_BASE_URL}/api/strategy/history`);
    if (!response.ok) throw new Error(`Failed to get strategy history: ${response.statusText}`);
    return response.json();
  },

  async deleteStrategyFromHistory(strategyId: string): Promise<void> {
    const response = await fetch(`${API_BASE_URL}/api/strategy/history/${strategyId}`, {
      method: "DELETE",
    });
    if (!response.ok) throw new Error(`Failed to delete strategy: ${response.statusText}`);
  },
};
