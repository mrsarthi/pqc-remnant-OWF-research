#!/usr/bin/env python3
"""Summarize paired reverse-tree and fixed-point-basin audits for Step 4."""
from pathlib import Path
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent
ORBIT_FILES = [
    BASE / "step4_orbit_target_reverse_n2_ell9.csv",
    BASE / "step4_orbit_target_reverse_n3_ell6.csv",
]
BASIN_FILES = [
    BASE / "step4_fixedpoint_basin_n2_ell9_100.csv",
    BASE / "step4_fixedpoint_basin_n3_ell6_100.csv",
]

orbit_rows = []
for path in ORBIT_FILES:
    df = pd.read_csv(path)
    config = f"n={int(df.n.iloc[0])}, ell={int(df.ell.iloc[0])}, k={int(df.k.iloc[0])}"
    for stage in sorted(df.orbit_stage.unique()):
        for depth in sorted(df.reverse_depth.unique()):
            sub = df[(df.orbit_stage == stage) & (df.reverse_depth == depth)]
            wide = sub.pivot(index="rep", columns="kind", values="reverse_ball_size")
            diff = wide["candidate"] - wide["random_control"]
            ci = stats.t.interval(0.95, len(diff)-1, loc=diff.mean(), scale=stats.sem(diff))
            orbit_rows.append({
                "configuration": config,
                "orbit_stage": int(stage),
                "reverse_depth": int(depth),
                "replicates": len(diff),
                "candidate_mean": wide["candidate"].mean(),
                "control_mean": wide["random_control"].mean(),
                "ratio": wide["candidate"].mean()/wide["random_control"].mean(),
                "paired_difference": diff.mean(),
                "ci95_low": ci[0],
                "ci95_high": ci[1],
                "paired_t_p": stats.ttest_rel(wide["candidate"], wide["random_control"]).pvalue,
            })
pd.DataFrame(orbit_rows).to_csv(BASE / "step4_orbit_target_reverse_summary.csv", index=False)

basin_rows = []
for path in BASIN_FILES:
    df = pd.read_csv(path)
    config = f"n={int(df.n.iloc[0])}, ell={int(df.ell.iloc[0])}, k={int(df.k.iloc[0])}"
    for metric in ["basin0", "depth0", "indegree_zero", "max_reverse_width_zero",
                   "fixed_points", "cycle_count", "max_cycle_length", "max_basin"]:
        wide = df.pivot(index="rep", columns="kind", values=metric)
        diff = wide["candidate"] - wide["random_control"]
        p = stats.wilcoxon(wide["candidate"], wide["random_control"], zero_method="wilcox").pvalue
        basin_rows.append({
            "configuration": config,
            "metric": metric,
            "replicates": len(diff),
            "candidate_mean": wide["candidate"].mean(),
            "control_mean": wide["random_control"].mean(),
            "candidate_median": wide["candidate"].median(),
            "control_median": wide["random_control"].median(),
            "candidate_q90": wide["candidate"].quantile(0.9),
            "control_q90": wide["random_control"].quantile(0.9),
            "paired_median_difference": diff.median(),
            "positive_pairs": int((diff > 0).sum()),
            "negative_pairs": int((diff < 0).sum()),
            "ties": int((diff == 0).sum()),
            "wilcoxon_p": p,
        })
pd.DataFrame(basin_rows).to_csv(BASE / "step4_fixedpoint_basin_summary.csv", index=False)
print("Wrote reverse-graph summary CSVs.")
