from __future__ import annotations

import os
from collections.abc import Callable, Iterable
from pathlib import Path

from .config import CODE_EXTENSIONS, COMMENT_PATTERNS, IGNORE_DIRS, NAME_ONLY_FILES, TEXT_ENCODINGS
from .models import ScanResult

ProgressCallback = Callable[[int], None]
_BLOCK_COMMENT_MARKER = "__COUNT_CODE_BLOCK_COMMENT__"


def resolve_language(path: str | os.PathLike[str]) -> str | None:
    source = Path(path)
    suffix = source.suffix.lower()
    if suffix in CODE_EXTENSIONS:
        return CODE_EXTENSIONS[suffix]
    return NAME_ONLY_FILES.get(source.name.lower())


def read_text_file(path: str | os.PathLike[str], encodings: Iterable[str] = TEXT_ENCODINGS) -> str | None:
    for encoding in encodings:
        try:
            return Path(path).read_text(encoding=encoding)
        except (UnicodeDecodeError, OSError):
            continue
    return None


def count_text_detail(content: str, language: str) -> tuple[int, int, int]:
    code_lines = 0
    comment_lines = 0
    blank_lines = 0
    patterns = COMMENT_PATTERNS.get(language, [])

    for pattern, pattern_type in patterns:
        if pattern_type != "block":
            continue
        for match in pattern.finditer(content):
            comment_lines += match.group().count("\n") + 1
        content = pattern.sub(
            lambda match: "\n".join(_BLOCK_COMMENT_MARKER for _ in match.group().splitlines()),
            content,
        )

    for line in content.splitlines():
        if line.strip() == _BLOCK_COMMENT_MARKER:
            continue
        if not line.strip():
            blank_lines += 1
            continue

        is_comment = any(
            pattern_type == "line" and pattern.match(line)
            for pattern, pattern_type in patterns
        )
        if is_comment:
            comment_lines += 1
        else:
            code_lines += 1

    return code_lines, comment_lines, blank_lines


def count_file_detail(path: str | os.PathLike[str], language: str) -> tuple[int, int, int]:
    content = read_text_file(path)
    if content is None:
        return 0, 0, 0
    return count_text_detail(content, language)


def analyze_directory(
    root_dir: str | os.PathLike[str],
    ignore_dirs: Iterable[str] = IGNORE_DIRS,
    progress_callback: ProgressCallback | None = None,
) -> ScanResult:
    root = Path(root_dir).resolve()
    result = ScanResult(root_dir=str(root))
    ignored = set(ignore_dirs)
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in ignored]
        for filename in filenames:
            full_path = Path(dirpath) / filename
            language = resolve_language(full_path)
            if language is None:
                continue

            code, comment, blank = count_file_detail(full_path, language)
            result.add_file(language, code, comment, blank)

            file_count += 1
            if progress_callback and file_count % 100 == 0:
                progress_callback(file_count)

    return result
