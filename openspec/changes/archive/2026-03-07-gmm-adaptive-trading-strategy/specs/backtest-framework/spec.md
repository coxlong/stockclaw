## ADDED Requirements

### Requirement: 使用 Backtesting.py 执行回测
回测框架 SHALL 使用 Backtesting.py 库执行回测。

#### Scenario: 创建回测实例
- **WHEN** 提供历史数据和策略类
- **THEN** 系统 SHALL 创建 Backtest 实例

#### Scenario: 运行回测
- **WHEN** 调用 backtest.run()
- **THEN** 系统 SHALL 执行回测并返回结果

#### Scenario: 策略类结构
- **WHEN** 定义策略类
- **THEN** 系统 SHALL 继承 backtesting.Strategy 并实现 init() 和 next() 方法

### Requirement: GMM 策略集成
回测框架 SHALL 支持 GMM 状态识别在 Backtesting.py 中的集成。

#### Scenario: 预计算指标和 GMM
- **WHEN** 策略初始化（init）
- **THEN** 系统 SHALL 预计算技术指标、训练 GMM 模型

#### Scenario: 每日状态预测
- **WHEN** 每个交易日（next）
- **THEN** 系统 SHALL 使用当前特征预测 GMM 状态概率

#### Scenario: 执行交易决策
- **WHEN** 根据状态和仓位计算结果
- **THEN** 系统 SHALL 调用 self.buy() 或 self.sell() 执行交易

### Requirement: 绩效指标
回测框架 SHALL 提供回测绩效指标。

#### Scenario: 获取内置统计
- **WHEN** 回测完成
- **THEN** 系统 SHALL 返回 Backtesting.py 内置的收益率、夏普比率、最大回撤等

#### Scenario: 自定义指标计算
- **WHEN** 回测完成
- **THEN** 系统 SHALL 计算索提诺比率、卡尔玛比率等扩展指标

### Requirement: 参数优化
回测框架 SHALL 支持参数优化。

#### Scenario: 网格搜索
- **WHEN** 提供参数网格
- **THEN** 系统 SHALL 调用 backtesting.optimize() 进行优化

#### Scenario: 多目标优化
- **WHEN** 提供多个优化目标
- **THEN** 系统 SHALL 支持按夏普比率、收益率等指标优化

### Requirement: 回测可视化
回测框架 SHALL 提供可视化功能。

#### Scenario: 生成交互式图表
- **WHEN** 回测完成
- **THEN** 系统 SHALL 调用 backtest.plot() 生成图表

#### Scenario: 导出结果
- **WHEN** 调用导出方法
- **THEN** 系统 SHALL 导出统计数据和交易记录
