# count-code

中文友好的 cloc 可视化代码量报告工具。

count-code 默认优先调用 `cloc --json` 获取成熟可靠的统计结果，然后生成中文控制台报告和图表。如果本机没有可用的 cloc，它会自动回退到内置统计器。

## 功能

- 统计文件数、代码行、注释行、空行。
- 默认优先使用 cloc，支持 `auto`、`cloc`、`builtin` 三种统计引擎。
- 输出中文表格报告，也支持 JSON 输出。
- 生成柱状图、语言占比饼图、代码/注释/空行比例图。
- 自动忽略 `.git`、`node_modules`、`venv`、`dist`、缓存目录等常见非源码目录。
- 兼容 Windows / macOS / Linux 的命令行使用。

## 安装

从源码安装：

```powershell
git clone https://github.com/Markovnikov-Song/count-code.git
cd count-code
python -m pip install -e .
```

可选安装 cloc。装好后，count-code 会默认优先使用 cloc：

```powershell
winget install AlDanial.Cloc
```

macOS:

```bash
brew install cloc
```

Ubuntu / Debian:

```bash
sudo apt install cloc
```

如果使用 `npm install -g cloc`，部分 Windows 环境还需要额外安装 Perl；否则 cloc 命令可能存在，但运行时会提示找不到 `perl`。

## 使用

扫描当前目录：

```powershell
count-code .
```

扫描指定项目：

```powershell
count-code C:\path\to\project
```

只输出报告，不生成图表：

```powershell
count-code . --no-charts
```

输出 JSON：

```powershell
count-code . --json --no-charts
```

强制使用 cloc：

```powershell
count-code . --engine cloc
```

只使用内置统计：

```powershell
count-code . --engine builtin
```

指定 cloc 路径：

```powershell
count-code . --engine cloc --cloc-path C:\Users\you\AppData\Local\Microsoft\WinGet\Links\cloc.exe
```

仍然可以用兼容入口：

```powershell
python count_code.py .
python -m count_code_tool .
```

## 输出

默认输出中文报告，并在扫描目录下生成：

```text
code_analysis_charts/
  code_lines_bar.png
  language_pie.png
  code_ratio.png
```

报告会显示统计引擎。如果使用 cloc，还会显示 cloc 版本、耗时、扫描行数、文件/秒、行/秒。

## 统计引擎

```powershell
count-code . --engine auto      # 默认：优先 cloc，失败回退
count-code . --engine cloc      # 强制 cloc，失败即停止
count-code . --engine builtin   # 只用内置统计
```

内置统计使用正则规则，适合项目规模统计和趋势观察；它不是完整语言解析器，所以遇到字符串内伪注释、复杂嵌套注释等情况时，统计结果可能和编译器语义略有差异。

## 开发

```powershell
python -m pip install -e .
python -m unittest -v
count-code . --engine builtin --no-charts --quiet
```

## 项目结构

```text
count_code.py                # 兼容入口
count_code_tool/
  cli.py                     # 命令行入口
  cloc_runner.py             # cloc 调用和 JSON 解析
  config.py                  # 文件类型、忽略目录、注释规则
  counter.py                 # 内置扫描和统计逻辑
  charts.py                  # 图表生成
  report.py                  # 文本/JSON 报告
  interactive.py             # 交互式目录选择
  models.py                  # 统计数据模型
tests/
  test_cloc_runner.py
  test_counter.py
```

## License

MIT
