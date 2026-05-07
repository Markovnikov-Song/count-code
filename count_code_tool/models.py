from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LanguageStats:
    files: int = 0
    code: int = 0
    comment: int = 0
    blank: int = 0

    @property
    def total(self) -> int:
        return self.code + self.comment + self.blank

    def add_file(self, code: int, comment: int, blank: int) -> None:
        self.files += 1
        self.code += code
        self.comment += comment
        self.blank += blank

    def to_dict(self) -> dict[str, int]:
        return {
            "files": self.files,
            "code": self.code,
            "comment": self.comment,
            "blank": self.blank,
            "total": self.total,
        }


@dataclass
class ScanResult:
    root_dir: str
    languages: dict[str, LanguageStats] = field(default_factory=dict)
    total: LanguageStats = field(default_factory=LanguageStats)
    engine: str = "builtin"
    engine_version: str | None = None
    elapsed_seconds: float | None = None
    engine_metrics: dict[str, int | float | str] = field(default_factory=dict)
    warning: str | None = None

    def add_file(self, language: str, code: int, comment: int, blank: int) -> None:
        self.languages.setdefault(language, LanguageStats()).add_file(code, comment, blank)
        self.total.add_file(code, comment, blank)

    def sorted_languages(self) -> list[tuple[str, LanguageStats]]:
        return sorted(self.languages.items(), key=lambda item: item[1].code, reverse=True)

    def to_dict(self) -> dict[str, object]:
        return {
            "root_dir": self.root_dir,
            "engine": self.engine,
            "engine_version": self.engine_version,
            "elapsed_seconds": self.elapsed_seconds,
            "engine_metrics": self.engine_metrics,
            "warning": self.warning,
            "total": self.total.to_dict(),
            "languages": {
                language: stats.to_dict()
                for language, stats in self.sorted_languages()
            },
        }
