#!/usr/bin/env bash
# 在 VM 上執行此腳本：安裝 Nginx 並把 80 轉發到 8000（API Gateway）
# 執行方式：在 VM 上 bash setup-on-vm.sh（需要 sudo）

set -e
echo "Installing nginx..."
sudo apt-get update -qq
sudo apt-get install -y nginx

echo "Installing config..."
sudo cp -f "$(dirname "$0")/nginx-storybook.conf" /etc/nginx/sites-available/storybook
sudo ln -sf /etc/nginx/sites-available/storybook /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default 2>/dev/null || true

echo "Testing nginx config..."
sudo nginx -t

echo "Reloading nginx..."
sudo systemctl reload nginx

echo "Done. Nginx is now proxying port 80 -> localhost:8000"
echo "Ensure: 1) API Gateway is running on VM (port 8000); 2) GCP firewall allows tcp:80 to this VM."
