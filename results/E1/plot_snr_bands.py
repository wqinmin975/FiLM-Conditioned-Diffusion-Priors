"""Regenerate the FALCON Fig.1/Fig.2 SNR curves from the E1 aggregate CSVs.

Mean over seeds with a +/-1 std band (std columns written by the E1 pipeline).
Reads the nine per-method aggregate CSVs and writes:
  results/E1/figures/recon_vs_snr.png
  results/E1/figures/semantic_utility_vs_snr.png
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent
FIG_DIR = ROOT / "figures"
ORDER = [
    ("B1_DeepJSCC_agg.csv", "B1 DeepJSCC"),
    ("B2_SC_VAE_agg.csv", "B2 SC-VAE"),
    ("B3_GAN_SC_agg.csv", "B3 GAN-SC"),
    ("B4_DM_DeepJSCC_noCSI_agg.csv", "B4 Uncond. noCSI"),
    ("B5_FALCON_agg.csv", "B5 FALCON-style"),
    ("B6_Greedy_agg.csv", "B6 Greedy"),
    ("B7_DRL_only_agg.csv", "B7 DRL-only"),
    ("B8_MPC_only_agg.csv", "B8 MPC-only"),
    ("Ours_agg.csv", "Ours"),
]
FILES = {
    "B1_DeepJSCC_agg.csv": "B1_DeepJSCC/B1_DeepJSCC_agg.csv",
    "B2_SC_VAE_agg.csv": "B2_SC_VAE/B2_SC_VAE_agg.csv",
    "B3_GAN_SC_agg.csv": "B3_GAN_SC/B3_GAN_SC_agg.csv",
}


def plot(metric: str, out_name: str, ylabel: str, title: str) -> None:
    fig, ax = plt.subplots(figsize=(5.2, 3.4), dpi=300)
    for fname, label in ORDER:
        path = ROOT / FILES.get(fname, fname)
        df = pd.read_csv(path).sort_values("snr")
        x = df["snr"].to_numpy()
        y = df[metric].to_numpy()
        s = df[f"{metric}_std"].to_numpy()
        (line,) = ax.plot(x, y, marker="o", markersize=3.5, linewidth=1.4,
                          label=label)
        ax.fill_between(x, y - s, y + s, color=line.get_color(), alpha=0.16,
                        linewidth=0)
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel(ylabel)
    ax.set_xticks(sorted(pd.read_csv(ROOT / "Ours_agg.csv")["snr"].tolist()))
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=5.8, loc="lower right", framealpha=0.95)
    fig.tight_layout()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / out_name)
    plt.close(fig)
    print("wrote", FIG_DIR / out_name)


if __name__ == "__main__":
    plot("recon", "recon_vs_snr.png", "Reconstruction quality (Recon.)",
         "Reconstruction quality vs SNR (mean +/- 1 std, 3 seeds)")
    plot("semantic_utility", "semantic_utility_vs_snr.png",
         "Semantic utility", "Semantic utility vs SNR (mean +/- 1 std, 3 seeds)")