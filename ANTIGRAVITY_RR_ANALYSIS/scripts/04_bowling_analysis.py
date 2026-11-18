"""
04_bowling_analysis.py
Bowling Performance Engine Under Pressure and Baseline
SupeRR Selector Season 2 - Rajasthan Royals IPL 2027
"""

import os
import pandas as pd
import numpy as np

def run_bowling_analysis():
    print("=== STARTING BOWLING ANALYSIS ENGINE ===")
    out_dir = "ANTIGRAVITY_RR_ANALYSIS"
    data_dir = os.path.join(out_dir, "data")
    
    df = pd.read_parquet(os.path.join(data_dir, "clean_deliveries.parquet"))
    
    # Bowler canonical mapping
    bowler_names = df[["bowler_id", "bowler_name"]].drop_duplicates().set_index("bowler_id")["bowler_name"].to_dict()
    bowler_styles = df[["bowler_id", "bowling_type", "pace_or_spin"]].drop_duplicates().groupby("bowler_id").first()
    
    # Match-level bowling aggregations for consistency
    # Positive contribution: pressure economy <= 8.5 with >= 6 balls, or took >= 1 pressure wicket
    match_press_bowl = df[df["press_primary"] == 1].groupby(["bowler_id", "match_id"]).agg(
        press_balls=("is_legal_ball", "sum"),
        press_runs=("bowler_runs_conceded", "sum"),
        press_wkts=("is_bowler_wicket", "sum"),
        press_dots=("is_bowler_dot", "sum"),
        press_boundaries=("is_bowler_boundary", "sum")
    ).reset_index()
    
    match_press_bowl["match_econ"] = np.where(match_press_bowl["press_balls"] > 0,
                                              (match_press_bowl["press_runs"] * 6.0) / match_press_bowl["press_balls"], 0.0)
    match_press_bowl["is_positive_contrib"] = ((match_press_bowl["press_balls"] >= 6) & 
                                               ((match_press_bowl["match_econ"] <= 8.5) | (match_press_bowl["press_wkts"] >= 1))).astype(int)
    
    consistency = match_press_bowl.groupby("bowler_id").agg(
        press_matches_total=("match_id", "nunique"),
        positive_contrib_matches=("is_positive_contrib", "sum"),
        match_econ_mean=("match_econ", "mean"),
        match_econ_std=("match_econ", "std"),
        match_econ_median=("match_econ", "median")
    ).reset_index()
    
    consistency["contrib_rate"] = np.where(consistency["press_matches_total"] > 0,
                                           (consistency["positive_contrib_matches"] * 100.0) / consistency["press_matches_total"], 0.0)
    consistency["match_econ_std"] = consistency["match_econ_std"].fillna(0.0)
    
    # Function to aggregate bowling metrics
    def aggregate_bowling(sub_df, prefix=""):
        pfx = f"{prefix}_" if prefix else ""
        agg = sub_df.groupby("bowler_id").agg(
            legal_balls=("is_legal_ball", "sum"),
            runs_conceded=("bowler_runs_conceded", "sum"),
            wickets=("is_bowler_wicket", "sum"),
            dots=("is_bowler_dot", "sum"),
            boundaries=("is_bowler_boundary", "sum"),
            matches=("match_id", "nunique"),
            wides=("extras_type", lambda s: (s == "wide").sum()),
            noballs=("extras_type", lambda s: s.isin(["Overstep", "other"]).sum())
        ).reset_index()
        
        # Unique innings bowled
        inns = sub_df.groupby(["bowler_id", "match_id", "innings"]).size().reset_index().groupby("bowler_id").size().reset_index(name="innings_count")
        agg = pd.merge(agg, inns, on="bowler_id", how="left")
        
        agg[f"{pfx}balls"] = agg["legal_balls"]
        agg[f"{pfx}overs"] = agg["legal_balls"] / 6.0
        agg[f"{pfx}runs"] = agg["runs_conceded"]
        agg[f"{pfx}wickets"] = agg["wickets"]
        agg[f"{pfx}dots"] = agg["dots"]
        agg[f"{pfx}boundaries"] = agg["boundaries"]
        agg[f"{pfx}matches"] = agg["matches"]
        agg[f"{pfx}innings"] = agg["innings_count"]
        agg[f"{pfx}wides"] = agg["wides"]
        agg[f"{pfx}noballs"] = agg["noballs"]
        
        # Rates
        agg[f"{pfx}economy"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}runs"] * 6.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}wicket_rate"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}wickets"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}bowling_sr"] = np.where(agg[f"{pfx}wickets"] > 0, agg[f"{pfx}balls"] / agg[f"{pfx}wickets"], agg[f"{pfx}balls"].astype(float))
        agg[f"{pfx}average"] = np.where(agg[f"{pfx}wickets"] > 0, agg[f"{pfx}runs"] / agg[f"{pfx}wickets"], agg[f"{pfx}runs"].astype(float))
        agg[f"{pfx}dot_pct"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}dots"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}boundary_pct"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}boundaries"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        
        keep_cols = [c for c in agg.columns if c.startswith(pfx)]
        return agg[["bowler_id"] + keep_cols]

    # 1. Overall Bowling Aggregations
    # Primary Pressure
    bowl_press = aggregate_bowling(df[df["press_primary"] == 1], prefix="press")
    # Baseline
    bowl_base = aggregate_bowling(df[df["baseline_primary"] == 1], prefix="base")
    
    # Merge press and base
    bowl_full = pd.merge(bowl_press, bowl_base, on="bowler_id", how="outer").fillna(0)
    bowl_full["bowler_name"] = bowl_full["bowler_id"].map(bowler_names)
    bowl_full = pd.merge(bowl_full, bowler_styles.reset_index(), on="bowler_id", how="left")
    
    # Merge consistency
    bowl_full = pd.merge(bowl_full, consistency, on="bowler_id", how="left").fillna(0)
    
    # Improvements (positive = improvement)
    bowl_full["diff_economy"] = bowl_full["base_economy"] - bowl_full["press_economy"] # positive = lower economy under pressure
    bowl_full["diff_wicket_rate"] = bowl_full["press_wicket_rate"] - bowl_full["base_wicket_rate"] # positive = higher wicket rate
    bowl_full["diff_dot_pct"] = bowl_full["press_dot_pct"] - bowl_full["base_dot_pct"] # positive = more dots under pressure
    bowl_full["diff_boundary_pct"] = bowl_full["base_boundary_pct"] - bowl_full["press_boundary_pct"] # positive = fewer boundaries conceded
    
    # 2. Competitions breakdowns
    # IPL only
    bowl_ipl_press = aggregate_bowling(df[(df["comp_group"] == "IPL") & (df["press_primary"] == 1)], prefix="ipl_press")
    bowl_ipl_base = aggregate_bowling(df[(df["comp_group"] == "IPL") & (df["baseline_primary"] == 1)], prefix="ipl_base")
    bowl_ipl = pd.merge(bowl_ipl_press, bowl_ipl_base, on="bowler_id", how="outer").fillna(0)
    bowl_ipl["ipl_diff_economy"] = bowl_ipl["ipl_base_economy"] - bowl_ipl["ipl_press_economy"]
    
    # Domestic T20 only
    bowl_dom_press = aggregate_bowling(df[(df["comp_group"] == "Other T20 leagues") & (df["press_primary"] == 1)], prefix="dom_press")
    # T20I only
    bowl_t20i_press = aggregate_bowling(df[(df["comp_group"] == "T20I") & (df["press_primary"] == 1)], prefix="t20i_press")
    
    # 3. Sub-pressure situations
    # Death overs bowling (overs 16-20)
    bowl_death = aggregate_bowling(df[df["press_death_only"] == 1], prefix="death")
    # Chase pressure bowling
    bowl_chase = aggregate_bowling(df[df["press_chase_only"] == 1], prefix="chase")
    # Defending a total bowling (innings 2)
    bowl_defend = aggregate_bowling(df[(df["innings"] == 2) & (df["press_primary"] == 1)], prefix="defend")
    
    # 4. Vs LHB and RHB pressure bowling
    bowl_lhb_press = aggregate_bowling(df[(df["press_primary"] == 1) & (df["batting_type"] == "LHB")], prefix="lhb_press")
    bowl_rhb_press = aggregate_bowling(df[(df["press_primary"] == 1) & (df["batting_type"] == "RHB")], prefix="rhb_press")
    
    # Merge all into bowl_full
    for sub in [bowl_ipl, bowl_dom_press, bowl_t20i_press, bowl_death, bowl_chase, bowl_defend, bowl_lhb_press, bowl_rhb_press]:
        bowl_full = pd.merge(bowl_full, sub, on="bowler_id", how="left").fillna(0)
        
    # Save intermediate bowling stats
    out_path = os.path.join(data_dir, "bowling_metrics_raw.parquet")
    bowl_full.to_parquet(out_path, index=False)
    print(f"Bowling metrics computed for {len(bowl_full)} unique bowlers. Saved to {out_path}")
    
if __name__ == "__main__":
    run_bowling_analysis()

