from __future__ import annotations

from pathlib import Path

from .models import LanguageStats, ScanResult

_CANDIDATE_FONTS = [
    "Microsoft YaHei",
    "SimHei",
    "DengXian",
    "PingFang SC",
    "Hiragino Sans GB",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
    "SimSun",
    "FangSong",
    "STFangsong",
]


def _load_matplotlib():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.font_manager as fm
    import matplotlib.pyplot as plt

    available = {font.name for font in fm.fontManager.ttflist}
    cjk_font = next((name for name in _CANDIDATE_FONTS if name in available), None)
    plt.rcParams.update(
        {
            "font.sans-serif": [cjk_font, "DejaVu Sans"] if cjk_font else ["DejaVu Sans"],
            "axes.unicode_minus": False,
            "figure.dpi": 120,
            "savefig.dpi": 150,
            "savefig.bbox": "tight",
            "figure.facecolor": "white",
            "axes.facecolor": "#FAFAFA",
            "axes.grid": True,
            "grid.alpha": 0.3,
            "grid.linestyle": "--",
        }
    )
    return plt, fm


def _non_empty_code_items(result: ScanResult) -> list[tuple[str, LanguageStats]]:
    return [(language, stats) for language, stats in result.sorted_languages() if stats.code > 0]


def _plot_bar_chart(result: ScanResult, output_path: Path) -> None:
    plt, _ = _load_matplotlib()
    items = _non_empty_code_items(result)
    if not items:
        return

    languages = [language for language, _ in items]
    code_values = [stats.code for _, stats in items]
    comment_values = [stats.comment for _, stats in items]
    blank_values = [stats.blank for _, stats in items]

    fig, ax = plt.subplots(figsize=(max(10, len(languages) * 0.8), 7))
    x_values = range(len(languages))
    width = 0.6

    code_bars = ax.bar(x_values, code_values, width, label="Code Lines", color="#4E79A7", zorder=3)
    ax.bar(x_values, comment_values, width, bottom=code_values, label="Comment Lines", color="#F28E2B", zorder=3)
    ax.bar(
        x_values,
        blank_values,
        width,
        bottom=[code + comment for code, comment in zip(code_values, comment_values)],
        label="Blank Lines",
        color="#B0B0B0",
        zorder=3,
    )

    if len(languages) <= 20:
        for bar in code_bars:
            height = bar.get_height()
            if height > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    height / 2,
                    f"{int(height):,}",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="white",
                    fontweight="bold",
                )

    ax.set_xticks(x_values)
    ax.set_xticklabels(languages, rotation=40, ha="right", fontsize=9)
    ax.set_ylabel("Lines", fontsize=11)
    ax.set_title(
        f"Code Analysis - {result.total.files} files, {result.total.code:,} code lines",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def _plot_pie_chart(result: ScanResult, output_path: Path) -> None:
    plt, fm = _load_matplotlib()
    items = _non_empty_code_items(result)
    if not items:
        return

    if len(items) > 10:
        top = items[:9]
        others_code = sum(stats.code for _, stats in items[9:])
        if others_code > 0:
            top.append(("Others", LanguageStats(code=others_code)))
        items = top

    languages = [language for language, _ in items]
    values = [stats.code for _, stats in items]
    colors = [
        "#4E79A7",
        "#F28E2B",
        "#E15759",
        "#76B7B2",
        "#59A14F",
        "#EDC948",
        "#B07AA1",
        "#FF9DA7",
        "#9C755F",
        "#BAB0AC",
    ]

    fig, ax = plt.subplots(figsize=(9, 8))
    wedges, _, autotexts = ax.pie(
        values,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 3 else "",
        colors=colors[: len(languages)],
        startangle=140,
        pctdistance=0.75,
        wedgeprops={"edgecolor": "white", "linewidth": 1.5},
    )
    for autotext in autotexts:
        autotext.set_fontsize(8)
        autotext.set_fontweight("bold")
        autotext.set_color("white")

    legend_labels = [f"{language}  ({value:,} lines)" for language, value in zip(languages, values)]
    ax.legend(
        wedges,
        legend_labels,
        title="Languages",
        title_fontproperties=fm.FontProperties(weight="bold", size=11),
        loc="center left",
        bbox_to_anchor=(1.0, 0.5),
        fontsize=10,
        frameon=True,
        fancybox=True,
        shadow=True,
    )
    ax.set_title("Language Distribution by Code Lines", fontsize=13, fontweight="bold", pad=15)
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)


def _plot_ratio_chart(result: ScanResult, output_path: Path) -> None:
    plt, _ = _load_matplotlib()
    items = [(language, stats) for language, stats in result.sorted_languages() if stats.total > 0]
    if len(items) < 2:
        return

    languages = [language for language, _ in items]
    code_pct = []
    comment_pct = []
    blank_pct = []
    for _, stats in items:
        code_pct.append(stats.code / stats.total * 100)
        comment_pct.append(stats.comment / stats.total * 100)
        blank_pct.append(stats.blank / stats.total * 100)

    fig, ax = plt.subplots(figsize=(max(10, len(languages) * 0.8), 5))
    x_values = range(len(languages))
    width = 0.7
    ax.bar(x_values, code_pct, width, label="Code %", color="#4E79A7", zorder=3)
    ax.bar(x_values, comment_pct, width, bottom=code_pct, label="Comment %", color="#F28E2B", zorder=3)
    ax.bar(
        x_values,
        blank_pct,
        width,
        bottom=[code + comment for code, comment in zip(code_pct, comment_pct)],
        label="Blank %",
        color="#B0B0B0",
        zorder=3,
    )

    ax.set_xticks(x_values)
    ax.set_xticklabels(languages, rotation=40, ha="right", fontsize=9)
    ax.set_ylabel("Percentage (%)", fontsize=11)
    ax.set_ylim(0, 105)
    ax.set_title("Code / Comment / Blank Ratio per Language", fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="upper right", fontsize=9)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0f}%"))
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def generate_charts(result: ScanResult, output_dir: str | Path) -> list[Path]:
    if result.total.files == 0:
        return []

    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    paths = [
        target / "code_lines_bar.png",
        target / "language_pie.png",
        target / "code_ratio.png",
    ]

    _plot_bar_chart(result, paths[0])
    _plot_pie_chart(result, paths[1])
    _plot_ratio_chart(result, paths[2])
    return [path for path in paths if path.exists()]
