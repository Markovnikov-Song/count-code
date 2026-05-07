from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .config import IGNORE_DIRS
from .models import LanguageStats, ScanResult


class ClocError(RuntimeError):
    """Raised when cloc cannot produce a usable JSON report."""


def parse_cloc_json(payload: str, root_dir: str | Path) -> ScanResult:
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ClocError(f"cloc 没有返回有效 JSON: {exc}") from exc

    if not isinstance(data, dict) or "SUM" not in data:
        raise ClocError("cloc JSON 缺少 SUM 汇总字段")

    header = data.get("header", {})
    result = ScanResult(
        root_dir=str(Path(root_dir).resolve()),
        engine="cloc",
        engine_version=str(header.get("cloc_version")) if header.get("cloc_version") else None,
        elapsed_seconds=_to_float(header.get("elapsed_seconds")),
        engine_metrics={
            "n_lines": _to_int(header.get("n_lines")),
            "files_per_second": _to_float(header.get("files_per_second")) or 0,
            "lines_per_second": _to_float(header.get("lines_per_second")) or 0,
        },
    )

    for language, raw_stats in data.items():
        if language in {"header", "SUM"} or not isinstance(raw_stats, dict):
            continue
        stats = _stats_from_cloc(raw_stats)
        result.languages[language] = stats

    result.total = _stats_from_cloc(data["SUM"])
    return result


def run_cloc(
    root_dir: str | Path,
    cloc_path: str = "cloc",
    ignore_dirs: set[str] | None = None,
) -> ScanResult:
    root = Path(root_dir).resolve()
    ignored = sorted(ignore_dirs if ignore_dirs is not None else IGNORE_DIRS)
    command = _build_cloc_command(cloc_path) + [
        str(root),
        "--json",
        f"--exclude-dir={','.join(ignored)}",
    ]

    try:
        completed = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as exc:
        raise ClocError(f"无法运行 cloc: {exc}") from exc

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    if completed.returncode != 0:
        detail = _clean_process_text(stderr or stdout or f"退出码 {completed.returncode}")
        raise ClocError(f"cloc 执行失败: {detail}")
    if stderr and not stdout:
        raise ClocError(f"cloc 没有产生统计结果: {_clean_process_text(stderr)}")

    return parse_cloc_json(stdout, root)


def _stats_from_cloc(raw_stats: dict[str, object]) -> LanguageStats:
    return LanguageStats(
        files=_to_int(raw_stats.get("nFiles")),
        code=_to_int(raw_stats.get("code")),
        comment=_to_int(raw_stats.get("comment")),
        blank=_to_int(raw_stats.get("blank")),
    )


def _build_cloc_command(cloc_path: str) -> list[str]:
    resolved = _resolve_command(cloc_path)
    if os.name == "nt" and resolved and resolved.lower().endswith(".ps1"):
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", resolved]
    return [resolved or cloc_path]


def _resolve_command(command: str) -> str | None:
    path = shutil.which(command)
    if path:
        return path
    if os.name != "nt" or any(sep in command for sep in ("\\", "/")):
        return None

    try:
        completed = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                f"(Get-Command {command} -ErrorAction SilentlyContinue).Source",
            ],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError:
        return None

    source = completed.stdout.strip().splitlines()
    return source[0] if completed.returncode == 0 and source else None


def _to_int(value: object) -> int:
    try:
        return int(value) if value is not None else 0
    except (TypeError, ValueError):
        return 0


def _to_float(value: object) -> float | None:
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def _clean_process_text(text: str) -> str:
    return " ".join(text.strip().split())
