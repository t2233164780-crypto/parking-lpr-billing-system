# -*- coding: utf-8 -*-
"""车牌识别模块：OpenCV 图像预处理 + 百度AI licensePlate 接口。

真实模式：config 中填入 APP_ID/API_KEY/SECRET_KEY 后调用百度AI车牌识别。
演示模式：无密钥时，从内置车牌库按序返回车牌，模拟识别结果，保证系统可运行。
无论哪种模式，图像都先经 OpenCV 缩放与高斯滤波预处理。
"""
import os
import cv2
import numpy as np
import config

# 内置车牌库（演示模式按序轮换，模拟入口来车）
DEMO_PLATES = [
    "京A·8F62L", "京N·3K90P", "津B·2D17Q", "京P·5H38M", "冀A·9W21R",
    "京Q·7T45N", "京Y·1C86K", "晋A·4M73D", "京G·6B29F", "鲁B·3X51S",
]
_demo_idx = 0
_client = None


def get_client():
    """惰性创建百度AI客户端；密钥齐全时返回 AipOcr 对象。"""
    global _client
    if _client is not None:
        return _client
    if config.APP_ID and config.API_KEY and config.SECRET_KEY:
        from aip import AipOcr
        _client = AipOcr(config.APP_ID, config.API_KEY, config.SECRET_KEY)
    return _client


def preprocess(img_bgr):
    """OpenCV 预处理：缩放至 640 宽 + 高斯滤波降噪。"""
    h, w = img_bgr.shape[:2]
    scale = 640.0 / w
    resized = cv2.resize(img_bgr, (640, int(h * scale)))
    blurred = cv2.GaussianBlur(resized, (3, 3), 0)
    return blurred


def recognize(img_bgr):
    """返回 (车牌号, 来源标记)。img_bgr 为 BGR 格式的摄像头帧。"""
    global _demo_idx
    processed = preprocess(img_bgr)
    ok, buf = cv2.imencode(".jpg", processed)
    if not ok:
        return "", "error"
    image_bytes = buf.tobytes()
    client = get_client()
    if client is not None:
        try:
            res = client.licensePlate(image_bytes)
            words = res.get("words_result", {})
            plate = words.get("plate_number", {}).get("words", "")
            if plate:
                return plate.replace(" ", ""), "baidu"
        except Exception as e:
            print("  [百度AI] 调用失败：%s，切换演示模式" % str(e)[:60])
    # 演示模式：按序轮换车牌
    plate = DEMO_PLATES[_demo_idx % len(DEMO_PLATES)]
    _demo_idx += 1
    return plate, "demo"
