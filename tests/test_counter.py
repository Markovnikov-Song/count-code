from __future__ import annotations

import unittest
from pathlib import Path

from count_code_tool.counter import analyze_directory, count_text_detail, resolve_language


class CounterTests(unittest.TestCase):
    def test_resolve_language_by_extension_and_name(self) -> None:
        self.assertEqual(resolve_language("app.py"), "Python")
        self.assertEqual(resolve_language("Dockerfile"), "Dockerfile")
        self.assertIsNone(resolve_language("image.png"))

    def test_counts_python_lines(self) -> None:
        content = "\n# heading\nprint('hello')\nvalue = 1\n"
        self.assertEqual(count_text_detail(content, "Python"), (2, 1, 1))

    def test_counts_c_like_block_comments(self) -> None:
        content = "int main() {\n/* one\ntwo */\nreturn 0;\n}\n"
        self.assertEqual(count_text_detail(content, "C"), (3, 2, 0))

    def test_analyze_directory_ignores_common_build_dirs(self) -> None:
        root = Path(__file__).resolve().parent / "fixtures" / "sample_project"
        result = analyze_directory(root, ignore_dirs={"ignored_dir"})

        self.assertEqual(result.total.files, 1)
        self.assertEqual(result.languages["Python"].code, 1)


if __name__ == "__main__":
    unittest.main()
