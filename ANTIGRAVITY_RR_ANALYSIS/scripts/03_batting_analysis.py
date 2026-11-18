"""
03_batting_analysis.py
Batting Performance Engine Under Pressure and Baseline
SupeRR Selector Season 2 - Rajasthan Royals IPL 2027
"""

import os
import pandas as pd
import numpy as np

def run_batting_analysis():
    print("=== STARTING BATTING ANALYSIS ENGINE ===")
    out_dir = "ANTIGRAVITY_RR_ANALYSIS"
    data_dir = os.path.join(out_dir, "data")
    
    df = pd.read_parquet(os.path.join(data_dir, "clean_deliveries.parquet"))
    
    # Player canonical mapping
    player_names = df[["striker_id", "striker_name"]].drop_duplicates().set_index("striker_id")["striker_name"].to_dict()
    
    # Match-level batting aggregations for consistency
    # A positive match contribution: either scored at SR >= 135 with >= 10 runs, or boundary % >= 20%
    match_press_bat = df[df["press_primary"] == 1].groupby(["striker_id", "match_id"]).agg(
        press_runs=("batter_runs", "sum"),
        press_balls=("is_batter_ball", "sum"),
        press_fours=("is_batter_four", "sum"),
        press_sixes=("is_batter_six", "sum"),
        press_dots=("is_batter_dot", "sum"),
        press_dismissed=("is_striker_dismissed", "sum")
    ).reset_index()
    
    match_press_bat["match_sr"] = np.where(match_press_bat["press_balls"] > 0, 
                                           (match_press_bat["press_runs"] * 100.0) / match_press_bat["press_balls"], 0.0)
    match_press_bat["is_positive_contrib"] = ((match_press_bat["press_balls"] >= 5) & 
                                              ((match_press_bat["match_sr"] >= 130.0) | (match_press_bat["press_runs"] >= 20))).astype(int)
    
    consistency = match_press_bat.groupby("striker_id").agg(
        press_matches_total=("match_id", "nunique"),
        positive_contrib_matches=("is_positive_contrib", "sum"),
        match_sr_mean=("match_sr", "mean"),
        match_sr_std=("match_sr", "std"),
        match_sr_median=("match_sr", "median")
    ).reset_index()
    
    consistency["contrib_rate"] = np.where(consistency["press_matches_total"] > 0,
                                           (consistency["positive_contrib_matches"] * 100.0) / consistency["press_matches_total"], 0.0)
    consistency["match_sr_std"] = consistency["match_sr_std"].fillna(0.0)
    
    # Function to aggregate batting metrics
    def aggregate_batting(sub_df, prefix=""):
        pfx = f"{prefix}_" if prefix else ""
        agg = sub_df.groupby("striker_id").agg(
            runs=("batter_runs", "sum"),
            balls=("is_batter_ball", "sum"),
            dismissals=("is_striker_dismissed", "sum"),
            fours=("is_batter_four", "sum"),
            sixes=("is_batter_six", "sum"),
            dots=("is_batter_dot", "sum"),
            matches=("match_id", "nunique"),
            innings=("match_id", "count") # proxy for ball count, will use unique (match, inn)
        ).reset_index()
        
        # Unique innings
        inns = sub_df.groupby(["striker_id", "match_id", "innings"]).size().reset_index().groupby("striker_id").size().reset_index(name="innings_count")
        agg = pd.merge(agg.drop(columns=["innings"]), inns, on="striker_id", how="left")
        
        agg[f"{pfx}runs"] = agg["runs"]
        agg[f"{pfx}balls"] = agg["balls"]
        agg[f"{pfx}dismissals"] = agg["dismissals"]
        agg[f"{pfx}fours"] = agg["fours"]
        agg[f"{pfx}sixes"] = agg["sixes"]
        agg[f"{pfx}dots"] = agg["dots"]
        agg[f"{pfx}matches"] = agg["matches"]
        agg[f"{pfx}innings"] = agg["innings_count"]
        
        # Rates
        agg[f"{pfx}sr"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}runs"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}boundary_pct"] = np.where(agg[f"{pfx}balls"] > 0, ((agg[f"{pfx}fours"] + agg[f"{pfx}sixes"]) * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}dot_pct"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}dots"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}dismissal_rate"] = np.where(agg[f"{pfx}balls"] > 0, (agg[f"{pfx}dismissals"] * 100.0) / agg[f"{pfx}balls"], 0.0)
        agg[f"{pfx}average"] = np.where(agg[f"{pfx}dismissals"] > 0, agg[f"{pfx}runs"] / agg[f"{pfx}dismissals"], agg[f"{pfx}runs"].astype(float))
        
        keep_cols = [c for c in agg.columns if c.startswith(pfx)]
        return agg[["striker_id"] + keep_cols]

    # 1. Overall Batting Aggregations
    # Primary Pressure
    bat_press = aggregate_batting(df[df["press_primary"] == 1], prefix="press")
    # Baseline
    bat_base = aggregate_batting(df[df["baseline_primary"] == 1], prefix="base")
    
    # Merge press and base
    bat_full = pd.merge(bat_press, bat_base, on="striker_id", how="outer").fillna(0)
    bat_full["striker_name"] = bat_full["striker_id"].map(player_names)
    
    # Merge consistency
    bat_full = pd.merge(bat_full, consistency, on="striker_id", how="left").fillna(0)
    
    # Improvements
    bat_full["diff_sr"] = bat_full["press_sr"] - bat_full["base_sr"]
    bat_full["diff_boundary_pct"] = bat_full["press_boundary_pct"] - bat_full["base_boundary_pct"]
    bat_full["diff_dot_pct"] = bat_full["base_dot_pct"] - bat_full["press_dot_pct"] # positive = dot reduction
    bat_full["diff_survival"] = bat_full["base_dismissal_rate"] - bat_full["press_dismissal_rate"] # positive = survival improvement
    
    # 2. Competitions breakdowns
    # IPL only
    bat_ipl_press = aggregate_batting(df[(df["comp_group"] == "IPL") & (df["press_primary"] == 1)], prefix="ipl_press")
    bat_ipl_base = aggregate_batting(df[(df["comp_group"] == "IPL") & (df["baseline_primary"] == 1)], prefix="ipl_base")
    bat_ipl = pd.merge(bat_ipl_press, bat_ipl_base, on="striker_id", how="outer").fillna(0)
    bat_ipl["ipl_diff_sr"] = bat_ipl["ipl_press_sr"] - bat_ipl["ipl_base_sr"]
    
    # Domestic T20 only
    bat_dom_press = aggregate_batting(df[(df["comp_group"] == "Other T20 leagues") & (df["press_primary"] == 1)], prefix="dom_press")
    # T20I only
    bat_t20i_press = aggregate_batting(df[(df["comp_group"] == "T20I") & (df["press_primary"] == 1)], prefix="t20i_press")
    
    # 3. Sub-pressure situations
    # Death batting
    bat_death = aggregate_batting(df[df["press_death_only"] == 1], prefix="death")
    # Chase pressure batting
    bat_chase = aggregate_batting(df[df["press_chase_only"] == 1], prefix="chase")
    # Collapse batting (>= 5 down)
    bat_wkt = aggregate_batting(df[df["press_wkt_only"] == 1], prefix="wkt")
    
    # 4. Pace vs Spin pressure batting
    bat_pace_press = aggregate_batting(df[(df["press_primary"] == 1) & (df["pace_or_spin"] == "Pace")], prefix="pace_press")
    bat_spin_press = aggregate_batting(df[(df["press_primary"] == 1) & (df["pace_or_spin"] == "Spin")], prefix="spin_press")
    
    # Merge all into bat_full
    for sub in [bat_ipl, bat_dom_press, bat_t20i_press, bat_death, bat_chase, bat_wkt, bat_pace_press, bat_spin_press]:
        bat_full = pd.merge(bat_full, sub, on="striker_id", how="left").fillna(0)
        
    # Save intermediate batting stats
    out_path = os.path.join(data_dir, "batting_metrics_raw.parquet")
    bat_full.to_parquet(out_path, index=False)
    print(f"Batting metrics computed for {len(bat_full)} unique batters. Saved to {out_path}")
    
if __name__ == "__main__":
    run_batting_analysis()
