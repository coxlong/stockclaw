"""WebSocket endpoint for real-time updates."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Set, Dict, List
import json
import asyncio
from datetime import datetime

router = APIRouter()

# Store active connections with their subscriptions
class Connection:
    """WebSocket connection with subscriptions."""
    def __init__(self, websocket: WebSocket):
        self.websocket = websocket
        self.subscriptions: Set[str] = set()
        self.last_ping = datetime.now()

# Store active connections
active_connections: Dict[WebSocket, Connection] = {}


@router.websocket("/")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await websocket.accept()
    connection = Connection(websocket)
    active_connections[websocket] = connection

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            msg_type = message.get("type")

            if msg_type == "subscribe":
                channel = message.get("channel")
                connection.subscriptions.add(channel)
                await websocket.send_json({
                    "type": "subscribed",
                    "channel": channel,
                    "status": "success",
                    "timestamp": datetime.now().isoformat(),
                })
            elif msg_type == "unsubscribe":
                channel = message.get("channel")
                connection.subscriptions.discard(channel)
                await websocket.send_json({
                    "type": "unsubscribed",
                    "channel": channel,
                    "status": "success",
                    "timestamp": datetime.now().isoformat(),
                })
            elif msg_type == "ping":
                connection.last_ping = datetime.now()
                await websocket.send_json({
                    "type": "pong",
                    "timestamp": datetime.now().isoformat(),
                })
            elif msg_type == "get_status":
                await websocket.send_json({
                    "type": "status",
                    "subscriptions": list(connection.subscriptions),
                    "timestamp": datetime.now().isoformat(),
                })
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}",
                    "timestamp": datetime.now().isoformat(),
                })

    except WebSocketDisconnect:
        active_connections.pop(websocket, None)
    except Exception:
        active_connections.pop(websocket, None)


async def broadcast_to_channel(channel: str, message: dict):
    """Broadcast message to all clients subscribed to a channel."""
    disconnected = []

    for websocket, connection in active_connections.items():
        if channel in connection.subscriptions:
            try:
                await websocket.send_json(message)
            except Exception:
                disconnected.append(websocket)

    # Remove disconnected clients
    for ws in disconnected:
        active_connections.pop(ws, None)


async def send_to_client(websocket: WebSocket, message: dict):
    """Send message to a specific client."""
    try:
        await websocket.send_json(message)
    except Exception:
        active_connections.pop(websocket, None)


# Market state streaming
async def stream_market_state(symbol: str, state_probabilities: Dict[str, float], dominant_state: str):
    """Stream market state update to subscribed clients."""
    channel = f"market_state:{symbol}"
    message = {
        "type": "market_state_update",
        "channel": channel,
        "data": {
            "symbol": symbol,
            "dominant_state": dominant_state,
            "probabilities": state_probabilities,
            "timestamp": datetime.now().isoformat(),
        },
    }
    await broadcast_to_channel(channel, message)


# Backtest progress streaming
async def stream_backtest_progress(task_id: str, progress: float, operation: str):
    """Stream backtest progress to subscribed clients."""
    channel = f"backtest:{task_id}"
    message = {
        "type": "backtest_progress",
        "channel": channel,
        "data": {
            "task_id": task_id,
            "progress": progress,
            "operation": operation,
            "timestamp": datetime.now().isoformat(),
        },
    }
    await broadcast_to_channel(channel, message)


async def stream_backtest_complete(task_id: str, result: dict):
    """Stream backtest completion to subscribed clients."""
    channel = f"backtest:{task_id}"
    message = {
        "type": "backtest_complete",
        "channel": channel,
        "data": {
            "task_id": task_id,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        },
    }
    await broadcast_to_channel(channel, message)


async def stream_backtest_failed(task_id: str, error: str):
    """Stream backtest failure to subscribed clients."""
    channel = f"backtest:{task_id}"
    message = {
        "type": "backtest_failed",
        "channel": channel,
        "data": {
            "task_id": task_id,
            "error": error,
            "timestamp": datetime.now().isoformat(),
        },
    }
    await broadcast_to_channel(channel, message)


# Heartbeat check
async def check_connections():
    """Check and clean up stale connections."""
    now = datetime.now()
    timeout_seconds = 60  # 60 seconds timeout

    disconnected = []
    for websocket, connection in active_connections.items():
        if (now - connection.last_ping).total_seconds() > timeout_seconds:
            disconnected.append(websocket)

    for ws in disconnected:
        active_connections.pop(ws, None)
        try:
            await ws.close()
        except Exception:
            pass


async def heartbeat_loop():
    """Periodic heartbeat to check connections."""
    while True:
        await asyncio.sleep(30)  # Check every 30 seconds
        await check_connections()
