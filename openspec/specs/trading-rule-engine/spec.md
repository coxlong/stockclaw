## ADDED Requirements

### Requirement: 策略模式实现
交易规则引擎 SHALL 实现三种策略模式。

#### Scenario: 趋势跟踪策略
- **WHEN** GMM 状态为"趋势市"
- **THEN** 系统 SHALL 执行趋势跟踪：均线多头排列买入，趋势反转卖出

#### Scenario: 均值回归策略
- **WHEN** GMM 状态为"震荡市"
- **THEN** 系统 SHALL 执行均值回归：触及布林带下轨买入，触及上轨卖出

#### Scenario: 风险规避策略
- **WHEN** GMM 状态为"风险市"
- **THEN** 系统 SHALL 执行风险规避：减仓或空仓，避免新开仓

### Requirement: 与 Backtesting.py 集成
交易规则引擎 SHALL 在 Strategy 类中实现。

#### Scenario: 策略类结构
- **WHEN** 定义策略类
- **THEN** 系统 SHALL 继承 backtesting.Strategy

#### Scenario: 每日决策
- **WHEN** 策略 next() 调用
- **THEN** 系统 SHALL 根据 GMM 状态选择策略逻辑并执行

#### Scenario: 生成交易信号
- **WHEN** 策略逻辑触发条件
- **THEN** 系统 SHALL 返回买入/卖出信号

### Requirement: 参数配置
交易规则引擎 SHALL 支持外部配置。

#### Scenario: 加载配置
- **WHEN** 提供 YAML 配置
- **THEN** 系统 SHALL 读取均线周期、布林带参数、止损比例等
