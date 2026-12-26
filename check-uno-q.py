#!/usr/bin/env python3
"""在 UNO Q 上只读核对 AI 全量包的首装条件，不运行安装器。"""

import os
import platform
import shutil
import sys
from pathlib import Path

TARGET = Path("/var/lib/arduino-app-cli/releases/xgoduck-ai-0-3-10-unoq")
MIN_FREE = 2560 * 1024 * 1024


def main() -> int:
    if sys.platform != "linux":
        print("请在 UNO Q 上通过 SSH 运行。")
        return 1

    import pwd

    errors = []
    release = platform.freedesktop_os_release()
    if release.get("ID") != "debian" or release.get("VERSION_ID") != "13":
        errors.append("系统需要 Debian 13，请核对官方镜像来源。")
    if platform.machine() != "aarch64":
        errors.append("架构不是 aarch64，请确认 SSH 目标。")
    model = Path("/proc/device-tree/model")
    # 主线设备树将型号写成 Arduino UnoQ，部分系统显示时会分词。
    compatible = model.with_name("compatible")
    names = compatible.read_bytes().split(b"\0") if compatible.is_file() else []
    product = model.read_text().lower().rstrip("\0\n") if model.is_file() else ""
    if b"arduino,imola" not in names and product.replace(" ", "") != "arduinounoq":
        errors.append("设备树未确认 UNO Q 型号，请核对板卡。")
    print(f"系统可见内存 {os.sysconf('SC_PHYS_PAGES') * os.sysconf('SC_PAGE_SIZE') // (1024 * 1024)} MiB")
    account = pwd.getpwuid(os.getuid())
    if os.getuid() != 1000 or account.pw_name != "arduino":
        errors.append("请以 arduino 用户（UID 1000）登录，勿用 sudo 运行检查。")

    # 默认将 ZIP 和解压目录放在用户主目录下。传输后再查一次实际剩余空间。
    home = Path(account.pw_dir)
    for label, directory in (("用户主目录", home), ("应用分区", Path("/var/lib"))):
        if not directory.is_dir():
            errors.append(f"找不到{label}。")
            continue
        free = shutil.disk_usage(directory).free
        print(f"{label}可用 {free // (1024 * 1024)} MiB")
        if free < MIN_FREE:
            errors.append(f"{label}可用空间不足 2.5 GiB。")
    if not os.access(home, os.W_OK | os.X_OK):
        errors.append("当前账户无法在主目录准备安装包。")
    for tool in ("sha256sum", "bash", "sudo"):
        if not shutil.which(tool):
            errors.append(f"找不到 {tool}，须先核对系统环境。")
    # 只核对安装路径，避免误报已有应用可直接覆盖。
    try:
        TARGET.lstat()
    except FileNotFoundError:
        pass
    else:
        errors.append("目标已存在，保留原目录，按 SOFTWARE.md 检查应用、备份和安装收据。")
    if errors:
        for error in errors:
            print(f"待处理  {error}")
        return 1
    print("首装环境初筛通过。另核对官方镜像、容量、已有应用及实际解压分区。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, UnicodeError) as exc:
        print(f"无法完成只读检查（{type(exc).__name__}），请在板端核对环境。")
        sys.exit(1)
