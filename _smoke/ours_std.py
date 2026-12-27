import pandas as pd
p = r"D:\ace\falcon\results\E1\Ours_agg.csv"
df = pd.read_csv(p)
for snr in [-5,0,5,10,15,20,25]:
    r = df[df.snr==snr].iloc[0]
    print(snr,
          f"acc={r['accuracy']:.3f}±{r['accuracy_std']:.3f}",
          f"f1={r['f1']:.3f}±{r['f1_std']:.3f}",
          f"recon={r['recon']:.3f}±{r['recon_std']:.3f}",
          f"util={r['semantic_utility']:.3f}±{r['semantic_utility_std']:.3f}",
          f"psnr={r['psnr']:.2f}±{r['psnr_std']:.2f}")
