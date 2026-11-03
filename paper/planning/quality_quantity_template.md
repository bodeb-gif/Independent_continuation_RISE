# Quality & Quantity: ranked paper-building template

Prepared November 1, 2026. Selected target: **Quality & Quantity — International Journal of Methodology, Springer Nature**. This is the current planning template; the earlier JCSS version remains an alternative.

The [journal homepage](https://link.springer.com/journal/11135) lists a **7-day median from submission to first decision**. This metric is not a publication deadline or acceptance guarantee. The [scope](https://link.springer.com/journal/11135/aims-and-scope) makes methodology and measurement the natural emphasis; the ranking below follows that contribution.

## 1. The argument to build the paper around

**Proposed title:** *Validating newspaper economic forecasts: Precision, recall, and the consequences of measurement choices*

**Central claim:** Evaluating historical expectations requires three separate checks: whether a passage is a forecast, whether forecasts were missed, and whether the extracted meaning matches the outcome used to score it. Better candidate precision alone does not establish better economic measurement.

Use the annual verified ProQuest corpus, **1900–2010**, as the primary analysis and annual raw exports as sensitivity data. The two precision reviewers assessed 300 candidates overall: **250 historical candidates are the primary validation population**, and 50 modern candidates are a separately identified supplement. The two recall reviewers cover the same **215 historical articles**, based on the author's completion confirmations. Do not pool these denominators or combine their estimates into one validation percentage. LOC and old crisis-window economic results are excluded. Modern economic/model results are outside this template's active analysis scope.

## 2. Ranked findings: most important to least for this paper

The ranking is an editorial judgment about relevance, evidentiary strength, and what readers learn. It is not a ranking of p-values or a prediction of future citations.

| Priority | Finding and role | Numbers available now | Placement and limit |
| --- | --- | --- | --- |
| **1** | **Additional verification improves precision while losing valid forecasts.** Strongest completed methods result; leads the abstract and results. | Historical reviewer 1: 70.8% → 77.6%, gain +6.77 percentage points, 95% interval [3.82, 10.01]; 25 invalid candidates removed, 11 valid lost. Reviewer 2: 68.4% → 76.6%, +8.24 points [5.18, 11.58]; 29 invalid removed, 7 valid lost. Same 250 candidates; 214 retained. | Main text, Table 2 and Figure 1. This tests an **additional pass on already verified candidates**, not the original production verifier. Retention of accepted candidates is not source-level recall. Preserve the alternative treatment of reviewer 1's unclear case. |
| **2** | **Economic conclusions depend on target, horizon, tolerance band, and comparator.** Most consequential measurement lesson. | On the same 9,260 employment claims, accuracy is 34.2% under the original band and 57.6% under sign-only scoring. The sign-only gap changes from +10.8 points for falling unemployment to −8.2 for rising payroll employment; both gap intervals include zero. | Main text, Table 4 and Figure 2. These are matched measurement sensitivities, not validated corrections or established superiority reversals. A numeric machine horizon is not proof of explicit source timing. |
| **3** | **Price forecasts fall well below a matched always-rising-price baseline.** Clearest economic scoring deficit under the saved contract. | About 46.0% versus 74.5%; gap −28.57 points. Adjusted five-year interval [−36.46, −14.07]. 22,531 claims, 16,098 articles. | Main economic result, Table 5 and Figure 3. Survives the saved local 15-contrast adjustment at 2-, 5-, and 10-year blocks. Conditional on machine interpretation; price levels and inflation acceleration differ. |
| **4** | **Market forecasts also trail the matched always-rising-market baseline.** Supporting economic result. | About 38.7% versus 58.3%; gap −19.59 points. Adjusted five-year interval [−34.65, −0.39]. 25,546 claims, 16,159 articles. | Same table/figure as prices. Less decisive than prices because the interval approaches zero and the broad index may not match the asset forecast. Show other topics alongside these results. |
| **5** | **Cross-topic outlooks may carry employment information.** Potentially interesting economics, with weaker robustness. | Saved exploratory discovery: about 0.25 percentage points more six-month unemployment improvement per standard deviation of the other-topic index; 694 origins. Original 204-test adjusted p = 0.0249. | Short exploratory subsection or supplement. Temporal-placement and richer-control challenges weaken the evidence. Do not label it causal or a new independent confirmatory discovery. |
| **6** | **Predictive applications do not establish stable incremental superiority.** Sets the boundary of the contribution. | Selected historical macro comparison: Brier improvement about 0.0099, interval [−0.0637, +0.0808]. Original claim-level GRU average-precision gap interval [−0.1912, +0.2102]. | Short final results subsection; full architecture/seed results in the supplement. Keep tasks, samples, baselines, and metrics separate. Failure to establish superiority is not proof of no information. |

**Recall is completed human validation.** Put it immediately after precision in the main results. Both human reviewers completed extraction on the same 215 articles, as reaffirmed by the author on November 2. The first reference contains 543 definite forecasts; the second contains 463 definite and 135 uncertain candidates. Report the saved numerical pipeline comparison against the first reference, and preserve the second completed inventory separately. Do not describe human review as unfinished or infer a second reviewer-specific percentage from inventory totals. The current reporting is in `Sol_paper/main.tex` and its `human_recall_completion.csv` supplement.

## 3. Exact manuscript order

Draft toward **7,000–8,000 words including abstract, references, and captions**, leaving room below the journal's 10,000-word ceiling. The journal states 5,000–10,000 words, with about 7,500 typical; its posted rule does not specify every component, so count conservatively. This skeleton is shorter because it contains prompts, not a complete article.

| Section | Writing instruction | Approximate words |
| --- | --- | ---: |
| Abstract | Problem → separate human precision/recall designs → strongest numerical result → measurement consequence → bounded contribution. | 180–220 |
| 1. Introduction | Explain why newspaper expectations matter; distinguish inclusion, completeness, and meaning; state three contributions in that order. Preview ranks 1–3 without listing every experiment. | 800 |
| 2. Related research | Locate the work among text measurement, historical expectations, forecast evaluation, and cost-quality filtering. Explain the specific contribution beyond generic sentiment prediction or LLM annotation. | 600 |
| 3. Data and research design | Historical corpus, source lineage, separate sampling frames, reviewer provenance, deterministic outcome rules, weights, print-time inputs, and temporal evaluation. | 1,300 |
| 4. Human validation: precision, recall, and interpretation | Lead with rank 1; then report each recall reference separately; then attribute agreement and unresolved cases. Keep validation of source extraction distinct from economic correctness. | 1,600 |
| 5. How measurement changes economic conclusions | Rank 2 first; then ranks 3 and 4 together, with all topics and the adjusted intervals visible. | 1,300 |
| 6. Exploratory information and predictive applications | Rank 5, then rank 6. Explain benchmark strength and dependence without presenting every model search as a contribution. | 450 |
| 7. Discussion | What researchers can use; what filtering fails to solve; source coverage, temporal dependence, reviewer uncertainty, and prior search exposure. | 600 |
| 8. Conclusion | Restate the measurement contribution and its strongest evidence; no new findings. | 200 |

### Title page and abstract fill-in

Title: **[Use the proposed title or a shorter substantive version]**

Author details: **[Prepare full author list, affiliation/address, corresponding email, ORCID, and declarations privately for the submission portal. Keep identities out of the review manuscript.]**

Abstract paragraph template:

> Newspaper archives preserve economic expectations, but using them as data requires distinguishing forecast inclusion, extraction completeness, and economic interpretation. We study annual ProQuest newspaper exports for 1900–2010, containing 274,070 retained candidates and 175,855 deterministically scorable claims. Precision is assessed by two human reviewers on [250 historical candidates; identify the separate 50-candidate modern supplement]; recall is assessed by two human reviewers on [215 common historical articles]. An additional verification pass raises historical candidate precision by [reviewer-specific gains and intervals], while discarding [reviewer-specific valid-claim counts]. Whole-article review yields [reviewer-specific detection recall and uncertainty after matching; leave blank until calculated]. On fixed employment observations, changes to outcome definitions and comparators alter measured performance substantially. Price and market forecasts also underperform matched fixed-direction baselines under the saved scoring contract. [State one principal limitation of semantic interpretation and dependence.] These findings show [the narrow contribution about validation and economic measurement, without claiming an adjudicated gold standard or established predictive superiority].

Keywords: economic expectations; newspaper archives; measurement validity; human validation; forecast evaluation; computational social science.

## 4. Main-text exhibits

| Exhibit | What to show | Why it earns space |
| --- | --- | --- |
| Table 1 | Corpus flow and the separate validation samples: primary historical claims, scorable subset, 250 historical precision candidates, 215 recall articles; identify the 50 modern validation candidates separately. | Makes every denominator traceable. |
| Table 2 / Figure 1 | Precision before/after the extra pass, paired intervals, invalid removals, valid losses, and accepted-candidate retention for both reviewers. | Supports the strongest completed methods claim and its tradeoff. |
| Table 3 | Raw versus retained detection and interpretation recall against each reviewer; reference counts, matched counts, missing-stage coverage, ambiguity, and intervals. | Measures omissions separately from precision. Latest reviewer-specific cells remain unfilled until source matching is complete. |
| Table 4 / Figure 2 | Same 9,260 employment claims under different bands and targets, with fixed baselines and gap intervals. | Shows the consequence of measurement choices without changing the sample. |
| Table 5 / Figure 3 | All five economic populations, paired accuracy gaps, and simultaneous block intervals; visually emphasize prices and markets. | Makes the strongest economic deficits visible while retaining less conclusive comparisons. |

Keep full label-field results, reviewer disagreements, bootstrap details, all alternative blocks, publisher/era breakdowns, cross-topic challenges, and neural architecture/seed comparisons in the supplement. Move corpus size and pipeline engineering out of the headline unless they directly support the argument. Exclude LOC cost projections from this paper.

### Recall table: fill without inventing a second estimate

| Reference | Pipeline stage | Coverage | Detection recall | Interpretation recall | Status |
| --- | --- | --- | --- | --- | --- |
| Original saved reference, credited to Bode | Raw | 203 paired articles; 532 reference forecasts | 340/532 = 63.9% | 91/532 = 17.1% | Existing saved comparison; preserve reference and matching qualifications. |
| Original saved reference, credited to Bode | Retained | Same paired support | 273/532 = 51.3% | 80/532 = 15.0% | Twelve of 215 articles lack retained-stage records; absence remains unknown. |
| Latest human reviewer, author-confirmed | Raw | [Matched coverage / definite reference count] | [Matched / reference, interval] | [Correctly interpreted / reference, interval] | 215 inventories; 463 definite forecasts, 135 uncertain candidates. Matching and rates pending. |
| Latest human reviewer, author-confirmed | Retained | [Matched coverage / definite reference count] | [Matched / reference, interval] | [Correctly interpreted / reference, interval] | Keep uncertain candidates separate; do not infer a match from equal labels or overlapping totals. |

Do not average 543 and 463 inventories into an adjudicated denominator. Do not label the earlier reference-exposed supported subset or expanded exploratory reference as the latest independent reviewer. Author confirmation establishes human review provenance; it does not establish independence, blinding, adjudication, or agreement. The original exported metadata are preserved alongside the dated confirmation.

## 5. Paragraph template for every result

1. **Claim:** State the single conclusion, in one sentence.
2. **Evidence:** Give the population, numerator/denominator or effect, comparator, and uncertainty.
3. **Meaning:** Explain why the result changes measurement or interpretation.
4. **Boundary:** State the specific unresolved issue beside the result.
5. **Connection:** Explain why the next result follows.

Example opening for rank 1:

> An additional verifier selectively removes invalid forecast candidates, but also removes valid ones. In the 250-candidate historical audit, precision rises from 70.8% to 77.6% against reviewer 1 and from 68.4% to 76.6% against reviewer 2. The same pass drops 11 and 7 candidates those reviewers accept. This supports precision enrichment on the reviewed sample; it does not establish improved attribute interpretation or complete coverage of newspaper forecasts. We therefore next assess omissions using full-article inventories.

## 6. Evidence map and drafting checks

All paths below are relative to the repository root.

| ID | Canonical evidence | Use |
| --- | --- | --- |
| V1 | `data/scored/proquest/important_findings_20261024/verification_effects.csv`, `verification_tests.csv`, `verification_sensitivities.csv` | Historical precision gains, retained-candidate tradeoffs, uncertainty and corrected tests. |
| V2 | `data/scored/proquest/verification_pass_audit_20261022/summary.json`; `data/scored/proquest/reviewer2_300_v1/human_review_attestation_20261022.json` | Two precision reviewers, sample separation, inclusion agreement and exposure. |
| R1 | `data/scored/proquest/recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations/comparison/recall_metrics.csv` | Existing reference-specific recall comparison; not a second estimate from the latest inventory. |
| R2 | `data/scored/proquest/recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/article_summary.csv`, `categorical_claims.csv`, `uncertain_candidates.json`; `data/scored/proquest/recall_215_20261025_v1/reviewer2_human_attestation_20261101.json` | Latest inventory and author-confirmed second human recall reviewer. |
| M1 | `data/scored/proquest/benchmark_interpretation_v2/primary_comparisons.csv`; `data/scored/proquest/benchmark_input_review_v1/summary.json`; `docs/PROQUEST_ANALYSIS_DEEP_DIVE.md` | Matched band and target sensitivity. |
| E1 | `data/scored/proquest/target_robustness_v1/primary_verified_topics.csv`; `data/scored/proquest/important_findings_20261024/accuracy_tail_refinement.csv` | Economic point estimates and refined simultaneous intervals. |
| X1 | `data/scored/proquest/important_findings_20261024/report_content.json`; archived discovery and block-follow-up paths listed there | Cross-topic candidate and its failed challenges. Use archived committed evidence if the ignored working directories are absent. |
| P1 | `data/scored/proquest/macro_benchmark/summary.json`; `data/scored/proquest/rnn/summary.json` | Historical predictive applications; check task-specific denominators before quoting. |

Before turning this template into a submission: complete reviewer-specific recall matching and uncertainty, expose unresolved cases, verify the reference-to-reviewer mapping, confirm source-supported horizons and target interpretations, and reconcile every displayed count with its saved table. Keep the local 15-contrast accuracy adjustment distinct from the broader exploratory search. No new models, source review, or statistical tests were run to prepare this outline.

## 7. Quality & Quantity packaging and writing sequence

The [author guidelines](https://link.springer.com/journal/11135/submission-guidelines), checked November 1, 2026, specify 5,000–10,000 words, a 150–250-word abstract, 4–6 keywords, author–year citations, an alphabetized reference list, and headings no deeper than three levels. Editable LaTeX or Word and a compiled PDF are accepted. The supplied skeleton uses single-column Springer Nature `sn-basic`; that layout is an editorial choice, not a claimed journal requirement.

The journal's newer submission-system notice takes precedence over its older title-page wording. Keep identities and declaration details in the private author worksheet for portal entry, and keep reviewer-facing files anonymous. The [linked submission-system instructions](https://www.springernature.com/gp/snapp/submitting/how-to-submit/double-anonymous) also cover metadata and related files. Do not upload the private worksheet or this evidence-linked outline as anonymous supplementary material.

The review manuscript includes an anonymous data/code-access field and a Methods field for actual AI use. Identity, funding, competing interests, contributions, acknowledgments, and ethics/consent details belong in the private worksheet and portal fields. Confirm actual declarations; do not invent them.

Write in this sequence: **evidence tables → methods → ranked results → discussion → introduction → abstract/title**. Reading order stays conventional even though writing starts with evidence.

## 8. Files and handoff

- [Editable manuscript](../templates/quality_quantity/main.tex): anonymous reviewer-facing skeleton, five planned main tables, all 29 supplied references cited in context, and drafting fields.
- [Full reference list](../templates/quality_quantity/references.tex): 29 alphabetized author–year entries; supplied publication details and retrieval dates are retained, and the missing Mathy–Stekler entry header is restored.
- [Private author worksheet](../templates/quality_quantity/author_details_private.txt): portal preparation; keep separate from review materials.
- [Package instructions](../templates/quality_quantity/README.txt): build commands, file roles, and remaining drafting work.
- [PDF preview](../../output/pdf/quality_quantity_template.pdf): compiled template, not a completed submission.
- [Overleaf ZIP](../../output/overleaf/quality_quantity_template.zip): editable working package; do not upload the entire working ZIP as anonymous supplementary material.

The existing canonical manuscript and source/review exports remain unchanged. Complete all bracketed fields and reviewer-specific recall matching before manuscript submission.
