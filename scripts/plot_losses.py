"""Plot train loss vs dev loss (and dev MER) per epoch for one or more runs.

    python scripts/plot_losses.py R1_small_full R2b_medium_lora R3_small_lora
Saves results/loss_curves.png.
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def per_epoch(history):
    train, dev, mer = {}, {}, {}
    for x in history:
        ep = round(x.get("epoch", 0), 2)
        if "loss" in x:
            train.setdefault(round(ep + 0.4999), []).append(x["loss"])  # bucket steps into their epoch
        if "eval_loss" in x:
            dev[round(ep)] = x["eval_loss"]
        if "eval_mer" in x:
            mer[round(ep)] = x["eval_mer"]
    train = {k: sum(v) / len(v) for k, v in train.items() if k > 0}
    return train, dev, mer


def main(runs):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    for i, name in enumerate(runs):
        f = ROOT / "runs" / name / "log_history.json"
        if not f.exists():
            print(f"skipping {name}: no log_history.json yet")
            continue
        h = json.loads(f.read_text())
        train, dev, mer = per_epoch(h)
        c = f"C{i}"
        ax1.plot(list(train), list(train.values()), "--", color=c, label=f"{name} train")
        ax1.plot(list(dev), list(dev.values()), "-o", color=c, label=f"{name} dev")
        if mer:
            ax2.plot(list(mer), list(mer.values()), "-o", color=c, label=name)
    ax1.set(xlabel="epoch", ylabel="loss", title="Train (dashed) vs dev (solid) loss")
    ax2.set(xlabel="epoch", ylabel="dev MER (%)", title="Dev MER")
    ax1.legend(fontsize=7)
    ax2.legend(fontsize=7)
    fig.tight_layout()
    out = ROOT / "results" / "loss_curves.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=150)
    print(f"saved {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
