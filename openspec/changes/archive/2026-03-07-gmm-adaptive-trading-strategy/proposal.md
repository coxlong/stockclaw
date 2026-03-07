## Why

金融市场并非处于单一状态，而是由"趋势"、"震荡"、"高波动"等多种状态交织而成。传统技术分析方法使用固定规则（如RSI=70即为超买）应对所有行情，往往效果不佳。本系统通过高斯混合模型（GMM）自动识别当前市场状态，并针对不同状态采取差异化的交易逻辑和动态的仓位管理方案，实现"自适应"交易，提升交易系统的稳健性和收益率。

## What Changes

- 使用 **Backtesting.py** 作为回测引擎，集成 GMM 状态识别和动态仓位逻辑
- 使用 **pandas-ta** 计算技术指标（RSI、MACD、布林带、ATR、KDJ、OBV等）
- 使用 **AKShare** 获取 A 股历史数据，支持本地缓存
- 使用 **Plotly** 进行自定义可视化（状态概率热力图、特征分布等）
- 构建 GMM 状态识别模块，自动识别趋势市、震荡市、风险市
- 开发状态依赖的交易规则引擎，支持三种策略模式
- 实现概率加权仓位管理，基于 GMM 概率输出动态调整仓位
- 提供完整的回测验证和参数优化功能

## Capabilities

### New Capabilities
- `feature-extraction`: 多维技术指标特征提取模块，支持RSI、MACD、布林带、ATR、成交量等指标的自动计算与标准化
- `gmm-state-detector`: 基于高斯混合模型的市场状态识别器，支持训练、预测、状态标签映射
- `trading-rule-engine`: 状态依赖的交易规则引擎，根据市场状态执行不同的交易逻辑
- `position-manager`: 动态仓位管理模块，基于GMM概率输出计算概率加权仓位
- `backtest-framework`: 回测验证框架，支持历史数据回测与策略性能评估
- `visualization`: 可视化分析模块，展示市场状态分布、仓位变化、收益曲线等

### Modified Capabilities
- (无)

## Impact

- **新增依赖**：backtesting, pandas-ta, akshare, plotly, kaleido, scikit-learn, pandas, numpy
- **数据接口**：使用 AKShare 获取 A 股数据，支持 CSV/Parquet 本地缓存
- **架构模式**：适配器模式封装开源库，策略类继承 Backtesting.py Strategy 基类
- **配置文件**：YAML 格式配置策略参数、状态阈值、仓位配置等
- **CLI工具**：支持数据下载、模型训练、回测、可视化等命令
