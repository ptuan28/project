#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PORT="${BACKEND_PORT:-8001}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"
VENV_UVICORN="$ROOT_DIR/.venv/bin/uvicorn"

RESTART=0
if [[ "${1:-}" == "--restart" ]]; then
  RESTART=1
fi

stop_port() {
  local port="$1"
  local pids
  pids="$(lsof -t -iTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  if [[ -n "$pids" ]]; then
    if [[ "$RESTART" -eq 1 ]]; then
      echo "Đang tắt tiến trình cũ trên cổng $port (PID: $pids)..."
      kill $pids 2>/dev/null || true
      sleep 1
    else
      echo "Lỗi: Cổng $port đang được sử dụng (PID: $pids)."
      echo "Chạy lại với cờ --restart để tự tắt tiến trình cũ: ./start.sh --restart"
      exit 1
    fi
  fi
}

if [[ ! -x "$VENV_UVICORN" ]]; then
  echo "Không tìm thấy uvicorn tại $VENV_UVICORN"
  echo "Hãy kích hoạt môi trường ảo và cài dependencies từ backend/requirements.txt."
  exit 1
fi

if [[ ! -d "$ROOT_DIR/frontend/node_modules" ]]; then
  echo "Chưa có frontend/node_modules. Đang cài dependencies..."
  npm --prefix "$ROOT_DIR/frontend" install --no-audit --no-fund
fi

stop_port "$BACKEND_PORT"
stop_port "$FRONTEND_PORT"

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "Đang dừng MatchHub..."
  if [[ -n "$FRONTEND_PID" ]]; then kill "$FRONTEND_PID" 2>/dev/null || true; fi
  if [[ -n "$BACKEND_PID" ]]; then kill "$BACKEND_PID" 2>/dev/null || true; fi
  wait 2>/dev/null || true
  echo "Đã dừng toàn bộ dịch vụ."
}
trap cleanup EXIT INT TERM

echo "Đang khởi động Backend FastAPI tại http://127.0.0.1:$BACKEND_PORT ..."
"$VENV_UVICORN" app.main:app \
  --app-dir "$ROOT_DIR/backend" \
  --host 127.0.0.1 \
  --port "$BACKEND_PORT" &
BACKEND_PID=$!

# Chờ Backend sẵn sàng
for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:$BACKEND_PORT/api/health" >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

if ! curl -sf "http://127.0.0.1:$BACKEND_PORT/api/health" >/dev/null 2>&1; then
  echo "Backend không phản hồi trên cổng $BACKEND_PORT."
  exit 1
fi

echo "Đang khởi động Frontend Vite tại http://127.0.0.1:$FRONTEND_PORT ..."
npm --prefix "$ROOT_DIR/frontend" run dev -- --host 127.0.0.1 --port "$FRONTEND_PORT" &
FRONTEND_PID=$!

for _ in $(seq 1 30); do
  if curl -sf "http://127.0.0.1:$FRONTEND_PORT/" >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

echo ""
echo "============================================"
echo " MatchHub đã sẵn sàng!"
echo " Website : http://127.0.0.1:$FRONTEND_PORT"
echo " API Docs: http://127.0.0.1:$BACKEND_PORT/docs"
echo ""
echo " Tài khoản DEMO:"
echo "   Admin        : admin@matchhub.edu.vn / Admin@123"
echo "   Sinh viên    : student1@matchhub.edu.vn / Student@123"
echo "   Doanh nghiệp : hr@vng.demo / Company@123"
echo ""
echo " Nhấn Ctrl+C để dừng cả Backend và Frontend."
echo "============================================"

wait "$BACKEND_PID" "$FRONTEND_PID"
