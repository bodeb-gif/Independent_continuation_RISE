"""Assemble historical and authorized modern evidence for Sol_paper.

No network, model calls, fitting, rescoring, or modifications of source exports.
Derived audit tables and figures go under data/scored/proquest/sol_paper_20261102.
"""
from collections import Counter
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile
from functools import lru_cache

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BASE = REPO / "data/scored/proquest"
OUT = BASE / "sol_paper_20261102"
OUT.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(OUT / "mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import fitz

INPUTS = [
    "important_findings_20261024/verification_effects.csv",
    "important_findings_20261024/verification_tests.csv",
    "important_findings_20261024/accuracy_tail_refinement.csv",
    "important_findings_20261024/source_verification.json",
    "target_robustness_v1/primary_verified_topics.csv",
    "reverify300_20261022/paired_comparison.json",
    "reverify300_20261022/summary.json",
    "verification_pass_audit_20261022/summary.json",
    "benchmark_interpretation_v2/primary_comparisons.csv",
    "alternative_targets_v1/primary_comparisons.csv",
    "alternative_targets_v1/label_disagreement.csv",
    "recall_215_20261025_v1/reviewer2_human_attestation_20261101.json",
    "recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations/comparison/recall_metrics.csv",
    "target_robustness_v1/comparisons.csv",
    "inventory.json",
    "descriptive/summary.json",
    "recall_215_20261025_v1/human_completion_confirmation_20261102.json",
    "recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/article_summary.csv",
    "recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/categorical_claims.csv",
    "recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations/original_validation.csv",
    "recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations/comparison/proquest_recall215_comparison_20261027.json",
]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(name):
    return json.loads((BASE / name).read_text())


def rows(name):
    with (BASE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def save_csv(path, data):
    with Path(path).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def kept(row):
    # An unresolved verdict is retained, as in the frozen comparison.
    return row["new_keep"] is not False


def assemble():
    before = {name: sha(BASE / name) for name in INPUTS}
    frozen = read("important_findings_20261024/source_verification.json")["source_hashes"]
    assert len(frozen) == 222
    assert all(sha(REPO / name) == digest for name, digest in frozen.items())
    inventory = read("inventory.json")
    descriptive = read("descriptive/summary.json")
    assert inventory["raw"]["claims"] == 488660
    assert inventory["verified"]["claims"] == 274070
    assert inventory["verified"]["represented_articles"] == 146720
    assert inventory["verified"]["articles_with_claims"] == 105604
    assert descriptive["scorable_claims"] == 175855
    effects = rows(INPUTS[0])
    displayed = [next(r for r in effects if r["scenario"] == key) for key in
                 ["reviewer1_unclear_false", "reviewer2"]]
    paired = read("reverify300_20261022/paired_comparison.json")
    historical = [r for r in paired if r["sampling_frame"] == "historical_1900_2010"]
    assert len(historical) == 250 and sum(kept(r) for r in historical) == 214
    article_ids = sorted({r["source_metadata"]["page_id"] for r in historical})
    assert len(article_ids) == 249
    clusters = {key: f"A{index:03d}" for index, key in enumerate(article_ids, 1)}
    anon = [dict(case=f"C{i:03d}", article_cluster=clusters[r["source_metadata"]["page_id"]],
                 publication_year=int(r["publication_date"][:4]), batch=r["batch"],
                 reviewer1=r["reviewer1_decision"], reviewer2=r["reviewer2_decision"],
                 keep=int(kept(r)), model_status=r["new_status"])
            for i, r in enumerate(historical, 1)]
    save_csv(OUT / "verification_cases_anonymous.csv", anon)
    for index, effect in enumerate(displayed, 1):
        field = f"reviewer{index}_decision"
        accepted = [r for r in historical if r[field] == "include"]
        lost = sum(not kept(r) for r in accepted)
        invalid_removed = sum(r[field] == "exclude" and not kept(r) for r in historical)
        assert len(accepted) == int(effect["valid_before"])
        assert lost == int(effect["valid_lost"])
        assert invalid_removed == int(effect["invalid_removed"])
        assert abs(len(accepted) / 250 - float(effect["precision_before"])) < 1e-12
        assert abs((len(accepted) - lost) / 214 - float(effect["precision_after"])) < 1e-12
    assert sum(r["reviewer1_decision"] == r["reviewer2_decision"] for r in historical) == 233
    fields = read("reverify300_20261022/summary.json")["field_comparison"]["historical_1900_2010"]
    field_rows = []
    for reviewer in ["reviewer1", "reviewer2"]:
        for field in fields[reviewer]:
            d = fields[reviewer][field]
            field_rows.append(dict(reviewer=reviewer, field=field,
                before_matches=d["before"]["matches"], before_n=d["before"]["denominator"],
                after_matches=d["after"]["matches"], after_n=d["after"]["denominator"],
                interpretation=("Incompatible original-batch convention; not a comparable overall accuracy"
                                if reviewer == "reviewer1" and field == "current_state"
                                else "Literal field agreement; may include not-applicable matches")))
    save_csv(OUT / "field_agreement.csv", field_rows)
    band_rows = [r for r in rows("benchmark_interpretation_v2/primary_comparisons.csv")
                 if r["source_set"] == "verified" and r["topic"] == "employment"
                 and r["horizon_months"] == "all" and r["rule"] == "original_fixed"]
    assert len(band_rows) == 3 and all(int(r["n_claims"]) == 9260 and int(r["n_articles"]) == 7463 for r in band_rows)
    bands = [next(r for r in band_rows if r["regime"] == k) for k in ["original", "duration_scaled", "sign_only"]]
    alternative = [r for r in rows("alternative_targets_v1/primary_comparisons.csv")
                   if r["source_set"] == "verified" and r["topic"] == "employment"
                   and r["comparator"] == "always_improve"]
    labor = [next(r for r in alternative if r["variant"] == k) for k in ["frozen_sign", "alternative_sign"]]
    assert all(int(r["n_claims"]) == 9260 for r in labor)
    for r in bands:
        assert abs(float(r["hit_rate"]) - float(r["fixed_baseline"]) - float(r["gap_vs_fixed"])) < 1e-10
    for r in labor:
        assert abs(float(r["hit_rate"]) - float(r["fixed_baseline"]) - float(r["gap_vs_fixed"])) < 1e-10
    save_csv(OUT / "employment_bands.csv", bands)
    save_csv(OUT / "labor_targets.csv", labor)
    for name, dest in [(INPUTS[0], "verification_effects.csv"), (INPUTS[1], "verification_tests.csv"),
                       (INPUTS[2], "topic_adjusted_intervals.csv")]:
        shutil.copyfile(BASE / name, OUT / dest)
    topic_rows = [r for r in rows("target_robustness_v1/comparisons.csv")
                  if r["source_set"] == "verified" and r["cohort"] == "all_legacy"
                  and r["weighting"] == "article" and r["block_years"] == "5"]
    assert len(topic_rows) == 5
    adjusted = rows("important_findings_20261024/accuracy_tail_refinement.csv")
    for r in topic_rows:
        assert abs(float(r["hit_rate"]) - float(r["fixed_baseline"]) - float(r["gap_vs_fixed"])) < 1e-10
        for d in adjusted:
            if d["topic"] == r["topic"] and r["topic"] in ["markets", "prices"]:
                assert float(d["high"]) < 0
    save_csv(OUT / "topic_estimates.csv", topic_rows)
    recall = [r for r in rows(INPUTS[12])
              if r["reference_set"] == "original_reference" and r["cohort"] == "paired"]
    assert len(recall) == 4
    assert {int(r["denominator"]) for r in recall} == {532}
    assert {int(r["article_records"]) for r in recall} == {203}
    assert sorted(int(r["numerator"]) for r in recall) == [80, 91, 273, 340]
    save_csv(OUT / "archived_reference_recall.csv", recall)
    # Human provenance follows the author's explicit confirmations, not the
    # superseded model-attribution strings inside the unchanged source archive.
    confirmation = read(INPUTS[16])
    assert confirmation["human_extraction_complete"] is True
    assert confirmation["reviewer_type"] == "human" and confirmation["reviewer_count"] == 2
    articles = rows(INPUTS[17])
    latest = rows(INPUTS[18])
    first = rows(INPUTS[19])
    comparison = read(INPUTS[20])
    assert len(articles) == len({r["page_id"] for r in articles}) == 215
    assert {r["page_id"] for r in articles} == {str(r["page_id"]) for r in comparison["articles"]}
    assert len(latest) == sum(int(r["forecasts"]) for r in articles) == 463
    assert sum(int(r["unclear"]) for r in articles) == 135
    assert sum(int(r["forecasts"]) == 0 for r in articles) == 107
    groups = Counter(r["reference_group"] for r in first)
    assert groups == {"claims": 543, "unclear_candidates": 50, "unresolved_candidates": 47}
    completion = [
        dict(reviewer="human_1", reviewer_type="human", articles_completed=215,
             extraction_status="complete", definite_forecasts=543, uncertain_candidates=50,
             source_support_unresolved_candidates="47", zero_definite_forecast_articles="not tabulated here",
             quantitative_comparison="Reported raw/retained recall percentages use this reference"),
        dict(reviewer="human_2", reviewer_type="human", articles_completed=215,
             extraction_status="complete", definite_forecasts=463, uncertain_candidates=135,
             source_support_unresolved_candidates="not separately classified", zero_definite_forecast_articles="107",
             quantitative_comparison="Completed separate inventory; second-reference capture bounds reported separately"),
    ]
    save_csv(OUT / "human_recall_completion.csv", completion)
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
    for name in ["verification.pdf", "measurement.pdf"]:
        shutil.copyfile(OUT / name, HERE / "figures" / name)
    assert before == {name: sha(BASE / name) for name in INPUTS}
    assert all(sha(REPO / name) == digest for name, digest in frozen.items())
    audit = dict(input_hashes=before, annual_export_hashes_verified=222,
                 historical_cases=250, unique_articles=249, retained=214, inclusion_agreement=233,
                 human_recall_reviewers=2, human_recall_articles_each=215,
                 human_recall_extraction_complete=True,
                 model_calls=0, new_fits=0, rescoring=False, original_inputs_unchanged=True)
    (OUT / "numeric_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    supplemental = HERE / "supplementary"
    supplemental.mkdir(exist_ok=True)
    for path in OUT.glob("*.csv"):
        shutil.copyfile(path, supplemental / path.name)
    return audit


def compile_paper():
    supplement_build = (OUT / "provenance_latex").resolve()
    supplement_build.mkdir(exist_ok=True)
    compiler = shutil.which("pdflatex") or "/Library/TeX/texbin/pdflatex"
    for run in range(2):
        proc = subprocess.run([compiler, "-interaction=nonstopmode", "-halt-on-error",
            f"-output-directory={supplement_build}", "provenance_note.tex"],
            cwd=HERE / "supplementary", capture_output=True, text=True)
        if proc.returncode:
            raise RuntimeError("Supplementary provenance note failed: " + proc.stdout[-2000:])
    shutil.copyfile(supplement_build / "provenance_note.pdf", HERE / "supplementary/provenance_note.pdf")
    for _ in range(2):
        proc = subprocess.run([compiler, "-interaction=nonstopmode", "-halt-on-error",
            f"-output-directory={supplement_build}", "OnlineResource1.tex"],
            cwd=HERE, capture_output=True, text=True)
        if proc.returncode:
            raise RuntimeError("Online Resource 1 failed: " + proc.stdout[-2500:])
    shutil.copyfile(supplement_build / "OnlineResource1.pdf", HERE / "OnlineResource1.pdf")
    build = OUT / "latex"
    build.mkdir(exist_ok=True)
    for run in range(1, 4):
        compiler = shutil.which("pdflatex") or "/Library/TeX/texbin/pdflatex"
        proc = subprocess.run([compiler, "-interaction=nonstopmode",
                               "-halt-on-error", f"-output-directory={build}", "main.tex"],
                              cwd=HERE, capture_output=True, text=True)
        (build / f"run-{run}.txt").write_text(proc.stdout + proc.stderr)
        if proc.returncode:
            raise RuntimeError(f"LaTeX failed; inspect {build / f'run-{run}.txt'}")
    log = (build / "main.log").read_text()
    warnings = [line for line in log.splitlines() if "Overfull" in line or "undefined" in line or "LaTeX Warning" in line]
    shutil.copyfile(build / "main.pdf", HERE / "manuscript.pdf")
    document = fitz.open(HERE / "manuscript.pdf")
    text = " ".join(" ".join(p.get_text().split()) for p in document)
    assert "bodeb@" not in text.lower() and "Bode Bosell" not in text and "Diego Mardian" not in text
    assert not document.metadata.get("author")
    assert not any(term in text for term in ["Writing prompt", "[Pending]", "[Match first]", "[Insert"])
    render = OUT / "rendered"
    render.mkdir(exist_ok=True)
    for old_page in render.glob("page-*.png"):
        old_page.unlink()
    for i, page in enumerate(document, 1):
        page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(render / f"page-{i}.png")
    refs = (HERE / "references.tex").read_text()
    keys = re.findall(r"\\bibitem\[[^\n]*?\]\{([^}]+)\}", refs)
    cites = {key.strip() for group in re.findall(r"\\cite\w*\{([^}]+)\}", (HERE / "main.tex").read_text()) for key in group.split(",")}
    assert len(keys) == len(set(keys)) and set(keys) == cites
    assert {"egami2023", "angelopoulos2023", "adcock2001", "cohen1960", "kunsch1989",
            "holm1979", "mcnemar1947", "hanssen1965", "tornberg2024",
            "pangakis2023", "reiss2023"} <= cites
    counter = shutil.which("texcount") or "/Library/TeX/texbin/texcount"
    counted = subprocess.run([counter, "-merge", "-sum=1,1,1,0,0,0,0", "-brief", "main.tex"],
                             cwd=HERE, capture_output=True, text=True, check=True)
    words = int(re.search(r"^(\d+): File:", counted.stdout, re.M).group(1))
    counted_total = subprocess.run([counter, "-merge", "-incbib", "-sum=1,1,1,0,0,0,0", "-brief", "main.tex"],
                                   cwd=HERE, capture_output=True, text=True, check=True)
    total_words = int(re.search(r"^(\d+): File:", counted_total.stdout, re.M).group(1))
    source = (HERE / "main.tex").read_text()
    abstract = re.search(r"\\abstract\{(.*?)\}\s*\\keywords", source, re.S).group(1)
    abstract = re.sub(r"\\[A-Za-z]+", "", abstract)
    abstract_words = len(abstract.split())
    keywords = re.search(r"\\keywords\{([^}]+)\}", source).group(1).split(",")
    assert 150 <= abstract_words <= 250 and 4 <= len(keywords) <= 6
    minus_fonts = [span["font"] for block in document[0].get_text("dict")["blocks"]
                   for line in block.get("lines", []) for span in line["spans"]
                   if "−" in span["text"]]
    assert minus_fonts and all(not any(x in f for x in ["Bold", "CMSYB", "CMB"]) for f in minus_fonts)
    assert "Four-stage evaluation framework" in text
    receipt = dict(pages=len(document), citation_keys=len(keys), all_references_cited=True,
                   abstract_words=abstract_words, keyword_count=len(keywords), abstract_minus_fonts=minus_fonts,
                   manuscript_words=words,
                   manuscript_words_including_references=total_words,
                   reference_words=total_words-words,
                   word_count_convention="Both counts include abstract, prose, headings, captions, table text and notes; the total additionally includes references. Symbolic mathematics and separate online resources are excluded. These are editorial counts, not a claimed journal counting rule.",
                   author_metadata_empty=True, drafting_prompts_absent=True, warnings=warnings,
                   pdf_sha256=sha(HERE / "manuscript.pdf"))
    (OUT / "build_receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))
    return receipt


def assemble_modern():
    """Use completed human validation and unchanged dated outcome definitions."""
    import pandas as pd
    sys.path.insert(0, str(REPO / "src"))
    import proquest_descriptive as descriptive

    package_dir = REPO / "data/proquest/modern/20261020"
    manifest = json.loads((package_dir / "manifest.json").read_text())
    source_hashes = {str((package_dir / r["path"]).relative_to(REPO)): r["sha256"]
                     for r in manifest["files"]}
    assert len(source_hashes) == 16
    assert all(sha(REPO / name) == digest for name, digest in source_hashes.items())
    names = ["modern_analysis_v1/claim_summary.json", "modern_analysis_v1/claim_outcomes.csv.gz",
             "modern_analysis_v1/claim_metrics.csv", "modern_analysis_v1/run_manifest.json",
             "reverify300_20261022/paired_comparison.json", "reverify300_20261022/summary.json"]
    before = {name: sha(BASE / name) for name in names}
    summary = read(names[0])
    reference_hashes = {r["file"]: r["sha256"] for r in summary["references"].values()}
    assert all(sha(REPO / name) == digest for name, digest in reference_hashes.items())
    paired = read(names[4])
    cases = [r for r in paired if r["sampling_frame"] == "modern_2011_2026"]
    assert len(cases) == 50 and sum(kept(r) for r in cases) == 43
    ids = sorted({r["source_metadata"]["page_id"] for r in cases})
    assert len(ids) == 50
    clusters = {key: f"M{index:03d}" for index, key in enumerate(ids, 1)}
    counts = Counter(int(r["publication_date"][:4]) for r in cases)
    assert counts == {year: 4 if year in [2011, 2026] else 3 for year in range(2011, 2027)}
    assert sum(r["reviewer1_decision"] == r["reviewer2_decision"] for r in cases) == 42
    anon = [dict(case=f"M{i:03d}", article_cluster=clusters[r["source_metadata"]["page_id"]],
                 publication_year=int(r["publication_date"][:4]), batch=r["batch"],
                 reviewer1=r["reviewer1_decision"], reviewer2=r["reviewer2_decision"],
                 keep=int(kept(r)), model_status=r["new_status"])
            for i, r in enumerate(cases, 1)]
    save_csv(OUT / "verification_cases_modern_anonymous.csv", anon)
    effects = []
    for i, expected in [(1, (35, 32, 4, 3)), (2, (33, 31, 5, 2))]:
        valid = [r for r in cases if r[f"reviewer{i}_decision"] == "include"]
        after = sum(kept(r) for r in valid)
        removed = sum(r[f"reviewer{i}_decision"] == "exclude" and not kept(r) for r in cases)
        assert (len(valid), after, removed, len(valid) - after) == expected
        effects.append(dict(reviewer=f"reviewer{i}", n=50, kept=43, valid_before=len(valid),
                            valid_after=after, invalid_removed=removed, valid_lost=len(valid)-after,
                            precision_before=len(valid)/50, precision_after=after/43,
                            precision_gain=after/43-len(valid)/50, valid_retention=after/len(valid),
                            inference="Descriptive year-stratified sample; no significance claim"))
    save_csv(OUT / "modern_verification_effects.csv", effects)
    fields = read(names[5])["field_comparison"]["modern_2011_2026"]
    field_rows = [dict(reviewer=reviewer, field=field,
                       before_matches=d["before"]["matches"], before_n=d["before"]["denominator"],
                       after_matches=d["after"]["matches"], after_n=d["after"]["denominator"])
                  for reviewer, data in fields.items() for field, d in data.items()]
    save_csv(OUT / "modern_field_agreement.csv", field_rows)
    all_rows = pd.read_csv(BASE / names[1], dtype={"page_id": str})
    assert len(all_rows) == 91099
    reasons = all_rows.unscorable_reason.fillna("").value_counts().to_dict()
    assert reasons == {"": 56886, "unsupported_scope_topic_direction_or_horizon": 32604,
                       "unmatured": 1138, "reference_gap": 471}
    eligible = all_rows[all_rows.scorable].copy()
    assert len(eligible) == summary["scored_claims"] == 56886
    assert eligible.page_id.nunique() == summary["scored_articles"] == 23775
    previous_reference_dir = descriptive.REF
    try:
        descriptive.REF = BASE / "modern_analysis_v1/reference"
        series, _ = descriptive.load_reference()
    finally:
        descriptive.REF = previous_reference_dir

    @lru_cache(maxsize=None)
    def outcome(topic, month, horizon):
        return descriptive.realized_outcome(series, topic, month, horizon)

    realized = [outcome(r.topic, r.month, int(r.horizon_used)) for r in eligible.itertuples()]
    assert all(value[2] is None for value in realized)
    actual = np.array([value[0] for value in realized])
    assert np.array_equal((actual == eligible.predicted_norm.to_numpy()).astype(float), eligible.hit.to_numpy())
    baseline = eligible.topic.map({"general_business": "improve", "markets": "improve",
                                   "prices": "up", "employment": "down"}).to_numpy()
    eligible["fixed_baseline_hit"] = (actual == baseline).astype(float)
    eligible["realized"] = actual
    distribution = []
    for topic in ["general_business", "markets", "prices", "employment", "all_topics"]:
        group = eligible if topic == "all_topics" else eligible[eligible.topic == topic]
        weights = 1/group.groupby("page_id").page_id.transform("size")
        for field in ["realized", "predicted_norm"]:
            for label in sorted(group[field].unique()):
                distribution.append(dict(topic=topic, field=field, label=label,
                    n_claims=int(group[field].eq(label).sum()),
                    article_weighted_share=float(weights[group[field].eq(label)].sum()/weights.sum())))
    save_csv(OUT / "modern_outcome_distribution.csv", distribution)
    economic = []
    for topic in ["general_business", "markets", "prices", "employment", "all_topics"]:
        group = eligible if topic == "all_topics" else eligible[eligible.topic == topic]
        means = group.groupby("page_id")[["hit", "fixed_baseline_hit"]].mean().mean()
        economic.append(dict(period="2011-2026", topic=topic, n_claims=len(group),
                             n_articles=int(group.page_id.nunique()), weighting="equal_article",
                             hit_rate=float(means.hit), fixed_baseline=float(means.fixed_baseline_hit),
                             gap_vs_fixed=float(means.hit-means.fixed_baseline_hit),
                             inference="Descriptive comparison; no modern significance claim"))
    saved = next(r for r in rows(names[2]) if r["model"] == "gru_ensemble__baseline" and r["weighting"] == "equal_article")
    assert abs(economic[-1]["hit_rate"] - float(saved["prevalence"])) < 1e-12
    save_csv(OUT / "modern_economic_comparisons.csv", economic)
    assert before == {name: sha(BASE / name) for name in names}
    assert all(sha(REPO / name) == digest for name, digest in {**source_hashes, **reference_hashes}.items())
    audit = dict(input_hashes=before, source_export_hashes=source_hashes, reference_hashes=reference_hashes,
                 modern_annual_exports_verified=16, modern_validation_cases=50, human_reviewers=2,
                 human_validation_complete=True, retained_after_extra_pass=43, inclusion_agreement=42,
                 eligible_claims=56886, eligible_articles=23775, saved_hit_labels_reproduced=56886,
                 same_outcome_rules=True, model_calls=0, new_fits=0, original_scores_changed=False,
                 outcome_function_sha256=sha(REPO / "src/proquest_descriptive.py"))
    (OUT / "modern_numeric_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    for name in ["verification_cases_modern_anonymous.csv", "modern_verification_effects.csv",
                 "modern_field_agreement.csv", "modern_economic_comparisons.csv", "modern_outcome_distribution.csv"]:
        shutil.copyfile(OUT / name, HERE / "supplementary" / name)
    return audit


def package():
    """Keep author details and editorial history out of the review package."""
    from anonymous_packaging import package_resources, inspect_bytes
    resources = package_resources()
    candidates = [HERE / name for name in ["main.tex", "references.tex", "evaluation_framework.tex",
        "review_agreement_tables.tex", "review_estimator_table.tex", "sn-jnl.cls", "manuscript.pdf",
        "OnlineResource1.pdf", "OnlineResource2.zip", "OnlineResource3.zip"]]
    candidates += [HERE / "figures" / name for name in ["measurement.pdf", "historical_coverage.pdf"]]
    with zipfile.ZipFile(HERE / "anonymous_submission.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in candidates:
            archive.write(path, path.relative_to(HERE).as_posix())
        archive.writestr("README.txt", "Anonymous manuscript and numbered resources for Quality & Quantity.\n"
            "Compile main.tex with pdflatex three times.\n"
            "OnlineResource1.pdf: supplementary results, methods and provenance.\n"
            "OnlineResource2.zip: source-free replication tables, index and portable code.\n"
            "OnlineResource3.zip: full categorical AI recall matching log and sensitivity.\n"
            "Private title page, author details and unsigned reviewer statement are excluded.\n")
    findings = inspect_bytes("anonymous_submission.zip", (HERE / "anonymous_submission.zip").read_bytes())
    assert not findings, findings
    (BASE / "review_revision_20261107/anonymity_audit.json").write_text(json.dumps(resources, indent=2)+"\n")
    manifest = {p.relative_to(HERE).as_posix(): sha(p) for p in candidates}
    manifest["anonymous_submission.zip"] = sha(HERE / "anonymous_submission.zip")
    (HERE / "review" / "final_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    pdf_output = REPO / "output/pdf"
    pdf_output.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "manuscript.pdf", pdf_output / "Sol_paper.pdf")


if __name__ == "__main__":
    assemble()
    assemble_modern()
    from revision_evidence import assemble_revision
    assemble_revision()
    from selection_evidence import assemble_selection
    assemble_selection()
    from validation_evidence import assemble_validation
    assemble_validation()
    from review_evidence import assemble_review
    assemble_review()
    compile_paper()
    package()
