#!/bin/bash
# 东山潮汐助手 - 启动脚本

set -e

PROJECT_DIR="/root/git/dongshanTide"
SRC_DIR="$PROJECT_DIR/src"

echo "=========================================="
echo "🌊 东山潮汐助手 - 启动脚本"
echo "=========================================="

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3"
    exit 1
fi

echo "✅ Python 版本: $(python3 --version)"

# 进入源码目录
cd "$SRC_DIR"

# 检查依赖
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

echo "📦 激活虚拟环境..."
source venv/bin/activate

echo "📦 安装/更新依赖..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "=========================================="
echo "🚀 启动服务..."
echo "=========================================="

# 启动服务
python3 main.py
