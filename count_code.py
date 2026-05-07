"""Backward-compatible entry point for the code analysis tool."""

from count_code_tool.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
