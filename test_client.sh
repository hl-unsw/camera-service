#!/bin/bash

# 摄像头流服务器测试客户端

if [ -z "$1" ]; then
    echo "使用方法: $0 <SERVER_IP> <TOKEN>"
    echo "示例: $0 192.168.80.98 YOUR_TOKEN_HERE"
    exit 1
fi

SERVER_IP=$1
TOKEN=$2
PORT=8000

BASE_URL="http://${SERVER_IP}:${PORT}"

echo "🧪 测试摄像头流服务器"
echo "服务器: $BASE_URL"
echo ""

# 测试健康检查（无需认证）
echo "1️⃣  测试健康检查..."
curl -s "${BASE_URL}/health" | python3 -m json.tool
echo ""

# 测试状态（需要认证）
echo "2️⃣  测试状态端点..."
curl -s "${BASE_URL}/status?token=${TOKEN}" | python3 -m json.tool
echo ""

# 获取截图
echo "3️⃣  获取截图..."
curl -s "${BASE_URL}/snapshot?token=${TOKEN}" -o test_snapshot.jpg
if [ -f test_snapshot.jpg ]; then
    SIZE=$(wc -c < test_snapshot.jpg)
    echo "✅ 截图已保存: test_snapshot.jpg (${SIZE} bytes)"
    echo "💡 使用以下命令查看: open test_snapshot.jpg"
else
    echo "❌ 截图获取失败"
fi
echo ""

# 测试未授权访问
echo "4️⃣  测试未授权访问..."
curl -s "${BASE_URL}/snapshot?token=invalid_token" | python3 -m json.tool
echo ""

echo "✅ 测试完成！"
echo ""
echo "💡 要在浏览器中查看实时视频流，访问:"
echo "   ${BASE_URL}/stream?token=${TOKEN}"
