# Paired LOC claim reviews and methods preparation — November 24, 2026

Both submissions are definitive. The user explicitly confirmed Diego's review
on November 24; the word `draft` in its preserved filename is not its current
status. That confirmation is recorded in
`data/scored/loc/review1000_20261113/review_status_confirmation_20261124.json`.
Original workbook bytes, labels and historical import reports remain unchanged.

## Compilation and comparison

Exactly 1,000 candidate claim IDs match across Bode, Diego and the frozen
sample manifest, covering 952 source pages. There are no unmatched or duplicate
IDs. Records are joined by claim ID, with exact source-page and physical-line
checks. Repeated quotes and distinct source mentions are retained. No ProQuest
records, retrospective outcomes or model labels enter this comparison.

| Field | Eligible claims | Exact matches | Agreement | 95% page-bootstrap interval | Nominal kappa |
| --- | ---: | ---: | ---: | --- | ---: |
| Forecast validity | 1,000 | 891 | 89.1% | 87.3–91.0% | 0.710 |
| Quote support | 1,000 | 893 | 89.3% | 87.4–91.1% | 0.800 |
| Topic | 700 | 492 | 70.3% | 66.8–73.6% | 0.559 |
| Direction | 700 | 599 | 85.6% | 82.8–88.2% | 0.772 |
| Geographic scope | 700 | 523 | 74.7% | 71.6–77.9% | 0.660 |
| Horizon wording | 700 | 593 | 84.7% | 81.9–87.4% | n.a. |
| Speaker wording | 700 | 337 | 48.1% | 44.5–51.9% | n.a. |

Forecast validity and quote support use all 1,000 paired candidates.
Interpretation fields use only the 700 claims both reviewers mark `yes`;
the other 300 remain in the compiled data and their IDs are explicitly listed
as ineligible for each interpretation comparison. Conditional agreement does
not describe those disputed/non-forecast cases. `uncertain` is retained as a
forecast category, not dropped or recoded as `no`.

Intervals use 2,000 bootstrap replicates, seed 20261124, resampling whole source
pages from the 952-page paired sample and retaining all their sampled claims.
Conditional eligibility is retained within each resample, including pages
with no applicable interpretation labels. Intervals are 95% percentile
intervals with linear interpolation and no finite-population correction.
They describe the sampled eligible candidate frame, not all LOC newspapers.
The machine-readable report includes kappa intervals and valid replicate counts.

Kappa is nominal and unweighted for categorical fields. Free-text horizon and
speaker comparisons use exact strings; kappa is not calculated. Folding only
case and whitespace raises their agreement to 85.0% and 48.4%, respectively.
This diagnostic does not infer aliases, titles, missing context or semantic
equivalence, and does not replace any submitted label.

### Forecast validity cross-tabulation

Rows are Bode and columns are Diego; all 1,000 claims are included.

| Bode / Diego | yes | no | uncertain |
| --- | ---: | ---: | ---: |
| yes | 700 | 26 | 4 |
| no | 76 | 190 | 2 |
| uncertain | 0 | 1 | 1 |

The 109 off-diagonal cases include 76 Bode `no` / Diego `yes` and 26 in the
opposite direction. These are disagreements to resolve, not evidence that
either reviewer is correct. Topic disagreements are concentrated in 158
`general_business` / `other` cases (Bode / Diego). Scope disagreements include
74 `unclear` / `national` cases. Those boundaries and source evidence deserve
attention during adjudication. The 363 speaker-string differences need
source-grounded attribution review rather than automatic name matching.

## Adjudication package

There are 699 claims with at least one applicable label difference. Including
equal-but-uncertain forecasts and partial/missing source-support flags yields
724 claims requiring adjudication. Another 276 have identical applicable
labels and no source-support flags; agreement alone does not make them
adjudicated gold.

The queue has 1,830 field-level tasks. This includes 550 conditional
interpretation tasks for the 110 forecast-dispute/uncertainty cases: if the
final forecast label is `yes`, these fields need resolving even though they
were not eligible for initial both-yes agreement. If final `no` or `uncertain`,
mark interpretation tasks `not_applicable` and retain the gating rationale.
Source-support tasks retain partial support separately from full support.

Resolve forecast validity first, then source support, then topic, direction,
scope, horizon and speaker. Record final labels, exact source evidence/location,
adjudicator and rationale separately. All final answer cells start blank.
Never overwrite first-pass labels or silently resolve disagreements by
majority vote. Unverifiable sources remain explicit, with their denominators.

## Methods-testing preparation

A page-grouped development/evaluation split was created after this human-label
comparison and before model experiments. Sorting pages by SHA-256 of seed
20261124, a NUL separator and page ID assigns the first 190 pages to development
and the remaining 762 to evaluation. This gives 200 development claims and
800 evaluation claims, with no shared page IDs. The split is not described as
having preceded the human review or its descriptive comparison.

The separate model-input files contain candidate quotes, source identifiers,
dates, publishers, source URLs and locally available OCR only. They contain
no reviewer labels/notes, shared reference labels, original machine
interpretations, verifier prose or eventual outcomes. Do not give the compiled
workbook or reference files to a model under test.

Only one of the 952 pages (one claim) matches the repository's local 103-page
monthly OCR shard. Reviewer-reported source access is retained but is not a
substitute for reproducible local source text. Retrieve, preserve and hash the
other 951 pages before running full-sample source-grounded candidate
verification or page extraction. Do not silently substitute quote-only input
or evaluate only the one available page as if it covered the sample.

Use development pages to finalize the rubric and prompts. Freeze exact model
identifiers/interfaces, input mode, prompts, settings, pass counts and retry
policy before evaluation. Initial candidate model labels remain GPT-4o mini,
`sol 6.1` and DeepSeek; exact accessible endpoints are still to be recorded.
The experiment-plan and model-output-schema JSON files record the initial
design without starting any paid or external runs.

For this candidate-selected sample, compare one-pass interpretation with
source verification and selected same-model/different-model pipelines. Save
every pass and measure both useful revisions and damage to valid claims,
alongside tokens, costs, latency, failures and human review effort. Evaluate
against both first passes transparently until a separate adjudicated reference
is frozen; report field-specific denominators and source-page uncertainty.

Whole-page extraction and recovery-pass recall still require independent
blinded human enumeration on a page sampling frame, including zero-extraction
pages. These claim worksheets do not supply that reference. Keep any pages
used for prompt tuning out of that future held-out page evaluation.

## Files and reproduction

All derived comparison files are in `data/scored/loc/comparison_20261124/`:

- `compiled_reviews.jsonl` and `.csv`: all 1,000 paired records and unmodified labels.
- `comparison_report.json`: metrics, exact denominators, exclusions, confusion
  counts, intervals, input hashes, source coverage and split details.
- `adjudication_queue.jsonl` and `.csv`: unresolved field tasks with blank answers.
- `shared_labels_not_gold.jsonl`: exact shared applicable labels, with unresolved
  values left null and provenance explicit.
- `source_coverage.csv`: local OCR availability for every sampled page.
- `split_manifest.csv`: fixed page assignments.
- `model_inputs.jsonl`, `model_inputs_development.jsonl` and
  `model_inputs_evaluation.jsonl`: inputs separated from human reference labels.
- `experiment_plan.json` and `model_output_schema.json`: initial testing contract.

The comparison/adjudication workbook is also in Downloads as
`LOC_reviews_compiled_2026-11-24.xlsx`. Its statistics preserve the first-pass
comparison when later adjudication cells are filled. Reproduce the core
compilation with `python3 src/loc_review_comparison.py`; the default uses 2,000
page-bootstrap replicates. No model experiments were run in preparing this
package. See `validation_checks.json` for code checks and workbook export QA.
