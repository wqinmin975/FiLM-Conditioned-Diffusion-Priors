"""Aggregate per-seed held-out CSVs produced by run_e12_heldout.ps1.

For every method directory under E12_heldout, read ``{Method}_seed{seed}.csv``
(and ``{Method}_seed{seed}_nocsi_inf.csv``), and when all requested seeds are
present emit ``{Method}_agg.csv`` + ``{Method}.csv`` using the same
mean/std aggregation as ``lawn_semantic.evaluate``.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(r"D:\ace\falcon\results\E12_heldout")
SEEDS = (42, 123, 7)

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.evaluate import aggregate_seeds, write_csv  # noqa: E402
from lawn_semantic.significance import load_csv  # noqa: E402

STR_KEYS = {"method", "recall_per_class", "confusion_matrix"}


def _numeric(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        d = {}
        for k, v in r.items():
            if k in STR_KEYS or v in (None, ""):
                d[k] = v
                continue
            try:
                d[k] = float(v)
            except ValueError:
                d[k] = v
        out.append(d)
    return out


def main() -> None:
    pat = re.compile(r"^(?P<m>.+)_seed(?P<s>\d+)(?P<suf>_nocsi_inf)?\.csv$")
    groups: dict[tuple[pathlib.Path, str, str], dict[int, pathlib.Path]] = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name != "_tmp"):
        for f in d.glob("*_seed*.csv"):
            m = pat.match(f.name)
            if not m:
                continue
            key = (d, m.group("m"), m.group("suf") or "")
            groups.setdefault(key, {})[int(m.group("s"))] = f

    for (d, method, suf), seed_files in sorted(groups.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2])):
        if not all(s in seed_files for s in SEEDS):
            print(f"[aggregate] skip {d.name}/{method}{suf}: seeds={sorted(seed_files)}")
            continue
        rows_per_seed = [_numeric(load_csv(seed_files[s])) for s in SEEDS]
        agg = aggregate_seeds(rows_per_seed)
        write_csv(agg, str(d / f"{method}{suf}_agg.csv"))
        write_csv(agg, str(d / f"{method}{suf}.csv"))
        # Also write the canonical no-suffix name expected by report.py for Ours.
        print(f"[aggregate] wrote {d.name}/{method}{suf}_agg.csv ({len(agg)} rows)")


if __name__ == "__main__":
    main()