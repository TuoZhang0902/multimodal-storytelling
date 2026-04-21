#!/usr/bin/env bash
# 在 Jupyter Lab 的一個 Terminal 裡執行：後台啟動 ComfyUI + Story + Image + API
# 用法: bash /tmp/cocobunai_micro/scripts/start-all-jupyter.sh

set -e
export PATH="/home/jupyter/.local/bin:$PATH"
BASE="${BASE:-/home/jupyter/cocobunai_micro}"
COMFY_DIR="${COMFY_DIR:-/home/jupyter/cocobunai_micro/comfyui}"

echo "Starting ComfyUI (port 8188)..."
cd "$COMFY_DIR"
nohup python3 main.py --listen 0.0.0.0 --port 8188 > /tmp/comfyui.log 2>&1 &
sleep 5

echo "Starting Story Worker (port 8001)..."
cd "$BASE/story_worker"
nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8001 > /tmp/story_worker.log 2>&1 &
sleep 3

echo "Starting Image Worker (port 8002)..."
cd "$BASE/image_worker"
COMFY_HOST=http://127.0.0.1:8188 nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8002 > /tmp/image_worker.log 2>&1 &
sleep 2

echo "Starting API Gateway (port 8000)..."
cd "$BASE/api_gateway"
STORY_WORKER_URL=http://127.0.0.1:8001 IMAGE_WORKER_URL=http://127.0.0.1:8002 nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > /tmp/api_gateway.log 2>&1 &
sleep 3

echo "Health check:"
curl -s http://127.0.0.1:8000/health && echo ""
curl -s http://127.0.0.1:8001/health && echo ""
curl -s http://127.0.0.1:8002/health && echo ""
echo "Done. Logs: /tmp/comfyui.log, /tmp/story_worker.log, /tmp/image_worker.log, /tmp/api_gateway.log"
