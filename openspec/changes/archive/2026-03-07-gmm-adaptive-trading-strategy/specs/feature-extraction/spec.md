## ADDED Requirements

### Requirement: 使用 pandas-ta 计算技术指标
特征提取模块 SHALL 使用 pandas-ta 库计算技术指标。

#### Scenario: 计算RSI指标
- **WHEN** 输入包含收盘价的历史数据
- **THEN** 系统 SHALL 调用 df.ta.rsi(length=14) 计算 RSI 指标

#### Scenario: 计算KDJ的K值
- **WHEN** 输入包含高低收价格的历史数据
- **THEN** 系统 SHALL 调用 df.ta.stoch() 计算 KDJ 的 K 值

#### Scenario: 计算价格与均线乖离率
- **WHEN** 输入包含收盘价的历史数据
- **THEN** 系统 SHALL 计算价格与 SMA(20) 的乖离率 (close/sma-1)

#### Scenario: 计算MACD柱状图
- **WHEN** 输入包含收盘价的历史数据
- **THEN** 系统 SHALL 调用 df.ta.macd() 提取柱状图列

#### Scenario: 计算布林带宽度
- **WHEN** 输入包含收盘价的历史数据
- **THEN** 系统 SHALL 调用 df.ta.bbands() 计算带宽 (upper-lower)/middle

#### Scenario: 计算ATR指标
- **WHEN** 输入包含高低收价格的历史数据
- **THEN** 系统 SHALL 调用 df.ta.atr(length=14) 计算 ATR

#### Scenario: 计算成交量变化率
- **WHEN** 输入包含成交量的历史数据
- **THEN** 系统 SHALL 计算 volume/sma(volume,20)-1

#### Scenario: 计算OBV斜率
- **WHEN** 输入包含价格和成交量的历史数据
- **THEN** 系统 SHALL 调用 df.ta.obv() 后计算 N 日斜率

#### Scenario: 批量计算所有指标
- **WHEN** 提供指标配置列表
- **THEN** 系统 SHALL 使用 df.ta.strategy() 批量计算

### Requirement: 特征标准化
特征提取模块 SHALL 对特征进行标准化处理。

#### Scenario: Z-Score标准化
- **WHEN** 完成所有指标计算
- **THEN** 系统 SHALL 对每个特征列进行 Z-Score 标准化

#### Scenario: 处理缺失值
- **WHEN** 特征计算产生缺失值
- **THEN** 系统 SHALL 删除包含缺失值的行

### Requirement: 特征向量组装
特征提取模块 SHALL 组装特征向量矩阵。

#### Scenario: 生成特征DataFrame
- **WHEN** 所有指标计算完成
- **THEN** 系统 SHALL 返回标准化后的特征 DataFrame

#### Scenario: 在 Backtesting.py 中预计算
- **WHEN** 策略初始化
- **THEN** 系统 SHALL 在 init() 中预计算所有指标和特征
