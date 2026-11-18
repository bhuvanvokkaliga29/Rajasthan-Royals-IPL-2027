"""
05_ranking_model.py
Transparent Explainable Scoring Engine and Ranking Generation
SupeRR Selector Season 2 - Rajasthan Royals IPL 2027
"""

import os
import pandas as pd
import numpy as np

def run_ranking_model():
    print("=== STARTING RANKING MODEL ENGINE ===")
    out_dir = "ANTIGRAVITY_RR_ANALYSIS"
    data_dir = os.path.join(out_dir, "data")
    
    bat = pd.read_parquet(os.path.join(data_dir, "batting_metrics_raw.parquet"))
    bowl = pd.read_parquet(os.path.join(data_dir, "bowling_metrics_raw.parquet"))
    
    # -------------------------------------------------------------------------
    # 1. BATTING RANKINGS (COMBINED ELIGIBLE T20)
    # -------------------------------------------------------------------------
    # Filter qualified batters: >= 60 pressure balls, >= 60 baseline balls
    # Tier classification:
    # High confidence: >= 150 press balls, >= 15 press matches
    # Medium confidence: >= 100 press balls, >= 10 press matches
    # Low / Emerging: 60 to 99 press balls, or < 10 matches
    
    b_eligible = bat[(bat["press_balls"] >= 60) & (bat["base_balls"] >= 60)].copy()
    
    def get_bat_confidence(row):
        if row["press_balls"] >= 150 and row["press_matches_total"] >= 15:
            return "High Confidence"
        elif row["press_balls"] >= 100 and row["press_matches_total"] >= 10:
            return "Medium Confidence"
        else:
            return "Low Confidence / Emerging"
            
    b_eligible["confidence_tier"] = b_eligible.apply(get_bat_confidence, axis=1)
    
    # Primary component percentiles
    b_eligible["pct_press_sr"] = b_eligible["press_sr"].rank(pct=True) * 100.0
    b_eligible["pct_diff_sr"] = b_eligible["diff_sr"].rank(pct=True) * 100.0
    b_eligible["pct_press_bnd"] = b_eligible["press_boundary_pct"].rank(pct=True) * 100.0
    b_eligible["pct_diff_bnd"] = b_eligible["diff_boundary_pct"].rank(pct=True) * 100.0
    b_eligible["pct_dismissal_ctrl"] = b_eligible["press_dismissal_rate"].rank(pct=True, ascending=False) * 100.0
    b_eligible["pct_dot_ctrl"] = b_eligible["press_dot_pct"].rank(pct=True, ascending=False) * 100.0
    b_eligible["pct_consistency"] = b_eligible["contrib_rate"].rank(pct=True) * 100.0
    
    # Absolute score (65% weight baseline)
    b_eligible["score_absolute"] = (
        0.25 * b_eligible["pct_press_sr"] +
        0.15 * b_eligible["pct_press_bnd"] +
        0.15 * b_eligible["pct_dismissal_ctrl"] +
        0.10 * b_eligible["pct_dot_ctrl"]
    ) / 0.65
    
    # Improvement score (35% weight baseline)
    b_eligible["score_improvement"] = (
        0.20 * b_eligible["pct_diff_sr"] +
        0.10 * b_eligible["pct_diff_bnd"] +
        0.05 * b_eligible["pct_consistency"]
    ) / 0.35
    
    # Combined raw score
    b_eligible["raw_composite_score"] = (
        0.25 * b_eligible["pct_press_sr"] +
        0.20 * b_eligible["pct_diff_sr"] +
        0.15 * b_eligible["pct_press_bnd"] +
        0.10 * b_eligible["pct_diff_bnd"] +
        0.15 * b_eligible["pct_dismissal_ctrl"] +
        0.10 * b_eligible["pct_dot_ctrl"] +
        0.05 * b_eligible["pct_consistency"]
    )
    
    # Empirical Bayes Reliability Shrinkage
    # Prior weight = 50 balls
    shrink_b = b_eligible["press_balls"] / (b_eligible["press_balls"] + 50.0)
    b_eligible["shrinkage_factor"] = shrink_b
    b_eligible["final_adjusted_score"] = shrink_b * b_eligible["raw_composite_score"] + (1.0 - shrink_b) * 50.0
    
    # Batting role inference
    def infer_bat_role(row):
        d_balls = row.get("death_balls", 0)
        p_balls = row.get("press_balls", 1)
        sr = row["press_sr"]
        avg = row["press_average"]
        if (d_balls / p_balls >= 0.50) or (sr >= 165 and avg < 35):
            return "Finisher / Lower-Order Hitter"
        elif avg >= 38 and sr >= 135:
            return "Top-Order Anchor / Accelerator"
        elif sr >= 145:
            return "Middle-Order Aggressor"
        else:
            return "Top-Order Batter"
            
    b_eligible["inferred_role"] = b_eligible.apply(infer_bat_role, axis=1)
    
    # Rank overall
    b_eligible = b_eligible.sort_values(by="final_adjusted_score", ascending=False).reset_index(drop=True)
    b_eligible["overall_rank"] = b_eligible.index + 1
    
    # Save Batting_Rankings.csv
    b_cols = [
        "overall_rank", "striker_id", "striker_name", "confidence_tier", "inferred_role",
        "final_adjusted_score", "raw_composite_score", "score_absolute", "score_improvement", "shrinkage_factor",
        "press_balls", "press_runs", "press_sr", "press_average", "press_boundary_pct", "press_dot_pct", "press_dismissal_rate",
        "base_balls", "base_runs", "base_sr", "base_average", "base_boundary_pct", "base_dot_pct", "base_dismissal_rate",
        "diff_sr", "diff_boundary_pct", "diff_dot_pct", "diff_survival",
        "press_matches_total", "contrib_rate",
        "ipl_press_balls", "ipl_press_sr", "dom_press_balls", "dom_press_sr", "t20i_press_balls", "t20i_press_sr",
        "death_balls", "death_sr", "chase_balls", "chase_sr", "wkt_balls", "wkt_sr",
        "pace_press_balls", "pace_press_sr", "spin_press_balls", "spin_press_sr"
    ]
    b_eligible[b_cols].to_csv(os.path.join(out_dir, "Batting_Rankings.csv"), index=False)
    print(f"Batting rankings generated for {len(b_eligible)} qualified batters. Saved to Batting_Rankings.csv")

    # -------------------------------------------------------------------------
    # 2. BOWLING RANKINGS (COMBINED ELIGIBLE T20)
    # -------------------------------------------------------------------------
    # Filter qualified bowlers: >= 60 pressure balls, >= 60 baseline balls
    # Tier classification:
    # High confidence: >= 180 press balls, >= 15 press matches
    # Medium confidence: >= 120 press balls, >= 10 press matches
    # Low / Emerging: 60 to 119 press balls, or < 10 matches
    
    bw_eligible = bowl[(bowl["press_balls"] >= 60) & (bowl["base_balls"] >= 60)].copy()
    
    def get_bowl_confidence(row):
        if row["press_balls"] >= 180 and row["press_matches_total"] >= 15:
            return "High Confidence"
        elif row["press_balls"] >= 120 and row["press_matches_total"] >= 10:
            return "Medium Confidence"
        else:
            return "Low Confidence / Emerging"
            
    bw_eligible["confidence_tier"] = bw_eligible.apply(get_bowl_confidence, axis=1)
    
    # Primary component percentiles
    bw_eligible["pct_press_econ"] = bw_eligible["press_economy"].rank(pct=True, ascending=False) * 100.0
    bw_eligible["pct_diff_econ"] = bw_eligible["diff_economy"].rank(pct=True) * 100.0
    bw_eligible["pct_press_wkt"] = bw_eligible["press_wicket_rate"].rank(pct=True) * 100.0
    bw_eligible["pct_press_dot"] = bw_eligible["press_dot_pct"].rank(pct=True) * 100.0
    bw_eligible["pct_diff_bnd"] = bw_eligible["diff_boundary_pct"].rank(pct=True) * 100.0
    bw_eligible["pct_consistency"] = bw_eligible["contrib_rate"].rank(pct=True) * 100.0
    
    # Absolute score (60% weight baseline)
    bw_eligible["score_absolute"] = (
        0.25 * bw_eligible["pct_press_econ"] +
        0.20 * bw_eligible["pct_press_wkt"] +
        0.15 * bw_eligible["pct_press_dot"]
    ) / 0.60
    
    # Improvement score (40% weight baseline)
    bw_eligible["score_improvement"] = (
        0.20 * bw_eligible["pct_diff_econ"] +
        0.10 * bw_eligible["pct_diff_bnd"] +
        0.10 * bw_eligible["pct_consistency"]
    ) / 0.40
    
    # Combined raw score
    bw_eligible["raw_composite_score"] = (
        0.25 * bw_eligible["pct_press_econ"] +
        0.20 * bw_eligible["pct_diff_econ"] +
        0.20 * bw_eligible["pct_press_wkt"] +
        0.15 * bw_eligible["pct_press_dot"] +
        0.10 * bw_eligible["pct_diff_bnd"] +
        0.10 * bw_eligible["pct_consistency"]
    )
    
    # Empirical Bayes Reliability Shrinkage
    # Prior weight = 60 balls
    shrink_bw = bw_eligible["press_balls"] / (bw_eligible["press_balls"] + 60.0)
    bw_eligible["shrinkage_factor"] = shrink_bw
    bw_eligible["final_adjusted_score"] = shrink_bw * bw_eligible["raw_composite_score"] + (1.0 - shrink_bw) * 50.0
    
    # Bowling role inference
    def infer_bowl_role(row):
        d_balls = row.get("death_balls", 0)
        p_balls = row.get("press_balls", 1)
        wkt_rate = row["press_wicket_rate"]
        econ = row["press_economy"]
        style = str(row.get("bowling_type", ""))
        is_spin = row.get("pace_or_spin", "") == "Spin"
        
        if (d_balls / p_balls >= 0.40):
            return "Death-Over Specialist Pace" if not is_spin else "Death-Over Specialist Spin"
        elif is_spin and wkt_rate >= 6.5:
            return "Middle-Over Attacking Spin"
        elif is_spin:
            return "Middle-Over Defensive Spin"
        elif wkt_rate >= 7.0:
            return "Pace Enforcer / Strike Bowler"
        else:
            return "Pace Control / All-Phase Bowler"
            
    bw_eligible["inferred_role"] = bw_eligible.apply(infer_bowl_role, axis=1)
    
    # Rank overall
    bw_eligible = bw_eligible.sort_values(by="final_adjusted_score", ascending=False).reset_index(drop=True)
    bw_eligible["overall_rank"] = bw_eligible.index + 1
    
    # Save Bowling_Rankings.csv
    bw_cols = [
        "overall_rank", "bowler_id", "bowler_name", "confidence_tier", "inferred_role", "pace_or_spin", "bowling_type",
        "final_adjusted_score", "raw_composite_score", "score_absolute", "score_improvement", "shrinkage_factor",
        "press_balls", "press_overs", "press_runs", "press_wickets", "press_economy", "press_wicket_rate", "press_bowling_sr", "press_average", "press_dot_pct", "press_boundary_pct",
        "base_balls", "base_overs", "base_runs", "base_wickets", "base_economy", "base_wicket_rate", "base_bowling_sr", "base_average", "base_dot_pct", "base_boundary_pct",
        "diff_economy", "diff_wicket_rate", "diff_dot_pct", "diff_boundary_pct",
        "press_matches_total", "contrib_rate",
        "ipl_press_balls", "ipl_press_economy", "ipl_press_wicket_rate",
        "dom_press_balls", "dom_press_economy", "t20i_press_balls", "t20i_press_economy",
        "death_balls", "death_economy", "death_wicket_rate", "chase_balls", "chase_economy", "defend_balls", "defend_economy",
        "lhb_press_balls", "lhb_press_economy", "rhb_press_balls", "rhb_press_economy"
    ]
    bw_eligible[bw_cols].to_csv(os.path.join(out_dir, "Bowling_Rankings.csv"), index=False)
    print(f"Bowling rankings generated for {len(bw_eligible)} qualified bowlers. Saved to Bowling_Rankings.csv")

    # -------------------------------------------------------------------------
    # 3. IPL-ONLY RANKINGS
    # -------------------------------------------------------------------------
    # Batters with >= 60 IPL pressure balls and >= 60 IPL baseline balls
    ipl_b = bat[(bat["ipl_press_balls"] >= 60) & (bat["ipl_base_balls"] >= 60)].copy()
    ipl_b["pct_press_sr"] = ipl_b["ipl_press_sr"].rank(pct=True) * 100.0
    ipl_b["pct_diff_sr"] = ipl_b["ipl_diff_sr"].rank(pct=True) * 100.0
    ipl_b["pct_press_bnd"] = ipl_b["ipl_press_boundary_pct"].rank(pct=True) * 100.0
    ipl_b["pct_dismissal_ctrl"] = ipl_b["ipl_press_dismissal_rate"].rank(pct=True, ascending=False) * 100.0
    ipl_b["pct_dot_ctrl"] = ipl_b["ipl_press_dot_pct"].rank(pct=True, ascending=False) * 100.0
    
    ipl_b["raw_score"] = (
        0.30 * ipl_b["pct_press_sr"] +
        0.25 * ipl_b["pct_diff_sr"] +
        0.15 * ipl_b["pct_press_bnd"] +
        0.15 * ipl_b["pct_dismissal_ctrl"] +
        0.15 * ipl_b["pct_dot_ctrl"]
    )
    shrink_ipl_b = ipl_b["ipl_press_balls"] / (ipl_b["ipl_press_balls"] + 50.0)
    ipl_b["ipl_adjusted_score"] = shrink_ipl_b * ipl_b["raw_score"] + (1.0 - shrink_ipl_b) * 50.0
    ipl_b = ipl_b.sort_values(by="ipl_adjusted_score", ascending=False).reset_index(drop=True)
    ipl_b["ipl_bat_rank"] = ipl_b.index + 1
    
    # Bowlers with >= 60 IPL pressure balls and >= 60 IPL baseline balls
    ipl_bw = bowl[(bowl["ipl_press_balls"] >= 60) & (bowl["ipl_base_balls"] >= 60)].copy()
    ipl_bw["pct_press_econ"] = ipl_bw["ipl_press_economy"].rank(pct=True, ascending=False) * 100.0
    ipl_bw["pct_diff_econ"] = ipl_bw["ipl_diff_economy"].rank(pct=True) * 100.0
    ipl_bw["pct_press_wkt"] = ipl_bw["ipl_press_wicket_rate"].rank(pct=True) * 100.0
    ipl_bw["pct_press_dot"] = ipl_bw["ipl_press_dot_pct"].rank(pct=True) * 100.0
    ipl_bw["pct_press_bnd"] = ipl_bw["ipl_press_boundary_pct"].rank(pct=True, ascending=False) * 100.0
    
    ipl_bw["raw_score"] = (
        0.30 * ipl_bw["pct_press_econ"] +
        0.25 * ipl_bw["pct_diff_econ"] +
        0.20 * ipl_bw["pct_press_wkt"] +
        0.15 * ipl_bw["pct_press_dot"] +
        0.10 * ipl_bw["pct_press_bnd"]
    )
    shrink_ipl_bw = ipl_bw["ipl_press_balls"] / (ipl_bw["ipl_press_balls"] + 50.0)
    ipl_bw["ipl_bowl_adjusted_score"] = shrink_ipl_bw * ipl_bw["raw_score"] + (1.0 - shrink_ipl_bw) * 50.0
    ipl_bw = ipl_bw.sort_values(by="ipl_bowl_adjusted_score", ascending=False).reset_index(drop=True)
    ipl_bw["ipl_bowl_rank"] = ipl_bw.index + 1
    
    # Combine IPL Batting and Bowling into IPL_Only_Rankings.csv
    # Format as two sections or merged table
    ipl_bat_export = ipl_b[["ipl_bat_rank", "striker_id", "striker_name", "ipl_adjusted_score", "ipl_press_balls", "ipl_press_sr", "ipl_base_sr", "ipl_diff_sr", "ipl_press_boundary_pct", "ipl_press_average", "ipl_press_dot_pct"]].copy()
    ipl_bat_export.columns = ["IPL_Rank", "Player_ID", "Player_Name", "IPL_Score", "Press_Balls", "Press_SR_or_Econ", "Base_SR_or_Econ", "Diff_SR_or_Econ", "Boundary_Pct", "Average", "Dot_Pct"]
    ipl_bat_export["Discipline"] = "Batting"
    
    ipl_bw_export = ipl_bw[["ipl_bowl_rank", "bowler_id", "bowler_name", "ipl_bowl_adjusted_score", "ipl_press_balls", "ipl_press_economy", "ipl_base_economy", "ipl_diff_economy", "ipl_press_boundary_pct", "ipl_press_average", "ipl_press_dot_pct"]].copy()
    ipl_bw_export.columns = ["IPL_Rank", "Player_ID", "Player_Name", "IPL_Score", "Press_Balls", "Press_SR_or_Econ", "Base_SR_or_Econ", "Diff_SR_or_Econ", "Boundary_Pct", "Average", "Dot_Pct"]
    ipl_bw_export["Discipline"] = "Bowling"
    
    ipl_combined = pd.concat([ipl_bat_export, ipl_bw_export], ignore_index=True)
    ipl_combined.to_csv(os.path.join(out_dir, "IPL_Only_Rankings.csv"), index=False)
    print(f"IPL-Only rankings generated ({len(ipl_bat_export)} batters, {len(ipl_bw_export)} bowlers). Saved to IPL_Only_Rankings.csv")

if __name__ == "__main__":
    run_ranking_model()

