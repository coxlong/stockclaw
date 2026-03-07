## ADDED Requirements

### Requirement: 概率加权仓位计算
仓位管理模块 SHALL 基于 GMM 概率计算目标仓位。

#### Scenario: 加权计算
- **WHEN** 输入状态概率 [P1,P2,P3] 和基础仓位 [70%,30%,10%]
- **THEN** 系统 SHALL 计算最终仓位 = P1*70% + P2*30% + P3*10%

#### Scenario: 边界限制
- **WHEN** 仓位超出 0-100%
- **THEN** 系统 SHALL 限制在有效范围内

### Requirement: 与 Backtesting.py 集成
仓位管理模块 SHALL 在 Strategy 中执行仓位调整。

#### Scenario: 计算交易数量
- **WHEN** 目标仓位与当前仓位不同
- **THEN** 系统 SHALL 根据资金和股价计算交易股数

#### Scenario: 执行调仓
- **WHEN** 计算出目标交易数量
- **THEN** 系统 SHALL 调用 self.buy(size=) 或 self.sell(size=)

#### Scenario: 仓位平滑
- **WHEN** 启用平滑
- **THEN** 系统 SHALL 限制单日最大仓位变化幅度

### Requirement: 基础仓位配置
仓位管理模块 SHALL 支持配置基础仓位。

#### Scenario: 配置各状态仓位
- **WHEN** 提供配置
- **THEN** 系统 SHALL 设置趋势市/震荡市/风险市的基础仓位
