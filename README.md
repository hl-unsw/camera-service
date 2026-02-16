# 📹 摄像头流服务器

基于 Python + Flask + OpenCV 的实时摄像头流服务器，支持局域网访问和简单的 Token 认证。

## ✨ 特性

- 🎥 **实时视频流** - MJPEG 格式，浏览器原生支持
- 📸 **截图功能** - 获取单帧图片
- 🔐 **Token 认证** - 简单安全的访问控制
- 🌐 **局域网访问** - 支持局域网内所有设备访问
- 📱 **多设备支持** - 支持主摄像头、桌面视角等多个设备
- 🚀 **即开即用** - 无需复杂配置

## 📦 依赖

- Python 3.x
- Flask 3.x
- OpenCV 4.x
- FFmpeg 8.x（可选，用于高级功能）

## 🚀 快速开始

### 1. 启动服务器

```bash
chmod +x start_server.sh
./start_server.sh
```

服务器启动后会显示：
- 🔑 认证 Token（请妥善保管）
- 📡 本机和局域网访问地址
- 💡 API 端点 URL

### 2. 浏览器访问

打开浏览器访问首页（会自动显示使用说明）：
```
http://YOUR_IP:8000
```

查看实时视频流：
```
http://YOUR_IP:8000/stream?token=YOUR_TOKEN
```

### 3. 命令行测试

```bash
chmod +x test_client.sh
./test_client.sh YOUR_IP YOUR_TOKEN
```

## 📡 API 端点

### GET /stream
实时视频流（MJPEG 格式）

**参数：**
- `token` (required) - 认证 Token

**示例：**
```bash
# 浏览器访问
http://192.168.80.98:8000/stream?token=YOUR_TOKEN

# 使用 ffplay 播放
ffplay "http://192.168.80.98:8000/stream?token=YOUR_TOKEN"
```

### GET /snapshot
获取单帧截图（JPEG 格式）

**参数：**
- `token` (required) - 认证 Token

**示例：**
```bash
# 下载截图
curl "http://192.168.80.98:8000/snapshot?token=YOUR_TOKEN" -o snapshot.jpg

# 使用 wget
wget "http://192.168.80.98:8000/snapshot?token=YOUR_TOKEN" -O snapshot.jpg
```

### GET /status
服务器状态信息

**参数：**
- `token` (required) - 认证 Token

**示例：**
```bash
curl "http://192.168.80.98:8000/status?token=YOUR_TOKEN"
```

**响应：**
```json
{
  "status": "online",
  "camera_index": 0,
  "fps": 30,
  "quality": 85,
  "camera_opened": true,
  "endpoints": {
    "stream": "/stream?token=YOUR_TOKEN",
    "snapshot": "/snapshot?token=YOUR_TOKEN",
    "status": "/status?token=YOUR_TOKEN"
  }
}
```

### GET /health
健康检查（无需认证）

**示例：**
```bash
curl http://192.168.80.98:8000/health
```

## ⚙️ 配置

编辑 `camera_server.py` 中的配置参数：

```python
CAMERA_INDEX = 0     # 摄像头索引 (0=主摄像头, 1=桌面视角, 2/3=屏幕截图)
FPS = 30             # 帧率
QUALITY = 85         # JPEG 质量 (1-100)
```

### 可用的摄像头设备

根据探测结果，您的 MacBook Pro 有以下设备：
- `0` - MacBook Pro Camera（主摄像头）
- `1` - MacBook Pro Desk View Camera（桌面视角）
- `2` - Capture screen 0（屏幕1）
- `3` - Capture screen 1（屏幕2）

## 🔧 高级用法

### 在其他设备上观看视频流

**在 iPhone/iPad 上：**
1. 确保设备连接到同一 WiFi 网络
2. 打开 Safari 浏览器
3. 访问: `http://YOUR_MAC_IP:8000/stream?token=YOUR_TOKEN`

**在 Android 上：**
1. 确保设备连接到同一 WiFi 网络
2. 打开 Chrome 浏览器
3. 访问: `http://YOUR_MAC_IP:8000/stream?token=YOUR_TOKEN`

**在另一台电脑上：**
```bash
# 使用 ffplay 播放（低延迟）
ffplay "http://YOUR_MAC_IP:8000/stream?token=YOUR_TOKEN"

# 使用 VLC 播放
vlc "http://YOUR_MAC_IP:8000/stream?token=YOUR_TOKEN"

# 使用 curl 保存为视频文件
curl "http://YOUR_MAC_IP:8000/stream?token=YOUR_TOKEN" -o output.mjpeg
```

### Python 客户端示例

```python
import requests
from PIL import Image
from io import BytesIO

SERVER = "http://192.168.80.98:8000"
TOKEN = "YOUR_TOKEN"

# 获取截图
response = requests.get(f"{SERVER}/snapshot", params={"token": TOKEN})
img = Image.open(BytesIO(response.content))
img.show()

# 检查状态
response = requests.get(f"{SERVER}/status", params={"token": TOKEN})
print(response.json())
```

### JavaScript 客户端示例

```javascript
const SERVER = "http://192.168.80.98:8000";
const TOKEN = "YOUR_TOKEN";

// 在网页中嵌入视频流
const img = document.createElement('img');
img.src = `${SERVER}/stream?token=${TOKEN}`;
document.body.appendChild(img);

// 获取截图
fetch(`${SERVER}/snapshot?token=${TOKEN}`)
  .then(response => response.blob())
  .then(blob => {
    const url = URL.createObjectURL(blob);
    const img = document.createElement('img');
    img.src = url;
    document.body.appendChild(img);
  });
```

## 🛡️ 安全建议

1. **Token 保护**: 不要在公共代码仓库中提交 Token
2. **网络隔离**: 仅在可信的局域网中使用
3. **防火墙**: 考虑配置防火墙规则限制访问
4. **HTTPS**: 生产环境建议使用 HTTPS（需要额外配置）

## 🐛 故障排查

### 摄像头无法打开
```bash
# 检查摄像头权限
# 系统偏好设置 > 安全性与隐私 > 隐私 > 摄像头
# 确保 Terminal.app 或您的终端有摄像头权限
```

### 局域网无法访问
```bash
# 检查防火墙设置
# 系统偏好设置 > 安全性与隐私 > 防火墙
# 允许端口 8000 的入站连接
```

### 端口被占用
```bash
# 查找占用端口的进程
lsof -i :8000

# 或修改 camera_server.py 中的端口号
app.run(host='0.0.0.0', port=9000, ...)
```

## 📝 文件说明

- `camera_server.py` - 主服务器代码
- `start_server.sh` - 启动脚本
- `test_client.sh` - 测试客户端
- `probe_env.sh` - 环境探测脚本
- `README.md` - 本文档

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**享受使用！** 如有问题请查看故障排查部分或提交 Issue。
