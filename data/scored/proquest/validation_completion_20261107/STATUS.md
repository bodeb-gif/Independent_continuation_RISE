# Validation completion, November 7, 2026

Bode Bosell and Diego Mardian reviewed and approved the earlier exported decisions. The new source reassessment below is labelled assistant work and does not claim a new human approval.

1. **Eight absent original reasons closed.** At the author's instruction, record each as “original reason not recorded” and retain the approved later adjudications. No original reason was invented. See `eight_exclusion_reasons_closed.json`.
2. **Recall source reassessment finished.** All 124 flagged events across 42 articles were manually compared with source quotations and annotation intent in TDM. Four pipeline events become certain matches, ten become no-match; two inventory relations become same-assertion and six become distinct. Remaining relations are documented as compound/split, joint coverage, repeated-reference coverage or partial overlap. Such units cannot all be converted into unique one-to-one matches. `source_reassessment_events.json` binds every resolution to its original event index, article, IDs and reference hash. Licensed prose remains in TDM.
3. **Archive provenance discrepancy resolved by author attestation.** The correction identifies the frozen 463-claim inventory as the human extraction; its original conflicting metadata remains preserved. This is an author-confirmed correction, not a recovered contemporaneous per-claim audit. See `archive_provenance_resolution.json`.
4. **Full recall log exported.** `received/recall_categorical_results_20261107.json` contains all 1,389 original events. The official TDM export matches the previously recorded SHA-256. Original summary counts reproduce exactly. See `full_log_receipt.json`.
5. **Live form repaired and checked.** The original whole-file notebook check rejected ordinary runtime changes. The repaired check pins code and instructions while accepting execution metadata/outputs. Missing ipywidgets was installed from official PyPI. Both forms render in the TDM kernel with blank identities and no saved human responses. See `live_form_qa.json`, `FORM_SETUP.txt` and the source-free `human_review_pack_v3`.
6. **Analyses rerun.** Original approved inclusion and both-reviewer deterministic rescore estimates reproduce, with historical/modern denominators separate. New recall sensitivities are saved in `recall_summary_reassessed.json` and `recall_summary_strict_partial_overlap.json`. The manuscript and Downloads Overleaf ZIP include the updated summaries.

| Recall version | Certain inventory pairs + at most possible | Raw capture / 463 | Retained capture / 463 |
|---|---:|---:|---:|
| Original author-approved log | 307 + 33 | 267–292 (57.7–63.1%) | 207–225 (44.7–48.6%) |
| Subsequent assistant source reassessment | 309 + 28 | 269–286 (58.1–61.8%) | 209–223 (45.1–48.2%) |
| Strict sensitivity excluding partial overlap | 309 + 23 | 269–278 (58.1–60.0%) | 209–217 (45.1–46.9%) |

These are identification bounds, not confidence intervals. No arbitrary maximum-matching pair is treated as a semantic judgment. No duplicate labels or reference entries are removed. Compound/component coverage is not supported-interpretation recall. The original full event file remains unchanged.

**Human-dependent remainder:** the repaired follow-up form has 100 additional modern tasks and 25 inclusion-adjudication tasks, with no new human submissions saved during the technical check. The earlier joint approval remains recorded, but it does not supply new independent form responses or choose a consensus for eight differences between the two approved modern assistant passes. A new human-only/consensus analysis can run once actual reviewer responses exist. Current analyses use the saved approved decisions and original reviewer-specific labels; they do not fabricate fresh human judgments.

Reproduce recall evidence from the repository root with `python src/proquest_validation_completion.py`; rebuild the paper with `python Sol_paper/build.py` using a working environment. The broken root `.venv` is not used. Main tests passed: 97 offline, 33 scoring, 33 forecast checks. Relevant form, recall and completion tests also pass (28 total).
