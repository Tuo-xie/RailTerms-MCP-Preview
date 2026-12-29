import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CliUtf8(unittest.TestCase):
    def test_legacy_stdout_encoding(self):
        entries = (
            ("from railterms_education.cli import cards; cards()", "--lookup", "站厅", "EDUCATION_CARD"),
            ("from railterms_education.cli import candidates; candidates()", "--find", "铁路术语：电力机车", "LEXICAL_CANDIDATE"),
            ("from railterms_education.standards import main; main()", "--lookup", "乘降所", "STANDARD_REFERENCES"),
        )
        for encoding in ("cp1252", "gbk"):
            for entry, opt, query, status in entries:
                with self.subTest(encoding=encoding, query=query):
                    env = {**os.environ, "PYTHONIOENCODING": encoding, "PYTHONUTF8": "0", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT)}
                    run = subprocess.run([sys.executable, "-B", "-c", entry, opt, query], cwd=ROOT, env=env, capture_output=True, timeout=30)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertEqual(json.loads(run.stdout.decode("utf-8"))["status"], status)
                    self.assertIn(query.split("：")[-1].encode("utf-8"), run.stdout)

if __name__ == "__main__":
    unittest.main()
