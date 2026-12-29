# -*- coding: utf-8 -*-
"""数据存取模块：pandas 创建/读写本地车辆进出数据文件。"""
import os
import pandas as pd
from datetime import datetime
import config

COLUMNS = ["车牌号", "进入时间", "离开时间", "停车时长_分钟", "停车费_元", "状态"]


def init_file():
    """首次运行创建数据文件（含表头）。"""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    if not os.path.exists(config.RECORD_CSV):
        pd.DataFrame(columns=COLUMNS).to_csv(config.RECORD_CSV, index=False, encoding="utf-8-sig")


def load():
    init_file()
    df = pd.read_csv(config.RECORD_CSV, encoding="utf-8-sig")
    for c in COLUMNS:
        if c not in df.columns:
            df[c] = ""
    return df[COLUMNS]


def calc_fee(minutes):
    """计费：免费时长内 0 元，超出按每小时 5 元、不足 1 小时按 1 小时。"""
    if minutes <= config.FREE_MINUTES:
        return 0.0
    import math
    return math.ceil((minutes - config.FREE_MINUTES) / 60.0) * config.PRICE_PER_HOUR


def add_entry(plate):
    """车辆进场：新增一条状态为“在场”的记录。"""
    df = load()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = {"车牌号": plate, "进入时间": now, "离开时间": "",
           "停车时长_分钟": 0, "停车费_元": 0, "状态": "在场"}
    df.loc[len(df)] = row
    df.to_csv(config.RECORD_CSV, index=False, encoding="utf-8-sig")
    return row


def exit_parking(plate):
    """车辆出场：找到该车最近一条“在场”记录，计算时长与费用并更新。"""
    df = load()
    mask = (df["车牌号"] == plate) & (df["状态"] == "在场")
    if not mask.any():
        return None
    idx = df[mask].index[-1]
    enter = datetime.strptime(str(df.at[idx, "进入时间"]), "%Y-%m-%d %H:%M:%S")
    now = datetime.now()
    minutes = int((now - enter).total_seconds() // 60)
    fee = calc_fee(minutes)
    df.at[idx, "离开时间"] = now.strftime("%Y-%m-%d %H:%M:%S")
    df.at[idx, "停车时长_分钟"] = minutes
    df.at[idx, "停车费_元"] = fee
    df.at[idx, "状态"] = "已离场"
    df.to_csv(config.RECORD_CSV, index=False, encoding="utf-8-sig")
    return {"车牌号": plate, "停车时长_分钟": minutes, "停车费_元": fee}


def summary(df=None):
    """统计：总收入、在场车辆、总记录、今日收入。"""
    if df is None:
        df = load()
    total_income = float(pd.to_numeric(df["停车费_元"], errors="coerce").sum())
    in_park = int((df["状态"] == "在场").sum())
    today = datetime.now().strftime("%Y-%m-%d")
    today_mask = df["进入时间"].astype(str).str.startswith(today)
    today_income = float(pd.to_numeric(df.loc[today_mask, "停车费_元"], errors="coerce").sum())
    return {"总收入": total_income, "在场车辆": in_park,
            "总记录": len(df), "今日收入": today_income,
            "空余车位": config.TOTAL_SPACES - in_park}
