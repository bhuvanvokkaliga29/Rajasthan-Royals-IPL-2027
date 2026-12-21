"""CLI utility to display top pressure-adjusted batting and bowling selections."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_DIR = ROOT / "ANTIGRAVITY_RR_ANALYSIS"


def get_top_picks(top_n: int = 5) -> dict:
    bat = pd.read_csv(ANALYSIS_DIR / "Batting_Rankings.csv").head(top_n)
    bowl = pd.read_csv(ANALYSIS_DIR / "Bowling_Rankings.csv").head(top_n)
    return {
        "top_batters": bat[["overall_rank", "striker_name", "inferred_role", "final_adjusted_score"]].to_dict(orient="records"),
        "top_bowlers": bowl[["overall_rank", "bowler_name", "pace_or_spin", "final_adjusted_score"]].to_dict(orient="records"),
    }


if __name__ == "__main__":
    print(json.dumps(get_top_picks(5), indent=2))
