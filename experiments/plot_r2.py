"""Regenerate Figures 2, 3, 3b and 4 from the R2 patient-level runs.

Usage: python plot_r2.py <results_dir> <figures_dir> [seed]
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RESULTS = sys.argv[1] if len(sys.argv) > 1 else "../resultados"
FIGDIR = sys.argv[2] if len(sys.argv) > 2 else "../artigo/figures"
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42

COLORS = {
    "proposed": "#1f6f78",
    "pki": "#d98c2b",
    "reputation": "#7b4fa0",
    "baseline": "#b03a2e",
}
LABELS = {
    "proposed": "Proposed (on-chain identity gate)",
    "pki": "PKI (off-chain identity gate)",
    "reputation": "Reputation (reactive trust score)",
    "baseline": "Baseline (no defense)",
}
STYLES = {
    "proposed": "-",
    "pki": (0, (1, 1.6)),
    "reputation": (0, (5, 2)),
    "baseline": (0, (6, 2, 1.5, 2)),
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 13,
    "legend.fontsize": 11,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.7,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 200,
})


def load(cfg, seed=SEED):
    return pd.read_csv(os.path.join(RESULTS, f"s{seed}_{cfg}.csv"))


def fig2():
    d = load("proposed")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
    ax = axes[0]
    ax.plot(d["round"], d["accuracy"] * 100, color=COLORS["proposed"], lw=2)
    ax.set_title("Global Accuracy")
    ax.set_xlabel("Communication Round")
    ax.set_ylabel("Accuracy (%)")
    ax.set_xlim(0, 100)
    ax.text(0.98, 0.05, f"final = {d['accuracy'].iloc[-1]*100:.1f}%",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=11,
            color=COLORS["proposed"],
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none"))
    ax = axes[1]
    ax.plot(d["round"], d["loss"], color="#c27b1a", lw=2)
    ax.set_title("Global Loss")
    ax.set_xlabel("Communication Round")
    ax.set_ylabel("Loss")
    ax.set_xlim(0, 100)
    ax.text(0.98, 0.92, f"final L = {d['loss'].iloc[-1]:.3f}",
            transform=ax.transAxes, ha="right", va="top", fontsize=11,
            color="#c27b1a",
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none"))
    fig.suptitle("Convergence over 100 Federated Rounds (seed 42)", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(FIGDIR, "fig2_convergence.png"), bbox_inches="tight")
    plt.close(fig)


def fig3():
    p = load("proposed")
    b = load("baseline")
    fig, ax = plt.subplots(figsize=(12, 6.2))
    ax.plot(p["round"], p["auc"], color=COLORS["proposed"], lw=2.4,
            label=LABELS["proposed"])
    ax.plot(b["round"], b["auc"], color=COLORS["baseline"], lw=2.0,
            linestyle=STYLES["baseline"], label=LABELS["baseline"])
    ax.axvline(10, color="0.35", ls="--", lw=1.1)
    ax.annotate("5 Sybil nodes injected\n(33% of the network)",
                xy=(10, 0.62), xytext=(13, 0.60), fontsize=10.5,
                arrowprops=dict(arrowstyle="->", color="0.35", lw=1))
    ax.set_xlim(0, 100)
    ax.set_xlabel("Communication Round")
    ax.set_ylabel("AUC-ROC")
    ax.set_title("Impact of the Sybil Attack on Global AUC-ROC (seed 42)",
                 fontweight="bold")
    ax.legend(loc="lower right", framealpha=0.95)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGDIR, "fig3_sybil.jpg"), bbox_inches="tight", dpi=200)
    plt.close(fig)


def fig3b():
    fig, ax = plt.subplots(figsize=(13, 6.2))
    for cfg in ("proposed", "pki", "reputation", "baseline"):
        d = load(cfg)
        ax.plot(d["round"], d["auc"], color=COLORS[cfg], lw=2.2,
                linestyle=STYLES[cfg], label=LABELS[cfg])
    ax.axvline(10, color="0.35", ls="--", lw=1.1)
    ax.annotate("Sybil nodes injected (Round 10)",
                xy=(10, 0.60), xytext=(13, 0.585), fontsize=10.5,
                arrowprops=dict(arrowstyle="->", color="0.35", lw=1))
    ax.set_xlim(0, 100)
    ax.set_xlabel("Communication Round")
    ax.set_ylabel("AUC-ROC")
    ax.set_title("Defense Mechanisms under the Identical Sybil Attack (seed 42)",
                 fontweight="bold")
    ax.legend(loc="lower right", framealpha=0.95)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGDIR, "fig3b_defense_comparison.png"),
                bbox_inches="tight", dpi=200)
    plt.close(fig)


def fig4():
    d = load("proposed")
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))

    ax = axes[0]
    train = d["avg_train_time"].mean()
    chain = d["avg_blockchain_time"].mean()
    bars = ax.bar(["Local training", "Identity\nverification"],
                  [train, chain], color=["#4c78a8", "#1f6f78"], width=0.55)
    ax.set_yscale("log")
    ax.set_ylabel("Seconds per round (log scale)")
    ax.set_title("Computational Overhead")
    for bar, val in zip(bars, [train, chain]):
        ax.text(bar.get_x() + bar.get_width() / 2, val * 1.15,
                f"{val:.3f} s" if val < 1 else f"{val:.2f} s",
                ha="center", va="bottom", fontsize=11)
    ax.text(0.98, 0.95, f"{100*chain/train:.2f}% of training time",
            transform=ax.transAxes, ha="right", va="top", fontsize=11,
            color="0.25",
            bbox=dict(facecolor="white", alpha=0.85, edgecolor="none"))

    ax = axes[1]
    l1 = d["cumulative_cost_usd"]
    ax.plot(d["round"], l1, color="#b03a2e", lw=2.2, label="Ethereum L1 (20 Gwei)")
    ax.plot(d["round"], l1 / 200.0, color="#1f6f78", lw=2.2,
            label="Arbitrum L2 (0.1 Gwei)")
    ax.set_xlabel("Communication Round")
    ax.set_ylabel("Cumulative cost (USD, log scale)")
    ax.set_yscale("log")
    ax.set_title("Cumulative Economic Cost")
    ax.set_xlim(0, 100)
    ax.legend(loc="upper left", framealpha=0.95)
    ax.annotate(f"${l1.iloc[-1]:,.0f}", xy=(100, l1.iloc[-1]),
                xytext=(-6, 8), textcoords="offset points", ha="right",
                fontsize=11, color="#b03a2e")
    ax.annotate(f"${l1.iloc[-1]/200:,.2f}", xy=(100, l1.iloc[-1] / 200),
                xytext=(-6, 8), textcoords="offset points", ha="right",
                fontsize=11, color="#1f6f78")

    fig.suptitle("Operational Overhead and Economic Viability", fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(FIGDIR, "fig4_overhead_cost.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(FIGDIR, exist_ok=True)
    fig2()
    fig3()
    fig3b()
    fig4()
    print("wrote figures to", FIGDIR)
