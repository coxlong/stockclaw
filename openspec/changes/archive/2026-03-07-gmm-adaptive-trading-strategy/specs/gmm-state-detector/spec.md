## ADDED Requirements

### Requirement: GMM 模型训练
GMM 状态识别器 SHALL 使用 sklearn GaussianMixture 训练模型。

#### Scenario: 训练模型
- **WHEN** 提供特征矩阵和成分数（2-3）
- **THEN** 系统 SHALL 训练 GaussianMixture 模型

#### Scenario: 模型收敛检查
- **WHEN** 训练完成
- **THEN** 系统 SHALL 检查收敛状态，未收敛时发出警告

### Requirement: 状态预测
GMM 状态识别器 SHALL 预测市场状态。

#### Scenario: 概率预测
- **WHEN** 提供特征向量
- **THEN** 系统 SHALL 返回各状态的概率分布

#### Scenario: 硬分类
- **WHEN** 提供特征向量
- **THEN** 系统 SHALL 返回最可能的状态索引

### Requirement: 与 Backtesting.py 集成
GMM 状态识别器 SHALL 在回测框架中工作。

#### Scenario: 策略中初始化 GMM
- **WHEN** 策略 init() 调用
- **THEN** 系统 SHALL 使用历史数据训练 GMM

#### Scenario: 策略中预测状态
- **WHEN** 策略 next() 每日调用
- **THEN** 系统 SHALL 使用当前特征预测状态概率

### Requirement: 状态标签映射
GMM 状态识别器 SHALL 映射聚类到市场状态。

#### Scenario: 自动标注
- **WHEN** 训练完成
- **THEN** 系统 SHALL 根据收益率、波动率自动标注为趋势市/震荡市/风险市

#### Scenario: 手动配置
- **WHEN** 提供映射配置
- **THEN** 系统 SHALL 使用用户定义的标签

### Requirement: 模型持久化
GMM 状态识别器 SHALL 支持保存和加载。

#### Scenario: 保存模型
- **WHEN** 训练完成
- **THEN** 系统 SHALL 序列化模型到文件

#### Scenario: 加载模型
- **WHEN** 提供模型文件
- **THEN** 系统 SHALL 加载并用于预测
