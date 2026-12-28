import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from json_pointer_resolver import resolve


class PointerTests(unittest.TestCase):
    def setUp(self):
        self.doc = {"a/b": {"m~n": ["zero", {"value": 42}]}, "empty": None}

    def test_empty_pointer_returns_root(self):
        self.assertIs(resolve(self.doc, ""), self.doc)

    def test_object_member(self):
        self.assertEqual(resolve(self.doc, "/empty"), None)

    def test_array_index_and_nested_object(self):
        self.assertEqual(resolve(self.doc, "/a~1b/m~0n/1/value"), 42)

    def test_empty_object_key(self):
        self.assertEqual(resolve({"": 3}, "/"), 3)

    def test_tilde_unescaped_after_slash(self):
        self.assertEqual(resolve({"~1": "ok"}, "/~01"), "ok")

    def test_non_pointer_prefix(self):
        with self.assertRaisesRegex(ValueError, "start with"):
            resolve(self.doc, "a/b")

    def test_invalid_escape(self):
        with self.assertRaisesRegex(ValueError, "escape"):
            resolve(self.doc, "/bad~2")

    def test_missing_member(self):
        with self.assertRaisesRegex(ValueError, "no member"):
            resolve(self.doc, "/missing")

    def test_out_of_range_index(self):
        with self.assertRaisesRegex(ValueError, "out of range"):
            resolve(["x"], "/1")

    def test_leading_zero_index_rejected(self):
        with self.assertRaisesRegex(ValueError, "array index"):
            resolve(["x"], "/00")

    def test_non_ascii_digits_rejected_as_array_indexes(self):
        for token in ("٠", "１", "²"):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, "invalid array index"):
                resolve(["x"], f"/{token}")

    def test_very_long_array_index_is_out_of_range(self):
        with self.assertRaisesRegex(ValueError, "out of range"):
            resolve(["x"], "/" + "9" * 5000)

    def test_cannot_traverse_scalar(self):
        with self.assertRaisesRegex(ValueError, "cannot traverse"):
            resolve({"x": 2}, "/x/y")

    def test_cli_escapes_lone_surrogate_and_preserves_unicode(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            input_path.write_text(r'{"surrogate":"\ud800","text":"日本語"}', encoding="utf-8")
            script = Path(__file__).resolve().parents[1] / "json_pointer_resolver.py"
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            result = subprocess.run(
                [sys.executable, str(script), str(input_path), ""],
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                check=False,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(r"\ud800", result.stdout)
        self.assertIn("日本語", result.stdout)
        self.assertEqual(json.loads(result.stdout), {"surrogate": "\ud800", "text": "日本語"})


if __name__ == "__main__":
    unittest.main()
