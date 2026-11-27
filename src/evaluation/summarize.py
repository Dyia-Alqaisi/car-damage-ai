"""Phase 6 — collect metrics of all trained models into one report.

1. Download runs:  modal volume get car-damage-data /runs runs   (PowerShell: no path issue)
2. Run:            .venv\\Scripts\\python -m src.evaluation.summarize
Output: reports/model_results.md + reports/figures/results_*.png
"""
import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUNS, FIG = ROOT / "runs", ROOT / "reports" / "figures"
OUT = ROOT / "reports" / "model_results.md"


def yolo_section(job: str, title: str) -> list[str]:
    p = RUNS / job / "final_metrics.json"
    if not p.exists():
        return [f"### {title}\n\n_not finished yet_\n"]
    m = json.load(open(p))
    lines = [f"### {title} (`{job}`)\n", "| split | box mAP50 | box mAP50-95 | mask mAP50 | mask mAP50-95 | ms / image |",
             "|---|---|---|---|---|---|"]
    for s in ["val", "test"]:
        r = m[s]
        lines.append(f"| {s} | {r['box_map50']:.3f} | {r['box_map50_95']:.3f} | {r['mask_map50']:.3f} | "
                     f"{r['mask_map50_95']:.3f} | {r['speed_ms'].get('inference', float('nan')):.1f} |")
    pc = pd.Series(m["test"]["per_class_mask_map50_95"]).sort_values()
    lines += ["", "Per class, **test** mask mAP50-95:", "", "| class | mask mAP50-95 |", "|---|---|"]
    lines += [f"| {k} | {v:.3f} |" for k, v in pc.items()]
    fig, ax = plt.subplots(figsize=(7, 0.4 * len(pc) + 1))
    ax.barh(pc.index, pc.values, color="#2c4a6e"); ax.set_xlim(0, 1); ax.set_title(f"{title}: test mask mAP50-95 per class")
    for i, v in enumerate(pc.values):
        ax.text(v, i, f" {v:.2f}", va="center")
    plt.tight_layout(); fig.savefig(FIG / f"results_{job}_per_class.png", dpi=120); plt.close(fig)
    hist = RUNS / job / "results.csv"
    if hist.exists():
        h = pd.read_csv(hist); h.columns = [c.strip() for c in h.columns]
        lines.append(f"\nTrained {len(h)} epochs. Curves: `runs/{job}/results.png`, confusion matrix: `runs/{job}/eval_test/confusion_matrix_normalized.png`.\n")
    return lines + [""]


def cnn_section() -> list[str]:
    p = RUNS / "cnn" / "test_metrics.json"
    if not p.exists():
        return ["### M1 CNN photo check\n\n_not finished yet_\n"]
    t, v = json.load(open(p)), json.load(open(RUNS / "cnn" / "val_metrics.json"))
    lines = ["### M1 CNN photo check (EfficientNet-B0, multi-label)\n",
             f"Mean AUC: val {v['mean_auc']:.3f} · **test {t['mean_auc']:.3f}**\n",
             "| class | test AUC | test F1 @0.5 | positives |", "|---|---|---|---|"]
    for c, r in t["per_class"].items():
        lines.append(f"| {c} | {r['auc']:.3f} | {r['f1@0.5']:.3f} | {r['positives']} |")
    g = t["gate"]
    lines += ["", f"**Gate (damaged vs clean):** AUC {g['auc']:.3f}. At the threshold chosen on **val** for 95% recall "
              f"({g['threshold_95_recall']:.2f}): test recall {g['recall']:.2f}, false alarms on clean photos {g['false_alarm_rate']:.2f} "
              f"({g['n_damaged']} damaged / {g['n_clean']} clean). The production threshold comes from **val** "
              f"({v['gate']['threshold_95_recall']:.2f}).", ""]
    return lines


def choice_section() -> list[str]:
    p = RUNS / "damage_val_compare.json"
    if not p.exists():
        return []
    v = json.load(open(p))
    lines = ["### Choosing the damage model (validation only)", "",
             "| run | size | val mask mAP50 | val mask mAP50-95 | crack | ms/image (RTX 5080) |", "|---|---|---|---|---|---|"]
    for j, r in v.items():
        lines.append(f"| {j} | {r['imgsz']} | {r['mask_map50']:.3f} | {r['mask_map50_95']:.3f} | "
                     f"{r['per_class_mask_map50_95']['crack']:.3f} | {r['ms_per_image']} |")
    lines += ["", "**Decision:** YOLO26 @640. Rule: if two runs differ by < 0.01 val mask mAP50-95 (noise level), pick the faster one. "
              "1024 was +0.007 better overall, equal on cracks (the reason it was tried), and 2.7x slower — which matters on a free CPU server. "
              "Test (below) was computed after this decision; there 1024 is ~0.02 better, so 640 vs 1024 should be re-decided on a fresh "
              "validation set (Jordanian photos), not on test. Caveat: the 640 run also used mask_ratio=4 (vs 2), so it is not a pure size test. "
              "YOLO26 beats YOLO11 at the same size (val 0.590 vs 0.551).", ""]
    return lines


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    lines = ["# Model results — phase 6", "",
             "Model selection used **val** only; **test** was evaluated once per model. "
             "CarDD split = our frozen stratified split (not the official one).", "",
             *cnn_section(),
             *choice_section(),
             *yolo_section("damage_640", "M2 damage segmenter (PRODUCTION), YOLO26m-seg @640"),
             *yolo_section("parts", "M3 part segmenter, YOLO26m-seg @640"),
             *yolo_section("damage", "Ablation: damage YOLO26m-seg @1024"),
             *yolo_section("damage_y11", "Ablation: damage YOLO11m-seg @1024")]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(OUT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
