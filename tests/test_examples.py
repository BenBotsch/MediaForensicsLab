"""Checks for the constructed example report."""

import json
import unittest
from pathlib import Path

REPORT = Path(__file__).resolve().parent.parent / "data/synthetic_examples/fixture-19-web.json"


class ExampleReportTest(unittest.TestCase):
    def test_statements_stay_separate_and_abstention_has_a_reason(self) -> None:
        report = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(report["provenance"]["manifest"], "absent")
        self.assertEqual(report["decision"], "abstain")
        self.assertTrue(report["reason"])
        for signal in report["signals"]:
            self.assertTrue("status" in signal or signal["scale"] == "raw")


if __name__ == "__main__":
    unittest.main()
