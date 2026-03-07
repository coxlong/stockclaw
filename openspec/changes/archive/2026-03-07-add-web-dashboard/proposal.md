## Why

当前 GMM 交易策略仅通过 CLI 运行，用户需要手动执行数据下载、模型训练、回测和可视化等操作，交互体验不够友好。为了提升用户体验，让更多人能够方便地使用该策略进行量化交易分析，需要一个直观的 Web 交互界面。通过 Web 界面，用户可以实时查看市场状态、调整策略参数、运行回测并可视化结果，大幅降低使用门槛。

## What Changes

- **新增 Next.js 前端项目**: 在 `frontend/` 目录下创建完整的 Next.js 应用，提供现代化的 Web 交互界面
- **新增后端 API 服务**: 基于 Flask/FastAPI 提供 RESTful API，封装现有策略核心功能
- **实时数据展示**: 支持 K 线图、状态概率热力图、仓位变化曲线等实时可视化
- **交互式回测**: 用户可通过 Web 界面选择股票代码、时间范围、调整参数并运行回测
- **模型管理**: 支持模型训练、保存、加载和版本管理
- **多策略对比**: 支持同时对比不同参数或不同时间段的回测结果

## Capabilities

### New Capabilities
- `web-frontend`: Next.js 前端应用，包含仪表盘、回测界面、可视化组件、模型管理页面
- `backend-api`: RESTful API 服务，封装数据获取、特征计算、GMM 模型、回测引擎等核心功能
- `realtime-visualization`: WebSocket 或 SSE 实时数据推送，支持动态图表更新
- `backtest-runner`: 异步回测任务执行引擎，支持任务队列和进度通知

### Modified Capabilities
- 无现有 spec 需要修改，本次为纯新增功能

## Impact

- **新增依赖**: Next.js, React, TypeScript, Tailwind CSS, Recharts/Plotly.js (前端); FastAPI/Flask-CORS (后端)
- **项目结构**: 新增 `frontend/` 目录存放 Next.js 代码，后端 API 可放在 `api/` 或整合到现有 `strategy/` 中
- **部署方式**: 支持开发模式 (前后端分离) 和生产模式 (静态构建 + API 服务)
- **数据流**: 前端通过 API 与后端通信，后端复用现有策略核心逻辑
