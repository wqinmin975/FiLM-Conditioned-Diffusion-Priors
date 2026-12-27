"""Regenerate Fig.1/Fig.2 SNR curves from the E12 held-out aggregate CSVs.

Mean over 3 seeds with a +/-1 std band (std columns written by aggregate_e12).
Writes:
  results/E12_heldout/figures/recon_vs_snr.png
  results/E12_heldout/figures/semantic_utility_vs_snr.png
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
    ("B1_DeepJSCC", "B1 DeepJSCC"),
    ("B2_SC_VAE", "B2 SC-VAE"),
    ("B3_GAN_SC", "B3 GAN-SC"),
    ("B4_DM_DeepJSCC_noCSI", "B4 Uncond. noCSI"),
    ("B6_Greedy", "B6 Greedy"),
    ("B7_DRL_only", "B7 DRL-only"),
    ("B8_MPC_only", "B8 MPC-only"),
    ("Ours", "Ours"),
]


def plot(metric: str, out_name: str, ylabel: str, title: str) -> None:
    fig, ax = plt.subplots(figsize=(5.3, 3.9), dpi=300)
    for method, label in ORDER:
        path = ROOT / method / f"{method}_agg.csv"
        if not path.exists():
            print("missing", path)
            continue
        df = pd.read_csv(path).sort_values("snr")
        x = df["snr"].to_numpy()
        y = df[metric].to_numpy()
        s = df[f"{metric}_std"].to_numpy()
        (line,) = ax.plot(x, y, marker="o", markersize=3.0, linewidth=1.2,
                          label=label, alpha=0.9)
        ax.fill_between(x, y - s, y + s, color=line.get_color(), alpha=0.10,
                        linewidth=0)
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel(ylabel)
    ours = pd.read_csv(ROOT / "Ours" / "Ours_agg.csv")
    ax.set_xticks(sorted(ours["snr"].tolist()))
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=5.6, loc="upper center", bbox_to_anchor=(0.5, -0.22),
              ncol=4, frameon=False, handlelength=1.6, columnspacing=1.0)
    fig.tight_layout()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / out_name, bbox_inches="tight")
    plt.close(fig)
    print("wrote", FIG_DIR / out_name)


if __name__ == "__main__":
    plot("recon", "recon_vs_snr.png", "Reconstruction quality (Recon.)",
         "Held-out reconstruction quality vs SNR (mean +/- 1 std, 3 seeds)")
    plot("semantic_utility", "semantic_utility_vs_snr.png",
         "Semantic utility", "Held-out semantic utility vs SNR (mean +/- 1 std, 3 seeds)")