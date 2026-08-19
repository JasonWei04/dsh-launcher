# -*- coding: utf-8 -*-
"""
DeepSeek Harness 一键启动器
============================
功能：
  1. 自动在新的 cmd 窗口中执行 `dsh web` 启动 DeepSeek Harness 服务；
  2. 等待 localhost:3080 就绪；
  3. 让用户选择浏览器（或使用系统默认），自动打开 http://localhost:3080。

用法：
  python open_dsh.py
（也可以双击运行；若已在运行 dsh web，脚本会自动跳过启动步骤，只负责打开浏览器。）
"""

import os
import sys
import time
import shutil
import subprocess
import webbrowser
from urllib.request import urlopen, Request
from urllib.error import URLError

DSH_URL = "http://localhost:3080"

# 远程访问：服务器公网 IP 作为 /api 信任主机（配合 SSH 反向隧道 0.0.0.0:31808 -> 本机 3080）。
# 通过环境变量 DSH_TRUSTED_HOSTS 配置，多个主机用逗号分隔，例如：
#   set DSH_TRUSTED_HOSTS=121.40.141.241:31808
# 不需要远程访问时保持为空。
TRUSTED_HOSTS = [h.strip() for h in os.environ.get("DSH_TRUSTED_HOSTS", "").split(",") if h.strip()]


def server_ready(url=DSH_URL, timeout=3):
    """探测服务器是否已可访问。"""
    try:
        req = Request(url, method="GET", headers={"User-Agent": "dsh-launcher"})
        with urlopen(req, timeout=timeout) as resp:
            return resp.status < 500
    except Exception:
        return False


def run_dsh_web():
    """打开一个新的 cmd 窗口，在其中执行 `dsh web` 并保持窗口（/k）。"""
    dsh = shutil.which("dsh")
    if dsh:
        cmd_args = ["dsh", "web"]
        for host in TRUSTED_HOSTS:
            cmd_args += ["--trusted-host", host]
        cmd_line = " ".join(cmd_args)
        print(f"[1/3] 在新 cmd 窗口中执行: {cmd_line}")
        # start cmd /k dsh web —— 新窗口运行 dsh web，窗口保持不关闭
        subprocess.Popen(
            ["cmd", "/c", "start", "cmd", "/k"] + cmd_args,
            shell=False,
        )
    else:
        print("[警告] 未在 PATH 中找到 dsh 命令，请先确认已安装 DeepSeek Harness。")
        print("       仍将尝试打开浏览器……")
        subprocess.Popen(["cmd", "/c", "start", "cmd", "/k"], shell=False)


def wait_for_server(url=DSH_URL, timeout=120):
    """轮询等待服务器就绪，最多等待 timeout 秒。"""
    print(f"[2/3] 正在等待服务器 {url} 就绪 ...")
    start = time.time()
    while time.time() - start < timeout:
        if server_ready(url):
            print(f"      服务器已就绪 ✓")
            return True
        time.sleep(1)
    print("[警告] 等待超时，服务器可能尚未就绪，仍将尝试打开浏览器。")
    return False


def find_browsers():
    """探测本机已安装的常见浏览器。"""
    candidates = [
        ("Microsoft Edge", [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]),
        ("Google Chrome", [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ]),
        ("Firefox", [
            r"C:\Program Files\Mozilla Firefox\firefox.exe",
            r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
        ]),
    ]
    found = []
    for name, paths in candidates:
        for p in paths:
            if os.path.isfile(p):
                found.append((name, p))
                break
    return found


def choose_browser(browsers):
    """交互式选择要使用的浏览器，返回 (名称, 路径)；系统默认返回 (None, None)。"""
    print("\n已检测到以下浏览器：")
    print("  0. 系统默认浏览器")
    for i, (name, _) in enumerate(browsers, start=1):
        print(f"  {i}. {name}")
    print(f"  {len(browsers) + 1}. 其他（手动输入浏览器路径）")
    while True:
        try:
            choice = input("请选择要打开的浏览器 [0]: ").strip()
            if choice == "":
                choice = "0"
            n = int(choice)
            if n == 0:
                return None, None
            if 1 <= n <= len(browsers):
                return browsers[n - 1]
            if n == len(browsers) + 1:
                path = input("请输入浏览器可执行文件的完整路径: ").strip().strip('"')
                if os.path.isfile(path):
                    return (os.path.basename(path), path)
                print("路径无效，请重试。")
                continue
            print("无效选项，请重新输入。")
        except ValueError:
            print("请输入数字。")


def open_browser(name, path):
    """用指定浏览器打开 DSH 页面。"""
    print(f"[3/3] 正在用 {name} 打开 {DSH_URL} ...")
    if path is None:
        webbrowser.open(DSH_URL)
    else:
        subprocess.Popen([path, DSH_URL])
    print("完成！请在浏览器中操作。")


def main():
    print("=" * 52)
    print("   DeepSeek Harness 一键启动器")
    print("=" * 52)

    # 步骤 0：若服务已在运行则跳过启动
    if server_ready():
        print("[0/3] 检测到 DeepSeek Harness 已在运行，跳过启动步骤。")
    else:
        run_dsh_web()
        wait_for_server()

    # 步骤 1：选择浏览器
    browsers = find_browsers()
    if browsers:
        name, path = choose_browser(browsers)
    else:
        print("\n未检测到常见浏览器，将使用系统默认浏览器。")
        name, path = "系统默认浏览器", None
    if name is None:
        name, path = "系统默认浏览器", None

    # 步骤 2：打开页面
    open_browser(name, path)

    print("\n提示：dsh web 服务运行在独立的 cmd 窗口中，关闭该窗口即停止服务。")
    input("\n按回车键退出 ...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n已取消。")
        sys.exit(0)
