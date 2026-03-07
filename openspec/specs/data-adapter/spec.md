## ADDED Requirements

### Requirement: 使用 AKShare 获取数据
数据适配器 SHALL 使用 AKShare 获取 A 股数据。

#### Scenario: 获取股票数据
- **WHEN** 提供股票代码和时间范围
- **THEN** 系统 SHALL 调用 akshare.stock_zh_a_hist() 获取数据

#### Scenario: 获取指数数据
- **WHEN** 提供指数代码
- **THEN** 系统 SHALL 调用 akshare.index_zh_a_hist() 获取数据

### Requirement: 数据预处理
数据适配器 SHALL 预处理原始数据。

#### Scenario: 列名标准化
- **WHEN** 加载原始数据
- **THEN** 系统 SHALL 统一列名为 open, high, low, close, volume

#### Scenario: 日期索引
- **WHEN** 加载数据
- **THEN** 系统 SHALL 将日期设为 DataFrame 索引

#### Scenario: 复权处理
- **WHEN** 获取股票数据
- **THEN** 系统 SHALL 使用复权数据（默认前复权）

### Requirement: 数据缓存
数据适配器 SHALL 支持本地缓存。

#### Scenario: 保存缓存
- **WHEN** 首次下载
- **THEN** 系统 SHALL 保存到本地 CSV/Parquet

#### Scenario: 读取缓存
- **WHEN** 本地缓存存在且有效
- **THEN** 系统 SHALL 直接加载缓存
