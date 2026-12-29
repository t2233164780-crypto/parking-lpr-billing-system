# -*- coding: utf-8 -*-
"""生成停车场入口监控抓拍图片序列（OpenCV 绘制场景）。

工单步骤4要求：摄像头抓拍保存为图片并循环加载。本机摄像头被系统隐私策略
拦截，故用 OpenCV 合成入口监控场景图片，作为抓拍素材循环加载显示。
"""
import os
import cv2
import numpy as np
import config

OUT = os.path.join(config.BASE_DIR, "resources", "monitor")
os.makedirs(OUT, exist_ok=True)
W, H = 800, 500

# 演示车牌，与 recognizer 内置车牌库对应
CARS = [
    ("京A·8F62L", (0.30, 0.55)), ("京N·3K90P", (0.42, 0.50)),
    ("津B·2D17Q", (0.50, 0.58)), ("京P·5H38M", (0.36, 0.52)),
    ("冀A·9W21R", (0.46, 0.54)),
]
COLORS = [(60, 90, 150), (170, 70, 60), (80, 130, 90), (120, 100, 140), (70, 110, 130)]


def draw_scene(idx, plate, cx, color):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:] = (44, 48, 52)                      # 天空/远处
    cv2.rectangle(img, (0, int(H * 0.42)), (W, H), (60, 62, 64), -1)  # 地面
    # 透视车道线
    for x1, x2 in [(W * 0.20, W * 0.05), (W * 0.80, W * 0.95)]:
        cv2.line(img, (int(x1), H), (int(x2), int(H * 0.42)), (220, 220, 220), 3)
    # 道闸栏杆
    cv2.rectangle(img, (W - 90, int(H * 0.30)), (W - 78, H), (200, 200, 200), -1)
    cv2.rectangle(img, (W - 150, int(H * 0.28)), (W - 70, int(H * 0.34)), (230, 230, 230), -1)
    cv2.putText(img, "入口", (W - 140, int(H * 0.26)), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 2)
    # 车辆
    x = int(W * cx); y = int(H * 0.60)
    body_w, body_h = 260, 95
    cv2.rectangle(img, (x - body_w // 2, y - body_h // 2),
                  (x + body_w // 2, y + body_h // 2), color, -1)
    cv2.rectangle(img, (x - 90, y - body_h // 2 - 45),
                  (x + 90, y - body_h // 2 + 8), (35, 45, 55), -1)   # 车窗
    cv2.circle(img, (x - 80, y + body_h // 2), 22, (20, 20, 20), -1)
    cv2.circle(img, (x + 80, y + body_h // 2), 22, (20, 20, 20), -1)
    # 车牌（用 PIL 绘制中文，避免 OpenCV 字体不支持中文）
    from PIL import Image, ImageDraw, ImageFont
    px, py = x - 70, y + 12
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil)
    d.rectangle([px, py, px + 140, py + 38], fill=(245, 245, 245))
    d.text((px + 7, py + 6), plate, fill=(20, 20, 20),
           font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 20))
    img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # 识别框（模拟检测结果）
    cv2.rectangle(img, (px - 8, py - 8), (px + 148, py + 46), (0, 220, 120), 2)
    # 监控叠加信息
    cv2.putText(img, "CAM-01  ENTRANCE", (12, 28), cv2.FONT_HERSHEY_SIMPLEX,
                0.7, (0, 255, 180), 2)
    cv2.putText(img, "2026-12-21 14:30:%02d" % idx, (12, H - 14),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.putText(img, "REC", (W - 70, 28), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (0, 0, 255), 2)
    # 轻微噪点模拟真实监控
    noise = np.random.default_rng(idx).normal(0, 3, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    path = os.path.join(OUT, "monitor_%02d.jpg" % idx)
    ok, buf = cv2.imencode(".jpg", img)
    with open(path, "wb") as f:
        f.write(buf.tobytes())
    return path


if __name__ == "__main__":
    for i, (plate, (cx, _)) in enumerate(CARS):
        print("wrote", draw_scene(i * 7, plate, cx, COLORS[i % len(COLORS)]))
