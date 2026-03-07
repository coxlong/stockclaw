#!/bin/bash
# Development startup script

set -e

echo "Starting GMM Trading Strategy development environment..."

# Start API server in background
echo "Starting API server..."
uv run uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload &
API_PID=$!

# Start frontend dev server
echo "Starting frontend dev server..."
cd frontend && pnpm dev &
FRONTEND_PID=$!

# Cleanup function
cleanup() {
    echo "Shutting down servers..."
    kill $API_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}

trap cleanup INT TERM

echo "Development servers started:"
echo "  API: http://localhost:8000"
echo "  Frontend: http://localhost:3000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for both processes
wait
