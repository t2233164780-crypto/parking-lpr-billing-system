# -*- coding: utf-8 -*-
"""用 PyInstaller 把系统打包为单独可执行文件 exe。"""
import os
import subprocess
import sys
import config

ROOT = os.path.dirname(os.path.abspath(__file__))
import time
stamp = str(int(time.time()))
cmd = [
    sys.executable, "-m", "PyInstaller",
    "--noconfirm",
    "--workpath", os.path.join(ROOT, "build_" + stamp),
    "--distpath", os.path.join(ROOT, "dist_" + stamp),
    "--specpath", os.path.join(ROOT, "spec_" + stamp),
    "--name", "ParkingSystem",
    "--add-data", os.path.join(ROOT, "resources") + os.pathsep + "resources",
    "--hidden-import", "cv2",
    "--hidden-import", "pygame",
    "--hidden-import", "pandas",
    "--hidden-import", "matplotlib",
    "--hidden-import", "PIL",
    os.path.join(ROOT, "main.py"),
]
print("打包命令：", " ".join(cmd))
proc = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True,
                        encoding="utf-8", errors="replace")
for line in proc.stdout:
    print(line, end="")
proc.wait()
exe = os.path.join(ROOT, "dist_" + stamp, "ParkingSystem", "ParkingSystem.exe")
print("\nEXE_EXISTS", os.path.exists(exe), exe)
print("EXE_PATH", exe)
