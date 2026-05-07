from __future__ import annotations

import json
import unittest
from pathlib import Path

from count_code_tool.cloc_runner import ClocError, parse_cloc_json
from count_code_tool.report import format_report


class ClocRunnerTests(unittest.TestCase):
    def test_parse_cloc_json(self) -> None:
        payload = json.dumps(
            {
                "header": {
                    "cloc_version": "2.04",
                    "elapsed_seconds": 0.12,
                    "n_lines": 27,
                    "files_per_second": 16.6,
                    "lines_per_second": 225.0,
                },
                "Python": {
                    "nFiles": 2,
                    "blank": 3,
                    "comment": 4,
                    "code": 20,
                },
                "SUM": {
                    "nFiles": 2,
                    "blank": 3,
                    "comment": 4,
                    "code": 20,
                },
            }
        )

        result = parse_cloc_json(payload, Path.cwd())

        self.assertEqual(result.engine, "cloc")
        self.assertEqual(result.engine_version, "2.04")
        self.assertEqual(result.elapsed_seconds, 0.12)
        self.assertEqual(result.engine_metrics["n_lines"], 27)
        self.assertEqual(result.total.files, 2)
        self.assertEqual(result.languages["Python"].comment, 4)

    def test_parse_cloc_json_requires_sum(self) -> None:
        with self.assertRaises(ClocError):
            parse_cloc_json("{}", Path.cwd())

    def test_report_includes_cloc_metadata(self) -> None:
        payload = json.dumps(
            {
                "header": {
                    "cloc_version": "2.04",
                    "elapsed_seconds": 0.12,
                    "n_lines": 10,
                    "files_per_second": 2,
                    "lines_per_second": 20,
                },
                "SUM": {"nFiles": 0, "blank": 0, "comment": 0, "code": 0},
            }
        )
        result = parse_cloc_json(payload, Path.cwd())

        report = format_report(result)

        self.assertIn("统计引擎: cloc 2.04", report)
        self.assertIn("统计耗时: 0.120 秒", report)
        self.assertIn("cloc 指标: 扫描 10 行", report)


if __name__ == "__main__":
    unittest.main()
