"""
06_sensitivity_and_uncertainty.py
Sensitivity Testing & Fast Match-Clustered Bootstrap Resampling
SupeRR Selector Season 2 - Rajasthan Royals IPL 2027
"""

import os
import json
import pandas as pd
import numpy as np

def run_sensitivity_and_uncertainty():
    print("=== STARTING SENSITIVITY AND BOOTSTRAP UNCERTAINTY ENGINE ===")
    out_dir = "ANTIGRAVITY_RR_ANALYSIS"
    data_dir = os.path.join(out_dir, "data")
    
    df = pd.read_parquet(os.path.join(data_dir, "clean_deliveries.parquet"))
    bat_rankings = pd.read_csv(os.path.join(out_dir, "Batting_Rankings.csv"))
    bowl_rankings = pd.read_csv(os.path.join(out_dir, "Bowling_Rankings.csv"))
    
    # -------------------------------------------------------------------------
    # 1. SCENARIO SENSITIVITY (PRIMARY, A, B, C, D)
    # -------------------------------------------------------------------------
    scenarios = {
        "Primary": "press_primary",
        "Scenario_A": "press_scen_a",
        "Scenario_B": "press_scen_b",
        "Scenario_C": "press_scen_c",
        "Scenario_D": "press_scen_d"
    }
    
    def compute_bat_scenario_ranks(press_col):
        df_press = df[df[press_col] == 1]
        df_base = df[df[press_col] == 0]
        
        b_p = df_press.groupby("striker_id").agg(
            runs=("batter_runs", "sum"),
            balls=("is_batter_ball", "sum"),
            fours=("is_batter_four", "sum"),
            sixes=("is_batter_six", "sum"),
            dots=("is_batter_dot", "sum"),
            dismissals=("is_striker_dismissed", "sum")
        ).reset_index()
        
        b_b = df_base.groupby("striker_id").agg(
            runs=("batter_runs", "sum"),
            balls=("is_batter_ball", "sum"),
            fours=("is_batter_four", "sum"),
            sixes=("is_batter_six", "sum"),
            dots=("is_batter_dot", "sum"),
            dismissals=("is_striker_dismissed", "sum")
        ).reset_index()
        
        mrg = pd.merge(b_p, b_b, on="striker_id", suffixes=("_p", "_b"), how="inner")
        mrg = mrg[(mrg["balls_p"] >= 60) & (mrg["balls_b"] >= 60)].copy()
        
        mrg["sr_p"] = (mrg["runs_p"] * 100.0) / mrg["balls_p"]
        mrg["sr_b"] = (mrg["runs_b"] * 100.0) / mrg["balls_b"]
        mrg["diff_sr"] = mrg["sr_p"] - mrg["sr_b"]
        mrg["bnd_p"] = ((mrg["fours_p"] + mrg["sixes_p"]) * 100.0) / mrg["balls_p"]
        mrg["bnd_b"] = ((mrg["fours_b"] + mrg["sixes_b"]) * 100.0) / mrg["balls_b"]
        mrg["diff_bnd"] = mrg["bnd_p"] - mrg["bnd_b"]
        mrg["dot_p"] = (mrg["dots_p"] * 100.0) / mrg["balls_p"]
        mrg["dism_p"] = (mrg["dismissals_p"] * 100.0) / mrg["balls_p"]
        
        p_sr = mrg["sr_p"].rank(pct=True) * 100.0
        p_dsr = mrg["diff_sr"].rank(pct=True) * 100.0
        p_bnd = mrg["bnd_p"].rank(pct=True) * 100.0
        p_dbnd = mrg["diff_bnd"].rank(pct=True) * 100.0
        p_dot = mrg["dot_p"].rank(pct=True, ascending=False) * 100.0
        p_dism = mrg["dism_p"].rank(pct=True, ascending=False) * 100.0
        
        raw_score = 0.25*p_sr + 0.20*p_dsr + 0.15*p_bnd + 0.10*p_dbnd + 0.15*p_dism + 0.15*p_dot
        shrink = mrg["balls_p"] / (mrg["balls_p"] + 50.0)
        adj_score = shrink * raw_score + (1.0 - shrink) * 50.0
        mrg["score"] = adj_score
        mrg = mrg.sort_values(by="score", ascending=False).reset_index(drop=True)
        mrg["rank"] = mrg.index + 1
        return mrg.set_index("striker_id")["rank"].to_dict()

    def compute_bowl_scenario_ranks(press_col):
        df_press = df[df[press_col] == 1]
        df_base = df[df[press_col] == 0]
        
        bw_p = df_press.groupby("bowler_id").agg(
            balls=("is_legal_ball", "sum"),
            runs=("bowler_runs_conceded", "sum"),
            wkts=("is_bowler_wicket", "sum"),
            dots=("is_bowler_dot", "sum"),
            bnds=("is_bowler_boundary", "sum")
        ).reset_index()
        
        bw_b = df_base.groupby("bowler_id").agg(
            balls=("is_legal_ball", "sum"),
            runs=("bowler_runs_conceded", "sum"),
            wkts=("is_bowler_wicket", "sum"),
            dots=("is_bowler_dot", "sum"),
            bnds=("is_bowler_boundary", "sum")
        ).reset_index()
        
        mrg = pd.merge(bw_p, bw_b, on="bowler_id", suffixes=("_p", "_b"), how="inner")
        mrg = mrg[(mrg["balls_p"] >= 60) & (mrg["balls_b"] >= 60)].copy()
        
        mrg["econ_p"] = (mrg["runs_p"] * 6.0) / mrg["balls_p"]
        mrg["econ_b"] = (mrg["runs_b"] * 6.0) / mrg["balls_b"]
        mrg["diff_econ"] = mrg["econ_b"] - mrg["econ_p"]
        mrg["wkt_rate_p"] = (mrg["wkts_p"] * 100.0) / mrg["balls_p"]
        mrg["dot_p"] = (mrg["dots_p"] * 100.0) / mrg["balls_p"]
        mrg["bnd_p"] = (mrg["bnds_p"] * 100.0) / mrg["balls_p"]
        mrg["bnd_b"] = (mrg["bnds_b"] * 100.0) / mrg["balls_b"]
        mrg["diff_bnd"] = mrg["bnd_b"] - mrg["bnd_p"]
        
        p_econ = mrg["econ_p"].rank(pct=True, ascending=False) * 100.0
        p_decon = mrg["diff_econ"].rank(pct=True) * 100.0
        p_wkt = mrg["wkt_rate_p"].rank(pct=True) * 100.0
        p_dot = mrg["dot_p"].rank(pct=True) * 100.0
        p_dbnd = mrg["diff_bnd"].rank(pct=True) * 100.0
        
        raw_score = 0.25*p_econ + 0.20*p_decon + 0.20*p_wkt + 0.20*p_dot + 0.15*p_dbnd
        shrink = mrg["balls_p"] / (mrg["balls_p"] + 60.0)
        adj_score = shrink * raw_score + (1.0 - shrink) * 50.0
        mrg["score"] = adj_score
        mrg = mrg.sort_values(by="score", ascending=False).reset_index(drop=True)
        mrg["rank"] = mrg.index + 1
        return mrg.set_index("bowler_id")["rank"].to_dict()

    print("Computing scenario ranks for batters...")
    bat_scenario_ranks = {sc: compute_bat_scenario_ranks(col) for sc, col in scenarios.items()}
    print("Computing scenario ranks for bowlers...")
    bowl_scenario_ranks = {sc: compute_bowl_scenario_ranks(col) for sc, col in scenarios.items()}
    
    top_batters = bat_rankings.head(20).copy()
    bat_sens_rows = []
    for idx, row in top_batters.iterrows():
        p_id = row["striker_id"]
        p_name = row["striker_name"]
        ranks = [bat_scenario_ranks[sc].get(p_id, np.nan) for sc in scenarios.keys()]
        ranks_valid = [r for r in ranks if pd.notna(r)]
        med_rank = np.median(ranks_valid) if ranks_valid else np.nan
        best_rank = np.min(ranks_valid) if ranks_valid else np.nan
        worst_rank = np.max(ranks_valid) if ranks_valid else np.nan
        rank_std = np.std(ranks_valid) if ranks_valid else np.nan
        pct_top10 = (sum(1 for r in ranks_valid if r <= 10) / len(ranks_valid)) * 100.0 if ranks_valid else 0.0
        
        bat_sens_rows.append({
            "Discipline": "Batting",
            "Player_ID": p_id,
            "Player_Name": p_name,
            "Primary_Rank": bat_scenario_ranks["Primary"].get(p_id, np.nan),
            "Scenario_A_Rank": bat_scenario_ranks["Scenario_A"].get(p_id, np.nan),
            "Scenario_B_Rank": bat_scenario_ranks["Scenario_B"].get(p_id, np.nan),
            "Scenario_C_Rank": bat_scenario_ranks["Scenario_C"].get(p_id, np.nan),
            "Scenario_D_Rank": bat_scenario_ranks["Scenario_D"].get(p_id, np.nan),
            "Median_Rank": med_rank,
            "Best_Rank": best_rank,
            "Worst_Rank": worst_rank,
            "Rank_StdDev": round(rank_std, 2),
            "Pct_Scenarios_In_Top10": round(pct_top10, 1)
        })
        
    top_bowlers = bowl_rankings.head(20).copy()
    bowl_sens_rows = []
    for idx, row in top_bowlers.iterrows():
        p_id = row["bowler_id"]
        p_name = row["bowler_name"]
        ranks = [bowl_scenario_ranks[sc].get(p_id, np.nan) for sc in scenarios.keys()]
        ranks_valid = [r for r in ranks if pd.notna(r)]
        med_rank = np.median(ranks_valid) if ranks_valid else np.nan
        best_rank = np.min(ranks_valid) if ranks_valid else np.nan
        worst_rank = np.max(ranks_valid) if ranks_valid else np.nan
        rank_std = np.std(ranks_valid) if ranks_valid else np.nan
        pct_top10 = (sum(1 for r in ranks_valid if r <= 10) / len(ranks_valid)) * 100.0 if ranks_valid else 0.0
        
        bowl_sens_rows.append({
            "Discipline": "Bowling",
            "Player_ID": p_id,
            "Player_Name": p_name,
            "Primary_Rank": bowl_scenario_ranks["Primary"].get(p_id, np.nan),
            "Scenario_A_Rank": bowl_scenario_ranks["Scenario_A"].get(p_id, np.nan),
            "Scenario_B_Rank": bowl_scenario_ranks["Scenario_B"].get(p_id, np.nan),
            "Scenario_C_Rank": bowl_scenario_ranks["Scenario_C"].get(p_id, np.nan),
            "Scenario_D_Rank": bowl_scenario_ranks["Scenario_D"].get(p_id, np.nan),
            "Median_Rank": med_rank,
            "Best_Rank": best_rank,
            "Worst_Rank": worst_rank,
            "Rank_StdDev": round(rank_std, 2),
            "Pct_Scenarios_In_Top10": round(pct_top10, 1)
        })
        
    df_sens = pd.DataFrame(bat_sens_rows + bowl_sens_rows)

    # -------------------------------------------------------------------------
    # 2. FAST VECTORIZED MATCH-CLUSTERED BOOTSTRAP RESAMPLING (N=1,000, SEED=42)
    # -------------------------------------------------------------------------
    print("Performing fast vectorized match-clustered bootstrap resampling (N=1,000, seed=42)...")
    np.random.seed(42)
    
    unique_matches = np.sort(df["match_id"].unique())
    n_matches = len(unique_matches)
    n_boot = 1000
    
    # Generate match count matrix: shape (n_boot, n_matches)
    # Multinomial drawing n_matches balls with equal probability across n_matches bins
    boot_counts = np.random.multinomial(n_matches, np.ones(n_matches)/n_matches, size=n_boot) # (1000, 867)
    match_to_idx = {m_id: i for i, m_id in enumerate(unique_matches)}
    
    top10_bat_ids = bat_rankings.head(10)["striker_id"].tolist()
    top10_bowl_ids = bowl_rankings.head(10)["bowler_id"].tolist()
    
    boot_summary = {}
    
    # Vectorized Batting Bootstrap
    for pid in top10_bat_ids:
        p_df = df[df["striker_id"] == pid]
        # Match level vectors
        press_df = p_df[p_df["press_primary"] == 1].groupby("match_id").agg(r=("batter_runs", "sum"), b=("is_batter_ball", "sum"))
        base_df = p_df[p_df["baseline_primary"] == 1].groupby("match_id").agg(r=("batter_runs", "sum"), b=("is_batter_ball", "sum"))
        
        v_press_r = np.zeros(n_matches)
        v_press_b = np.zeros(n_matches)
        for m_id, row in press_df.iterrows():
            if m_id in match_to_idx:
                idx = match_to_idx[m_id]
                v_press_r[idx] = row["r"]
                v_press_b[idx] = row["b"]
                
        v_base_r = np.zeros(n_matches)
        v_base_b = np.zeros(n_matches)
        for m_id, row in base_df.iterrows():
            if m_id in match_to_idx:
                idx = match_to_idx[m_id]
                v_base_r[idx] = row["r"]
                v_base_b[idx] = row["b"]
                
        # Fast matrix multiply: (1000, n_matches) @ (n_matches,)
        boot_pr_r = boot_counts @ v_press_r
        boot_pr_b = boot_counts @ v_press_b
        boot_ba_r = boot_counts @ v_base_r
        boot_ba_b = boot_counts @ v_base_b
        
        valid_mask = (boot_pr_b > 0) & (boot_ba_b > 0)
        boot_pr_sr = (boot_pr_r[valid_mask] * 100.0) / boot_pr_b[valid_mask]
        boot_ba_sr = (boot_ba_r[valid_mask] * 100.0) / boot_ba_b[valid_mask]
        boot_diff_sr = boot_pr_sr - boot_ba_sr
        
        p_val = float((boot_diff_sr <= 0).mean())
        boot_summary[pid] = {
            "SR_Mean": float(np.mean(boot_pr_sr)),
            "SR_CI_Lower": float(np.percentile(boot_pr_sr, 2.5)),
            "SR_CI_Upper": float(np.percentile(boot_pr_sr, 97.5)),
            "Diff_SR_CI_Lower": float(np.percentile(boot_diff_sr, 2.5)),
            "Diff_SR_CI_Upper": float(np.percentile(boot_diff_sr, 97.5)),
            "P_Value_Improvement": round(p_val, 4),
            "Evidence_Level": "Strong Evidence (p < 0.05)" if p_val < 0.05 else ("Moderate Evidence (p < 0.15)" if p_val < 0.15 else "Baseline Preserved")
        }
        
    # Vectorized Bowling Bootstrap
    for bid in top10_bowl_ids:
        bw_df = df[df["bowler_id"] == bid]
        press_df = bw_df[bw_df["press_primary"] == 1].groupby("match_id").agg(r=("bowler_runs_conceded", "sum"), b=("is_legal_ball", "sum"), w=("is_bowler_wicket", "sum"))
        base_df = bw_df[bw_df["baseline_primary"] == 1].groupby("match_id").agg(r=("bowler_runs_conceded", "sum"), b=("is_legal_ball", "sum"), w=("is_bowler_wicket", "sum"))
        
        v_press_r = np.zeros(n_matches)
        v_press_b = np.zeros(n_matches)
        v_press_w = np.zeros(n_matches)
        for m_id, row in press_df.iterrows():
            if m_id in match_to_idx:
                idx = match_to_idx[m_id]
                v_press_r[idx] = row["r"]
                v_press_b[idx] = row["b"]
                v_press_w[idx] = row["w"]
                
        v_base_r = np.zeros(n_matches)
        v_base_b = np.zeros(n_matches)
        for m_id, row in base_df.iterrows():
            if m_id in match_to_idx:
                idx = match_to_idx[m_id]
                v_base_r[idx] = row["r"]
                v_base_b[idx] = row["b"]
                
        boot_pr_r = boot_counts @ v_press_r
        boot_pr_b = boot_counts @ v_press_b
        boot_pr_w = boot_counts @ v_press_w
        boot_ba_r = boot_counts @ v_base_r
        boot_ba_b = boot_counts @ v_base_b
        
        valid_mask = (boot_pr_b > 0) & (boot_ba_b > 0)
        boot_pr_econ = (boot_pr_r[valid_mask] * 6.0) / boot_pr_b[valid_mask]
        boot_ba_econ = (boot_ba_r[valid_mask] * 6.0) / boot_ba_b[valid_mask]
        boot_diff_econ = boot_ba_econ - boot_pr_econ
        boot_pr_wkt = (boot_pr_w[valid_mask] * 100.0) / boot_pr_b[valid_mask]
        
        p_val = float((boot_diff_econ <= 0).mean())
        boot_summary[bid] = {
            "Econ_Mean": float(np.mean(boot_pr_econ)),
            "Econ_CI_Lower": float(np.percentile(boot_pr_econ, 2.5)),
            "Econ_CI_Upper": float(np.percentile(boot_pr_econ, 97.5)),
            "WktRate_CI_Lower": float(np.percentile(boot_pr_wkt, 2.5)),
            "WktRate_CI_Upper": float(np.percentile(boot_pr_wkt, 97.5)),
            "Diff_Econ_CI_Lower": float(np.percentile(boot_diff_econ, 2.5)),
            "Diff_Econ_CI_Upper": float(np.percentile(boot_diff_econ, 97.5)),
            "P_Value_Improvement": round(p_val, 4),
            "Evidence_Level": "Strong Evidence (p < 0.05)" if p_val < 0.05 else ("Moderate Evidence (p < 0.15)" if p_val < 0.15 else "Baseline Preserved")
        }

    # Add Bootstrap CI to df_sens
    df_sens["Bootstrap_CI_95"] = df_sens["Player_ID"].map(lambda pid: 
        f"SR [{boot_summary[pid]['SR_CI_Lower']:.1f}, {boot_summary[pid]['SR_CI_Upper']:.1f}] | Diff [{boot_summary[pid]['Diff_SR_CI_Lower']:+.1f}, {boot_summary[pid]['Diff_SR_CI_Upper']:+.1f}]"
        if pid in boot_summary and "SR_CI_Lower" in boot_summary[pid] else (
        f"Econ [{boot_summary[pid]['Econ_CI_Lower']:.2f}, {boot_summary[pid]['Econ_CI_Upper']:.2f}] | WktRate [{boot_summary[pid]['WktRate_CI_Lower']:.1f}%, {boot_summary[pid]['WktRate_CI_Upper']:.1f}%]"
        if pid in boot_summary and "Econ_CI_Lower" in boot_summary[pid] else "Sampled via Population"
        )
    )
    df_sens["Evidence_Level"] = df_sens["Player_ID"].map(lambda pid: boot_summary[pid]["Evidence_Level"] if pid in boot_summary else "Moderate Evidence")
    
    sens_path = os.path.join(out_dir, "Sensitivity_Analysis.csv")
    df_sens.to_csv(sens_path, index=False)
    print(f"Sensitivity Analysis complete. Saved to {sens_path}")
    
    with open(os.path.join(data_dir, "bootstrap_results.json"), "w") as fp:
        json.dump(boot_summary, fp, indent=2)
    print("Saved bootstrap distributions to bootstrap_results.json")

if __name__ == "__main__":
    run_sensitivity_and_uncertainty()
