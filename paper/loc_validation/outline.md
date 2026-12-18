# LOC methods manuscript outline

Working title: **Recovering Economic Forecasts from Historical Newspaper OCR:
A Source-Grounded Validation Framework**.

This is a new paper outline, not a completed draft or a copy of the ProQuest
manuscript. Consult `../../docs/loc/PAPER_PLAN.md` and `../../docs/loc/DATA_STATUS.md` before
filling results. No new empirical estimates are asserted here.

1. **Introduction.** Why explicit future claims are difficult to recover from
   newspaper OCR; why forecast existence, meaning, and eventual correctness
   are separate measurement questions; the validation contribution.
2. **Sources and population.** LOC collection, page retrieval, availability,
   sampling, OCR limitations, and the difference between the development set,
   partial-shard pilot, and final evaluation population.
3. **Annotation design.** Inclusion rules, span boundaries, economic fields,
   independent blinded first passes, adjudication and disagreement retention.
4. **Extraction and verification.** Reproducible baselines, model/prompt versions,
   quote anchoring, handling empty outputs, and the verifier's role. Compare
   GPT-6.1 Sol, Claude Opus 5.5, DeepSeek V4.1 Flash, Qwen3.5-4B/9B and an
   optional Qwen3.5-27B capacity control using recorded provider/model identifiers. Distinguish
   single-pass extraction, verification, independent re-extraction, targeted
   recovery, and selected mixed-model pipelines; freeze configurations before
   held-out evaluation. Include independent-reader and compute controls, and
   staged tests of source context, evidence grounding, conventional classifiers
   and selective cascades. See `../../docs/loc/METHODS_PROTOCOL_20261124.md`.
   Use the [whole-page pilot audit](../../docs/loc/PAPER_PLAN.md#whole-page-pilot-and-offline-audit)
   to report stage availability and source-span counts on the paired pages.
5. **Evaluation.** One-to-one matching, manual resolution, precision/recall,
   field-specific agreement, sample weights, page dependence, and uncertainty.
6. **Results.** Populate only from completed LOC validation with exact provenance;
   show errors and subgroup coverage without replacing absent evidence with
   earlier model-gold or reconciled-consensus statistics. Report paired model
   and pass comparisons, true claims gained and lost at each pass, field
   revisions, run variability, and quality relative to total/incremental cost,
   latency, and human adjudication effort.
7. **Interpretation and limitations.** Generalization beyond sampled pages,
   OCR and retrieval selection, boundary ambiguity, and consequences for
   subsequent economic research.
8. **Reproducibility.** Available code, permitted source material, hashes,
   manifests, annotations and separation from the ProQuest economics study.

Supplement: rubric, prompts, source examples, complete comparison tables,
matching adjudications, and development-versus-evaluation history.
