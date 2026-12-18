# LOC validation and methods paper

Created November 8, 2026 for the LOC paper; moved to the LOC_validation branch on November 9.
Working title: *Recovering Economic Forecasts from Historical Newspaper OCR:
A Source-Grounded Validation Framework*.

## Distinct question

How reliably can an extraction and interpretation workflow recover economic
forecast claims from LOC newspaper pages? Study forecast existence, verbatim
spans, speaker attribution, economic target, geographic scope, direction, and
time horizon. Compare models and the benefits and costs of additional passes.
Distinguish extraction errors from disagreements about a real forecast's
meaning. The contribution must rest on evidence about these tasks, not on the
use of an LLM alone.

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
   on the same pages across the model and pass designs below. Keep development
   and evaluation pages separate. Record prompts, model versions,
   seeds/settings, costs, failures, and retry policy.
5. Use one-to-one span matching followed by blinded adjudication of contested
   matches. Report precision, recall, field agreement and denominators, with
   uncertainty clustered by page and stratification/weights where applicable.
6. Investigate OCR errors, missed forecasts, false future tense, attribution,
   geography, conditional language, and horizon ambiguity. Measure what an
   extra verification pass removes and what it misses.
7. If outcome scoring is useful, use it only to demonstrate the consequences of
   interpretation choices under deterministic rules. It is a LOC methods
   diagnostic, not a transfer of the ProQuest paper's economic results.

## Model and pass experiments — updated November 24, 2026

The LOC paper will compare extraction and interpretation methods across models
and test whether additional passes justify their costs. The current primary
panel is GPT-6.1 Sol (`gpt-6.1-sol`), Claude Opus 5.5 (`claude-opus-5-5`),
DeepSeek V4.1 Flash (`deepseek-flash`), Qwen3.5-4B and Qwen3.5-9B, with
Qwen3.5-27B as an optional capacity control. Official identifiers were checked
November 24; account access, serving/checkpoint revisions and native parameter
profiles remain to be frozen before runs. No LOC model performance is assumed.

Use `docs/loc/METHODS_PROTOCOL_20261124.md` and
`data/scored/loc/methods_design_20261124/` for the prepared protocol, documented
registry, ten primary one/two-pass conditions, secondary controls, prompt
templates and local smoke requests. The primary comparison reuses identical
pass-one outputs, then verifies with the same model and source. Independent
second-reader, cross-model verifier and approximate compute-matched one-pass
controls distinguish verification from anchoring and added compute. Alternative
methods include article/layout context, evidence spans, rubric examples,
selective small-to-strong routing, conventional classifiers, multi-reader
ensembles and scan-assisted OCR review. Executable switches for these variants,
result routing/aggregation and local baselines are now implemented in
`src/loc_method_switches.py`; see `docs/loc/METHOD_SWITCHES.md`. They are
implemented development methods, not completed model-accuracy experiments.

Use a staged design: develop prompts and select feasible configurations on
development pages, then freeze the primary comparisons before evaluating on
held-out pages with independent blinded human enumeration. Keep previously
reviewed development pages out of that evaluation. The existing 30,765 monthly
candidate records can inform development and inventories; they do not define
the page population or supply the human reference.

| Configuration | What each pass sees and does | Question |
| --- | --- | --- |
| One extraction pass | Full page OCR and a fixed extraction/interpretation rubric | How well does each model perform in one call? |
| Extraction plus verification | A second call receives the same source OCR and first-pass candidates; checks source support and fields, retaining every deletion and revision | Does verification improve precision or label accuracy, and does it remove true forecasts? |
| Extraction plus independent extraction | A fresh call sees the same full page OCR and rubric without first-pass outputs; candidate sets are compared with source-grounded matching | Does another extraction recover missed forecasts, and how many extra false positives or repeated mentions does it add? |
| Extraction plus targeted recovery | A second call sees full page OCR and first-pass candidates and explicitly searches for omitted forecasts | Does a search for omissions improve recall relative to independent extraction? |
| Recovery plus verification | A third call verifies the combined candidates against the source | Does combining recovery and filtering improve the quality/cost tradeoff? |

Begin with the one-pass and extraction-plus-verification comparisons for each
feasible model. Add recovery configurations and selected mixed-model pipelines
on development pages as resources allow; freeze any promoted comparisons
before held-out evaluation. Treat same-model and different-model verification
as separate configurations. A verifier limited to existing candidates cannot
demonstrate recovery of forecasts absent from those candidates.

Hold the page set, OCR input, rubric, output schema, and context policy fixed
across primary comparisons. Use the same prompt where supported and document
required provider adaptations. Log page truncation, chunking, failures, retries,
and exclusions; never silently drop hard pages or zero-output pages. Keep
source exports unchanged and preserve each pass's raw output and candidate
lineage. Any merging of candidates needs explicit source-level evidence and a
recorded rule; do not collapse distinct source mentions automatically.

Report precision, recall, and field agreement against the adjudicated human
reference with explicit denominators and paired differences on the same pages,
with uncertainty clustered by page. Track which true claims are added, removed,
or revised at every pass, including unsupported revisions. Human first-pass
enumerators must remain blind to all model outputs; keep their records separate
from subsequent matching and adjudication.

Report total and incremental token usage, billed cost at the recorded rate,
wall-clock latency, calls, failures/retries, and human adjudication workload for
each configuration. Compare quality both per page and at comparable cost
budgets, including a stronger single pass where feasible. On a prespecified
subset, repeat runs to measure output variability; log settings and seeds when
supported without assuming deterministic responses. Cap pass counts in advance
and use development evidence for stopping rules, not held-out results. More
passes are an empirical question: gains in coverage or accuracy must be weighed
against added cost, delay, correlated errors, and loss of valid claims.

Store derived run artifacts under `data/scored/loc/` with input hashes, page
manifests, configuration IDs, prompts, complete per-pass lineage, and evaluation
denominators.

## Whole-page pilot and offline audit

The November pilot ran the fixed regex condition on the 103 available monthly
OCR pages and the five whole-page stages with two local Qwen configurations
on six hash-selected pages. Treat these counts as exploratory extraction
diagnostics for the partial shard. Precision, recall, and field accuracy
require independent page references.

Rebuild the offline audit from the repository root with Python 3. The command
checks the OCR source, recorded artifact hashes, selected page frame, receipt
order, prompt hashes, and parsed results. It replays deterministic parsing and
OCR span checks and requires only the Python standard library.

```bash
pilot_dir=data/scored/loc/blind_extraction_20261124
python3 src/loc_blind_audit.py \
  --run "$pilot_dir/regex" --run "$pilot_dir/qwen_4b" --run "$pilot_dir/qwen_9b" \
  --out data/scored/loc/blind_extraction_audit_reproduction
```

The audit reports the shared scheduled population and the subset with usable
output on both sides of each comparison. A valid empty result and a verifier
with an empty draft each contribute zero candidates. A malformed, truncated,
or blocked stage stays visible in the availability breakdown and contributes
no count to the paired totals. The combined recovery count includes the first
extraction and any additions, preserving all occurrences. A locatable quote
must match one OCR span verbatim or after whitespace normalization.
Overlap with first-pass spans and verifier decisions are diagnostic measures.

For new extraction runs, `src/loc_blind_extract.py --resume --out RUN_DIR`
continues a running format-1 ledger after the last complete stage receipt.
The command checks the source, page frame, code, runtime, and recorded model
configuration before appending. A saved stage keeps its original response and
seed, including any recorded failure. A stage interrupted before its receipt
was written starts again with the same seed on resume. Track interruptions
separately when estimating compute spent on unfinished calls. A torn final
line requires inspection before resumption. The original November ledgers
can be audited in place.

Reserve independent whole-page annotation for a separately documented sample.
Each reviewer should receive the source page, print-time metadata, rubric, and
a form for explicit zero-claim pages. Freeze first-pass responses before
showing any candidate sets. The adjudicated records should name the source
occurrence with an OCR span or an explicitly recorded scan location. Resolve
ambiguous or contested overlaps before interpreting unmatched cases as misses
or false positives, and report any unresolved cases with their page counts.

## Evidence that already exists

The repository includes extraction and verification code, blinded review tools,
page-level recall sampling and matching, model-annotated development gold,
earlier consensus coding, monthly claims, and partial OCR. The inherited
benchmark results remain development evidence. A user-supplied completed Bode
claim-verification workbook was received November 17, 2026: 1,000 sample records,
stored unchanged with extracted responses and an import report. Diego's
submission for the same 1,000 claims was received and explicitly confirmed as
definitive by the user on November 24, 2026. Both first passes remain intact.
The paired comparison, source audit, separate adjudication queue and fixed
page-grouped development/evaluation inputs are documented in
`docs/loc/REVIEW_COMPARISON_20261124.md`. No final adjudication or model runs have
been completed. See `docs/loc/DATA_STATUS.md` for the receipts and exact
denominators. Independent human page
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
