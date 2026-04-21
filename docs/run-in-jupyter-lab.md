# 在 Jupyter Lab 裡跑完整流程

在 Jupyter 裡開 **4 個 Terminal**（File → New → Terminal，多開幾次），依序在 **Terminal 1～4** 執行下面指令。  
專案路徑在 VM 上為：`/tmp/cocobunai_micro`（ComfyUI 在 `/home/jupyter/ComfyUI`）。

---

## 第一步：把 PATH 設好（每個 Terminal 都要先跑一次）

```bash
export PATH="/home/jupyter/.local/bin:$PATH"
cd /tmp/cocobunai_micro
```

---

## Terminal 1：啟動 ComfyUI（先跑）

```bash
export PATH="/home/jupyter/.local/bin:$PATH"
cd /home/jupyter/ComfyUI
python3 main.py --listen 0.0.0.0 --port 8188
```

保持這個視窗開著，看到 ComfyUI 的 log 就表示在跑。  
（要關掉時在這個 Terminal 按 `Ctrl+C`。）

---

## Terminal 2：啟動 Story Worker

```bash
export PATH="/home/jupyter/.local/bin:$PATH"
cd /tmp/cocobunai_micro/story_worker
python3 -m uvicorn main:app --host 0.0.0.0 --port 8001
```

保持開著，看到 `Uvicorn running on http://0.0.0.0:8001` 就對了。

---

## Terminal 3：啟動 Image Worker

```bash
export PATH="/home/jupyter/.local/bin:$PATH"
cd /tmp/cocobunai_micro/image_worker
COMFY_HOST=http://127.0.0.1:8188 python3 -m uvicorn main:app --host 0.0.0.0 --port 8002
```

保持開著。

---

## Terminal 4：啟動 API Gateway

```bash
export PATH="/home/jupyter/.local/bin:$PATH"
cd /tmp/cocobunai_micro/api_gateway
STORY_WORKER_URL=http://127.0.0.1:8001 IMAGE_WORKER_URL=http://127.0.0.1:8002 python3 -m uvicorn main:app --host 0.0.0.0 --port 8000
```

保持開著。對外打 API 都用這個 port **8000**。

---

## 檢查是否都起來

在 **任意一個新 Terminal** 跑：

```bash
curl -s http://127.0.0.1:8000/health && echo ""
curl -s http://127.0.0.1:8001/health && echo ""
curl -s http://127.0.0.1:8002/health && echo ""
```

預期：
- `8000` → `{"status":"ok","service":"api-gateway"}`
- `8001` → `{"status":"ok","service":"story-worker"}`
- `8002` → `{"status":"ok","service":"image-worker","comfyui":"ok"}`（若 ComfyUI 有跑會是 `"comfyui":"ok"`）

---

## 測試 1：只生成故事（不生成圖，不用等 ComfyUI）

```bash
curl -s -X POST http://127.0.0.1:8000/storybook/generate \
  -H "Content-Type: application/json" \
  -d '{"age":5,"animal_type":"little white rabbit","skip_images":true}' | python3 -m json.tool
```

---

## 測試 2：完整流程（故事 + 插圖，ComfyUI 要先跑）

```bash
curl -s -X POST http://127.0.0.1:8000/storybook/generate \
  -H "Content-Type: application/json" \
  -d '{"age":5,"animal_type":"little white rabbit"}' | python3 -m json.tool
```

會比較久（約數分鐘），回傳裡會有 `segments[].image_paths`。

---

## 關掉所有服務

在對應的 Terminal 裡按 `Ctrl+C` 即可。  
建議順序：先關 **Terminal 4（API）**，再關 **3（Image）**、**2（Story）**，最後關 **1（ComfyUI）**。
