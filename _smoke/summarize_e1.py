import pandas as pd, pathlib
d = pathlib.Path(r"D:\ace\falcon\results\E1")
for p in sorted(d.rglob("*_agg.csv")):
    df = pd.read_csv(p)
    m = df["method"].iloc[0]
    def g(k):
        return round(float(df[k].mean()), 3)
    print(f"{m:28s} acc={g('accuracy'):.3f} f1={g('f1'):.3f} recon={g('recon'):.3f} "
          f"util={g('semantic_utility'):.3f} psnr={g('psnr'):.2f}")
print("\n--- per-SNR dedicated baselines ---")
for sub in ["B1_DeepJSCC", "B2_SC_VAE", "B3_GAN_SC"]:
    p = d / sub / f"{sub}_agg.csv"
    if not p.exists():
        print("missing", p); continue
    df = pd.read_csv(p)
    for snr in [-5, 0, 10, 25]:
        r = df[df.snr == snr].iloc[0]
        print(sub, snr, f"acc={r['accuracy']:.3f} f1={r['f1']:.3f} recon={r['recon']:.3f} "
              f"util={r['semantic_utility']:.3f} psnr={r['psnr']:.2f}")
