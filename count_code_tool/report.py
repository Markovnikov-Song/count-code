from __future__ import annotations

import json

from .models import ScanResult


def format_report(result: ScanResult) -> str:
    lines = [
        "",
        "=" * 65,
        "  代码量分析报告",
        "=" * 65,
        f"  统计引擎: {_engine_label(result)}",
    ]

    if result.elapsed_seconds is not None:
        lines.append(f"  统计耗时: {result.elapsed_seconds:.3f} 秒")
    if result.engine == "cloc" and result.engine_metrics:
        lines.append(_format_cloc_metrics(result))
    if result.warning:
        lines.append(f"  提示: {result.warning}")

    if result.total.files == 0:
        lines.append("  未扫描到任何符合条件的代码文件")
        return "\n".join(lines)

    lines.extend(
        [
            f"\n  {'语言':<18} {'文件数':>6} {'代码行':>8} {'注释行':>8} {'空行':>8} {'总计':>8}",
            "  " + "-" * 62,
        ]
    )

    for language, stats in result.sorted_languages():
        lines.append(
            f"  {language:<18} {stats.files:>6} {stats.code:>8} "
            f"{stats.comment:>8} {stats.blank:>8} {stats.total:>8}"
        )

    lines.extend(
        [
            "  " + "=" * 62,
            f"  {'合计':<18} {result.total.files:>6} {result.total.code:>8} "
            f"{result.total.comment:>8} {result.total.blank:>8} {result.total.total:>8}",
        ]
    )

    counted = result.total.code + result.total.comment
    if counted:
        ratio = result.total.comment / counted * 100
        lines.append(f"\n  注释率: {ratio:.1f}%  ({result.total.comment}/{counted})")

    lines.append("=" * 65)
    return "\n".join(lines)


def format_json(result: ScanResult) -> str:
    return json.dumps(result.to_dict(), ensure_ascii=False, indent=2)


def _engine_label(result: ScanResult) -> str:
    if result.engine_version:
        return f"{result.engine} {result.engine_version}"
    return result.engine


def _format_cloc_metrics(result: ScanResult) -> str:
    n_lines = result.engine_metrics.get("n_lines", 0)
    files_per_second = result.engine_metrics.get("files_per_second", 0)
    lines_per_second = result.engine_metrics.get("lines_per_second", 0)
    return (
        "  cloc 指标: "
        f"扫描 {int(n_lines):,} 行，"
        f"{float(files_per_second):.1f} 文件/秒，"
        f"{float(lines_per_second):.1f} 行/秒"
    )
