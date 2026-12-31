#!/usr/bin/env python3
"""按需列出、下载或离线校验官方资料。仅使用标准库，不安装、不解包。"""

import argparse
import csv
import hashlib
import http.client
import re
import shutil
import sys
import tempfile
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

ROOT = Path(__file__).resolve().parent
GROUPS = {"manuals": 2, "windows": 1, "install": 2, "source": 2,
          "v5": 35, "common6": 17, "delta": 10, "case12": 1}
HOSTS = {"raw.githubusercontent.com", "github.com", "downloads.arduino.cc", "wiki.xgorobot.com"}


@dataclass(frozen=True)
class Resource:
    name: str
    size: int
    sha256: str
    url: str
    copies: int


def select(groups: list[str]) -> list[Resource]:
    wanted = set(groups)
    if "v6" in wanted:
        wanted.remove("v6")
        wanted.update(("common6", "delta"))
    counts = dict.fromkeys(GROUPS, 0)
    seen = set()
    selected = []
    with (ROOT / "resources.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            item = Resource(row["filename"], int(row["bytes"]), row["sha256"],
                            row["url"], int(row["copies"]))
            url = urllib.parse.urlsplit(item.url)
            if (not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", item.name)
                    or url.scheme != "https" or url.netloc not in HOSTS
                    or not url.path.endswith("/" + item.name)
                    or not re.fullmatch(r"[0-9a-f]{64}", item.sha256)
                    or item.size < 1 or item.copies not in (1, 2)
                    or item.name.casefold() in seen):
                raise ValueError("资源清单有误，请重新核对文件名、来源和校验值。")
            seen.add(item.name.casefold())
            counts[row["group"]] += 1
            if row["group"] in wanted:
                selected.append(item)
    if counts != GROUPS or not selected:
        raise ValueError("清单缺项或没有选中资源。")
    return selected


def verify(stream: BinaryIO, item: Resource, save: BinaryIO | None = None) -> None:
    digest = hashlib.sha256()
    size = 0
    while chunk := stream.read(1024 * 1024):
        size += len(chunk)
        if size > item.size:
            raise ValueError("文件超过预期长度")
        digest.update(chunk)
        if save is not None:
            save.write(chunk)
    if size != item.size or digest.hexdigest() != item.sha256:
        raise ValueError("大小或 SHA-256 不符，检查版本和下载完整性")


def obtain(item: Resource, folder: Path, download: bool) -> str:
    target = folder / item.name
    if target.is_symlink():
        raise ValueError("跳过符号链接")
    if target.exists() or not download:
        with target.open("rb") as stream:
            verify(stream, item)
        return "已有且一致"

    # 只有校验通过才以独占方式创建目标，避免中断下载被当成完整包。
    with tempfile.TemporaryFile(dir=folder) as temp:
        with urllib.request.urlopen(item.url, timeout=60) as response:
            if urllib.parse.urlsplit(response.url).scheme != "https":
                raise ValueError("重定向未使用 HTTPS")
            verify(response, item, temp)
        temp.seek(0)
        with target.open("xb") as result:
            shutil.copyfileobj(temp, result, 1024 * 1024)
    return "已下载并校验"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "get", "check"))
    parser.add_argument("groups", nargs="+", choices=[*GROUPS, "v6"])
    parser.add_argument("--dir", type=Path, help="仓库外的缓存目录，下载与校验时必填")
    args = parser.parse_args()
    items = select(args.groups)
    models = sum(item.copies for item in items if item.name.endswith(".stl"))
    print(f"{len(items)} 个文件，共 {sum(i.size for i in items):,} 字节，含 {models} 个结构位置。")
    if args.action == "list":
        for item in items:
            print(f"{item.copies} × {item.name}  {item.size:,} 字节")
        return 0
    if not args.dir:
        parser.error("请用 --dir 指定缓存目录。")
    folder = args.dir.resolve()
    if args.action == "get":
        if folder.is_relative_to(ROOT):
            parser.error("请把缓存放在资料目录外。")
        folder.mkdir(parents=True, exist_ok=True)
    failures = 0
    for item in items:
        print(item.name, end="  ", flush=True)
        try:
            print(obtain(item, folder, args.action == "get"))
        except FileNotFoundError:
            failures += 1
            print("缺文件或目录")
        except (OSError, ValueError, http.client.HTTPException) as exc:
            failures += 1
            print("未通过", str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
    print(f"通过 {len(items) - failures}/{len(items)}。")
    if failures:
        print("已保留原文件。缺失项可重试，同名文件不一致时请核对来源或换新目录。")
    return int(failures > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, OSError, ValueError, csv.Error) as error:
        sys.exit(f"无法读取清单或缓存（{type(error).__name__}），请检查完整资料与目录权限。")
