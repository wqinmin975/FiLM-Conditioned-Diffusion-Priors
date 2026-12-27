"""Paired tests (Ours vs held-out ablations A3-A5) on E12 held-out results.

Exploratory: n=3 seeds, Holm over the available ablations for each metric.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.significance import compare_seed_level, holm  # noqa: E402

ROOT = Path(r"D:\ace\falcon\results\E12_heldout")
SEEDS = (42, 123, 7)
ABL = ["A3_noSaliency", "A4_noDataConsistency", "A5_fixedSteps"]
METRICS = [("recon", "higher"), ("psnr", "higher"), ("semantic_utility", "higher"),
           ("balanced_acc", "higher"), ("range_mse", "lower"), ("null_mse", "lower")]

ours_seeds = {s: str(ROOT / "Ours" / f"Ours_seed{s}.csv") for s in SEEDS}
available = [m for m in ABL if all((ROOT / m / f"{m}_seed{s}.csv").exists() for s in SEEDS)]
print("available ablations:", available)

out = {}
for metric, direction in METRICS:
    rows = []
    for m in available:
        bs = {s: str(ROOT / m / f"{m}_seed{s}.csv") for s in SEEDS}
        r = compare_seed_level(ours_seeds, bs, metric, direction)
        r["ablation"] = m
        rows.append(r)
    adj = holm([r["p_value"] for r in rows])
    for r, ap in zip(rows, adj):
        r["p_adj"] = ap
        r["significant"] = bool(ap is not None and ap < 0.05)
    out[metric] = rows
    print(f"\n== {metric} (seed-level paired t, n=3; Holm over {len(rows)} ablations)")
    for r in rows:
        p = "None" if r["p_value"] is None else f"{r['p_value']:.4g}"
        pa = "None" if r["p_adj"] is None else f"{r['p_adj']:.4g}"
        print(f"  {r['ablation']:24s} ours={r['mean_ours']:+.4f} abl={r['mean_base']:+.4f} "
              f"delta={r['delta']:+.4f} p={p} p_holm={pa} sig={r['significant']}")

json.dump(out, open(ROOT / "ablation_tests_seedlevel.json", "w"), indent=2, default=str)
print("\nsaved", ROOT / "ablation_tests_seedlevel.json")