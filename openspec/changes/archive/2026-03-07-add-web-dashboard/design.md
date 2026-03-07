## Context

当前项目是一个基于 GMM（高斯混合模型）的自适应交易策略系统，核心功能包括：
- 数据获取（AKShare 适配器）
- 技术指标计算（RSI、MACD、布林带等）
- GMM 市场状态识别
- 动态仓位管理
- 回测引擎（基于 Backtesting.py）
- 可视化工具（Plotly）

目前仅提供 CLI 接口，用户需要通过命令行执行各项操作。为了提升用户体验，计划增加 Web 交互界面。

## Goals / Non-Goals

**Goals:**
- 构建现代化的 Web 交互界面，使用户能够通过浏览器完成所有策略操作
- 提供实时可视化能力，展示市场状态、仓位变化、回测结果
- 封装现有核心功能为 RESTful API，保持后端逻辑复用
- 支持异步回测任务，避免长时间运行阻塞界面
- 前后端分离架构，便于独立开发和部署

**Non-Goals:**
- 不修改现有策略核心算法和逻辑
- 不支持实时交易接口（仅保留回测分析功能）
- 不实现用户认证和权限管理（单用户本地使用）
- 不替代 CLI 工具，CLI 仍然可用

## Decisions

### 1. 前端框架: Next.js + TypeScript + shadcn/ui
**Rationale:**
- Next.js 提供完整的前端解决方案（路由、API Routes、构建优化）
- TypeScript 提供类型安全，便于维护
- 支持静态导出，可打包为独立应用
- shadcn/ui 提供高质量的 React 组件，基于 Radix UI 和 Tailwind CSS
- 使用 pnpm 作为包管理器，速度快、节省磁盘空间

**初始化命令:**
```bash
cd frontend
pnpm create next-app@latest . --typescript --tailwind --eslint --app --src-dir=false --import-alias="@/*"
pnpm dlx shadcn@latest init
```

**Alternatives Considered:**
- React SPA: 缺少 SSR 和静态导出能力
- Vue/Nuxt: 团队技术栈偏向 React
- Streamlit: 灵活性不足，难以定制复杂交互
- Material-UI: 样式定制不如 shadcn/ui 灵活

### 2. 后端框架: FastAPI
**Rationale:**
- 自动生成 OpenAPI 文档，便于前后端对接
- 原生支持异步处理，适合长时间回测任务
- 类型注解与前端 TypeScript 对应
- 性能优于 Flask
- 使用 uv 管理 Python 依赖，与现有项目保持一致

**安装命令:**
```bash
# 后端依赖 (uv)
uv add fastapi uvicorn[standard] websockets python-multipart
uv add --dev httpx  # 用于测试
```

**Alternatives Considered:**
- Flask: 需要额外配置异步支持，API 文档需手动维护
- Django: 过于重量级，不需要 ORM 和 Admin

### 3. 图表库: Recharts + Plotly.js
**Rationale:**
- Recharts: React 原生集成，适合简单图表（仓位曲线、状态概率）
- Plotly.js: 专业金融图表（K 线图、热力图），与现有可视化代码兼容

**安装命令:**
```bash
# 前端依赖 (pnpm)
pnpm add recharts plotly.js react-plotly.js
pnpm add -D @types/react-plotly.js

# shadcn/ui 组件
pnpm dlx shadcn@latest add button card input table tabs dialog select date-picker
```

### 4. 异步任务: 内存队列 + WebSocket 进度推送
**Rationale:**
- 回测任务可能运行较长时间（数秒到数分钟）
- 使用内存队列管理任务，WebSocket 推送进度
- 避免引入 Redis/Celery 等外部依赖，保持部署简单

**Trade-off:** 重启服务会丢失队列中的任务，但对于本地使用场景可接受

### 5. 项目结构
```
stockclaw/
├── frontend/              # Next.js 前端
│   ├── app/              # App Router
│   ├── components/       # React 组件
│   ├── lib/              # 工具函数、API 客户端
│   └── public/           # 静态资源
├── api/                   # FastAPI 后端
│   ├── main.py           # 应用入口
│   ├── routers/          # API 路由
│   ├── services/         # 业务逻辑（复用 strategy/）
│   └── tasks/            # 异步任务管理
├── strategy/              # 现有策略核心（保持不变）
└── ...
```

## Risks / Trade-offs

| Risk | Mitigation |
|------|-----------|
| 前端构建复杂度 | 提供详细的开发文档和启动脚本 |
| 前后端数据格式不一致 | 使用 Pydantic 模型共享类型定义 |
| 长时间回测阻塞 | 异步任务队列 + 进度通知 |
| 浏览器内存限制（大数据集） | 分页加载、数据采样 |
| 现有代码耦合 | API 层仅做薄封装，不修改核心逻辑 |

## Migration Plan

1. **Phase 1**: 搭建基础架构
   - 初始化 Next.js 项目
   - 创建 FastAPI 骨架
   - 配置开发环境（热更新、代理）

2. **Phase 2**: 核心 API 实现
   - 数据获取 API
   - 模型训练 API
   - 回测执行 API（异步）

3. **Phase 3**: 前端界面
   - 仪表盘布局
   - 数据查询页面
   - 回测配置和结果展示

4. **Phase 4**: 可视化集成
   - 集成 Plotly.js 图表
   - 实时状态更新

5. **Phase 5**: 优化和文档
   - 性能优化
   - 部署文档

## Open Questions

1. 是否需要支持多用户（本地多账户）？
2. 回测结果是否需要持久化存储（SQLite）？
3. 是否需要支持策略参数实时优化（网格搜索）？
