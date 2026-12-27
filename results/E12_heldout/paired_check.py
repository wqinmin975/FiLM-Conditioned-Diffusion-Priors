import csv
import statistics as st
from pathlib import Path

base = Path(r"D:\ace\falcon\results\E12_heldout\Ours")
for suf in ["", "_nocsi_inf"]:
    print("==", suf or "conditioned")
    for s in [42, 123, 7]:
        rows = list(csv.DictReader(open(base / f"Ours_seed{s}{suf}.csv")))
        print(s, " ".join(f"{float(r['recon']):.4f}" for r in rows),
              "| psnr", " ".join(f"{float(r['psnr']):.2f}" for r in rows))
for s in [42, 123, 7]:
    a = list(csv.DictReader(open(base / f"Ours_seed{s}.csv")))
    b = list(csv.DictReader(open(base / f"Ours_seed{s}_nocsi_inf.csv")))
    print("seed", s,
          "d_recon=", [round(float(x["recon"]) - float(y["recon"]), 4) for x, y in zip(a, b)],
          "d_psnr=", [round(float(x["psnr"]) - float(y["psnr"]), 3) for x, y in zip(a, b)])

# mean over SNR per seed
for suf in ["", "_nocsi_inf"]:
    means = []
    for s in [42, 123, 7]:
        rows = list(csv.DictReader(open(base / f"Ours_seed{s}{suf}.csv")))
        means.append((st.fmean(float(r["recon"]) for r in rows), st.fmean(float(r["psnr"]) for r in rows)))
    print(suf or "cond", "recon mean±std:", round(st.fmean(m[0] for m in means), 4), round(st.stdev(m[0] for m in means), 4),
          "psnr:", round(st.fmean(m[1] for m in means), 3), round(st.stdev(m[1] for m in means), 3))