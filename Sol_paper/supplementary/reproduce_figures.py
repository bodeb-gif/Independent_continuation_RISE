"""Recreate manuscript figures and check candidate counts from source-free tables.

Requires numpy and matplotlib. Saved figure intervals are plotted; exploratory
directional intervals are reproduced from source-free five-year block cells.
"""
from pathlib import Path
import csv
import os
from collections import Counter
HERE = Path(__file__).resolve().parent
OUT = HERE / "reproduced_figures"
OUT.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / "mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def rows(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))

cases = rows("verification_cases_anonymous.csv")
assert len(cases) == 250
assert len({r["article_cluster"] for r in cases}) == 249
assert sum(int(r["keep"]) for r in cases) == 214
assert sum(r["reviewer1"] == r["reviewer2"] for r in cases) == 233
effects = rows("verification_effects.csv")
displayed = [next(r for r in effects if r["scenario"] == k)
             for k in ["reviewer1_unclear_false", "reviewer2"]]
for i, e in enumerate(displayed, 1):
    accepted = [r for r in cases if r[f"reviewer{i}"] == "include"]
    assert len(accepted) == int(e["valid_before"])
    assert sum(int(r["keep"]) for r in accepted) == int(e["valid_after"])
    assert len(accepted) - sum(int(r["keep"]) for r in accepted) == int(e["valid_lost"])
modern = rows("verification_cases_modern_anonymous.csv")
assert len(modern) == len({r["article_cluster"] for r in modern}) == 50
assert sum(int(r["keep"]) for r in modern) == 43
assert sum(r["reviewer1"] == r["reviewer2"] for r in modern) == 42
for i, e in enumerate(rows("modern_verification_effects.csv"), 1):
    accepted = [r for r in modern if r[f"reviewer{i}"] == "include"]
    assert len(accepted) == int(e["valid_before"])
    assert sum(int(r["keep"]) for r in accepted) == int(e["valid_after"])
    assert abs(float(e["precision_after"]) - int(e["valid_after"])/43) < 1e-12
for r in rows("modern_economic_comparisons.csv"):
    assert abs(float(r["hit_rate"]) - float(r["fixed_baseline"]) - float(r["gap_vs_fixed"])) < 1e-12
# Verify Supplementary Table S1 without confidential source identifiers.
selection = rows("recall_direction_selection.csv")
assert len(selection) == 12
for population in ["original_reference", "supported_subset_sensitivity"]:
    selected = [r for r in selection if r["population"] == population]
    total = next(r for r in selected if r["direction"] == "all")
    parts = [r for r in selected if r["direction"] != "all"]
    for field in ["reference_forecasts", "raw_detected", "retained_detected", "raw_and_retained_detected"]:
        assert sum(int(r[field]) for r in parts) == int(total[field])
    for r in selected:
        for numerator, denominator, rate in [("raw_detected", "reference_forecasts", "raw_detection_rate"),
            ("retained_detected", "reference_forecasts", "retained_detection_rate"),
            ("raw_and_retained_detected", "raw_detected", "retention_among_raw_detected")]:
            assert abs(int(r[numerator])/int(r[denominator])-float(r[rate])) < 1e-12
    overlap = next(r for r in rows("recall_stage_overlap.csv") if r["population"] == population)
    assert int(overlap["both"])+int(overlap["raw_only"]) == int(total["raw_detected"])
    assert int(overlap["both"])+int(overlap["retained_only"]) == int(total["retained_detected"])
    assert sum(int(overlap[k]) for k in ["both", "raw_only", "retained_only", "neither"]) == int(total["reference_forecasts"])
original = {r["direction"]: r for r in selection if r["population"] == "original_reference"}
assert [(int(original[d]["reference_forecasts"]), int(original[d]["retained_detected"]))
        for d in ["improve", "worsen", "no_change"]] == [(230, 123), (252, 133), (42, 14)]
for r in rows("recall_selection_signal_check.csv"):
    assert float(r["article_low"]) < 0 < float(r["article_high"])
# Reproduce the exploratory temporal intervals from source-free block cells.
block_rows = rows("directional_blocks.csv")
rng = np.random.default_rng(20261105)
for r in rows("directional_association.csv"):
    selected = sorted([b for b in block_rows if b["topic"] == r["topic"]
                       and b["weighting"] == r["weighting"]],
                      key=lambda b: int(b["block_start"]))
    blocks = np.array([[float(b[k]) for k in ["tp", "fn", "fp", "tn"]]
                       for b in selected])
    def skill(values):
        tp, fn, fp, tn = values.T
        return tp/(tp+fn) + tn/(fp+tn) - 1
    assert abs(skill(blocks.sum(axis=0).reshape(1,4))[0]-float(r["true_skill"])) < 1e-12
    draws = rng.integers(0,len(blocks),(20000,len(blocks)))
    values = skill(blocks[draws].sum(axis=1))
    low, high = np.quantile(values[np.isfinite(values)], [.025,.975])
    assert abs(low-float(r["low"])) < 1e-12
    assert abs(high-float(r["high"])) < 1e-12

bands = rows("employment_bands.csv")
labor = rows("labor_targets.csv")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.9), layout="constrained")
y = np.array([1, 0])
axes[0].scatter([100 * float(r["precision_before"]) for r in displayed], y, color="#557587", marker="o", label="Before", zorder=3)
axes[0].scatter([100 * float(r["precision_after"]) for r in displayed], y, color="#15384d", marker="s", label="After", zorder=3)
for r, yi in zip(displayed, y):
    axes[0].plot([100 * float(r["precision_before"]), 100 * float(r["precision_after"])], [yi, yi], color="#a6b9c3")
axes[0].set(yticks=y, yticklabels=["Reviewer 1", "Reviewer 2"], xlabel="Candidate precision (%)", xlim=(60, 85), ylim=(-.6, 1.6))
axes[0].legend(frameon=False, loc="lower right")
for r, yi in zip(displayed, y):
    x = 100 * float(r["precision_gain"])
    lo, hi = 100 * float(r["precision_gain_low"]), 100 * float(r["precision_gain_high"])
    axes[1].errorbar(x, yi, xerr=[[x - lo], [hi - x]], fmt="o", color="#15384d", capsize=3)
axes[1].axvline(0, color="gray", linewidth=.7)
axes[1].set(yticks=y, yticklabels=[], xlabel="Precision gain (percentage points)", xlim=(-.5, 13), ylim=(-.6, 1.6))
fig.savefig(OUT / "verification.pdf")
plt.close(fig)
fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.2), layout="constrained")
x = np.arange(3)
axes[0].bar(x - .18, [100 * float(r["hit_rate"]) for r in bands], .36, color="#15384d", label="Extracted forecasts")
axes[0].bar(x + .18, [100 * float(r["fixed_baseline"]) for r in bands], .36, color="#b8c7cc", edgecolor="#557587", hatch="//", label="Always improve")
axes[0].set(xticks=x, xticklabels=["Original", "Duration\nscaled", "Sign only"], ylabel="Article-weighted accuracy (%)", ylim=(0, 70))
axes[0].legend(frameon=False, fontsize=9, loc="upper left")
for r, yi in zip(labor, [1, 0]):
    d = 100 * float(r["gap_vs_fixed"])
    lo, hi = 100 * float(r["low"]), 100 * float(r["high"])
    axes[1].errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt="o", color="#15384d", capsize=3)
axes[1].axvline(0, color="gray", linewidth=.7)
axes[1].set(yticks=[1, 0], yticklabels=["Unemployment", "Payroll"], xlabel="Gap versus always improve (pp)", xlim=(-40, 35), ylim=(-.7, 1.7))
fig.savefig(OUT / "measurement.pdf")
plt.close(fig)

print("Precision counts, selection table and directional block intervals verified; both figures reproduced.")
