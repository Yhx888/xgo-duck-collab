#!/usr/bin/env python3
"""检查指定版本官方源码包内的运动 ONNX；不运行机器人主程序。"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort

EXPECTED_MODELS = {
    "xgoduck_walk.onnx",
    "xgoduck_roller.onnx",
    "xgoduck_getup.onnx",
    "xgoduck_pick.onnx",
    "xgoduck_roulade.onnx",
    "xgoduck_sitstand.onnx",
    "xgoduck_ballkick_right.onnx",
    "xgoduck_ballkick_left.onnx",
}
WARMUP_RUNS = 10
MEASURED_RUNS = 100
SEED = 0


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, int((len(ordered) - 1) * fraction))
    return ordered[index]


def latency_stats(samples: list[float]) -> dict[str, float]:
    return {
        "median_ms": statistics.median(samples),
        "p95_ms": percentile(samples, 0.95),
        "max_ms": max(samples),
    }


def dtype_from_onnx(type_name: str) -> np.dtype:
    mapping = {
        "tensor(float)": np.dtype("float32"),
        "tensor(double)": np.dtype("float64"),
        "tensor(float16)": np.dtype("float16"),
        "tensor(int64)": np.dtype("int64"),
        "tensor(int32)": np.dtype("int32"),
        "tensor(bool)": np.dtype("bool"),
    }
    if type_name not in mapping:
        raise ValueError(f"不支持的输入 dtype：{type_name}")
    return mapping[type_name]


def discover_models(archive: zipfile.ZipFile) -> tuple[list[str], dict[str, Any]]:
    controller = archive.read("python/controller.py").decode("utf-8")
    policy = archive.read("python/policy.py").decode("utf-8")
    loaded = set(re.findall(r"\.load\(['\"](xgoduck_[^'\"]+\.onnx)['\"]", controller))
    walk = re.search(r"p\s*=\s*PYTHON_DIR\s*/\s*['\"](xgoduck_[^'\"]+\.onnx)['\"]", policy)
    if walk:
        loaded.add(walk.group(1))
    models = sorted(loaded)
    evidence = {
        "source": ["python/controller.py", "python/policy.py"],
        "explicit_load_names": sorted(
            set(re.findall(r"\.load\(['\"](xgoduck_[^'\"]+\.onnx)['\"]", controller))
        ),
        "default_model_name": walk.group(1) if walk else None,
        "selected_models": models,
    }
    if loaded != EXPECTED_MODELS:
        raise ValueError(
            f"运行时加载清单与本脚本固定基线不同：实际 {sorted(loaded)}，预期 {sorted(EXPECTED_MODELS)}"
        )
    return models, evidence


def make_input(node: Any, rng: np.random.Generator, random_input: bool) -> np.ndarray:
    shape = tuple(dim if isinstance(dim, int) and dim > 0 else 1 for dim in node.shape)
    dtype = dtype_from_onnx(node.type)
    if np.issubdtype(dtype, np.floating):
        values = rng.standard_normal(shape).astype(dtype) if random_input else np.zeros(shape, dtype=dtype)
    elif np.issubdtype(dtype, np.integer):
        values = rng.integers(-2, 3, size=shape, dtype=dtype) if random_input else np.zeros(shape, dtype=dtype)
    else:
        values = np.zeros(shape, dtype=dtype)
    return values


def check_model(archive: zipfile.ZipFile, member: str, work_dir: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"member": member, "status": "failed"}
    started = time.perf_counter()
    try:
        info = archive.getinfo(member)
        if info.file_size > 100 * 1024 * 1024:
            raise ValueError(f"模型超过 100 MiB 限制：{info.file_size}")
        model_path = work_dir / Path(member).name
        digest = hashlib.sha256()
        with archive.open(info) as source, model_path.open("wb") as target:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
                target.write(chunk)
        result["sha256"] = digest.hexdigest()
        result["size_bytes"] = info.file_size

        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        session = ort.InferenceSession(
            str(model_path), sess_options=options, providers=["CPUExecutionProvider"]
        )
        result["providers"] = session.get_providers()
        result["inputs"] = [
            {"name": node.name, "shape": node.shape, "dtype": node.type}
            for node in session.get_inputs()
        ]
        result["outputs"] = [
            {"name": node.name, "shape": node.shape, "dtype": node.type}
            for node in session.get_outputs()
        ]
        if len(session.get_inputs()) != 1 or len(session.get_outputs()) != 1:
            raise ValueError("本检查约定每个运动模型恰好一个输入和一个输出")

        node = session.get_inputs()[0]
        output_names = [session.get_outputs()[0].name]
        rng = np.random.default_rng(SEED)
        zero_input = make_input(node, rng, random_input=False)
        random_values = make_input(node, rng, random_input=True)
        feeds_zero = {node.name: zero_input}
        feeds_random = {node.name: random_values}
        for _ in range(WARMUP_RUNS):
            session.run(output_names, feeds_random)

        smoke: dict[str, Any] = {}
        for name, feed in (("zeros", feeds_zero), ("random", feeds_random)):
            output = session.run(output_names, feed)[0]
            finite = bool(np.isfinite(output).all())
            smoke[name] = {
                "output_shape": list(output.shape),
                "all_finite": finite,
                "min": float(np.min(output)),
                "max": float(np.max(output)),
            }
            if not finite:
                raise ValueError(f"{name} 输入输出包含 NaN 或 Inf")

        samples: list[float] = []
        for _ in range(MEASURED_RUNS):
            start = time.perf_counter()
            output = session.run(output_names, feeds_random)[0]
            samples.append((time.perf_counter() - start) * 1000.0)
            if not np.isfinite(output).all():
                raise ValueError("计时推理输出包含 NaN 或 Inf")
        result["smoke"] = smoke
        result["timing"] = {
            "measured_input": "random",
            "seed": SEED,
            "warmup_runs": WARMUP_RUNS,
            "measured_runs": MEASURED_RUNS,
            **latency_stats(samples),
        }
        result["status"] = "passed"
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        result["elapsed_seconds"] = time.perf_counter() - started
    return result


def run_check(archive_path: Path, expected_version: str) -> dict[str, Any]:
    expected_hash = {
        "0.3.9": "aa4bd6ff701a4d49b7973bb69af715ff50042b1db9ad8d5f5ade6ac58cfec090",
        "0.3.10": "fb45bf75b57cbc952378625a47a990d1073356f40c4858364abbb75b42fc7c1c",
    }[expected_version]
    report: dict[str, Any] = {
        "schema_version": 1,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "archive": {
            "size_bytes": archive_path.stat().st_size,
            "sha256": sha256_file(archive_path),
        },
        "environment": {
            "python": sys.version.split()[0],
            "onnxruntime": ort.__version__,
            "numpy": np.__version__,
            "providers": ort.get_available_providers(),
        },
        "models": [],
        "status": "failed",
        "limitations": [
            "零向量和固定种子正态输入仅供数值检查，不能代表物理观测。",
            "电脑 CPU 单线程时延不代表 UNO Q 板端时延，也不证明真机运动安全。",
        ],
    }
    if report["archive"]["sha256"] != expected_hash:
        raise ValueError("与选定版本的官方源码包 SHA-256 不符，已停止加载。")
    if not zipfile.is_zipfile(archive_path):
        raise ValueError("请输入官方源码 ZIP")
    with zipfile.ZipFile(archive_path) as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise ValueError(f"ZIP CRC 校验失败：{bad_member}")
        version = archive.read("version.txt").decode("utf-8").strip()
        report["version_txt"] = version
        if version != expected_version:
            raise ValueError(f"version.txt 预期 {expected_version}，实际 {version!r}")
        models, evidence = discover_models(archive)
        report["model_selection"] = evidence
        with tempfile.TemporaryDirectory(prefix="xgo-onnx-check-") as temp_dir:
            for member in models:
                archive_member = f"python/{member}"
                if archive_member not in archive.namelist():
                    report["models"].append(
                        {"member": archive_member, "status": "failed", "error": "缺少模型"}
                    )
                else:
                    report["models"].append(
                        check_model(archive, archive_member, Path(temp_dir))
                    )
    report["summary"] = {
        "expected": len(models),
        "passed": sum(item["status"] == "passed" for item in report["models"]),
        "failed": sum(item["status"] != "passed" for item in report["models"]),
    }
    report["status"] = "passed" if report["summary"]["failed"] == 0 else "failed"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="官方 AI 源码 ZIP")
    parser.add_argument(
        "--version", choices=("0.3.9", "0.3.10"), default="0.3.10",
        help="必须与包内 version.txt 一致，默认 0.3.10",
    )
    parser.add_argument("--output", type=Path, required=True, help="逐模型 JSON 结果路径")
    args = parser.parse_args()
    if (args.output.suffix.lower() != ".json" or args.output.exists()
            or args.output.resolve().is_relative_to(Path(__file__).resolve().parent)):
        parser.error("请指定资料目录外尚不存在的 JSON 文件。")
    try:
        report = run_check(args.archive, args.version)
    except Exception as exc:
        report = {
            "schema_version": 1,
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "status": "failed",
            "models": [],
            "error": f"{type(exc).__name__}: {exc}",
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
