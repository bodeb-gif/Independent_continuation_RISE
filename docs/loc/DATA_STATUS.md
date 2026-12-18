# LOC data and validation status — updated November 24, 2026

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
| Returned 1,000-claim reviews | Bode received November 17 and Diego received November 24, 2026; both definitive, each with 1,000 matched records on the same 952 pages | First-pass comparison compiled; 89.1% forecast-validity agreement, adjudication outstanding |
| Recall pilot | 24 pages from the partial shard | Blinded packet; model-reference comparisons cannot establish absolute human recall |
| Earlier claim coding | `validation/handgrade_newspapers/` | Consensus/reconciled coding; not independent human–human agreement or whole-page recall |
| Earlier raw/graded/v2 claims | Other files in `data/claims/` | Legacy LOC development; exclude from the new paper's evaluation population unless a separate protocol justifies a defined use |

## Claim verification packets prepared November 13, 2026

Two separate Excel workbooks were prepared in Downloads for Bode and Diego,
each containing the same 1,000 sampled monthly claim records in a different
fixed random order. At preparation, all human response cells were blank;
model interpretations and reasoning were absent. The workbooks include a
shared rubric and source navigation links. See the November 17 and November 24
receipts below for returned workbooks.

The sample uses seed 20261113 and samples records without replacement from
30,539 eligible monthly candidates after excluding 226 records on pages in
known prepared LOC review/recall packets or development gold. The combined
exclusion list contains 91 page IDs. The sample spans 952 source pages. No
claim deduplication was performed. Input hashes, exact source line numbers,
page IDs, inclusion probabilities, exclusion sources, and packet checks are
retained in `data/scored/loc/review1000_20261113/`.

This is claim-level verification and interpretation review, not independent
full-page enumeration or a recall sample. Source pages are not embedded;
representative automated LOC source requests returned HTTP 403, so reviewers
must record actual source access and mark inaccessible cases separately.
LOC issue and source-frame links aid navigation; they are not verified exact
page matches. The exact-page OCR link derives from each raw source page ID.
Preserve independent first passes before discussion or separate adjudication.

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

## Returned Bode claim review — November 17, 2026

The user supplied `LOC_review_Bode_1000_completed.xlsx` as one of the two
review assignments. A byte-identical copy is preserved at
`validation/loc_review/received/bode_20261117/LOC_review_Bode_1000_completed.xlsx`.
Its SHA-256 is
`5539f387d09ce9affdee810194a505c09dfb3b0b15a03d3fdcbe1e4b27fb268e`.
The submitted workbook and its labels were not edited.

All 1,000 claim IDs match the frozen sample, with no duplicate, missing, or
unexpected IDs. Candidate quotes and all other non-response fields match the
original blank packet. All 1,000 rows meet the workbook's conditional
completion and label rules. The submitted forecast decisions are 730 `yes`,
268 `no`, and 2 `uncertain`, with denominator 1,000. Interpretation fields are
applicable to the 730 `yes` records. Reported quote support is 261 `verbatim`,
638 `OCR_variation`, and 101 `partial`, with denominator 1,000; partial support
remains distinct from full support. Reported source inspection is 994 `OCR`
and 6 `both` (OCR and scan), with denominator 1,000.

Responses are stored without label changes in
`data/scored/loc/review1000_20261113/reviews/bode_20261117/responses.jsonl`.
The adjacent `import_report.json` records hashes, source row linkage,
denominators, completion checks and provenance. The import treats these as
user-supplied first-pass labels; it does not independently establish authorship,
blinding, independence or actual source access, and did not reverify the OCR.

At the November 17 receipt, Diego's review had not been received. No
inter-reviewer agreement, consensus, adjudication, model-agreement or
extraction-performance estimates were computed during that import. This
claim-selected sample cannot estimate recall. Keep the submitted first pass
intact when a second review or adjudication arrives.

## Returned Diego review — November 24, 2026

The user supplied `LOC_review_all_1000_draft_2026-11-17.xlsx` after asking
whether both reviews were present. `Instructions!B4` identifies the reviewer
as Diego, and the row order matches the original Diego packet. A byte-identical
copy is preserved at
`validation/loc_review/received/diego_draft_20261124/LOC_review_all_1000_draft_2026-11-17.xlsx`.
Its SHA-256 is
`e9df932c338b944a823797c6db0f1632c97a8d79d4dc0ed602d1c5b1b5712351`.
The user explicitly confirmed this submission as definitive on November 24,
superseding the earlier filename-based draft inference. The original filename
is retained; its date is not treated as an established completion date.
No workbook cells or submitted labels were
changed, and Bode's archived submission and historical import report remain
unchanged.

All 1,000 claim IDs match the frozen sample, with no duplicate, missing or
unexpected IDs. All non-response fields match the original Diego packet.
All 1,000 rows meet the workbook's conditional completion and label rules.
Forecast decisions are 776 `yes`, 217 `no` and 7 `uncertain`, with denominator
1,000. Interpretation fields apply to the 776 `yes` records. Reported quote
support is 338 `verbatim`, 578 `OCR_variation` and 84 `partial`, with denominator
1,000. Reported source inspection is 988 `OCR` and 12 `both`, with denominator
1,000. These source-support and inspection entries were not independently
reverified during import.

Unmodified responses and the import report are in
`data/scored/loc/review1000_20261113/reviews/diego_draft_20261124/`.
The current receipt index is `data/scored/loc/review1000_20261113/review_receipts.json`.
The explicit user confirmation establishes definitive status for this
submission. Authorship, independent completion, blinding and actual source
access were not separately audited during import. No agreement, consensus,
adjudication or model-performance estimates were produced during the initial
receipt. The subsequent comparison is documented below. The claim-selected
design still does not provide an extraction-recall denominator.

## Definitive paired comparison — November 24, 2026

Both first passes are compiled by claim ID with raw labels intact under
`data/scored/loc/comparison_20261124/`. Definitive status is recorded separately
from historical import metadata in
`data/scored/loc/review1000_20261113/review_status_confirmation_20261124.json`.
Forecast validity agrees on 891/1,000 claims (89.1%; nominal kappa 0.710,
95% page-bootstrap agreement interval 87.3–91.0%). Both reviewers mark 700
claims `yes`; interpretation agreement uses that explicit denominator.

There are 699 claims with applicable label differences and 724 requiring
adjudication when uncertainty and source-support flags are included. The
1,830 field tasks have blank final labels; the 276 fully agreeing unflagged
claims are not relabelled adjudicated gold. Only one of the 952 sampled pages
is in the local monthly OCR shard. A page-grouped 200-claim development /
800-claim evaluation split and label-free model input files are prepared.
No model runs or final reference adjudication have been performed. Full
results, denominators, readiness limits and reproduction instructions are in
`docs/loc/REVIEW_COMPARISON_20261124.md`.

## Prepared model-methods design — November 24, 2026

`docs/loc/METHODS_PROTOCOL_20261124.md` defines five primary models, each with
one-pass and two-pass same-model verification conditions, plus independent
reader/cross-model controls and an optional Qwen3.5-27B capacity comparison.
Official model IDs and methodological sources are recorded in
`data/scored/loc/methods_design_20261124/`. The requested smaller `gwen` models
are interpreted as Qwen3.5-4B and Qwen3.5-9B. Versioned prompts and an offline
logical-request compiler are prepared. Fifteen quote-only development smoke
requests cover three cases and five models; they have not been executed and
do not establish source verification or accuracy. Confirmatory runs still
require source retrieval, separate adjudication and frozen model/run profiles.

## Implemented method switches — November 24, 2026

`src/loc_method_switches.py` now implements explicit source context, evidence
schemas/checks, matched adjudicated development examples, decomposition,
same/cross-model review, selective routing, independent readers, three-reader
aggregation, scan-file validation and operational abstention. The local
baselines include regex, majority and TF-IDF logistic classification, with
page-separated training and grouped development cross-validation.

Functional preparation and unscored regex predictions are stored separately
under `data/scored/loc/method_switches_20261124/`. The regex baseline produced
200 development predictions without reading human labels or invoking a model.
Source-based variants explicitly retain blocked cases: none of the 200
development claims has local OCR. Supervised/example arms remain blocked
until separately completed adjudication is provided. No external inference
calls, human label changes, accuracy results or recall estimates were produced.
Usage, dependencies and the version 2 request/result contracts are in
`docs/loc/METHOD_SWITCHES.md`. Earlier packages and original first passes are
preserved.

## Whole-page extraction pilot and offline audit — December 1, 2026

The November pilot files in `data/scored/loc/blind_extraction_20261124/`
contain a regex ledger for all 103 local OCR pages and two six-page Qwen ledgers.
These whole-page runs use the partial monthly shard as their frame. The
candidate-level experiment described above uses a separate population.

`data/scored/loc/blind_extraction_audit_20261201/audit.json` verifies the three
saved runs against the raw OCR. The two models shared six scheduled pages.
Both produced usable outputs on all six for first extraction and its
verification, and on four for independent extraction, targeted recovery, and
verification after recovery. These are stage-availability and OCR-span
diagnostics. Human evidence is required for accuracy and recall.

All three invalid targeted-recovery responses returned a `claim_id` field
outside the frozen response schema. The audit preserves the original errors
and reports this more specific diagnosis from the saved raw responses.

The audit command and the resume procedure for future runs are documented
under [Whole-page pilot and offline audit](PAPER_PLAN.md#whole-page-pilot-and-offline-audit).
