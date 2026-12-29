# -*- coding: utf-8 -*-
"""停车场车牌自动识别计费系统 —— pygame 主窗体。

布局：顶栏(校徽+班级/学号/姓名) | 左侧入口实时监控+识别结果 |
      右侧车辆进出/计费/车位信息 | 底部收入统计柱形图。
按键：空格=模拟车辆进场识别  退格=模拟车辆出场   Esc=退出。
"""
import os
import sys
import time
import threading
import pygame
import cv2
import numpy as np
import pandas as pd
import config
import data_manager as dm
import recognizer
import chart

pygame.init()
pygame.display.set_caption("停车场车牌自动识别计费系统 - " + config.STUDENT_NAME)
FONT = lambda s: pygame.font.Font(config.FONT_PATH, s)

# 自动演示模式：程序在自身主循环内保存真实渲染画面与视频帧，
# 避免外部抓屏因窗口焦点切换而抓错窗口。
AUTO = "--auto" in sys.argv
# 输出目录：默认脚本所在目录；exe 演示时可用环境变量 PARKING_OUT_DIR 指定，
# 避免 onefile/onedir 退出后临时目录被清理导致录像丢失。
ROOT = os.environ.get("PARKING_OUT_DIR") or os.path.dirname(os.path.abspath(__file__))
SHOT_DIR = os.path.join(ROOT, "shots")
os.makedirs(SHOT_DIR, exist_ok=True)


def img_surface(path, max_w, max_h):
    """等比加载图片为 pygame Surface。"""
    if not os.path.exists(path):
        return None
    img = pygame.image.load(path).convert_alpha()
    w, h = img.get_size()
    scale = min(max_w / w, max_h / h)
    return pygame.transform.smoothscale(img, (int(w * scale), int(h * scale)))


class Camera:
    """摄像头抓帧；若系统拦截摄像头则循环加载入口监控抓拍图片。"""
    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.frame = None
        self.lock = threading.Lock()
        self.alive = True
        self.use_pictures = False
        self.monitor_files = sorted([
            os.path.join(config.BASE_DIR, "resources", "monitor", f)
            for f in os.listdir(os.path.join(config.BASE_DIR, "resources", "monitor"))
            if f.endswith(".jpg")])
        self.midx = 0
        # 本机摄像头被系统隐私策略拦截，read() 返回的是"摄像头已禁用"提示帧，
        # 故强制采用工单步骤4允许的"抓拍图片循环加载"方式显示入口监控画面。
        ok, f = self.cap.read() if self.cap.isOpened() else (False, None)
        mean_brightness = float(f.mean()) if ok and f is not None else 0.0
        if ok and mean_brightness > 20 and not AUTO:  # 交互模式用实时摄像头；AUTO演示用抓拍图
            self.frame = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            threading.Thread(target=self._run, daemon=True).start()
        else:
            self.use_pictures = True
            if self.cap.isOpened():
                self.cap.release()
            threading.Thread(target=self._run_pictures, daemon=True).start()

    def _run(self):
        while self.alive:
            ok, f = self.cap.read()
            if ok:
                with self.lock:
                    self.frame = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            time.sleep(0.05)

    def _run_pictures(self):
        """循环加载监控抓拍图，模拟摄像头实时刷新（工单步骤4）。"""
        while self.alive and self.monitor_files:
            p = self.monitor_files[self.midx % len(self.monitor_files)]
            arr = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)
            if arr is not None:
                with self.lock:
                    self.frame = cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)
            self.midx += 1
            time.sleep(0.5)

    def get(self):
        with self.lock:
            return None if self.frame is None else self.frame.copy()

    def close(self):
        self.alive = False
        if self.cap.isOpened():
            self.cap.release()


def draw_text(surface, text, x, y, size, color, bold=False, anchor="tl"):
    surf = FONT(size).render(text, True, color)
    rect = surf.get_rect()
    if anchor == "tr":
        rect.topright = (x, y)
    elif anchor == "center":
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surface.blit(surf, rect)
    return surf


def rounded_panel(surface, rect, color=config.PANEL_COLOR, radius=10):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    pygame.draw.rect(surface, config.LINE_COLOR, rect, width=1, border_radius=radius)


def seed_demo_data():
    """首次运行时写入一批示例进出记录，便于展示统计与图表。"""
    if not os.path.exists(config.RECORD_CSV):
        rows = [
            ("京A·8F62L", "2026-12-18 08:12:30", "2026-12-18 10:35:12", 143, "10", "已离场"),
            ("京N·3K90P", "2026-12-18 09:05:41", "2026-12-18 09:58:20", 53, "5", "已离场"),
            ("津B·2D17Q", "2026-12-18 11:20:08", "2026-12-18 13:47:55", 168, "15", "已离场"),
            ("京P·5H38M", "2026-12-19 08:40:16", "2026-12-19 09:12:40", 32, "5", "已离场"),
            ("冀A·9W21R", "2026-12-19 10:15:33", "2026-12-19 12:50:09", 155, "15", "已离场"),
            ("京Q·7T45N", "2026-12-20 07:55:02", "2026-12-20 10:20:18", 145, "15", "已离场"),
        ]
        pd.DataFrame(rows, columns=dm.COLUMNS).to_csv(
            config.RECORD_CSV, index=False, encoding="utf-8-sig")


def main():
    os.makedirs(config.DATA_DIR, exist_ok=True)
    os.makedirs(config.FIG_DIR, exist_ok=True)
    seed_demo_data()
    screen = pygame.display.set_mode((config.WIN_W, config.WIN_H))
    clock = pygame.time.Clock()
    cam = Camera()
    logo = img_surface(config.LOGO_PATH, 330, 58)
    icon = img_surface(config.LOGO_PATH, 64, 64)
    if icon:
        pygame.display.set_icon(icon)

    # 识别结果与提示
    last_plate, last_source, last_action, last_time = "—", "—", "等待车辆进场…", ""
    chart_path = chart.draw_income_chart()
    chart_img = img_surface(chart_path, 560, 150)
    frames = {"chart_path": chart_path, "chart_mtime": os.path.getmtime(chart_path)}

    def refresh_chart():
        p = chart.draw_income_chart()
        frames["chart_path"] = p
        frames["chart_mtime"] = os.path.getmtime(p)
        return img_surface(p, 560, 150)

    def do_enter():
        nonlocal last_plate, last_source, last_action, last_time
        frame = cam.get()
        if frame is None:
            frame = np.full((480, 640, 3), 60, dtype=np.uint8)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        plate, source = recognizer.recognize(bgr)
        dm.add_entry(plate)
        last_plate, last_source = plate, source
        last_action = "车辆进场：%s 已登记" % plate
        last_time = time.strftime("%H:%M:%S")
        print("  [进场] %s 来源=%s" % (plate, source))

    def do_exit():
        nonlocal last_plate, last_action, last_time
        plate = recognizer.DEMO_PLATES[(recognizer._demo_idx - 1) % len(recognizer.DEMO_PLATES)] \
            if recognizer._demo_idx > 0 else last_plate
        if plate == "—":
            last_action = "当前无在场车辆"
            return
        res = dm.exit_parking(plate)
        if res:
            last_action = "车辆出场：%s 停车%d分钟 收费%.0f元" % (
                plate, res["停车时长_分钟"], res["停车费_元"])
            print("  [出场] %s 时长%d分钟 收费%.0f元" % (
                plate, res["停车时长_分钟"], res["停车费_元"]))
        else:
            last_action = "%s 未在场，无法出场" % plate
        last_time = time.strftime("%H:%M:%S")

    print("系统启动：百度AI模式=%s" % ("开启" if config.APP_ID else "演示模式（未配置密钥）"))
    print("监控画面：%s" % ("摄像头实时抓帧" if not cam.use_pictures else "抓拍图片循环加载"))

    # ---- 自动演示模式初始化 ----
    video_writer = None
    if AUTO:
        import imageio.v2 as imageio
        video_writer = imageio.get_writer(
            os.path.join(ROOT, "parking_system_demo.mp4"), fps=8,
            codec="libx264", quality=6)
        print("AUTO 模式：自动演示并保存界面截图与视频")

    def save_shot(name):
        pygame.image.save(screen, os.path.join(SHOT_DIR, name))
        print("  saved shot", name)

    running, frame_count = True, 0
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    do_enter()
                elif event.key == pygame.K_BACKSPACE:
                    do_exit()

        frame_count += 1
        if frame_count % 120 == 0:
            chart_img = refresh_chart()

        screen.fill(config.BG_COLOR)

        # ===== 顶栏 =====
        pygame.draw.rect(screen, config.TOP_COLOR, (0, 0, config.WIN_W, config.TOPBAR_H))
        if logo:
            screen.blit(logo, (16, 9))
        draw_text(screen, "停车场车牌自动识别计费系统", 400, 14, 24, (255, 255, 255), bold=True)
        draw_text(screen, config.PARKING_NAME, 400, 46, 14, (176, 205, 240))
        draw_text(screen, "班级：" + config.CLASS_NAME, config.WIN_W - 18, 12, 15,
                  (255, 255, 255), anchor="tr")
        draw_text(screen, "学号：" + config.STUDENT_ID, config.WIN_W - 18, 32, 15,
                  (255, 255, 255), anchor="tr")
        draw_text(screen, "姓名：" + config.STUDENT_NAME, config.WIN_W - 18, 52, 15,
                  (255, 255, 255), anchor="tr")

        # ===== 左侧：入口实时监控 =====
        LX, LY, LW, LH = 16, config.TOPBAR_H + 14, 620, 430
        rounded_panel(screen, (LX, LY, LW, LH))
        draw_text(screen, "① 停车场入口实时监控", LX + 14, LY + 10, 17, config.TEXT_COLOR, bold=True)
        cam_frame = cam.get()
        vx, vy, vw, vh = LX + 14, LY + 42, LW - 28, LH - 130
        if cam_frame is not None:
            rgb = cv2.cvtColor(cam_frame, cv2.COLOR_BGR2RGB) if cam_frame.ndim == 3 and cam_frame.shape[2] == 3 else cam_frame
            h, w = rgb.shape[:2]
            scale = min(vw / w, vh / h)
            resized = cv2.resize(rgb, (int(w * scale), int(h * scale)))
            surf = pygame.surfarray.make_surface(resized.transpose(1, 0, 2))
            screen.blit(surf, (vx + (vw - surf.get_width()) // 2, vy + (vh - surf.get_height()) // 2))
        else:
            pygame.draw.rect(screen, (45, 52, 64), (vx, vy, vw, vh), border_radius=6)
            draw_text(screen, "摄像头画面", vx + vw // 2, vy + vh // 2, 20,
                      (200, 205, 215), anchor="center")
        # 识别结果浮层
        ry = LY + LH - 82
        pygame.draw.rect(screen, (16, 32, 54), (LX + 14, ry, LW - 28, 66), border_radius=6)
        draw_text(screen, "识别车牌：" + last_plate, LX + 26, ry + 8, 19, (255, 255, 255), bold=True)
        draw_text(screen, "识别来源：" + ("百度AI" if last_source == "baidu" else
                  "演示模式" if last_source == "demo" else "—"), LX + 26, ry + 36, 14, (150, 210, 255))
        draw_text(screen, last_action, LX + LW - 26, ry + 10, 14, (255, 220, 150), anchor="tr")
        draw_text(screen, "时间 " + last_time, LX + LW - 26, ry + 36, 13,
                  (180, 190, 205), anchor="tr")

        # ===== 右侧：车辆/计费/车位 =====
        RX, RW = LX + LW + 14, config.WIN_W - (LX + LW + 14) - 16
        rounded_panel(screen, (RX, LY, RW, LH))
        draw_text(screen, "② 车辆进出与计费信息", RX + 14, LY + 10, 17, config.TEXT_COLOR, bold=True)
        df = dm.load()
        s = dm.summary(df)
        y = LY + 44
        for label, value, color in [
            ("在场车辆", "%d 辆" % s["在场车辆"], config.BLUE),
            ("空余车位", "%d / %d" % (s["空余车位"], config.TOTAL_SPACES), config.GREEN),
            ("累计收入", "%.0f 元" % s["总收入"], config.ACCENT),
            ("今日收入", "%.0f 元" % s["今日收入"], config.ACCENT),
        ]:
            draw_text(screen, label + "：", RX + 16, y, 15, config.TEXT_COLOR)
            draw_text(screen, value, RX + RW - 16, y, 15, color, bold=True, anchor="tr")
            y += 27
        pygame.draw.line(screen, config.LINE_COLOR, (RX + 14, y + 4), (RX + RW - 14, y + 4), 1)
        y += 14
        draw_text(screen, "最近进出记录", RX + 16, y, 14, (90, 100, 115))
        y += 24
        recent = df.tail(5).iloc[::-1]
        for _, r in recent.iterrows():
            plate = str(r["车牌号"])
            status = str(r["状态"])
            sc = config.GREEN if status == "已离场" else config.ACCENT
            draw_text(screen, plate, RX + 16, y, 14, config.TEXT_COLOR)
            draw_text(screen, status + "  ¥%s" % r["停车费_元"], RX + RW - 16, y, 13, sc, anchor="tr")
            y += 23

        # ===== 底部：收入统计柱形图 =====
        BY = config.TOPBAR_H + 14 + LH + 12
        BH = config.WIN_H - BY - 16
        rounded_panel(screen, (16, BY, config.WIN_W - 32, BH))
        draw_text(screen, "③ 停车场收入统计（matplotlib.pyplot.bar 自动生成）",
                  30, BY + 8, 16, config.TEXT_COLOR, bold=True)
        if chart_img:
            screen.blit(chart_img, (30, BY + 38))
        draw_text(screen, "操作提示：空格=车辆进场识别  退格=车辆出场结算  Esc=退出",
                  config.WIN_W - 30, BY + 12, 13, (90, 100, 115), anchor="tr")
        draw_text(screen, "计费规则：15分钟内免费，超出 5元/小时（不足1小时按1小时计）",
                  config.WIN_W - 30, BY + 34, 13, (90, 100, 115), anchor="tr")

        pygame.display.flip()

        # ---- 自动演示：绘制完成后按帧触发进出、保存截图与视频帧 ----
        if AUTO:
            if frame_count == 30:
                save_shot("shot1_系统主界面.png")
            elif frame_count == 75:
                do_enter()
            elif frame_count == 105:
                save_shot("shot2_车辆进场识别.png")
            elif frame_count == 160:
                do_enter()
            elif frame_count == 215:
                do_exit()
            elif frame_count == 245:
                save_shot("shot3_车辆出场计费.png")
            if frame_count % 4 == 0 and video_writer is not None:
                arr = pygame.surfarray.array3d(screen).transpose(1, 0, 2)
                video_writer.append_data(arr)
            if frame_count > 3840:      # 约 128 秒
                running = False

        clock.tick(30)

    if video_writer is not None:
        video_writer.close()
        print("视频已保存：parking_system_demo.mp4")
    cam.close()
    pygame.quit()
    print("系统已退出，数据文件：%s" % config.RECORD_CSV)


if __name__ == "__main__":
    main()
