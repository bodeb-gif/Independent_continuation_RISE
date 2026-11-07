# Validation follow-up — November 7, 2026

The recommendations are largely founded. This follow-up adds analyses and
review materials outside the paper. No manuscript, submission package, source
export, economic outcome, original human label, or recalled inventory was changed.

## Completed analyses

Reviewer 2's categorical labels were rescored using the existing deterministic
outcome rules and the original historical and modern sampling frames. All saved
reviewer 1 estimates were reproduced before the reviewer 2 comparison.

| Historical primary result | Reviewer 1 | Reviewer 2 |
| --- | ---: | ---: |
| Eligible national forecasts | 110/250 (44.0%) | 111/250 (44.4%) |
| Human-only accuracy | 39.1% | 45.0% |
| Human-only gap, pp [95%] | −10.9 [−20.8, −1.0] | −7.2 [−17.1, 2.7] |
| DSL accuracy | 41.8% | 47.8% |
| DSL gap, pp [95%] | −1.8 [−16.6, 12.9] | +1.8 [−12.8, 16.3] |

The central result is similar across references: fewer than half the sampled
machine-scored claims remain eligible national forecasts, and neither corrected
aggregate gap establishes an advantage or deficit. These are claim-weighted,
sampling-design intervals, conditional on the particular human labels and target
rules; they omit reviewer error and temporal generalization. Topic-specific
correction is still unsupported by the small reviewed subsamples.

The modern sample contains sixteen eligible cases under either reviewer.
Reviewer 2's weighted human-only eligible share is 30.8% [15.5, 46.1] and accuracy
60.5% [32.7, 88.2]. Its DSL accuracy is 3.0% [−68.0, 74.1], another unstable result.
The saved reviewer 1 modern DSL accuracy is negative. Neither is a useful
substantive probability estimate; every variant is retained in the CSV.
Reviewing 100 additional claims is justified but does not guarantee a stable DSL
ratio: design weights, scorable yield and estimator variability matter too.

`rescore_both_reviewers_estimates.csv` contains all original variants, including
strict horizons, article weights and the reviewer-1 exposure-batch subset.
For reviewer 2 that last subset is a comparison by reviewer 1's batch, not a
claim that reviewer 2 was exposed to machine labels. Reviewer 2's protocol
excludes all claim-level machine and reviewer 1 labels.

## Human agreement and exposure batches

Inclusion agreement and kappa reproduce the existing historical and modern audit.
The new file adds human–human and machine–human field agreement with kappas,
missing-field counts and exposure-batch splits.

| Inclusion comparison | Agreements | Kappa |
| --- | ---: | ---: |
| Historical, all | 233/250 (93.2%) | 0.840 |
| Initial exposed 100 | 92/100 (92.0%) | 0.813 |
| Next concealed 50 | 48/50 (96.0%) | 0.911 |
| Additional concealed historical 100 | 93/100 (93.0%) | 0.828 |
| Modern 50 | 42/50 (84.0%) | 0.633 |

On the 166 historical claims included by both reviewers, human–human agreement
is 95.8% for topic, 90.4% for direction, 88.6% for horizon and 94.6% for scope;
corresponding kappas are 0.930, 0.831, 0.805 and 0.891. Machine–human comparisons
use each named human's inclusion support, so differences in those percentages
are not automatically comparisons on identical cases. Missing or uncertain
fields receive no agreement credit; field kappa uses resolved pairs only. The
incompatible original current-state convention remains excluded. Batch contrasts
are observational, not randomized tests of anchoring.

## Exclusion taxonomy

The suggestion to code reasons is founded, but “roughly 75” is not the complete
audit denominator. There are 79 jointly excluded candidates, 96 exclusions by
reviewer 2, 87 by reviewer 1, and 104 candidates excluded by at least one.
Reviewer 2 already supplied categorical reason codes for all 96 exclusions.
Those were grouped using an explicit saved-code crosswalk, without adding source
interpretations or treating the groups as consensus reasons. The eight cases
excluded only by reviewer 1 still need reason coding in source context.

| Grouped reason from reviewer 2 | Cases |
| --- | ---: |
| Current or past conditions | 30 |
| Uncommitted/unresolved hypothetical | 19 |
| Unadopted policy counterfactual | 13 |
| Single-company or investment analysis | 10 |
| Generic or nonfalsifiable assertion | 10 |
| Completed-period or retrospective forecast | 7 |
| Policy action, advocacy or pledge | 4 |
| Explicit refusal to forecast | 1 |
| Noneconomic forecast | 1 |
| Performance target | 1 |
| Reviewer-1-only exclusions: reason still pending | 8 |

These categories explain exclusion under the implemented rubric. Some describe
forecasts outside that rubric rather than inherently erroneous newspaper claims.
The codes do not provide a causal explanation of extraction errors.

## Post hoc directional tests and band checks

The existing six price/market band comparisons were verified and saved separately
in `verified_price_market_band_checks.csv`. Their pointwise intervals stay below
zero conditional on machine interpretations; this check already existed before
this follow-up.

A new formal directional-association test estimates the difference in the
probability of a rise following opposing forecast directions. It uses CR1
calendar-block covariance and a t reference with number-of-blocks minus one
degrees of freedom. Five-year blocks retain shared articles and economic months;
2- and 10-year blocks are explicit sensitivities. Both claim and article weights
are retained. This is post hoc; twelve tests (2 topics × 2 weights × 3 block
lengths) form a stated local Holm family. Overlapping horizons across block
boundaries and historical nonstationarity remain limitations.

| Five-year result | Difference, pp | Unadjusted p | Holm p, 12-test family |
| --- | ---: | ---: | ---: |
| Markets, claim weights | −0.59 | 0.686 | 1.000 |
| Markets, article weights | −0.70 | 0.666 | 1.000 |
| Prices, claim weights | +3.39 | 0.024 | 0.287 |
| Prices, article weights | +3.53 | 0.033 | 0.358 |

The market association is near zero. The small positive price association does
not survive this multiplicity adjustment. These tests evaluate association of
machine-interpreted signs, not incremental information beyond economic controls,
causal target mismatch, or validated skill of source forecasters. They supplement
the previously saved block-bootstrap true-skill intervals; they are not an
independent-claim Pesaran–Timmermann p-value. The covariance implementation was
checked against statsmodels on an independently constructed synthetic example.

## Recall matching and remaining source work

The returned inventories contain 543 and 463 definite forecasts across the same
215 articles. Unique quote hashes plus identical source offsets identify **225
source-span correspondences**. The remaining queue has 318 first-inventory and
238 second-inventory annotations, including ambiguous repeated-span groups.
Correspondences are not semantic adjudication: one span can express multiple
assertions, and the reviewers can disagree about the quantity, geography or
timing. Source evidence must resolve splits, merges and omitted assertions.

Neither inventory defines an absolute “human recall ceiling”: both can omit a
forecast. Matching can estimate reviewer overlap relative to each inventory and
support a reviewer-specific pipeline recall calculation once source identities
and pipeline links are resolved. A full reviewer 2 pipeline recall number is
not calculated from the current incomplete correspondences.

Native Chrome control later restored access to the authenticated AppStream
Jupyter workspace. The source-free pack was uploaded and its ZIP hash verified.
All **30 price source checks were completed and saved in TDM**, explicitly as
assistant assessments. No new human review or human consensus was performed.
The original offline receipts below are supplemented by `live_tdm_20261107/`.

The fixed, source-free workpack prepares:

- 25 inclusion disagreements: 17 historical, 8 modern, with no adjudication votes
  entered. Consensus requires actual human agreement or a documented adjudicator.
- A 30-case simple random sample from 8,397 historical scored “prices down” claims,
  selected without economic outcomes. Quantity categories distinguish commodities,
  aggregate prices, inflation rates, other targets and ambiguity. All thirty
  now have assistant source classifications; the original pending sample remains
  unchanged as the sampling receipt.
- 100 new modern candidates, excluding the previous fifty. Six are selected per
  year, plus one in each of the four largest count-only strata. Conditional-new
  and combined sampling probabilities are saved for later weighted estimation.
  No new human annotations have been entered.
- Source-only recall article/span display and manual matching inputs, with
  separate annotator identities and human/assistant labels. Existing stage
  records can be linked through the original `baseline_vm_only.json` inside TDM.
  Missing stage records remain unknown.

Use `tdm_workpack_20261107.zip` through the established AppStream/Jupyter upload
workflow. The included notebook is unexecuted. It makes no model calls, checks
ordered-source prefix hashes, keeps machine attributes/outcomes hidden during
new source review, and exports validated category codes and identifiers. Never
export its executed source-bearing notebook. The pack was uploaded and its
reader was successfully exercised against all thirty original price sources,
including ordered-export prefix verification. The notebook file itself remains
unexecuted; source checks were conducted in a remote terminal using its helper.
The synthetic reader/export tests are distinct from these live checks.

## Completed 30-case price source spot-check

The fixed random sample was read in TDM using each source quote and original
article context. Additional context was displayed where OCR differences prevented
an exact initial anchor. Machine labels beyond the sample definition and economic
outcomes were not used to make the source assessments.

| Source quantity category | Cases |
| --- | ---: |
| General price level | 4 |
| Inflation rate | 8 |
| Commodity or sector prices, including housing | 7 |
| Other or ambiguous quantities | 7 |
| Asset prices | 2 |
| Foreign price or currency | 1 |
| Past observation rather than forecast | 1 |

Only **three** cases were assessed as clear national aggregate-price-decline
forecasts. The fourth general-price case was unclear about whether an actual
outcome prediction was made. There were 23 included forecasts of some economic
quantity, six exclusions under the eligibility rubric, and one unclear decision.
Inclusion alone does not make a forecast suitable for the CPI benchmark.

This directly supports the concern about scoring target mismatch. It does not
supply an independent human error rate, a revised corpus-wide deflation rate,
or a corrected economic accuracy estimate. The sample is small, and these are
assistant judgments that can be checked by humans.

`live_tdm_20261107/prices30_assistant_assessments_transcribed.csv` records the exact
category tuples entered in TDM, with sample addresses and frozen source hashes.
The original remote categorical event export contains 30 records, source/quote
hashes and timestamps; its visually verified SHA-256 is saved in the receipt.
The file remains in TDM: native coordinate input subsequently failed repeatedly
with `noWindowsAvailable`, despite window refresh, focus/zoom and kernel-reset
attempts. The local table is a transparent transcription, not a byte-for-byte
copy of that remote export. No source prose or executed source-bearing notebook
was downloaded.

Current dashboard metadata was also observed for the historical and modern
query datasets; the dated source-free receipt records query, date ranges and
counts. It describes the current dashboard, not immutable original request
history or completed-processing denominators.

## Reviewer provenance and framing decision

The author identifies reviewer 2 as Diego Mardian and confirms that Diego
annotated independently of the author's decisions, including independent review
of the same 215 recall articles. Diego helped somewhat, especially with the
paper. The author describes both reviewers' preparation as reading historical
newspapers, practicing labels and interpreting garbled OCR. Formal qualifications,
training duration, calibration examples and separation of practice from study
passages were not supplied. The exact statements are preserved in the dated
`reviewer_provenance_confirmation.json`; these facts have not been added to the
paper.

The human reviews remain complete under the author's confirmations. During
live inspection, the newest archive's summary recorded 463 definite forecasts
and `method=model_extraction`; the `human_passes` directory was empty. Asked
specifically about that location, the author clarified on November 7: "no the
model extraction pass is wrong. That's where we did the human extraction."
The dated correction identifies the archive location as the human extraction
location. This is an author-attested provenance correction; the conflicting
original technical metadata is preserved, and no separate manual override
history was recovered. The older `second_review_20261026` archive is explicitly
reference-exposed and is not substituted for the independent inventory. The
statement, observed metadata and evidence limits are saved in
`recall_metadata_reconciliation.json` and the live receipts.

The suggested **LLM extraction-validity framing is founded and recommended**:
source eligibility, human–human versus machine agreement, and recovery of meaning
are the lead findings. Economic comparisons illustrate how measurement choices
and source interpretation can change conclusions. Both reviewers' rescore
results support that framing, while neither establishes a general deficit in
newspaper forecasting skill. The current manuscript already moved toward this
framing in the November 5 revision; this follow-up prepares stronger evidence
for a later author-requested revision. No paper prose was edited or cut now.
A shareable Page was not created because the quoted offer was optional and the
user asked to keep this work outside the paper and report what was done.

## Reproduction and checks

Run from the repository root with the working research environment:

```sh
/tmp/proquest-validation-20261107-venv/bin/python src/proquest_validation_followup.py --out data/scored/proquest/validation_followup_rerun_NEW
```

The output directory must not already exist. The saved `analysis_code_snapshot.py`
records the exact analysis version used here. `audit.json` records input and
paper hashes, original reviewer 1 reproduction, sampling frames and service-call
count (zero). `CLAUDE.md` now reflects the October 22 second-reviewer attestation,
subsequent independence/training confirmations and authorized modern scope.

All **163 required main checks passed**. All **15 new focused checks passed**,
including lineage/append-prefix handling, source-free exports, sampling design,
matching ambiguity and independent covariance verification. The preexisting
human-rescore suite passed its four available checks; one optional neural-stack
compatibility check was skipped because that stack is absent from this working
environment. The broken repository-root environment was not used.
