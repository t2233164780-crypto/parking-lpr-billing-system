# -*- coding: utf-8 -*-
"""自动演示并采集系统真实界面：启动 main 主窗体，按序触发进场/出场，
定时抓取窗口截图保存；同时把抓帧序列合成为演示视频。
"""
import os
import sys
import time
import ctypes
import subprocess
import threading
from pathlib import Path

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass

import win32gui
import win32con
import win32api
from PIL import ImageGrab
import config

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "shots"
SHOTS.mkdir(exist_ok=True)
TITLE = "停车场车牌自动识别计费系统 - " + config.STUDENT_NAME


def find_window():
    found = []

    def cb(hwnd, _):
        if win32gui.IsWindowVisible(hwnd) and TITLE in win32gui.GetWindowText(hwnd):
            found.append(hwnd)
    win32gui.EnumWindows(cb, None)
    return found[0] if found else None


def bring_front(hwnd):
    user32 = ctypes.windll.user32
    fg = user32.GetForegroundWindow()
    t1 = user32.GetWindowThreadProcessId(fg, None)
    t2 = user32.GetWindowThreadProcessId(hwnd, None)
    user32.AttachThreadInput(t1, t2, True)
    user32.BringWindowToTop(hwnd)
    user32.SetForegroundWindow(hwnd)
    user32.AttachThreadInput(t1, t2, False)
    time.sleep(0.4)


def grab(hwnd, out):
    if win32gui.IsIconic(hwnd):
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    bring_front(hwnd)
    left, top, right, bottom = win32gui.GetWindowRect(hwnd)
    img = ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)
    img.save(out)
    return img


def key(vk):
    win32api.keybd_event(vk, win32api.MapVirtualKey(vk, 0), 0, 0)
    time.sleep(0.08)
    win32api.keybd_event(vk, win32api.MapVirtualKey(vk, 0), win32con.KEYEVENTF_KEYUP, 0)


def main():
    # 初始化数据文件（保留种子数据，不删除文件）
    import data_manager
    data_manager.init_file()
    proc = subprocess.Popen(
        [r"D:\python\python.exe", "-X", "utf8", "-u", "main.py"],
        cwd=str(ROOT), creationflags=subprocess.CREATE_NEW_CONSOLE)
    hwnd = None
    deadline = time.time() + 30
    while time.time() < deadline:
        hwnd = find_window()
        if hwnd:
            break
        time.sleep(0.5)
    if not hwnd:
        print("WINDOW NOT FOUND")
        proc.kill()
        return
    time.sleep(2.0)
    bring_front(hwnd)
    bring_front(hwnd)

    # 采集 1：初始界面
    grab(hwnd, str(SHOTS / "shot1_系统主界面.png"))
    print("saved shot1")

    # 触发两次进场 + 一次出场，展示识别与计费
    key(0x20)  # 空格 进场
    time.sleep(1.5)
    grab(hwnd, str(SHOTS / "shot2_车辆进场识别.png"))
    print("saved shot2")
    key(0x20)
    time.sleep(1.5)
    key(0x08)  # 退格 出场
    time.sleep(1.5)
    grab(hwnd, str(SHOTS / "shot3_车辆出场计费.png"))
    print("saved shot3")

    # 采集视频帧：约 2 分钟，8fps = 960 帧，展示实时刷新
    frames_dir = SHOTS / ("video_frames_%d" % int(time.time()))
    frames_dir.mkdir(exist_ok=True)
    fps, seconds = 8, 125
    total = fps * seconds
    print("recording %d frames ..." % total)
    for i in range(total):
        img = grab(hwnd, str(frames_dir / ("f%04d.png" % i)))
        # 每 400 帧模拟一次车辆进出，画面有变化
        if i % 400 == 0 and i > 0:
            bring_front(hwnd)
            key(0x20)
        if i % 100 == 0:
            print("  frame %d/%d" % (i, total))
    print("frames done")

    # 合成视频
    import imageio.v2 as imageio
    mp4 = ROOT / "parking_system_demo.mp4"
    writer = imageio.get_writer(str(mp4), fps=fps, codec="libx264", quality=6)
    for f in sorted(frames_dir.glob("f*.png")):
        writer.append_data(imageio.imread(str(f)))
    writer.close()
    print("saved video", mp4, "size", round(mp4.stat().st_size / 1048576, 2), "MB")

    key(0x1B)  # Esc 退出
    time.sleep(1)
    try:
        proc.wait(timeout=8)
    except subprocess.TimeoutExpired:
        proc.kill()
    print("ALL DONE")


if __name__ == "__main__":
    main()
