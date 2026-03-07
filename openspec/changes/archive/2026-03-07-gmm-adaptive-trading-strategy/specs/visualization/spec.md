## ADDED Requirements

### Requirement: 使用 Plotly 进行自定义可视化
可视化模块 SHALL 使用 Plotly 绘制 Backtesting.py 不支持的图表。

#### Scenario: 绘制状态概率热力图
- **WHEN** 提供 GMM 状态概率矩阵
- **THEN** 系统 SHALL 使用 plotly.express.imshow() 绘制热力图

#### Scenario: 绘制特征分布散点图
- **WHEN** 提供特征数据和状态标签
- **THEN** 系统 SHALL 使用 plotly.express.scatter() 绘制散点图

#### Scenario: 绘制仓位变化曲线
- **WHEN** 提供仓位历史记录
- **THEN** 系统 SHALL 使用 plotly.graph_objects 绘制仓位曲线

#### Scenario: 绘制 GMM 聚类结果
- **WHEN** 提供 GMM 模型和特征数据
- **THEN** 系统 SHALL 使用 plotly 绘制 2D/3D 聚类可视化

### Requirement: Backtesting.py 内置可视化
可视化模块 SHALL 使用 Backtesting.py 的 plot() 展示回测结果。

#### Scenario: 生成交互式回测图表
- **WHEN** 回测完成
- **THEN** 系统 SHALL 调用 backtest.plot() 生成图表

### Requirement: 图表导出
可视化模块 SHALL 支持导出功能。

#### Scenario: 导出为 HTML
- **WHEN** 调用导出方法
- **THEN** 系统 SHALL 使用 plotly 生成交互式 HTML

#### Scenario: 导出为图片
- **WHEN** 调用导出方法
- **THEN** 系统 SHALL 使用 kaleido 导出 PNG 图片
