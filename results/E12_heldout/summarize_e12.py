"""Summarise E12 held-out per-seed CSVs for manuscript backfill.

Prints, per method: seed-averaged mean over the SNR sweep (mean and std across
the three seeds) for the main metrics, plus per-SNR rows for a selected method.
"""
from __future__ import annotations

import csv
import pathlib
import re
import statistics as st
import sys

ROOT = pathlib.Path(r"D:\ace\falcon\results\E12_heldout")
SEEDS = (42, 123, 7)
METRICS = ["recon", "psnr", "semantic_utility", "accuracy", "balanced_acc", "f1",
           "range_mse", "null_mse", "prior_mmd", "kappa_proxy", "power", "bandwidth", "compute"]


def load(path: pathlib.Path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def method_table():
    pat = re.compile(r"^(?P<m>.+)_seed(?P<s>\d+)\.csv$")
    groups: dict[str, dict[int, pathlib.Path]] = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir()):
        for f in d.glob("*_seed*.csv"):
            m = pat.match(f.name)
            if m:
                groups.setdefault(m.group("m"), {})[int(m.group("s"))] = f
    print(f"{'method':24s} " + " ".join(f"{k:>16s}" for k in METRICS[:6]))
    for meth in sorted(groups):
        seeds = sorted(groups[meth])
        if not all(s in groups[meth] for s in SEEDS):
            continue
        stats = {}
        for k in METRICS:
            vals = []
            for s in SEEDS:
                rows = load(groups[meth][s])
                vals.append(st.fmean(fnum(r[k]) for r in rows))
            stats[k] = (st.fmean(vals), st.stdev(vals) if len(vals) > 1 else 0.0)
        line = f"{meth:24s} " + " ".join(
            f"{stats[k][0]:8.4f}±{stats[k][1]:<6.4f}" for k in METRICS[:6])
        print(line)
        print(f"{'':24s} " + " ".join(f"{k}={stats[k][0]:.4f}±{stats[k][1]:.4f}" for k in METRICS[6:]))
    return groups


def snr_rows(method: str):
    pat = re.compile(rf"^{re.escape(method)}_seed(?P<s>\d+)\.csv$")
    files = []
    for d in ROOT.iterdir():
        if d.is_dir():
            for f in d.glob(f"{method}_seed*.csv"):
                mm = pat.match(f.name)
                if mm:
                    files.append((int(mm.group("s")), f))
    files = sorted(files)
    if not files:
        print(f"no files for {method}")
        return
    print(f"\nPer-SNR for {method} (mean over seeds ± std across seeds):")
    by_snr = {}
    for s, f in files:
        for r in load(f):
            by_snr.setdefault(fnum(r["snr"]), {}).setdefault(s, r)
    print(f"{'snr':>5s} " + " ".join(f"{k:>15s}" for k in ["recon", "psnr", "utility", "range_mse", "null_mse", "kappa_proxy", "kept_ratio"]))
    for snr in sorted(by_snr):
        cells = []
        for k in ["recon", "psnr", "semantic_utility", "range_mse", "null_mse", "kappa_proxy", "kept_ratio"]:
            vals = [fnum(by_snr[snr][s][k]) for s in sorted(by_snr[snr])]
            cells.append(f"{st.fmean(vals):8.4f}±{st.stdev(vals) if len(vals) > 1 else 0:5.4f}")
        print(f"{snr:5.0f} " + " ".join(cells))


if __name__ == "__main__":
    which = sys.argv[1:] or ["Ours"]
    method_table()
    for m in which:
        snr_rows(m)