#!/bin/bash
# Lette AI — Start backend + frontend together
# Usage: ./run.sh

set -e

# Kill any existing processes on our ports
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:5173 | xargs kill -9 2>/dev/null || true

# Check for .env
if [ ! -f .env ]; then
  echo "ERROR: No .env file found. Create one with your API key:"
  echo "  echo 'GOOGLE_API_KEY=your-key' > .env"
  exit 1
fi

cleanup() {
  echo ""
  echo "Shutting down..."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
  exit 0
}
trap cleanup INT TERM

# Start backend
echo "Starting backend on http://localhost:8000 ..."
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# Start frontend
echo "Starting frontend on http://localhost:5173 ..."
cd frontend && npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Lette AI is running:"
echo "  Frontend → http://localhost:5173"
echo "  Backend  → http://localhost:8000"
echo "  Swagger  → http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop."

wait
