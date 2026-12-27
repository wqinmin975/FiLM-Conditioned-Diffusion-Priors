"""Conditioning-gain test for E12 held-out: Ours (conditioned) vs Ours_nocsi_inf."""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.significance import compare, compare_seed_level, load_csv  # noqa: E402

base = Path(r"D:\ace\falcon\results\E12_heldout\Ours")
ours_csv = base / "Ours_agg.csv"
nocsi_csv = base / "Ours_nocsi_inf_agg.csv"
ours_seeds = {s: str(base / f"Ours_seed{s}.csv") for s in (42, 123, 7)}
nocsi_seeds = {s: str(base / f"Ours_seed{s}_nocsi_inf.csv") for s in (42, 123, 7)}

for metric, direction in [("recon", "higher"), ("psnr", "higher"), ("range_mse", "lower"),
                          ("null_mse", "lower"), ("prior_mmd", "lower"), ("accuracy", "higher")]:
    r_snr = compare(load_csv(ours_csv), load_csv(nocsi_csv), metric, direction)
    r_seed = compare_seed_level(ours_seeds, nocsi_seeds, metric, direction)
    print(f"{metric:10s} SNR-level: delta={r_snr['delta']:+.4f} p={r_snr['p_value']:.4g} test={r_snr['test']} | "
          f"seed-level: delta={r_seed['delta']:+.4f} p={r_seed['p_value']:.4g} n={r_seed['n']}")