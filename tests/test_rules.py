"""Run the shipped page and launch decisions. Not a copy of those rules."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ShippedRulesTest(unittest.TestCase):
    def test_launch_navigation_and_field_refusal(self):
        completed = subprocess.run(
            ["node", str(ROOT / "tests/rules.mjs")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        self.assertIn("page rules passed", completed.stdout)
