#!/bin/bash

echo "🚀 启动摄像头流服务器..."

# 添加 Homebrew 到 PATH
export PATH="/opt/homebrew/bin:$PATH"

# 检查依赖
echo "📋 检查依赖..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未找到"
    exit 1
fi

if ! python3 -c "import cv2" 2>/dev/null; then
    echo "❌ OpenCV 未安装"
    echo "请运行: pip3 install opencv-python"
    exit 1
fi

if ! python3 -c "import flask" 2>/dev/null; then
    echo "❌ Flask 未安装"
    echo "请运行: pip3 install flask"
    exit 1
fi

echo "✅ 所有依赖已就绪"
echo ""

# 设置 OpenCV 环境变量（macOS 权限处理）
export OPENCV_AVFOUNDATION_SKIP_AUTH=1

# 启动服务器
cd "$(dirname "$0")"
python3 camera_server.py
