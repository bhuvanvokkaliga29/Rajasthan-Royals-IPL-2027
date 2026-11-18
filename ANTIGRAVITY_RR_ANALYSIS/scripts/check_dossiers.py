import pandas as pd
import json

bat = pd.read_csv('ANTIGRAVITY_RR_ANALYSIS/Batting_Rankings.csv')
bowl = pd.read_csv('ANTIGRAVITY_RR_ANALYSIS/Bowling_Rankings.csv')
with open('ANTIGRAVITY_RR_ANALYSIS/data/bootstrap_results.json') as f:
    boot = json.load(f)

print('=== TOP 10 BATTERS DOSSIER DATA ===')
for idx, r in bat.head(10).iterrows():
    pid = str(r['striker_id'])
    b_info = boot.get(pid, {})
    print(f"{r['overall_rank']}. {r['striker_name']} (ID: {r['striker_id']})")
    print(f"   Role: {r['inferred_role']} | Tier: {r['confidence_tier']}")
    print(f"   Press: {r['press_runs']} runs, {r['press_balls']} balls, SR {r['press_sr']:.2f}, Avg {r['press_average']:.2f}, Bnd {r['press_boundary_pct']:.2f}%, Dot {r['press_dot_pct']:.2f}%, DismRate {r['press_dismissal_rate']:.2f}%")
    print(f"   Base: {r['base_runs']} runs, {r['base_balls']} balls, SR {r['base_sr']:.2f}, Avg {r['base_average']:.2f}, Bnd {r['base_boundary_pct']:.2f}%")
    print(f"   Diff: SR {r['diff_sr']:+.2f}, Bnd {r['diff_boundary_pct']:+.2f}%, Dot {r['diff_dot_pct']:+.2f}%, Surv {r['diff_survival']:+.2f}%")
    print(f"   Score: Adj {r['final_adjusted_score']:.2f} (Raw {r['raw_composite_score']:.2f}) | IPL balls: {r['ipl_press_balls']}, T20I balls: {r['t20i_press_balls']}")
    print(f"   Bootstrap: SR 95% CI [{b_info.get('SR_CI_Lower', 'N/A')}, {b_info.get('SR_CI_Upper', 'N/A')}], Diff CI [{b_info.get('Diff_SR_CI_Lower', 'N/A')}, {b_info.get('Diff_SR_CI_Upper', 'N/A')}], Evidence: {b_info.get('Evidence_Level', 'N/A')}")

print('\n=== TOP 10 BOWLERS DOSSIER DATA ===')
for idx, r in bowl.head(10).iterrows():
    pid = str(r['bowler_id'])
    b_info = boot.get(pid, {})
    print(f"{r['overall_rank']}. {r['bowler_name']} (ID: {r['bowler_id']})")
    print(f"   Role: {r['inferred_role']} | Style: {r['bowling_type']} ({r['pace_or_spin']}) | Tier: {r['confidence_tier']}")
    print(f"   Press: {r['press_wickets']} wkts, {r['press_balls']} balls, Econ {r['press_economy']:.2f}, WktRate {r['press_wicket_rate']:.2f}%, Dot {r['press_dot_pct']:.2f}%, Bnd {r['press_boundary_pct']:.2f}%")
    print(f"   Base: {r['base_wickets']} wkts, {r['base_balls']} balls, Econ {r['base_economy']:.2f}, WktRate {r['base_wicket_rate']:.2f}%")
    print(f"   Diff: Econ {r['diff_economy']:+.2f}, WktRate {r['diff_wicket_rate']:+.2f}%, Dot {r['diff_dot_pct']:+.2f}%, BndSupp {r['diff_boundary_pct']:+.2f}%")
    print(f"   Score: Adj {r['final_adjusted_score']:.2f} (Raw {r['raw_composite_score']:.2f}) | IPL balls: {r['ipl_press_balls']}, T20I balls: {r['t20i_press_balls']}")
    print(f"   Bootstrap: Econ 95% CI [{b_info.get('Econ_CI_Lower', 'N/A')}, {b_info.get('Econ_CI_Upper', 'N/A')}], WktRate CI [{b_info.get('WktRate_CI_Lower', 'N/A')}, {b_info.get('WktRate_CI_Upper', 'N/A')}], Evidence: {b_info.get('Evidence_Level', 'N/A')}")

