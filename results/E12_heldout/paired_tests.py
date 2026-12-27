"""Paired tests (Ours vs every finished baseline) on E12 held-out results."""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.significance import compare_seed_level, compare, holm, load_csv  # noqa: E402

ROOT = Path(r"D:\ace\falcon\results\E12_heldout")
SEEDS = (42, 123, 7)
BASE_METHODS = ["B1_DeepJSCC", "B2_SC_VAE", "B3_GAN_SC", "B4_DM_DeepJSCC_noCSI",
                "B6_Greedy", "B7_DRL_only", "B8_MPC_only"]
METRICS = [("recon", "higher"), ("psnr", "higher"), ("semantic_utility", "higher"),
           ("accuracy", "higher"), ("balanced_acc", "higher"), ("f1", "higher"),
           ("range_mse", "lower"), ("null_mse", "lower"), ("prior_mmd", "lower")]

ours_dir = ROOT / "Ours"
ours_seeds = {s: str(ours_dir / f"Ours_seed{s}.csv") for s in SEEDS}
ours_agg = load_csv(ours_dir / "Ours_agg.csv")

available = []
for m in BASE_METHODS:
    d = ROOT / m
    if all((d / f"{m}_seed{s}.csv").exists() for s in SEEDS):
        available.append(m)
print("available baselines:", available)

out = {}
for metric, direction in METRICS:
    rows = []
    for m in available:
        d = ROOT / m
        bs = {s: str(d / f"{m}_seed{s}.csv") for s in SEEDS}
        r = compare_seed_level(ours_seeds, bs, metric, direction)
        r["baseline"] = m
        rows.append(r)
    adj = holm([r["p_value"] for r in rows])
    for r, ap in zip(rows, adj):
        r["p_adj"] = ap
        r["significant"] = bool(ap is not None and ap < 0.05)
    out[metric] = rows
    print(f"\n== {metric} (seed-level paired t, n=3; Holm over {len(rows)} baselines)")
    for r in rows:
        p = "None" if r["p_value"] is None else f"{r['p_value']:.4g}"
        pa = "None" if r["p_adj"] is None else f"{r['p_adj']:.4g}"
        print(f"  {r['baseline']:22s} ours={r['mean_ours']:+.4f} base={r['mean_base']:+.4f} "
              f"delta={r['delta']:+.4f} p={p} p_holm={pa} sig={r['significant']}")

json.dump(out, open(ROOT / "paired_tests_seedlevel.json", "w"), indent=2, default=str)
print("\nsaved", ROOT / "paired_tests_seedlevel.json")