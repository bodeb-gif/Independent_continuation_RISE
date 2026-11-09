# LOC data and validation status — November 8, 2026

This is an inventory of inherited evidence, not a completed validation study.
The full original project is retained on this branch. Hashes and import paths
for the added LOC planning files and partial OCR are in `BRANCH_IMPORT_20261109.json`.
Machine-readable observed counts are in `IMPORTED_DATA_COUNTS_20261108.json`.

| Material | Available evidence | Interpretation |
| --- | --- | --- |
| Monthly extracted claims | 30,765 records on 11,736 page IDs in `data/claims/claims_monthly.jsonl` | Candidate collection; every physical JSONL line parses; valid Unicode line separators inside strings are preserved |
| Monthly OCR | 103 pages in `data/loc/partial/pages_monthly.shard1of153.jsonl` | Partial shard only; no full-corpus recall denominator |
| Monthly frame files | `monthly_manifest.csv`, `monthly_denominators.csv` beside the shard | Retained source frame records; their presence does not imply all OCR is local |
| Development gold | 16 pages and their claim enumerations in `validation/gold_extraction/` | Model annotations; selected crisis-window pages, not human validation |
| Prepared claim review | 120 candidates on 62 pages | A review interface and selection manifest, not completed reviewer responses |
| Recall pilot | 24 pages from the partial shard | Blinded packet; model-reference comparisons cannot establish absolute human recall |
| Earlier claim coding | `validation/handgrade_newspapers/` | Consensus/reconciled coding; not independent human–human agreement or whole-page recall |
| Earlier raw/graded/v2 claims | Other files in `data/claims/` | Legacy LOC development; exclude from the new paper's evaluation population unless a separate protocol justifies a defined use |

The original gold protocol's assertion that crisis selection cannot bias
extraction performance is not adopted here. OCR, layout, forecast prevalence,
and economic context can affect extraction quality. Generalization requires
appropriate coverage and validation. Also, a kappa threshold alone does not
establish construct validity, independent coding, or publication readiness.

Do not describe multiple files containing shared or reconciled labels as
independent reviewers. Preserve the original consensus and reconciliation
history when citing any earlier agreement statistic. No new human judgments
were created during this repository split.

Before a paper-level recall result, reconcile a complete eligible page frame or
define a narrower defensible population; sample pages including empty extractor
outputs; obtain independent blinded full-page human enumeration; adjudicate
disagreements; retain unmatched spans; and report sampling weights and
page-clustered uncertainty. The 103-page shard is suitable for a pilot, not an
unqualified estimate for all LOC newspapers.

The original project source exports remain unchanged. The three partial LOC
page/frame files were copied without edits from the standalone repository,
which originally obtained them from the neighboring practicum checkout.
Historical review manifests retain their original paths and hashes.
