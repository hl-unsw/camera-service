#!/usr/bin/env python3
"""
摄像头流服务器
提供实时视频流和截图功能，支持简单的 Token 认证
"""

import cv2
import time
import secrets
from flask import Flask, Response, request, jsonify, send_file
from functools import wraps
import io
import logging
import threading
import atexit

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Flask 应用
app = Flask(__name__)

# 配置
AUTH_TOKEN = secrets.token_urlsafe(32)  # 自动生成随机 token
CAMERA_INDEX = 0  # 默认使用主摄像头
FPS = 30  # 帧率
QUALITY = 85  # JPEG 质量 (1-100)

# 全局摄像头对象和线程锁
camera = None
camera_lock = threading.Lock()
frame_lock = threading.Lock()
latest_frame = None

def get_camera():
    """获取摄像头对象（单例模式，线程安全）"""
    global camera
    with camera_lock:
        if camera is None or not camera.isOpened():
            logger.info(f"正在打开摄像头 {CAMERA_INDEX}...")
            camera = cv2.VideoCapture(CAMERA_INDEX)
            if not camera.isOpened():
                logger.error("无法打开摄像头")
                return None
            # 设置摄像头参数
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            camera.set(cv2.CAP_PROP_FPS, FPS)
            logger.info("摄像头打开成功")
        return camera

def capture_frames():
    """后台线程：持续捕获帧"""
    global latest_frame, camera
    logger.info("帧捕获线程启动")

    fail_count = 0
    max_fails = 10

    while True:
        # 获取摄像头引用
        with camera_lock:
            cam = camera
            if cam is None or not cam.isOpened():
                logger.warning("摄像头未打开，等待重新初始化...")
                time.sleep(1)
                continue

        # 读取帧（不持有锁，避免阻塞）
        try:
            success, frame = cam.read()
        except Exception as e:
            logger.error(f"读取帧异常: {e}")
            fail_count += 1
            time.sleep(0.1)
            continue

        if success and frame is not None:
            fail_count = 0
            with frame_lock:
                latest_frame = frame.copy()
        else:
            fail_count += 1
            logger.warning(f"读取帧失败 ({fail_count}/{max_fails})")

            if fail_count >= max_fails:
                logger.error("连续读取失败次数过多，尝试重新打开摄像头")
                with camera_lock:
                    if camera is not None:
                        camera.release()
                        camera = None
                fail_count = 0
                time.sleep(1)
                continue

            time.sleep(0.5)
            continue

        time.sleep(1.0 / FPS)

    logger.info("帧捕获线程结束")

def get_latest_frame():
    """获取最新的帧（线程安全）"""
    with frame_lock:
        if latest_frame is not None:
            return latest_frame.copy()
    return None

def require_auth(f):
    """认证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.args.get('token') or request.headers.get('Authorization')
        if token != AUTH_TOKEN:
            return jsonify({"error": "未授权访问", "message": "请提供有效的 token"}), 401
        return f(*args, **kwargs)
    return decorated_function

def generate_frames():
    """生成视频帧（MJPEG 流）- 从缓存读取"""
    logger.info("开始视频流传输")
    frame_count = 0

    while True:
        frame = get_latest_frame()
        if frame is None:
            logger.warning("没有可用的帧")
            time.sleep(0.1)
            continue

        # 编码为 JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, QUALITY])
        if not ret:
            continue

        frame_bytes = buffer.tobytes()
        frame_count += 1

        # 返回 MJPEG 格式
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

        # 控制帧率
        time.sleep(1.0 / FPS)

    logger.info(f"视频流结束，共传输 {frame_count} 帧")

@app.route('/')
@require_auth
def index():
    """首页 - 显示使用说明（需要认证）"""
    local_ip = request.host.split(':')[0]
    port = request.host.split(':')[1] if ':' in request.host else '8000'

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>摄像头流服务器</title>
        <meta charset="utf-8">
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }}
            h1 {{ color: #333; }}
            .info {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 10px 0; }}
            code {{ background: #e0e0e0; padding: 2px 5px; border-radius: 3px; }}
            .token {{ color: #d9534f; font-weight: bold; }}
            img {{ max-width: 100%; border: 2px solid #ddd; border-radius: 5px; }}
        </style>
    </head>
    <body>
        <h1>📹 摄像头流服务器</h1>

        <div class="info">
            <h3>🔑 认证 Token:</h3>
            <p class="token">{AUTH_TOKEN}</p>
            <p><small>请妥善保管此 Token，用于所有 API 请求</small></p>
        </div>

        <div class="info">
            <h3>📡 API 端点:</h3>
            <ul>
                <li><strong>实时视频流:</strong> <code>GET /stream?token=YOUR_TOKEN</code></li>
                <li><strong>截图:</strong> <code>GET /snapshot?token=YOUR_TOKEN</code></li>
                <li><strong>状态:</strong> <code>GET /status?token=YOUR_TOKEN</code></li>
            </ul>
        </div>

        <div class="info">
            <h3>💡 使用示例:</h3>
            <p><strong>浏览器访问视频流:</strong></p>
            <code>http://{local_ip}:{port}/stream?token={AUTH_TOKEN}</code>

            <p><strong>命令行获取截图:</strong></p>
            <code>curl "http://{local_ip}:{port}/snapshot?token={AUTH_TOKEN}" -o snapshot.jpg</code>
        </div>

        <div class="info">
            <h3>🎥 实时预览:</h3>
            <img src="/stream?token={AUTH_TOKEN}" alt="实时视频流">
        </div>
    </body>
    </html>
    """
    return html

@app.route('/stream')
@require_auth
def stream():
    """实时视频流端点"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/snapshot')
@require_auth
def snapshot():
    """截图端点"""
    frame = get_latest_frame()
    if frame is None:
        return jsonify({"error": "无法获取帧"}), 500

    # 编码为 JPEG
    ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, QUALITY])
    if not ret:
        return jsonify({"error": "图像编码失败"}), 500

    # 返回图片
    img_io = io.BytesIO(buffer.tobytes())
    img_io.seek(0)

    return send_file(img_io, mimetype='image/jpeg', as_attachment=False,
                     download_name=f'snapshot_{int(time.time())}.jpg')

@app.route('/status')
@require_auth
def status():
    """状态检查端点"""
    cam = get_camera()
    is_opened = cam is not None and cam.isOpened()

    return jsonify({
        "status": "online" if is_opened else "offline",
        "camera_index": CAMERA_INDEX,
        "fps": FPS,
        "quality": QUALITY,
        "camera_opened": is_opened,
        "endpoints": {
            "stream": "/stream?token=YOUR_TOKEN",
            "snapshot": "/snapshot?token=YOUR_TOKEN",
            "status": "/status?token=YOUR_TOKEN"
        }
    })

@app.route('/health')
def health():
    """健康检查（无需认证）"""
    return jsonify({"status": "healthy"}), 200

def cleanup():
    """清理资源（仅在程序退出时调用）"""
    global camera
    logger.info("正在清理摄像头资源...")
    with camera_lock:
        if camera is not None:
            camera.release()
            camera = None
    logger.info("摄像头资源已释放")

if __name__ == '__main__':
    import socket

    # 注册清理函数
    atexit.register(cleanup)

    # 获取本机 IP
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)

    print("=" * 60)
    print("🚀 摄像头流服务器启动中...")
    print("=" * 60)
    print(f"\n🔑 认证 Token: {AUTH_TOKEN}")
    print(f"\n📡 服务器地址:")
    print(f"   - 本机访问: http://127.0.0.1:8000")
    print(f"   - 局域网访问: http://{local_ip}:8000")
    print(f"\n💡 API 端点:")
    print(f"   - 视频流: http://{local_ip}:8000/stream?token={AUTH_TOKEN}")
    print(f"   - 截图: http://{local_ip}:8000/snapshot?token={AUTH_TOKEN}")
    print(f"   - 状态: http://{local_ip}:8000/status?token={AUTH_TOKEN}")
    print(f"\n⚠️  请妥善保管 Token，用于所有 API 请求")
    print("=" * 60)
    print("\n按 Ctrl+C 停止服务器\n")

    # 先初始化摄像头
    logger.info("初始化摄像头...")
    cam = get_camera()
    if cam is None:
        logger.error("无法打开摄像头，服务器将无法提供视频流")
    else:
        logger.info("摄像头初始化成功")

    # 启动后台帧捕获线程
    capture_thread = threading.Thread(target=capture_frames, daemon=True)
    capture_thread.start()
    logger.info("后台帧捕获线程已启动")

    # 等待第一帧
    time.sleep(2)

    # 启动服务器（监听所有网络接口，允许局域网访问）
    app.run(host='0.0.0.0', port=8000, debug=False, threaded=True)
