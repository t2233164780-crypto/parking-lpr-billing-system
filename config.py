# -*- coding: utf-8 -*-
"""系统配置文件：学生信息、百度AI密钥、计费规则与界面常量。"""
import os

# ---------- 学生信息（顶栏右侧与封面一致）----------
CLASS_NAME = "25级人工智能工程技术11班"
STUDENT_ID = "2530500018"
STUDENT_NAME = "张新旭"

# ---------- 百度AI 文字识别密钥 ----------
# 真实使用时把申请到的密钥填入此处（或设置同名环境变量），
# 程序即自动切换到 AipOcr.licensePlate() 真实识别；留空则运行演示模式。
APP_ID = os.environ.get("BAIDU_APP_ID", "")
API_KEY = os.environ.get("BAIDU_API_KEY", "")
SECRET_KEY = os.environ.get("BAIDU_SECRET_KEY", "")

# ---------- 计费规则 ----------
FREE_MINUTES = 15          # 15分钟内免费
PRICE_PER_HOUR = 5.0       # 超过免费时长后每小时 5 元，不足1小时按1小时计

# ---------- 停车场信息 ----------
PARKING_NAME = "兰资环智能停车场"
TOTAL_SPACES = 30          # 总车位

# ---------- 路径 ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "resources", "lanzhihuan_logo.png")
DATA_DIR = os.path.join(BASE_DIR, "data")
FIG_DIR = os.path.join(BASE_DIR, "figs")
RECORD_CSV = os.path.join(DATA_DIR, "parking_records.csv")
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
ICONS = {"car": "🚗", "in": "↘", "out": "↗"}

# ---------- 界面尺寸与配色 ----------
WIN_W, WIN_H = 1280, 800
TOPBAR_H = 76
BOTTOM_H = 190
BG_COLOR = (236, 240, 245)
TOP_COLOR = (24, 54, 93)
PANEL_COLOR = (255, 255, 255)
LINE_COLOR = (200, 210, 222)
TEXT_COLOR = (30, 42, 58)
ACCENT = (196, 42, 42)
GREEN = (32, 138, 92)
BLUE = (36, 104, 190)
