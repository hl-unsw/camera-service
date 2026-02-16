#!/usr/bin/env python3
"""
请求摄像头权限脚本
在主线程中运行，触发 macOS 的权限请求对话框
"""

import cv2
import sys
import time

print("=" * 60)
print("🎥 摄像头权限请求工具")
print("=" * 60)
print()
print("此脚本将尝试访问摄像头，这会触发 macOS 的权限请求对话框。")
print("如果看到权限请求弹窗，请点击「允许」。")
print()
print("正在尝试打开摄像头...")
print()

# 尝试打开摄像头
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ 无法打开摄像头")
    print()
    print("可能的原因：")
    print("1. 摄像头正被其他应用使用")
    print("2. 系统设置中未授予权限")
    print()
    print("解决方法：")
    print("1. 打开「系统设置」>「隐私与安全性」>「摄像头」")
    print("2. 确保您的终端应用已被勾选")
    print("3. 重新运行此脚本")
    print()
    sys.exit(1)

print("✅ 成功打开摄像头！")
print()

# 尝试读取一帧
ret, frame = cap.read()

if ret:
    print(f"✅ 成功读取帧：{frame.shape[1]}x{frame.shape[0]} 分辨率")
    print()
    print("权限已正确设置！现在可以启动服务器了。")
    print()
    print("运行以下命令启动服务器：")
    print("    ./start_server.sh")
else:
    print("⚠️  打开了摄像头但无法读取帧")

# 释放摄像头
cap.release()

print()
print("=" * 60)
print("完成")
print("=" * 60)
