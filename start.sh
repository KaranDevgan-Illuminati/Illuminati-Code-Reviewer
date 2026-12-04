#!/usr/bin/env bash
# Illuminati Code Reviewer — dev launcher
# Starts FastAPI backend (port 8000) and Vite frontend (port 5173).
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

# --- Backend ---
echo "▶ Preparing backend (Python venv)…"
cd "$ROOT/backend"
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

if [ ! -f ".env" ]; then
  echo "ℹ  No backend/.env found — copying .env.example"
  cp .env.example .env
fi

echo "▶ Starting FastAPI on http://localhost:8000"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

cleanup() {
  echo ""
  echo "⏹  Shutting down…"
  kill "$BACKEND_PID" 2>/dev/null || true
  kill "$FRONTEND_PID" 2>/dev/null || true
  wait 2>/dev/null || true
  exit 0
}
trap cleanup INT TERM

# --- Frontend ---
echo "▶ Preparing frontend (npm)…"
cd "$ROOT/frontend"
# (Re)install if node_modules missing OR package.json newer than the install marker
if [ ! -d "node_modules" ] || [ "package.json" -nt "node_modules/.package-lock.json" ]; then
  npm install
fi

echo "▶ Starting Vite on http://localhost:5173"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "✅ Illuminati Code Reviewer is up."
echo "   Backend:   http://localhost:8000  (Swagger: /docs)"
echo "   Frontend:  http://localhost:5173"
echo "   Press Ctrl+C to stop both."
echo ""

wait
