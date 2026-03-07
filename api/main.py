"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from api.routers import data, features, models, backtest, websocket, analysis, strategy
from api.middleware.error_handler import add_error_handlers
from api.tasks.backtest_queue import init_queue, shutdown_queue


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    await init_queue()

    # Start WebSocket heartbeat
    heartbeat_task = asyncio.create_task(websocket.heartbeat_loop())

    yield

    # Shutdown
    heartbeat_task.cancel()
    try:
        await heartbeat_task
    except asyncio.CancelledError:
        pass
    await shutdown_queue()


app = FastAPI(
    title="GMM Trading Strategy API",
    description="RESTful API for GMM adaptive trading strategy",
    version="1.0.0",
    lifespan=lifespan,
)

# Add error handlers
add_error_handlers(app)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(data.router, prefix="/api/data", tags=["data"])
app.include_router(features.router, prefix="/api/features", tags=["features"])
app.include_router(models.router, prefix="/api", tags=["models"])
app.include_router(backtest.router, prefix="/api/backtest", tags=["backtest"])
app.include_router(analysis.router, prefix="/api", tags=["analysis"])
app.include_router(strategy.router, prefix="/api", tags=["strategy"])

# WebSocket
app.include_router(websocket.router, prefix="/ws")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
