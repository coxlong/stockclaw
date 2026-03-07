## Context

本系统基于高斯混合模型（GMM）与多技术指标构建动态仓位管理策略。核心思想是通过GMM自动识别市场状态（趋势市、震荡市、高波动风险市），针对不同状态采取差异化的交易逻辑和仓位管理方案。

系统需要处理以下关键问题：
- 如何从原始行情数据中提取有效的多维特征
- 如何训练GMM模型并映射到可解释的市场状态
- 如何根据市场状态动态调整交易规则和仓位
- 如何验证策略有效性并进行回测

## Goals / Non-Goals

**Goals:**
- 构建完整的技术指标特征提取管道，支持动量、趋势、波动、量能四类指标
- 实现可训练的GMM状态识别器，支持2-3个市场状态的自动聚类
- 开发状态依赖的交易规则引擎，支持趋势跟踪、均值回归、风险规避三种策略模式
- 实现概率加权的动态仓位计算，避免"一刀切"的硬切换
- 提供完整的回测框架，支持策略性能评估与参数优化
- 提供可视化工具，直观展示市场状态分布与策略表现

**Non-Goals:**
- 不实现实时交易执行接口（仅生成交易信号）
- 不实现高频交易策略（聚焦中短期交易）
- 不提供多因子选股功能（聚焦择时与仓位管理）
- 不保证策略盈利（仅提供决策支持工具）

## Decisions

### 1. 回测框架：Backtesting.py
**决策**：使用 Backtesting.py 作为回测引擎。

**理由**：
- 纯 Python 实现，与现有代码栈一致
- 支持向量化回测，性能优秀
- 内置可视化功能，交互式图表
- API 简洁，学习曲线平缓

**替代方案**：
- Backtrader：功能强大但 API 复杂
- Zipline：已停止维护
- 自研回测：工作量大，边界情况处理复杂

### 2. 技术指标库：pandas-ta
**决策**：使用 pandas-ta 计算技术指标。

**理由**：
- 纯 Python 实现，无需编译
- 与 pandas 深度集成，返回 DataFrame
- 200+ 指标，支持链式调用

**替代方案**：
- TA-Lib：需要编译安装
- 自研实现：工作量大

### 3. 数据源：AKShare
**决策**：使用 AKShare 获取 A 股历史数据。

**理由**：
- 完全免费，无需 API Key
- 数据覆盖 A 股全市场
- 纯 Python 实现，社区活跃

**替代方案**：
- Tushare：需要积分/付费
- Baostock：数据字段有限

### 4. 架构模式：适配器模式 + Backtesting.py Strategy
**决策**：使用适配器模式封装开源库，策略类继承 Backtesting.py Strategy。

**理由**：
- 隔离开源库变化对业务代码的影响
- 策略类通过 init() 预计算指标，next() 执行每日决策
- GMM 概率加权仓位通过 self.buy()/self.sell() 实现

**结构**：
```
strategy/
  adapters/
    data_adapter.py       # AKShare 封装
    indicator_adapter.py  # pandas-ta 封装
  core/
    gmm_strategy.py       # 继承 Backtesting.Strategy
    gmm_detector.py       # GMM 状态识别
    position_manager.py   # 仓位管理
```

### 5. 配置管理：YAML
**决策**：使用 YAML 管理策略参数、状态阈值、仓位配置。

**理由**：
- 人类可读，便于调参
- 支持嵌套结构
- Python 原生支持

## Risks / Trade-offs

| 风险 | 缓解措施 |
|------|----------|
| GMM聚类结果难以解释 | 提供状态标签映射工具，基于统计特征自动标注 |
| 历史数据不足导致过拟合 | 要求训练数据包含完整牛熊周期，提供滚动回测 |
| 状态切换滞后性 | 使用较短的特征窗口，支持滑动窗口更新 |
| 技术指标钝化 | 在高波动状态下降低仓位 |
| AKShare 接口变更 | 封装数据获取层，接口变更只需修改适配器 |
| Backtesting.py 仓位限制 | 通过 self.buy(size=)/self.sell(size=) 实现百分比仓位 |

## Migration Plan

**部署步骤**：
1. 安装依赖：`pip install -r requirements.txt`
2. 下载历史数据：`python -m strategy.data.download --symbol SH000001`
3. 训练GMM模型：`python -m strategy.train --config config.yaml`
4. 运行回测：`python -m strategy.backtest --start 2020-01-01 --end 2024-01-01`
5. 生成实时信号：`python -m strategy.signal --symbol SH000001`

**回滚策略**：
- 保留历史模型版本，支持快速切换
- 配置文件版本控制，便于回退参数

## Open Questions

1. 是否需要支持多标的组合策略？（当前聚焦单标的择时）
2. 是否需要支持分钟级数据？（当前聚焦日线数据）
3. 是否需要支持实盘交易接口？（当前仅回测）
