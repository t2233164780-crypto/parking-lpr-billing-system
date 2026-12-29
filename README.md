# 停车场车牌自动识别计费系统

兰州资源环境职业技术大学《Python项目开发》综合实践项目 —— 停车场车牌自动识别计费系统源码。

## 学生信息

- 姓名：张新旭
- 学号：2530500018
- 班级：25级人工智能工程技术11班

## 功能简介

- 基于 `pygame` 的主界面：车牌录入/识别、车辆进出场登记、计费规则（15 分钟内免费，超过后每小时 5 元，不足 1 小时按 1 小时计）、车位管理与收入统计。
- 支持双模式车牌识别：配置百度 AI 密钥（`BAIDU_APP_ID` / `BAIDU_API_KEY` / `BAIDU_SECRET_KEY`）后调用 `AipOcr.licensePlate()` 真实识别；未配置时使用离线监控抓拍图循环演示模式。
- `pandas` 读写本地车辆进出数据 `data/parking_records.csv`，`matplotlib` 生成收入统计图表。
- 提供 PyInstaller 打包脚本，可生成独立 exe。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `config.py` | 学生信息、百度 AI 密钥、计费规则与界面常量 |
| `recognizer.py` | 车牌识别封装（百度 AI / 演示双模式） |
| `data_manager.py` | 车辆进出记录 CSV 读写与计费计算 |
| `chart.py` | 收入统计图表生成 |
| `capture_system.py` | 监控画面抓拍与预处理 |
| `make_monitor.py` | 生成模拟监控抓拍图 |
| `make_signature.py` | 生成手写电子签名图 |
| `main.py` | pygame 主程序入口 |
| `build_exe.py` | PyInstaller 打包脚本 |
| `fill_report.py` | 实训报告填充脚本 |
| `resources/` | 校徽、监控抓拍图与签名图资源 |

## 运行方式

```bash
pip install pygame opencv-python pandas matplotlib pillow baidu-aip
python main.py
```

如需真实车牌识别，设置环境变量 `BAIDU_APP_ID`、`BAIDU_API_KEY`、`BAIDU_SECRET_KEY`；否则默认运行演示模式。

## 打包

```bash
python build_exe.py
```
