#!/bin/bash
# 东山潮汐助手 - 部署脚本

set -e

PROJECT_DIR="/root/git/dongshanTide"
SERVICE_NAME="dongshantide"

echo "=========================================="
echo "🌊 东山潮汐助手 - 部署脚本"
echo "=========================================="

# 1. 检查配置
echo "🔍 检查配置..."
if ! grep -q "dbd6b3e4b93b41388e0cd02e8298ec3f" "$PROJECT_DIR/src/config.py"; then
    echo "⚠️  警告: 请先在 src/config.py 中配置正确的 API KEY"
fi

# 2. 安装依赖
echo "📦 安装 Python 依赖..."
cd "$PROJECT_DIR/src"

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "✅ 依赖安装完成"

# 3. 创建 systemd 服务文件
echo "📋 创建 systemd 服务..."
sudo tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null << EOF
[Unit]
Description=Dongshan Tide Assistant
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$PROJECT_DIR/src
Environment="PATH=$PROJECT_DIR/src/venv/bin"
ExecStart=$PROJECT_DIR/src/venv/bin/python3 $PROJECT_DIR/src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE_NAME"

echo "✅ systemd 服务已安装"

# 4. 启动服务
echo "🚀 启动服务..."
sudo systemctl restart "$SERVICE_NAME"

# 等待服务启动
sleep 2

# 5. 检查服务状态
echo ""
echo "=========================================="
echo "📊 服务状态"
echo "=========================================="
sudo systemctl status "$SERVICE_NAME" --no-pager || true

# 6. 测试健康检查
echo ""
echo "=========================================="
echo "🧪 健康检查"
echo "=========================================="
if curl -s http://localhost:8081/api/health > /dev/null; then
    echo "✅ 服务运行正常"
    curl -s http://localhost:8081/api/health | python3 -m json.tool
else
    echo "❌ 服务健康检查失败"
    echo "💡 查看日志: sudo journalctl -u $SERVICE_NAME -n 50"
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ 部署完成！"
echo "=========================================="
echo "📍 本地访问: http://localhost:8081"
echo "📖 API 文档: http://localhost:8081/docs"
echo ""
echo "💡 下一步："
echo "   1. 配置 Nginx 反向代理（可选）"
echo "   2. 查看日志: sudo journalctl -u $SERVICE_NAME -f"
echo "   3. 重启服务: sudo systemctl restart $SERVICE_NAME"
echo "   4. 停止服务: sudo systemctl stop $SERVICE_NAME"
echo ""
echo "⚠️  注意事项："
echo "   - 请确保在和风天气控制台配置了正确的 API Host"
echo "   - 免费订阅必须使用 devapi.qweather.com"
echo "   - 确认 API KEY 有海洋数据（潮汐）权限"
echo "=========================================="
