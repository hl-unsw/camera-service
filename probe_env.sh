#!/bin/bash

echo "==================================="
echo "系统环境探测"
echo "==================================="

echo -e "\n--- 系统信息 ---"
sw_vers
uname -m

echo -e "\n--- Python 环境 ---"
which python3
python3 --version 2>/dev/null || echo "Python3 未安装"
pip3 --version 2>/dev/null || echo "pip3 未安装"

echo -e "\n--- Node.js 环境 ---"
which node
node --version 2>/dev/null || echo "Node.js 未安装"
npm --version 2>/dev/null || echo "npm 未安装"

echo -e "\n--- FFmpeg ---"
which ffmpeg
ffmpeg -version 2>/dev/null | head -3 || echo "FFmpeg 未安装"

echo -e "\n--- 摄像头设备检测 ---"
system_profiler SPCameraDataType 2>/dev/null || echo "无法获取摄像头信息"

echo -e "\n--- 可用的视频设备 (AVFoundation) ---"
if command -v ffmpeg &> /dev/null; then
    ffmpeg -f avfoundation -list_devices true -i "" 2>&1 | grep -A 20 "AVFoundation"
else
    echo "FFmpeg 未安装，无法列出 AVFoundation 设备"
fi

echo -e "\n--- 网络信息 ---"
echo "本机 IP 地址:"
ifconfig | grep "inet " | grep -v 127.0.0.1

echo -e "\n--- 端口占用检查 (8000-8010) ---"
for port in {8000..8010}; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "端口 $port: 已占用"
    else
        echo "端口 $port: 可用"
    fi
done

echo -e "\n--- 已安装的相关 Python 包 ---"
pip3 list 2>/dev/null | grep -E "(flask|fastapi|opencv|cv2|stream)" || echo "无相关包或pip3未安装"

echo -e "\n--- 已安装的相关 Node 包 (全局) ---"
npm list -g --depth=0 2>/dev/null | grep -E "(express|node-media-server)" || echo "无相关全局包或npm未安装"

echo -e "\n==================================="
echo "探测完成"
echo "==================================="
