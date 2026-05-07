from __future__ import annotations

import ctypes
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog


def select_target_path() -> Path:
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

    in_pycharm = "PYCHARM_HOSTED" in os.environ
    print("\n" + "=" * 45)
    if in_pycharm:
        print("  检测到 PyCharm 环境")
        print("  Tkinter 对话框可能无法正常弹出")
        print("=" * 45)
    print("\n请选择扫描路径:")
    print("  1. 使用当前路径（默认）")
    print("  2. 手动输入文件夹路径")
    print("  3. 打开文件选择对话框")
    print("=" * 45)

    choice = input("请输入选项（直接回车默认选1）: ").strip()
    target_path = Path.cwd()

    if choice == "2":
        custom = input("请输入文件夹路径: ").strip().strip('"').strip("'")
        candidate = Path(custom).expanduser()
        if custom and candidate.is_dir():
            target_path = candidate.resolve()
        else:
            print(f"  路径无效或不存在，使用当前路径: {target_path}")
    elif choice == "3":
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            selected = filedialog.askdirectory(title="选择要扫描的项目文件夹", mustexist=True)
            root.destroy()
            if selected:
                target_path = Path(selected).resolve()
            else:
                print("  未选择文件夹，使用当前路径")
        except Exception as exc:
            print(f"  Tkinter 不可用 ({exc})，使用当前路径")

    return target_path
