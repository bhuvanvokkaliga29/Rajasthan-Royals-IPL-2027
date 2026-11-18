"""
02_pressure_modeling.py
Pre-delivery Pressure State Engine & Metric Construction
SupeRR Selector Season 2 - Rajasthan Royals IPL 2027
"""

import os
import pandas as pd
import numpy as np

def run_pressure_modeling():
    print("=== STARTING PRESSURE MODELING ENGINE ===")
    out_dir = "ANTIGRAVITY_RR_ANALYSIS"
    data_dir = os.path.join(out_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    
    # 1. Load data
    bbb = pd.read_csv("ball_by_ball.csv", low_memory=False)
    matches = pd.read_csv("matches.csv", low_memory=False)
    comp = pd.read_csv("competitions.csv", low_memory=False)
    ctpm = pd.read_csv("competition_team_player_mapping.csv", low_memory=False)
    
    # 2. Exclude Super Overs (innings > 2)
    print(f"Total raw BBB records: {len(bbb)}")
    bbb_reg = bbb[bbb["innings"].isin([1, 2])].copy()
    print(f"Retained regulation match deliveries: {len(bbb_reg)}")
    
    # 3. Clean dismissal anomalies
    # Anomaly 1: 12 rows where is_wicket is False but dismissed_player_id is populated
    false_dismissal_mask = (~bbb_reg["is_wicket"]) & bbb_reg["dismissed_player_id"].notna()
    bbb_reg.loc[false_dismissal_mask, "dismissed_player_id"] = np.nan
    
    # Anomaly 2: Row 127899 runout where dismissed_player_id is NaN (Tilak Varma non-striker runout)
    unassigned_ro_mask = bbb_reg["is_wicket"] & (bbb_reg["dismissal_type"] == "RunOut") & bbb_reg["dismissed_player_id"].isna()
    if unassigned_ro_mask.sum() > 0:
        bbb_reg.loc[unassigned_ro_mask, "dismissed_player_id"] = bbb_reg.loc[unassigned_ro_mask, "non_striker_id"]
    
    # Sort rigorously by match_id, innings, overid, over_ball_num
    bbb_reg = bbb_reg.sort_values(by=["match_id", "innings", "overid", "over_ball_num"]).reset_index(drop=True)
    
    # 4. Merge match and competition metadata
    match_cols = ["match_id", "comp_id", "match_date", "home_team", "away_team", 
                  "first_inn_revised_overs", "second_inn_revised_overs", "revised_target", "result"]
    bbb_reg = pd.merge(bbb_reg, matches[match_cols], on="match_id", how="left")
    
    comp_cols = ["comp_id", "comp_name", "match_format", "season"]
    bbb_reg = pd.merge(bbb_reg, comp[comp_cols], on="comp_id", how="left")
    
    def classify_comp(row):
        cname = str(row["comp_name"])
        mfmt = str(row["match_format"])
        if "IPL" in cname:
            return "IPL"
        elif mfmt == "T20":
            return "Other T20 leagues"
        elif mfmt == "T20I":
            return "T20I"
        else:
            return "Other"
            
    bbb_reg["comp_group"] = bbb_reg.apply(classify_comp, axis=1)
    
    # 5. Core cricket flags
    # Illegal balls (wides, overstep/no-ball, other)
    is_illegal = bbb_reg["extras_type"].isin(["wide", "Overstep", "other"])
    bbb_reg["is_legal_ball"] = (~is_illegal).astype(int)
    
    # Batter ball faced (wides do not count as ball faced, no-balls count)
    bbb_reg["is_batter_ball"] = (bbb_reg["extras_type"] != "wide").astype(int)
    bbb_reg["batter_runs"] = bbb_reg["runs"].fillna(0).astype(int)
    bbb_reg["is_batter_boundary"] = (bbb_reg["is_four"] | bbb_reg["is_six"]).astype(int)
    bbb_reg["is_batter_four"] = bbb_reg["is_four"].astype(int)
    bbb_reg["is_batter_six"] = bbb_reg["is_six"].astype(int)
    bbb_reg["is_batter_dot"] = ((bbb_reg["batter_runs"] == 0) & (bbb_reg["is_batter_ball"] == 1)).astype(int)
    
    # Batter dismissal (striker dismissed or non-striker dismissed)
    bbb_reg["is_striker_dismissed"] = (bbb_reg["is_wicket"] & (bbb_reg["dismissed_player_id"] == bbb_reg["striker_id"])).astype(int)
    bbb_reg["is_non_striker_dismissed"] = (bbb_reg["is_wicket"] & (bbb_reg["dismissed_player_id"] == bbb_reg["non_striker_id"])).astype(int)
    
    # Bowler metrics
    bowler_extras_mask = bbb_reg["extras_type"].isin(["wide", "Overstep", "other"])
    bowler_extra_runs = np.where(bowler_extras_mask, bbb_reg["extras1_runs"].fillna(0) + bbb_reg["extras_2_runs"].fillna(0), 0)
    bbb_reg["bowler_runs_conceded"] = bbb_reg["batter_runs"] + bowler_extra_runs
    
    # Bowler credited wickets
    bowler_wkt_types = ["Caught", "Bowled", "LBW", "Stump", "Hit Wicket"]
    bbb_reg["is_bowler_wicket"] = (bbb_reg["is_wicket"] & bbb_reg["dismissal_type"].isin(bowler_wkt_types)).astype(int)
    
    # Team runs on the ball
    bbb_reg["team_runs_ball"] = bbb_reg["batter_runs"] + bbb_reg["extras1_runs"].fillna(0) + bbb_reg["extras_2_runs"].fillna(0)
    bbb_reg["is_wicket_int"] = bbb_reg["is_wicket"].astype(int)
    
    # Bowler dot ball & boundary conceded
    bbb_reg["is_bowler_dot"] = ((bbb_reg["is_legal_ball"] == 1) & (bbb_reg["bowler_runs_conceded"] == 0)).astype(int)
    bbb_reg["is_bowler_boundary"] = (bbb_reg["is_four"] | bbb_reg["is_six"]).astype(int)
    
    # 6. Cumulative Pre-Delivery State (Strictly before each ball)
    grp = bbb_reg.groupby(["match_id", "innings"])
    bbb_reg["pre_team_runs"] = grp["team_runs_ball"].cumsum() - bbb_reg["team_runs_ball"]
    bbb_reg["pre_wickets"] = grp["is_wicket_int"].cumsum() - bbb_reg["is_wicket_int"]
    bbb_reg["pre_legal_balls"] = grp["is_legal_ball"].cumsum() - bbb_reg["is_legal_ball"]
    
    # Scheduled overs per innings
    def get_scheduled_overs(row):
        inn = row["innings"]
        if inn == 1:
            rev = row["first_inn_revised_overs"]
            if pd.notna(rev) and rev > 0:
                return float(rev)
            return 20.0
        else:
            rev2 = row["second_inn_revised_overs"]
            if pd.notna(rev2) and rev2 > 0:
                return float(rev2)
            rev1 = row["first_inn_revised_overs"]
            if pd.notna(rev1) and rev1 > 0:
                return float(rev1)
            return 20.0

    bbb_reg["scheduled_overs"] = bbb_reg.apply(get_scheduled_overs, axis=1)
    bbb_reg["total_legal_balls_scheduled"] = (bbb_reg["scheduled_overs"] * 6).astype(int)
    bbb_reg["legal_balls_remaining"] = np.maximum(0, bbb_reg["total_legal_balls_scheduled"] - bbb_reg["pre_legal_balls"])
    
    # Target for Innings 2
    inn1_totals = bbb_reg[bbb_reg["innings"] == 1].groupby("match_id")["team_runs_ball"].sum().to_dict()
    
    def calculate_target(row):
        if row["innings"] == 1:
            return np.nan
        rev_t = row["revised_target"]
        if pd.notna(rev_t) and rev_t > 0:
            return float(rev_t)
        m_id = row["match_id"]
        inn1_tot = inn1_totals.get(m_id, np.nan)
        if pd.notna(inn1_tot):
            return float(inn1_tot + 1)
        return np.nan
        
    bbb_reg["target"] = bbb_reg.apply(calculate_target, axis=1)
    bbb_reg["runs_required"] = np.where(bbb_reg["innings"] == 2, np.maximum(0, bbb_reg["target"] - bbb_reg["pre_team_runs"]), np.nan)
    
    # Required Run Rate before ball
    rrr_valid = (bbb_reg["innings"] == 2) & (bbb_reg["legal_balls_remaining"] > 0) & (bbb_reg["runs_required"] > 0)
    bbb_reg["rrr"] = np.where(rrr_valid, (bbb_reg["runs_required"] * 6.0) / bbb_reg["legal_balls_remaining"], 0.0)
    
    # 7. Pressure Situations Construction
    # Death phase definitions
    death_start_5 = np.maximum(1, np.round(bbb_reg["scheduled_overs"] - 4)).astype(int)
    death_start_4 = np.maximum(1, np.round(bbb_reg["scheduled_overs"] - 3)).astype(int)
    
    is_death_5 = bbb_reg["overid"] >= death_start_5
    is_death_4 = bbb_reg["overid"] >= death_start_4
    
    # RRR flags
    is_rrr_9 = (bbb_reg["innings"] == 2) & (bbb_reg["rrr"] >= 9.0) & (bbb_reg["runs_required"] > 0) & (bbb_reg["legal_balls_remaining"] > 0)
    is_rrr_8_5 = (bbb_reg["innings"] == 2) & (bbb_reg["rrr"] >= 8.5) & (bbb_reg["runs_required"] > 0) & (bbb_reg["legal_balls_remaining"] > 0)
    is_rrr_10 = (bbb_reg["innings"] == 2) & (bbb_reg["rrr"] >= 10.0) & (bbb_reg["runs_required"] > 0) & (bbb_reg["legal_balls_remaining"] > 0)
    is_rrr_12 = (bbb_reg["innings"] == 2) & (bbb_reg["rrr"] >= 12.0) & (bbb_reg["runs_required"] > 0) & (bbb_reg["legal_balls_remaining"] > 0)
    
    # Wicket thresholds
    is_wkt_5 = bbb_reg["pre_wickets"] >= 5
    is_wkt_6 = bbb_reg["pre_wickets"] >= 6
    is_wkt_7 = bbb_reg["pre_wickets"] >= 7
    
    # Scenarios:
    # Primary: RRR >= 9.0, Wickets >= 5, Death = Final 5 overs
    bbb_reg["press_primary"] = (is_death_5 | is_rrr_9 | is_wkt_5).astype(int)
    
    # Scenario A: RRR >= 8.5, Wickets >= 5, Death = Final 4 overs
    bbb_reg["press_scen_a"] = (is_death_4 | is_rrr_8_5 | is_wkt_5).astype(int)
    
    # Scenario B: RRR >= 10.0, Wickets >= 6, Death = Final 5 overs
    bbb_reg["press_scen_b"] = (is_death_5 | is_rrr_10 | is_wkt_6).astype(int)
    
    # Scenario C: RRR >= 12.0, Wickets >= 7, Death = Final 4 overs
    bbb_reg["press_scen_c"] = (is_death_4 | is_rrr_12 | is_wkt_7).astype(int)
    
    # Scenario D: RRR >= 9.0, Wickets >= 6, Death = Final 4 overs
    bbb_reg["press_scen_d"] = (is_death_4 | is_rrr_9 | is_wkt_6).astype(int)
    
    # Specific isolated pressure signals for sub-specialization
    bbb_reg["press_death_only"] = is_death_5.astype(int)
    bbb_reg["press_chase_only"] = is_rrr_9.astype(int)
    bbb_reg["press_wkt_only"] = is_wkt_5.astype(int)
    
    # Non-pressure baseline
    bbb_reg["baseline_primary"] = (bbb_reg["press_primary"] == 0).astype(int)
    
    # Print summary statistics
    print("\n--- PRESSURE CLASSIFICATION SUMMARY ---")
    print(f"Total regulation deliveries: {len(bbb_reg)}")
    print(f"Primary Pressure deliveries: {bbb_reg['press_primary'].sum()} ({bbb_reg['press_primary'].mean():.1%})")
    print(f"Baseline / Non-Pressure deliveries: {bbb_reg['baseline_primary'].sum()} ({bbb_reg['baseline_primary'].mean():.1%})")
    print(f"  - Death Overs (Final 5 ov): {bbb_reg['press_death_only'].sum()}")
    print(f"  - Chase Pressure (RRR >= 9.0): {bbb_reg['press_chase_only'].sum()}")
    print(f"  - Batting Collapse / Wicket Pressure (>= 5 down): {bbb_reg['press_wkt_only'].sum()}")
    print(f"Scenario A deliveries: {bbb_reg['press_scen_a'].sum()} ({bbb_reg['press_scen_a'].mean():.1%})")
    print(f"Scenario B deliveries: {bbb_reg['press_scen_b'].sum()} ({bbb_reg['press_scen_b'].mean():.1%})")
    print(f"Scenario C deliveries: {bbb_reg['press_scen_c'].sum()} ({bbb_reg['press_scen_c'].mean():.1%})")
    print(f"Scenario D deliveries: {bbb_reg['press_scen_d'].sum()} ({bbb_reg['press_scen_d'].mean():.1%})")
    
    # Save clean deliveries parquet
    out_path = os.path.join(data_dir, "clean_deliveries.parquet")
    bbb_reg.to_parquet(out_path, index=False)
    print(f"\nSaved processed deliveries to {out_path} ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    run_pressure_modeling()
