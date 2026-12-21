"""Verification tests for Rajasthan Royals IPL 2027 pressure analytics outputs."""

import json
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_DIR = ROOT / "ANTIGRAVITY_RR_ANALYSIS"


class TestRRAnalyticsOutputs(unittest.TestCase):
    def test_batting_and_bowling_rankings_valid_and_ordered(self):
        bat = pd.read_csv(ANALYSIS_DIR / "Batting_Rankings.csv")
        bowl = pd.read_csv(ANALYSIS_DIR / "Bowling_Rankings.csv")

        self.assertGreaterEqual(len(bat), 200)
        self.assertGreaterEqual(len(bowl), 250)
        self.assertEqual(list(bat["overall_rank"]), list(range(1, len(bat) + 1)))
        self.assertEqual(list(bowl["overall_rank"]), list(range(1, len(bowl) + 1)))
        self.assertFalse(bat["final_adjusted_score"].isna().any())
        self.assertFalse(bowl["final_adjusted_score"].isna().any())

    def test_sensitivity_and_ipl_only_rankings_non_empty(self):
        sens = pd.read_csv(ANALYSIS_DIR / "Sensitivity_Analysis.csv")
        ipl = pd.read_csv(ANALYSIS_DIR / "IPL_Only_Rankings.csv")

        self.assertGreaterEqual(len(sens), 30)
        self.assertGreaterEqual(len(ipl), 200)
        self.assertIn("Primary_Rank", sens.columns)
        self.assertIn("IPL_Score", ipl.columns)

    def test_final_submission_selection_json_complete(self):
        sel_path = ANALYSIS_DIR / "data" / "final_submission_selection.json"
        self.assertTrue(sel_path.exists())
        data = json.loads(sel_path.read_text(encoding="utf-8"))
        self.assertIn("final_top_10_batters", data)
        self.assertIn("final_top_10_bowlers", data)
        self.assertEqual(len(data["final_top_10_batters"]), 10)
        self.assertEqual(len(data["final_top_10_bowlers"]), 10)


if __name__ == "__main__":
    unittest.main()
