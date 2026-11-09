# LOC validation and methods paper

Created November 8, 2026 for the LOC paper; moved to the LOC_validation branch on November 9.
Working title: *Recovering Economic Forecasts from Historical Newspaper OCR:
A Source-Grounded Validation Framework*.

## Distinct question

How reliably can an extraction and interpretation workflow recover economic
forecast claims from LOC newspaper pages? Study forecast existence, verbatim
spans, speaker attribution, economic target, geographic scope, direction, and
time horizon. Distinguish extraction errors from disagreements about a real
forecast's meaning. The contribution must rest on evidence about these tasks,
not on the use of an LLM alone.

The ProQuest economics paper on the `Bode_Econ` branch asks what reported forecasts
reveal about economic expectations and performance. It retains its ProQuest
human validation. This paper uses LOC evidence and its own denominators; the
two projects may share documented methods but not interchangeable results.

## Evaluation design to complete

1. Define the eligible LOC page population and retrieval process. Audit coverage
   by date, newspaper, layout/OCR quality, and forecast density. The imported
   partial shard is an explicit pilot; a broader frame is still needed for
   broader claims. Exclude old crisis-window exports from primary evaluation.
2. Freeze a rubric that separates forecast identification from economic labels.
   Preserve quoted and attributed forecasts, exclude retrospective descriptions
   and advertisements, and record ambiguity rather than infer meaning from
   subsequent economic outcomes.
3. Sample complete pages with known selection probabilities, including pages
   producing no machine claims. Obtain two independent blinded enumerations,
   preserve first-pass records, and adjudicate with source evidence. Choose
   sample size from a precision calculation that accounts for page clustering.
4. Compare a documented regex baseline, extraction, and extraction-plus-verifier
   on the same pages. Keep development and evaluation pages separate. Record
   prompts, model versions, seeds/settings, costs, failures, and retry policy.
5. Use one-to-one span matching followed by blinded adjudication of contested
   matches. Report precision, recall, field agreement and denominators, with
   uncertainty clustered by page and stratification/weights where applicable.
6. Investigate OCR errors, missed forecasts, false future tense, attribution,
   geography, conditional language, and horizon ambiguity. Measure what an
   extra verification pass removes and what it misses.
7. If outcome scoring is useful, use it only to demonstrate the consequences of
   interpretation choices under deterministic rules. It is a LOC methods
   diagnostic, not a transfer of the ProQuest paper's economic results.

## Evidence that already exists

The repository includes extraction and verification code, blinded review tools,
page-level recall sampling and matching, model-annotated development gold,
earlier consensus coding, monthly claims, and partial OCR. The inherited
benchmark results remain development evidence. New independent human page
validation and a defensible evaluation frame remain outstanding. No validation
results or manuscript conclusions should be invented to complete the outline.

## Paper exhibits and deliverables

| Exhibit | What it must establish |
| --- | --- |
| Retrieval and sampling flow | Pages available, eligible, sampled, reviewed and excluded, with zero-claim pages retained |
| Annotation and matching diagram | Independent first pass, adjudication, one-to-one matching, and unmatched-case review |
| Extraction comparison | Same-page precision and recall with source-page uncertainty and actual reference provenance |
| Label agreement | Field-specific denominators and disagreement types; consensus not relabelled independence |
| Error taxonomy | Source-grounded examples and frequencies within the declared frame |
| Reproduction package | Versioned code, prompts, hashes, sampling manifests, permitted source material and frozen judgments |

Use `paper/loc_validation/outline.md` as the new manuscript skeleton. Select a methods-oriented
journal after the validation contribution is established; the economics
journal shortlist belongs to the companion paper. No journal submission or
paid extraction is part of this repository setup.
