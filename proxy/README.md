# Proxy：讓團隊用一個網址存取 API Gateway

已設定 **Nginx** 把對外 **80** 轉發到 VM 內部的 **8000**（API Gateway）。只暴露 8000，8001/8002 不對外。

## VM 上已完成的步驟

- 安裝 Nginx
- 設定 `80 → 127.0.0.1:8000`
- 已 reload Nginx

## 你需要做的

### 1. 確認 API Gateway 在 VM 上有跑

在 VM 上（Jupyter Terminal 或 SSH）執行：

```bash
curl -s http://127.0.0.1:8000/health
```

有回 `{"status":"ok",...}` 就代表 8000 有在跑。

### 2. 開 GCP 防火牆（讓別人能連 VM 的 80）

在 **本機**（或 GCP Console）執行：

```bash
# 取得 VM 的網路標籤（可選）
gcloud compute instances describe cocobunai-wb --zone us-east1-d --format='get(tags.items)'

# 建立防火牆規則：允許 tcp:80 連到這台 VM
gcloud compute firewall-rules create allow-http-80 \
  --allow tcp:80 \
  --source-ranges 0.0.0.0/0 \
  --target-tags http-server
```

若 VM 沒有 `http-server` tag，先加上：

```bash
gcloud compute instances add-tags cocobunai-wb --zone us-east1-d --tags http-server
```

或**不設 tag**，改為允許所有 instance（較寬鬆）：

```bash
gcloud compute firewall-rules create allow-http-80 \
  --allow tcp:80 \
  --source-ranges 0.0.0.0/0
```

### 3. 團隊用的網址

查 VM 外網 IP：

```bash
gcloud compute instances describe cocobunai-wb --zone us-east1-d --format='get(networkInterfaces[0].accessConfigs[0].natIP)'
```

團隊在瀏覽器開：**http://<上面的 IP>**  
例如：`http://34.75.212.63`

---

## 本機檔案

- `nginx-storybook.conf`：Nginx 設定（80 → 8000）
- `setup-on-vm.sh`：在 VM 上安裝並啟用用的腳本（已跑過）
