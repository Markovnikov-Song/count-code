from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .cloc_runner import ClocError, run_cloc
from .counter import analyze_directory
from .report import format_json, format_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="分析项目代码行、注释行和空行。")
    parser.add_argument("path", nargs="?", help="要扫描的目录，默认进入交互选择。")
    parser.add_argument("--no-charts", action="store_true", help="只输出报告，不生成图表。")
    parser.add_argument("--charts-dir", help="图表输出目录，默认是扫描目录下的 code_analysis_charts。")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出统计结果。")
    parser.add_argument("--quiet", action="store_true", help="隐藏扫描进度提示。")
    parser.add_argument("--open", action="store_true", help="生成图表后打开输出目录（Windows）。")
    parser.add_argument(
        "--engine",
        choices=("auto", "cloc", "builtin"),
        default="auto",
        help="统计引擎：auto 优先使用 cloc，失败时回退；cloc 只用 cloc；builtin 使用内置统计。",
    )
    parser.add_argument("--cloc-path", default="cloc", help="cloc 命令路径，默认使用 PATH 中的 cloc。")
    return parser


def _progress(count: int) -> None:
    print(f"  已扫描 {count} 个文件...")


def main(argv: list[str] | None = None) -> int:
    _configure_console_encoding()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.path:
        target_path = Path(args.path).expanduser().resolve()
    else:
        from .interactive import select_target_path

        target_path = select_target_path()
    if not target_path.is_dir():
        parser.error(f"路径不存在或不是有效文件夹: {target_path}")

    result = _scan(target_path, args)

    if args.json:
        print(format_json(result))
    else:
        print(format_report(result))

    if not args.no_charts:
        from .charts import generate_charts

        charts_dir = Path(args.charts_dir).expanduser().resolve() if args.charts_dir else target_path / "code_analysis_charts"
        if not args.json:
            print("\n正在生成可视化图表...")
        generated = generate_charts(result, charts_dir)
        if not args.json:
            if generated:
                print(f"\n图表保存位置: {charts_dir}")
            else:
                print("\n没有可视化数据，未生成图表。")
        if args.open and sys.platform == "win32" and charts_dir.is_dir():
            os.startfile(charts_dir)

    return 0


def _configure_console_encoding() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def _scan(target_path: Path, args: argparse.Namespace):
    if not args.quiet and not args.json:
        print(f"正在扫描目录: {target_path}")

    if args.engine in {"auto", "cloc"}:
        try:
            return run_cloc(target_path, cloc_path=args.cloc_path)
        except ClocError as exc:
            if args.engine == "cloc":
                raise SystemExit(f"cloc 不可用: {exc}") from exc
            if not args.quiet and not args.json:
                print(f"  cloc 不可用，已回退到内置统计: {exc}")
            result = analyze_directory(
                target_path,
                progress_callback=None if args.quiet or args.json else _progress,
            )
            result.warning = f"cloc 不可用，已回退到内置统计: {exc}"
            return result

    return analyze_directory(
        target_path,
        progress_callback=None if args.quiet or args.json else _progress,
    )
