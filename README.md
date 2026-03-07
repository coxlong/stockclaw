# GMM Adaptive Trading Strategy

基于高斯混合模型（GMM）的动态仓位管理交易策略，通过识别市场状态（趋势市、震荡市、风险市）实现自适应交易。

## 特性

- **市场状态识别**: 使用 GMM 自动聚类识别市场状态
- **动态仓位管理**: 根据市场状态概率加权计算目标仓位
- **多策略路由**: 趋势跟踪、均值回归、风险规避三种策略模式
- **完整回测框架**: 基于 Backtesting.py 的回测支持
- **可视化工具**: 状态概率热力图、特征分布、仓位变化曲线
- **CLI 工具**: 命令行工具支持数据下载、模型训练、回测、可视化
- **Web 界面**: 现代化的 Web 交互界面，支持实时数据查询、模型管理、回测执行和结果可视化

## 快速开始

### 安装依赖

```bash
pip install -e .
```

或使用 uv:

```bash
uv sync
```

### 开发依赖

```bash
pip install pytest pytest-cov
```

### Web 界面使用

```bash
# 启动开发服务器（同时启动前端和后端）
./scripts/dev.sh

# 或分别启动
# 后端 API
uv run uvicorn api.main:app --reload --port 8000

# 前端（在另一个终端）
cd frontend && pnpm dev
```

然后访问 http://localhost:3000

### 命令行使用

```bash
# 下载数据
python -m strategy.cli download 000001 --type stock --start 2020-01-01 --end 2023-12-31

# 训练 GMM 模型
python -m strategy.cli train 000001 --type stock --start 2020-01-01 --end 2023-12-31

# 运行回测
python -m strategy.cli backtest 000001 --type stock --start 2020-01-01 --end 2023-12-31

# 生成可视化
python -m strategy.cli visualize 000001 --type stock --start 2020-01-01 --end 2023-12-31
```

### Python API 使用

```python
from strategy.adapters.data_adapter import DataAdapter
from strategy.adapters.indicator_adapter import IndicatorAdapter
from strategy.core.gmm_detector import GMMStateDetector
from strategy.core.gmm_strategy import GMMStrategy
from strategy.core.backtest_engine import BacktestEngine

# 1. 下载数据
adapter = DataAdapter()
df = adapter.get_stock_data(symbol="000001", start_date="2020-01-01", end_date="2023-12-31")

# 2. 计算特征
indicator_adapter = IndicatorAdapter()
features_df = indicator_adapter.extract_features(df, standardize=True)

# 3. 训练 GMM
detector = GMMStateDetector(n_components=3)
detector.fit(features_df)

# 4. 预测状态
state_probs = detector.get_state_probabilities(features_df)
labels = detector.predict_state_labels(features_df)

# 5. 运行回测
bt_data = df.rename(columns={
    "open": "Open", "high": "High", "low": "Low",
    "close": "Close", "volume": "Volume"
})
engine = BacktestEngine()
results = engine.run_backtest(bt_data, GMMStrategy)
```

## 项目结构

```
stockclaw/
├── api/                     # FastAPI 后端
│   ├── main.py              # API 入口
│   ├── routers/             # API 路由
│   │   ├── data.py          # 数据接口
│   │   ├── features.py      # 特征计算接口
│   │   ├── models.py        # 模型管理接口
│   │   ├── backtest.py      # 回测接口
│   │   └── websocket.py     # WebSocket 实时推送
│   ├── models/              # Pydantic 模型
│   ├── tasks/               # 异步任务队列
│   └── middleware/          # 中间件
├── frontend/                # Next.js 前端
│   ├── app/                 # App Router 页面
│   │   ├── page.tsx         # 仪表盘
│   │   ├── data/page.tsx    # 数据查询
│   │   ├── models/page.tsx  # 模型管理
│   │   ├── backtest/page.tsx # 回测执行
│   │   ├── results/page.tsx # 结果展示
│   │   └── status/page.tsx  # 实时状态
│   ├── components/          # React 组件
│   │   ├── layout/          # 布局组件
│   │   └── ui/              # shadcn/ui 组件
│   └── lib/                 # 工具函数
│       └── api.ts           # API 客户端
├── config/
│   └── config.yaml          # 配置文件
├── strategy/                # 核心策略逻辑
│   ├── adapters/            # 数据适配器
│   │   ├── data_adapter.py
│   │   └── indicator_adapter.py
│   ├── core/                # 核心策略组件
│   │   ├── gmm_detector.py
│   │   ├── position_manager.py
│   │   ├── trading_rules.py
│   │   ├── gmm_strategy.py
│   │   └── backtest_engine.py
│   ├── utils/
│   │   └── visualization.py
│   └── cli.py               # 命令行接口
├── tests/                   # 单元测试
├── docs/                    # 文档
│   ├── web-dashboard.md     # Web 界面文档
│   └── api-reference.md     # API 参考
├── examples/                # 使用示例
└── data/                    # 数据缓存目录
```

## 配置说明

配置文件 `config/config.yaml`:

```yaml
# 数据设置
data:
  cache_dir: "./data/cache"
  adjust: "qfq"  # 前复权

# 技术指标参数
features:
  rsi:
    length: 14
  macd:
    fast: 12
    slow: 26
    signal: 9
  bbands:
    length: 20
    std: 2

# GMM 参数
gmm:
  n_components: 3
  max_iter: 100
  random_state: 42

# 仓位管理
position:
  base_positions:
    trend: 0.7        # 趋势市 70%
    oscillation: 0.3  # 震荡市 30%
    risk: 0.1         # 风险市 10%
  max_change_per_day: 0.2
  smoothing: true

# 回测设置
backtest:
  initial_cash: 100000
  commission: 0.0003
  slippage: 0.001
```

## 核心组件

### GMMStateDetector

高斯混合模型状态识别器，自动聚类市场状态并映射到可解释的标签。

```python
detector = GMMStateDetector(n_components=3)
detector.fit(features_df)
state_probs = detector.get_state_probabilities(features_df)
```

### PositionManager

概率加权仓位管理器，根据 GMM 状态概率计算目标仓位。

```python
position_manager = PositionManager(
    base_positions={"trend": 0.7, "oscillation": 0.3, "risk": 0.1}
)
target_position = position_manager.get_position_for_state_probs(state_probs)
```

### TradingRuleEngine

交易规则引擎，根据市场状态路由到不同的策略逻辑。

```python
trading_engine = TradingRuleEngine()
signal = trading_engine.get_signal(market_state, df, current_idx)
```

## 测试

运行所有测试:

```bash
pytest tests/ -v
```

运行特定模块测试:

```bash
pytest tests/test_gmm_detector.py -v
pytest tests/test_position_manager.py -v
pytest tests/test_trading_rules.py -v
pytest tests/test_data_adapter.py -v
pytest tests/test_indicator_adapter.py -v
pytest tests/test_gmm_strategy.py -v
pytest tests/test_backtest_engine.py -v
pytest tests/test_visualization.py -v
```

运行集成测试:

```bash
pytest tests/test_integration.py -v
```

## 可视化

生成可视化图表:

```python
from strategy.utils.visualization import (
    plot_state_probabilities,
    plot_feature_distribution,
    create_dashboard,
)

# 状态概率热力图
fig = plot_state_probabilities(state_history, price_data)

# 特征分布散点图
fig = plot_feature_distribution(features_df, labels)

# 综合仪表盘
fig = create_dashboard(state_history, positions, features_df, equity, price)
```

## 许可证

MIT License
