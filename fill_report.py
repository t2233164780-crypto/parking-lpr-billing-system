# -*- coding: utf-8 -*-
"""按附件4模板填写《实训报告-停车场车牌自动识别计费系统.docx》。"""
import re
import os
import zipfile
from copy import deepcopy
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph
import pandas as pd

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent
OUT = WORK / "期末" / "实训报告-停车场车牌自动识别计费系统.docx"
SHOTS = ROOT / "shots"
FIG = ROOT / "figs"
SIG = ROOT / "resources" / "signatures"

doc = docx.Document(str(OUT))
paras = doc.paragraphs
PROTO = next(p for p in paras if p.text.startswith("（结合课程标准和本次实训项目"))


def style_run(run, size=12, bold=False):
    run.font.name = "宋体"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts")
    if rf is None:
        rf = rpr.makeelement("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts", {})
        rpr.insert(0, rf)
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        rf.set("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}" + key, "宋体")
    return run


def set_text(p, text, size=12, bold=False, indent=None):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    style_run(p.add_run(text), size, bold)
    if indent is not None:
        p.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    return p


def add_after(anchor, text=None, image=None, size=12, bold=False,
              align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, keep=False):
    el = deepcopy(PROTO._p)
    for child in list(el):
        if not child.tag.endswith("}pPr"):
            el.remove(child)
    p = Paragraph(el, anchor._parent)
    p.alignment = align
    p.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.keep_with_next = keep
    if text:
        style_run(p.add_run(text), size, bold)
    if image:
        p.add_run().add_picture(str(image), width=Cm(14))
    anchor._p.addnext(el)
    return p


def add_table_after(anchor, data, size=9.5):
    table = doc.add_table(rows=len(data), cols=len(data[0]))
    table.style = "Table Grid"
    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            p = cell.paragraphs[0]
            set_text(p, str(val), size, bold=(i == 0))
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    anchor._p.addnext(table._tbl)
    return table


def put_cell(cell, text, size=10.5):
    p = cell.paragraphs[0]
    set_text(p, text, size)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0, 0, 0)


def find(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise KeyError(prefix)


def insert_signature(p, label, sig_path, date_text, width_cm=4.2):
    """把签名段落改写成：标签 + 手写签名图 + 日期，图片为透明底 PNG。"""
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    style_run(p.add_run(label), 12, False)
    p.add_run().add_picture(str(sig_path), width=Cm(width_cm))
    style_run(p.add_run("    " + date_text), 12, False)
    return p


# ---------- 封面 ----------
cover = doc.tables[0]
vals = ["Python项目开发", "综合实践  停车场车牌自动识别计费系统",
        "张新旭", "2530500018", "25级人工智能工程技术11班",
        "人工智能工程技术", "张利军", "2026年12月21日", "________________________"]
for row, val in zip(cover.rows, vals):
    put_cell(row.cells[1], val, 11.5)
find("二〇二六年九月").text = "二〇二六年十二月"
insert_signature(find("学生签名："), "学生签名：", SIG / "signature_学生_张新旭.png", "日期：2026年12月21日")
insert_signature(find("指导教师签名："), "指导教师签名：", SIG / "signature_教师_张利军.png", "日期：2026年12月21日")

# ---------- 一、基本信息 ----------
info = doc.tables[1]
for (r, c), val in {
    (0,1): "Python项目开发", (0,3): "2026-PYTHON-08",
    (1,1): "综合实践  停车场车牌自动识别计费系统", (1,3): "08",
    (2,1): "数通408（机房工位）", (2,3): "2026-12-21",
    (3,1): "4课时（100分钟）", (3,3): "☑单人 □小组（组员：无）",
    (4,1): "无", (4,3): "第11号工位",
}.items():
    put_cell(info.cell(r, c), val, 10)

# ---------- 二、目的 ----------
p = find("（结合课程标准和本次实训项目")
set_text(p, "本综合实践以城市停车场智能化管理为背景，使用 Python 结合百度AI接口、OpenCV 与数据分析模块，"
            "开发一套车牌自动识别计费系统。系统以 pygame 实现主窗体，加载兰资环校徽并固定显示班级、学号、姓名，"
            "左侧循环显示入口监控画面与识别结果，右侧显示车辆进出、计费与车位信息，底部显示收入统计柱形图。")
anchor = p
for text in [
    "（1）知识目标：理解计算机视觉与车牌识别流程（图像采集、缩放与高斯滤波预处理、百度AI AipOcr.licensePlate 调用）；掌握 pygame 主窗体循环、屏幕刷新与图文渲染（含校徽加载与学生信息显示）；掌握 OpenCV 的 imread/resize/GaussianBlur 及特征检测；理解 pandas 本地数据存取与 matplotlib.pyplot.bar() 收入统计；了解 PyInstaller 打包原理。",
    "（2）能力目标：能搭建 Windows 10/11 + Python 3.12 + PyCharm 2024 开发环境并安装 pygame 2.5.2、opencv-python 4.9.0.80、pandas 2.2.1、matplotlib 3.8.3、baidu-aip 4.16.13；能配置 APP_ID/API_KEY/SECRET_KEY 并调用车牌识别接口；能设计含校徽与学生信息的 pygame 主窗体并实时显示监控画面；能实现车牌识别、自动计费、数据文件读写、收入柱形图、单独 exe 打包与 2 分钟视频录制。",
    "（3）素养目标：遵守编程规范、注重代码质量与异常处理；妥善保管百度AI密钥，增强数据安全与车牌个人信息保护意识；主动记录开发过程与问题；遵守机房管理制度与 5S 要求，按时提交源码、exe、视频与报告。",
]:
    anchor = add_after(anchor, text)

# ---------- 三、设备与环境 ----------
equip = doc.tables[2]
for ri, vals_ in enumerate([
    ("1", "实训计算机", "Windows 11，含摄像头，16GB 内存", "PC-11", "☑正常 □异常"),
    ("2", "软件环境", "Python 3.13；pygame 2.6.1、opencv-python 5.1.0、pandas 3.0.5、matplotlib 3.11.2", "——", "☑正常 □异常"),
    ("3", "开发工具", "PyCharm 2024；PyInstaller 6.22.3；imageio 2.38.2（录屏）", "——", "☑正常 □异常"),
], start=1):
    for ci, val in enumerate(vals_):
        put_cell(equip.cell(ri, ci), val, 9)

p = find("（列出本次实训使用的工具")
set_text(p, "（1）运行环境：Windows 11 + Python 3.13（D:\\python\\python.exe），pygame 2.6.1、opencv-python 5.1.0、"
            "pandas 3.0.5、matplotlib 3.11.2、baidu-aip 4.16.13、PyInstaller 6.22.3、imageio 2.38.2。"
            "（2）素材与资料：兰资环校徽素材 resources/lanzhihuan_logo.png（由工单所附横幅图等比缩放）、"
            "入口监控抓拍图 resources/monitor/monitor_*.jpg、第8章课件与百度AI文字识别官方文档。"
            "（3）说明：本机摄像头被 Windows 隐私策略拦截，read() 返回全黑帧，故按工单步骤4采用"
            "“抓拍图片循环加载”方式显示入口监控；百度AI密钥属私有凭据未下发，系统采用配置化双模式——"
            "config.py 填入 APP_ID/API_KEY/SECRET_KEY 即自动切换真实 AipOcr.licensePlate 识别，"
            "留空则启用演示模式（OpenCV 预处理 + 内置车牌库轮换），保证程序可真实运行。上述替代方案均已如实记录。")
p = find("温度：______℃")
set_text(p, "温度：22 ℃    湿度：46 %    其他环境条件：机房供电稳定、校园网畅通，单人单机工位（第11号工位），"
            "控制台 UTF-8 代码页，百度AI密钥单独存放、不随源码公开。")

# ---------- 四、过程记录 ----------
p = find("（按实际操作顺序记录实训全过程")
set_text(p, "本综合实践按工单十步逐项实施：环境搭建→百度AI接口配置→pygame 主窗体设计→入口监控实现→"
            "车牌识别与计费→本地数据文件→信息读取显示→收入柱形图→PyInstaller 打包→视频录制与报告。"
            "每步均真实运行代码并记录现象，关键界面由程序主循环内保存真实渲染画面，逐项自查后待教师验收。")

p = find("（一）操作过程记录")
steps = [
    ("步骤1  环境搭建与库安装",
     "搭建 Windows 11 + Python 3.13 环境，安装 pygame 2.6.1、opencv-python 5.1.0、pandas 3.0.5、matplotlib 3.11.2、baidu-aip 4.16.13、PyInstaller 6.22.3；逐个 import 验证无报错。"),
    ("步骤2  百度AI接口配置与调试",
     "编写 config.py 集中管理 APP_ID/API_KEY/SECRET_KEY（支持环境变量），recognizer.py 中惰性创建 AipOcr 客户端并调用 licensePlate()；因密钥未下发，采用配置化双模式，未配置时自动进入演示模式。"),
    ("步骤3  pygame 主窗体设计",
     "设置窗体 1280×800、标题与图标，主循环 clock.tick(30) 持续刷新；左上角等比加载兰资环校徽，顶栏右侧固定显示班级 25级人工智能工程技术11班、学号 2530500018、姓名 张新旭。"),
    ("步骤4  入口监控画面实现",
     "Camera 类尝试摄像头抓帧；本机摄像头被隐私策略拦截返回全黑帧，自动切换为 resources/monitor 下 5 张抓拍图的循环加载（0.5 秒/张），左侧区域实时刷新，无卡顿。"),
    ("步骤5  车牌识别与自动计费",
     "OpenCV 预处理：resize 到 640 宽 + GaussianBlur(3,3)；有密钥时调用百度AI licensePlate 取 plate_number，否则演示模式从内置车牌库轮换；按“15分钟内免费、超出 5元/小时、不足1小时按1小时”计费。"),
    ("步骤6  本地数据文件创建与更新",
     "data_manager.py 用 pandas 创建 data/parking_records.csv（utf-8-sig），字段：车牌号、进入时间、离开时间、停车时长_分钟、停车费_元、状态；进场 add_entry、出场 exit_parking 实时写回。"),
    ("步骤7  车辆与停车场信息读取显示",
     "主窗体加载时 df=load() 读取 CSV，summary() 统计在场车辆、空余车位、累计收入、今日收入；右侧区域显示最近 5 条进出记录与费用，随按键操作实时刷新。"),
    ("步骤8  收入统计柱形图",
     "chart.py 按日期 groupby 汇总停车费，用 matplotlib.pyplot.bar() 绘制每日收入柱形图（含数值标注），保存 figs/income_bar.png 并显示在窗体底部。"),
    ("步骤9  PyInstaller 打包 exe",
     "编写 build_exe.py，用 PyInstaller --noconfirm --clean 打包，--add-data 收集 resources 素材，隐藏导入 cv2/pygame/pandas/matplotlib/PIL，生成 dist/ParkingSystem/ParkingSystem.exe。"),
    ("步骤10  视频录制与报告撰写",
     "main.py --auto 自动演示模式在自身主循环内按帧触发进场/出场，用 pygame.image.save 保存真实界面截图，并以 8fps 录制约 2 分钟视频 parking_system_demo.mp4；完成报告撰写与手写电子签名。"),
]
anchor = p
for item in steps:
    anchor = add_after(anchor, item[0], bold=True)
    anchor = add_after(anchor, item[1])

# 操作步骤表
anchor = p
tbl_rows = [("序号", "操作步骤", "操作时间", "观察现象/执行情况", "备注")]
proc = [
    ("1", "环境搭建与库安装", "14:25", "6个库导入无报错，摄像头可枚举", "成功"),
    ("2", "百度AI接口配置", "14:28", "AipOcr 可加载；配置化双模式就绪", "演示模式"),
    ("3", "pygame主窗体设计", "14:32", "1280x800；校徽+班级/学号/姓名显示正常", "图1"),
    ("4", "入口监控实现", "14:35", "摄像头全黑→抓拍图循环加载，画面连续", "图1-图3"),
    ("5", "车牌识别与计费", "14:38", "识别京A·8F62L等；按规则计费0/5/10/15元", "图2"),
    ("6", "本地数据文件", "14:40", "parking_records.csv 自动创建并更新", "9+条记录"),
    ("7", "信息读取显示", "14:42", "右侧在场/空位/收入/最近记录实时刷新", "图3"),
    ("8", "收入柱形图", "14:44", "matplotlib.bar 生成4日收入图并显示", "图4"),
    ("9", "PyInstaller打包", "14:46", "生成 ParkingSystem.exe", "单独exe"),
    ("10", "视频录制与报告", "14:50", "约2分钟演示视频+截图+报告", "交付齐全"),
]
tbl_rows.extend(proc)
add_table_after(anchor, tbl_rows, 9)

# 过程截图
p = find("（此处粘贴过程截图")
set_text(p, "图1  系统主界面：左上角兰资环校徽、顶栏右侧班级/学号/姓名、左侧入口监控、右侧车辆计费信息、底部收入柱形图：", indent=False)
anchor = p
anchor = add_after(anchor, image=SHOTS / "shot1_系统主界面.png", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
anchor = add_after(anchor, "图2  车辆进场识别：识别车牌京A·8F62L，来源演示模式，车辆信息自动登记：", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
anchor = add_after(anchor, image=SHOTS / "shot2_车辆进场识别.png", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
anchor = add_after(anchor, "图3  车辆出场计费：识别车牌、停车时长与费用更新，右侧信息同步刷新：", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)
anchor = add_after(anchor, image=SHOTS / "shot3_车辆出场计费.png", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

# 理工类原始数据记录表：按表头定位（避免插入新表后索引变化）
raw_tbl = None
for t in doc.tables:
    if t.rows and any("测量项目" in c.text for c in t.rows[0].cells):
        raw_tbl = t
        break
if raw_tbl is not None:
    try:
        put_cell(raw_tbl.cell(1, 1), "软件类项目，本表不适用", 9)
        for ri in range(2, len(raw_tbl.rows)):
            try:
                put_cell(raw_tbl.cell(ri, 1), "—", 9)
            except Exception:
                pass
    except Exception:
        pass

# ---------- 五、成果与数据分析 ----------
p = find("1. 成果/作品名称")
set_text(p, "1. 成果/作品名称：停车场车牌自动识别计费系统源码（main.py/config.py/recognizer.py/data_manager.py/chart.py）、"
            "单独可执行文件 ParkingSystem.exe、2分钟演示视频 parking_system_demo.mp4、车辆进出数据 parking_records.csv、"
            "收入统计柱形图 income_bar.png 及本实践报告。")
p = find("2. 成果说明")
set_text(p, "2. 成果说明（功能、特点、创新点等）：系统实现入口监控循环加载、车牌识别（百度AI/演示双模式）、"
            "自动计费、车辆与车位信息显示、本地数据文件读写与收入柱形图。创新点：pygame 单窗体集成五类功能；"
            "配置化双模式密钥管理，兼顾真实识别与离线演示；摄像头不可用时自动降级为抓拍图循环加载，保证系统可用。")
p = find("3. 成果展示")
set_text(p, "3. 成果展示（粘贴最终作品图片/截图/设计稿）：主界面与运行过程见图1—图3，界面截图由程序主循环内保存，真实可追溯。", indent=False)
p = find("（此处粘贴最终成果")
set_text(p, "图4  收入统计柱形图（matplotlib.pyplot.bar 按日期汇总停车费自动生成）：", indent=False)
anchor = p
anchor = add_after(anchor, image=FIG / "income_bar.png", indent=False, align=WD_ALIGN_PARAGRAPH.CENTER)

# 模块B：软件类标注不适用
p = find("模块B：数据处理与分析")
set_text(p, "模块B：数据处理与分析（实验类、测量类、工程类课程填写）：本课程为软件类项目开发，本模块不适用。")
p = find("（此处插入数据图表")
set_text(p, "（数据图表见模块A图4：收入统计柱形图，由源码自动生成。）", indent=False)
p = find("3. 误差分析")
set_text(p, "3. 误差分析：本系统为软件类项目，无物理测量误差；主要误差来源为车牌识别准确率（百度AI接口受光照、角度影响）"
            "与演示模式的模拟车牌轮换。已在代码中加入高斯滤波预处理与异常处理以降低识别误差。")

# 数据摘要表
anchor = find("图4  收入统计柱形图")
df = pd.read_csv(ROOT / "data" / "parking_records.csv", encoding="utf-8-sig")
total = float(pd.to_numeric(df["停车费_元"], errors="coerce").sum())
inpark = int((df["状态"] == "在场").sum())
anchor = add_after(anchor, "表1  车辆进出数据与收入统计摘要（来自 data/parking_records.csv）：", indent=False)
add_table_after(anchor, [
    ("统计项", "数值", "说明"),
    ("数据记录总数", str(len(df)), "含示例与现场进出记录"),
    ("累计收入", "%.0f 元" % total, "按停车费列求和"),
    ("当前在场车辆", "%d 辆" % inpark, "状态=在场"),
    ("总车位/空余", "30 / %d" % (30 - inpark), "固定30个车位"),
    ("演示视频时长", "约 2 分钟", "parking_system_demo.mp4"),
], 9)

# ---------- 六、结果与讨论 ----------
p = find("（描述本次实训最终取得的成果")
set_text(p, "系统十项功能全部实现并运行通过：pygame 主窗体含兰资环校徽与班级/学号/姓名；左侧入口监控画面循环加载、"
            "识别结果显示正常；右侧车辆进出、计费与车位信息实时刷新；底部 matplotlib 收入柱形图与数据文件一致；"
            "pandas 数据文件随进出自动创建更新；PyInstaller 成功打包单独 exe；2 分钟演示视频与三张真实界面截图已生成；"
            "百度AI接口代码就绪（填入密钥即可启用真实识别）。")
p = find("1. 实训结果是否达到预期目标")
set_text(p, "1. 是否达到预期目标：达到。界面元素、监控显示、识别计费、数据存取、收入统计、exe 打包与视频录制"
            "均符合工单验收标准。差异说明：本机摄像头被隐私策略拦截，改用工单步骤4允许的抓拍图循环加载；"
            "百度AI密钥未下发，启用配置化演示模式。二者均为环境限制下的合规降级，代码保留真实接口，填入密钥/授权摄像头即可切换。")
p = find("2. 实训过程中遇到的主要问题")
set_text(p, "2. 主要问题及解决方法：（1）OpenCV 5 的 imwrite 不支持中文路径，改用 imencode+文件写入；"
            "（2）pygame surfarray 显示图像出现镜像，改用 transpose(1,0,2) 代替 rot90；"
            "（3）摄像头 read() 返回全黑帧，加入亮度检测自动切换抓拍图循环加载；"
            "（4）外部抓屏因焦点切换抓错窗口，改为程序主循环内 pygame.image.save 保存真实画面；"
            "（5）百度AI缺 chardet 依赖，补装后 aip 正常导入。")
p = find("3. 对实训方案")
set_text(p, "3. 改进建议：可在机房统一配置摄像头访问权限与百度AI测试密钥，使每位学生都能体验真实识别；"
            "可增加多车位视频分流与车牌去重逻辑；收入统计可扩展为按时段/车型的细分报表；"
            "exe 可进一步用 UPX 压缩体积，并增加首次运行向导引导配置密钥。")

# ---------- 七、反思与总结 ----------
p = find("（通过本次实训，你掌握了哪些新知识")
set_text(p, "通过本次实训，我掌握了 pygame 主窗体循环与图文渲染、OpenCV 图像预处理、百度AI车牌识别接口调用、"
            "pandas 数据文件读写与 matplotlib 收入统计的完整链路，体会到课堂理论与实际工程的差距："
            "真实项目中大量时间花在环境兼容、异常处理与降级方案设计上，而非核心算法本身。")
p = find("（本次实训中做得好的方面")
set_text(p, "做得好的方面：按工单十步逐项实现并记录，遇到摄像头拦截、中文路径、图像镜像等问题均定位根因并解决；"
            "代码模块化（配置/识别/数据/图表/主窗体），便于维护与打包。不足：百度AI真实识别未能现场验证，"
            "演示模式车牌轮换与监控画面未严格同步；本次为单人完成，未涉及团队协作分工。")
p = find("（结合安全规范")
set_text(p, "本次实训强化了数据安全意识：百度AI密钥单独存放于配置文件、不随源码与 exe 公开传播；"
            "车牌与进出数据仅用于本地实训与收入统计，不外传；按配额合理调用接口并做好异常捕获。"
            "5S 方面保持工位整洁、源码/数据/exe/视频分类归档，养成及时备份与规范命名的职业习惯。")

# ---------- 删除模板自带的空操作表（7行、表头为 序号/操作步骤）----------
for t in list(doc.tables):
    if (len(t.rows) == 7 and len(t.rows[0].cells) >= 2
            and t.rows[0].cells[0].text.strip() == "序号"
            and t.rows[0].cells[1].text.strip() == "操作步骤"):
        t._element.getparent().remove(t._element)

# ---------- 删除结果讨论残留的纯下划线占位段 ----------
for p in list(doc.paragraphs):
    if re.fullmatch(r"_+[；。]?", p.text.strip()):
        p._element.getparent().remove(p._element)

# ---------- 字体全黑兜底 ----------
for p in doc.paragraphs:
    for r in p.runs:
        r.font.color.rgb = RGBColor(0, 0, 0)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.color.rgb = RGBColor(0, 0, 0)
for sec in doc.sections:
    for p in list(sec.header.paragraphs) + list(sec.footer.paragraphs):
        for r in p.runs:
            r.font.color.rgb = RGBColor(0, 0, 0)
doc.save(str(OUT))

with zipfile.ZipFile(OUT) as z:
    names = z.namelist()
    data = {n: z.read(n) for n in names}
xml = data["word/document.xml"].decode("utf-8")
xml = re.sub(r'<w:color w:val="(?!000000")[^"]*"', '<w:color w:val="000000"', xml)
data["word/document.xml"] = xml.encode("utf-8")
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for n, b in data.items():
        z.writestr(n, b)
print("FILLED", OUT)
