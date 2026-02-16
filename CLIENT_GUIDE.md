# 📱 客户端使用指南

**服务器地址:** http://192.168.80.98:8000
**认证Token:** `rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM`

---

## 🌐 浏览器访问

### 方式1: 网页查看（最简单）
直接在浏览器打开：
```
http://192.168.80.98:8000
```
首页会显示实时视频预览和所有使用说明。

### 方式2: 直接看视频流
```
http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM
```

---

## 💻 命令行访问

### 下载截图
```bash
# 使用 curl
curl "http://192.168.80.98:8000/snapshot?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM" -o snapshot.jpg

# 使用 wget
wget "http://192.168.80.98:8000/snapshot?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM" -O snapshot.jpg
```

### 播放视频流
```bash
# 使用 ffplay（低延迟）
ffplay "http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"

# 使用 VLC
vlc "http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"

# 使用 mpv
mpv "http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"
```

### 检查服务器状态
```bash
curl "http://192.168.80.98:8000/status?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM" | python3 -m json.tool
```

### 健康检查（无需Token）
```bash
curl http://192.168.80.98:8000/health
```

---

## 📱 手机/平板访问

### iPhone/iPad
1. 连接到同一 WiFi 网络
2. 打开 **Safari** 浏览器
3. 访问：http://192.168.80.98:8000
4. 点击页面中的视频流即可观看

### Android
1. 连接到同一 WiFi 网络
2. 打开 **Chrome** 浏览器
3. 访问：http://192.168.80.98:8000
4. 点击页面中的视频流即可观看

---

## 🐍 Python 示例

### 下载截图
```python
import requests
from PIL import Image
from io import BytesIO

SERVER = "http://192.168.80.98:8000"
TOKEN = "rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"

# 获取截图
response = requests.get(f"{SERVER}/snapshot", params={"token": TOKEN})
img = Image.open(BytesIO(response.content))
img.save("downloaded_snapshot.jpg")
img.show()
```

### 检查服务器状态
```python
import requests

SERVER = "http://192.168.80.98:8000"
TOKEN = "rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"

response = requests.get(f"{SERVER}/status", params={"token": TOKEN})
status = response.json()
print(f"服务器状态: {status['status']}")
print(f"摄像头状态: {'在线' if status['camera_opened'] else '离线'}")
```

### 持续接收视频流
```python
import requests
import cv2
import numpy as np

SERVER = "http://192.168.80.98:8000"
TOKEN = "rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"

url = f"{SERVER}/stream?token={TOKEN}"
stream = requests.get(url, stream=True)

bytes_data = bytes()
for chunk in stream.iter_content(chunk_size=1024):
    bytes_data += chunk
    a = bytes_data.find(b'\xff\xd8')  # JPEG start
    b = bytes_data.find(b'\xff\xd9')  # JPEG end

    if a != -1 and b != -1:
        jpg = bytes_data[a:b+2]
        bytes_data = bytes_data[b+2:]

        # 解码并显示
        img = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
        cv2.imshow('Stream', img)

        if cv2.waitKey(1) == 27:  # ESC to quit
            break

cv2.destroyAllWindows()
```

---

## 🟢 JavaScript/Node.js 示例

### 浏览器中嵌入视频流
```html
<!DOCTYPE html>
<html>
<head>
    <title>摄像头流</title>
    <style>
        body {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background: #000;
        }
        img {
            max-width: 90%;
            max-height: 90vh;
            border: 3px solid #fff;
        }
    </style>
</head>
<body>
    <img src="http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM"
         alt="实时视频流">
</body>
</html>
```

### 使用 Fetch API 获取截图
```javascript
const SERVER = "http://192.168.80.98:8000";
const TOKEN = "rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM";

// 获取截图
fetch(`${SERVER}/snapshot?token=${TOKEN}`)
  .then(response => response.blob())
  .then(blob => {
    const url = URL.createObjectURL(blob);
    const img = document.createElement('img');
    img.src = url;
    document.body.appendChild(img);

    // 下载图片
    const a = document.createElement('a');
    a.href = url;
    a.download = 'snapshot.jpg';
    a.click();
  });

// 检查状态
fetch(`${SERVER}/status?token=${TOKEN}`)
  .then(response => response.json())
  .then(data => {
    console.log('服务器状态:', data);
  });
```

### Node.js 下载截图
```javascript
const fs = require('fs');
const https = require('http');

const SERVER = "http://192.168.80.98:8000";
const TOKEN = "rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM";

const file = fs.createWriteStream("snapshot.jpg");
const url = `${SERVER}/snapshot?token=${TOKEN}`;

https.get(url, (response) => {
  response.pipe(file);
  file.on('finish', () => {
    file.close();
    console.log('截图下载完成: snapshot.jpg');
  });
});
```

---

## 🔧 OBS Studio 集成

在 OBS 中添加摄像头流：

1. 点击 **来源** 区域的 **+** 号
2. 选择 **媒体源**
3. 取消勾选 **本地文件**
4. 在 **输入** 中填入：
   ```
   http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM
   ```
5. 点击确定

---

## 🎮 Unity/Unreal Engine 集成

可以使用 HTTP 纹理流将视频流导入到游戏引擎中。

**Unity 示例：**
```csharp
using UnityEngine;
using System.Collections;

public class CameraStream : MonoBehaviour
{
    string url = "http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM";

    void Start()
    {
        Renderer renderer = GetComponent<Renderer>();
        StartCoroutine(LoadStream());
    }

    IEnumerator LoadStream()
    {
        WWW www = new WWW(url);
        yield return www;

        Renderer renderer = GetComponent<Renderer>();
        renderer.material.mainTexture = www.texture;
    }
}
```

---

## ⚠️ 故障排查

### 无法连接到服务器
1. 检查是否在同一局域网
2. 确认服务器正在运行
3. 检查防火墙设置

### 视频流卡顿
1. 检查网络连接质量
2. 尝试降低 FPS（编辑 `camera_server.py` 中的 `FPS` 参数）
3. 尝试降低质量（编辑 `QUALITY` 参数）

### 认证失败
1. 确认 Token 拼写正确
2. Token 区分大小写
3. 确保没有多余的空格

---

## 📞 快速参考

| 功能 | 完整 URL |
|------|----------|
| 首页 | http://192.168.80.98:8000 |
| 视频流 | http://192.168.80.98:8000/stream?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM |
| 截图 | http://192.168.80.98:8000/snapshot?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM |
| 状态 | http://192.168.80.98:8000/status?token=rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM |
| 健康检查 | http://192.168.80.98:8000/health |

**Token:** `rQtmS_kCfq5m96dpYj2zbN7C9q_6JogSn4PQX7FhGsM`

---

**祝使用愉快！** 🎉
