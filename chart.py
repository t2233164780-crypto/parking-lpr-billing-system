# -*- coding: utf-8 -*-
"""收入统计模块：matplotlib.pyplot.bar() 绘制停车场收入柱形图。"""
import matplotlib
matplotlib.use("Agg")
import warnings
warnings.filterwarnings("ignore")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import pandas as pd
import config

FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
if __import__("os").path.exists(FONT_PATH):
    fm.fontManager.addfont(FONT_PATH)
    plt.rcParams["font.sans-serif"] = [fm.FontProperties(fname=FONT_PATH).get_name()]
plt.rcParams["axes.unicode_minus"] = False


def draw_income_chart(df=None, save_path=None):
    """按日期汇总停车费并画柱形图，返回图片路径。"""
    if df is None:
        import data_manager
        df = data_manager.load()
    if save_path is None:
        save_path = config.FIG_DIR + "/income_bar.png"
    d = df.copy()
    d["日期"] = d["进入时间"].astype(str).str.slice(0, 10)
    d["停车费_元"] = pd.to_numeric(d["停车费_元"], errors="coerce").fillna(0)
    income = d.groupby("日期")["停车费_元"].sum()
    if income.empty:
        income = pd.Series({pd.Timestamp.now().strftime("%Y-%m-%d"): 0.0})
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=130)
    bars = ax.bar(income.index.astype(str), income.values, color="#2563a8", width=0.5)
    for b, v in zip(bars, income.values):
        ax.text(b.get_x() + b.get_width() / 2, v + max(income.values) * 0.02 + 1,
                "%.0f" % v, ha="center", va="bottom", fontsize=9)
    ax.set_title("停车场每日收入统计", fontsize=12)
    ax.set_xlabel("日期"); ax.set_ylabel("收入 / 元")
    ax.grid(axis="y", alpha=0.3); ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(save_path, bbox_inches="tight")
    plt.close(fig)
    return save_path


if __name__ == "__main__":
    print("chart saved:", draw_income_chart())
