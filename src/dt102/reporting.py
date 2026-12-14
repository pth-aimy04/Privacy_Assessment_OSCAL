"""Static research figures and tables; no web application."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import precision_recall_curve
from .io import read_json, write_json


def build_report(experiment):
    experiment = Path(experiment)
    manifest = read_json(experiment / "manifest.json")
    if not manifest["completed"]:
        raise ValueError("Experiment incomplete; do not summarize partial results as final")
    out = experiment / "report"
    out.mkdir(exist_ok=True)
    summary = pd.read_csv(experiment / "summary.csv")
    summary.groupby("variant").agg({"macro_f1": ["mean", "std"], "brier": ["mean", "std"],
                                   "decision_cost": ["mean", "std"]}).to_csv(out / "mean_std.csv")
    records = read_json(experiment / "records.json")
    figures = 0
    def save(name):
        nonlocal figures
        plt.tight_layout()
        plt.savefig(out / name, dpi=160)
        plt.close()
        figures += 1
    pd.Series([r["domain"] for r in records]).value_counts().plot.bar(title=f"Data domains ({manifest['status']})")
    save("domains.png")
    pd.crosstab(pd.Series([r["domain"] for r in records], name="domain"),
                pd.Series([r["priority_review"] for r in records], name="priority")).plot.bar(stacked=True, title="Reference labels by domain")
    save("labels.png")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot([0, 1], [0, 1], "k--", label="ideal")
    for row in summary.itertuples():
        if row.seed != manifest["config"].get("seeds", [42])[0]:
            continue
        predictions = read_json(experiment / row.variant / f"seed-{row.seed}" / "test/predictions.json")
        y, p = [r["label"] for r in predictions], [r["probability"] for r in predictions]
        observed, predicted = calibration_curve(y, p, n_bins=5, strategy="uniform")
        ax.plot(predicted, observed, "o-", label=row.variant)
    ax.set(xlabel="Mean predicted probability", ylabel="Observed reference-label rate", title=manifest["status"])
    ax.legend(fontsize=8)
    save("calibration.png")
    fig, ax = plt.subplots(figsize=(6, 4))
    for row in summary.itertuples():
        if row.seed != manifest["config"].get("seeds", [42])[0]:
            continue
        pred = read_json(experiment / row.variant / f"seed-{row.seed}" / "test/predictions.json")
        precision, recall, _ = precision_recall_curve([r["label"] for r in pred], [r["probability"] for r in pred])
        ax.plot(recall, precision, label=row.variant)
    ax.set(xlabel="Recall", ylabel="Precision", title=manifest["status"])
    ax.legend(fontsize=8)
    save("precision_recall.png")
    # Export every error; never select only a successful example.
    errors = []
    for row in summary.itertuples():
        pred = read_json(experiment / row.variant / f"seed-{row.seed}" / "test/predictions.json")
        errors.extend({"variant": row.variant, "seed": row.seed, **r} for r in pred if r["label"] != r["prediction"])
    pd.DataFrame(errors, columns=["variant", "seed", "id", "group_id", "domain", "label", "raw_probability", "probability", "prediction"]).to_csv(out / "errors.csv", index=False)
    (out / "README.md").write_text(f"# Experiment report\n\nScope: **{manifest['status']}**.\n\n"
        "These tables evaluate reference labels, not observed harm or deployed control efficacy.\n\n"
        "Figures use the first registered seed; tables retain all seeds. Missing std for one seed is undefined.\n\n"
        "Pending: " + ", ".join(manifest["pending"]) + ".\n", encoding="utf-8")
    result = {"figures": figures, "rows": len(summary), "scope": manifest["status"]}
    write_json(out / "report_manifest.json", result)
    return result
