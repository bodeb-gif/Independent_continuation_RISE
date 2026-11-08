# Source-free supporting materials

These materials accompany the anonymous manuscript. They contain no licensed article text, source quotations, author contact details, or mappings from anonymous case identifiers to ProQuest article identifiers.

| File | Use and interpretation |
| --- | --- |
| `verification_cases_anonymous.csv` | All 250 historical candidates, 249 anonymous article clusters, frozen human inclusion decisions, and additional verifier selections. An unresolved model response is retained. |
| `verification_cases_modern_anonymous.csv` | All fifty modern candidates from fifty anonymous article clusters, with both human reviewers' frozen decisions and the same additional verifier's selections. |
| `verification_effects.csv` | Three human-reference scenarios, including both interpretations of reviewer 1's unclear decision; main Table 1. The reproducible precision figure is supplementary. |
| `modern_verification_effects.csv` | Modern results in Table 1: 35/50 to 32/43 and 33/50 to 31/43, with three and two accepted forecasts lost. Descriptive year-stratified audit. |
| `verification_tests.csv` | Six enrichment/error tests and their saved adjustments. The additional stress-adjustment column is exploratory and is not the paper's principal adjustment. |
| `field_agreement.csv` | All eleven fields for each reviewer. Denominators vary by field. Literal agreement can include not-applicable codes; reviewer 1's original current-state convention is incompatible. Main Table 2 uses four interpretable fields, not an all-fields accuracy score. |
| `modern_field_agreement.csv` | Modern machine–human field agreement before and after the same keep/drop intervention. Counts condition on each reviewer's inclusion. |
| `archived_reference_recall.csv` | Four original-reference, paired-article results, with intervals. The main recall section reports the rates; the full table remains here. These are not the latest reviewer's estimates or an adjudicated two-human benchmark. |
| `recall_direction_selection.pdf`, `recall_direction_selection.tex` | Supplementary Table S1: descriptive raw and retained detection by original-reference direction, with a separately identified reference-exposed supported-subset sensitivity. The PDF includes matching and interpretation qualifications; the TeX source compiles independently. |
| `recall_direction_selection.csv` | All five original direction categories and totals for both reference populations, with exact detection counts and retained-among-raw counts. Original labels are not presumed repaired. |
| `recall_stage_overlap.csv` | Source-free counts of certain matches at both stages, raw only, retained only or neither. These distinguish net detection differences from individual losses. |
| `recall_selection_signal_check.csv` | The paired national-business net-direction contrast under claim weights and fixed reference-article weights; pointwise exploratory article and five-year-block intervals from the saved extension. Both article intervals span zero. |
| `human_recall_completion.csv` | Two completed human inventories of the same 215 articles: first reference 543 definite forecasts; second reference 463 definite and 135 uncertain candidates. Completeness of human extraction and the reference used for numerical recall are recorded separately. |
| `employment_bands.csv` | Three unemployment scoring rules on the same 9,260 claims; pointwise five-year block intervals; main Table 4 and Figure 1. |
| `labor_targets.csv` | Two sign-only labor targets on common support, each compared with always-improve; main Table 4 and Figure 1. |
| `topic_estimates.csv` | Four topic estimates plus the separately weighted all-topic estimate. Its `low` and `high` columns are ordinary pointwise intervals, **not** main Table 5's adjusted intervals. |
| `topic_adjusted_intervals.csv` | Fifteen locally adjusted intervals: five populations by three temporal block lengths. Main Table 5 uses five-year rows. |
| `modern_economic_comparisons.csv` | Main Table 7: 56,886 mature modern claims, equal article weights, and the matched constant-direction baseline. Reconstructed outcomes exactly reproduce saved hit/miss labels. Modern estimates are descriptive; no historical interval is transferred to them. |
| `human_rescore_estimates.csv` | All saved human-rescore variants and estimators; main Table 3 shows the historical claim-weighted primary comparison. Modern DSL accuracy can be outside [0,1] and is not a substantive estimate. |
| `human_rescore_methods.json` | Saved frames, horizon compatibility rules, sampling-design variance and estimator definitions. This specification predates outcome calculations but follows inspection of field disagreement. |
| `human_agreement.csv` | Historical and modern inclusion agreement and Cohen's kappa. Historical unresolved decisions remain a separate category. |
| `stated_horizon_topics.csv` | Six price/market band comparisons on numeric-machine-horizon, nonproxy common support, with saved pointwise five-year intervals. |
| `historical_scoring_composition.csv` | Counts distinguishing numeric horizons, inferred/default horizons and early business recession-proxy rows. |
| `directional_association.csv` | Main Table 6: claim and article weights, sign-only directional supports, contingency cells, conditional probabilities and true-skill statistic. Exploratory pointwise five-year block intervals; 20,000 draws; no iid PT p-values. |
| `directional_blocks.csv` | Source-free five-year contingency-cell totals, sufficient to reproduce directional point estimates and intervals with the supplied script. |
| `modern_outcome_distribution.csv` | Outcome and forecast class frequencies on exactly the mature modern scoring support, including article-weighted shares. |
| `pipeline_documentation.md` | Documented modern query, label schema, archived extraction/verifier prompts, hashes, prompt-date mismatch, and explicit limits on identification of historical retrieval and production deployments. |
| `evidence_map.csv` | Exhibit-to-source map, with original repository-relative addresses and inferential qualifications. |
| `reproduce_figures.py` | Checks inclusion counts, Supplementary Table S1 arithmetic, stage overlaps and the inconclusive signal check, then regenerates both figures from the supplied estimates; no API calls or fitting. |

Run `python supplementary/reproduce_figures.py` from the extracted package, using NumPy and Matplotlib. Output goes to `supplementary/reproduced_figures/`. Figure intervals are preserved saved estimates; the exploratory directional block intervals are recomputed from the supplied aggregate cells. No confidential source records are needed for that calculation. Compile `recall_direction_selection.tex` with `pdflatex` from its own directory to reproduce the one-page Supplementary Table S1.

Two human precision reviewers assessed 250 historical and fifty modern candidates using the same method. Both validations are complete. Two human recall reviewers completed source-based extraction for all 215 historical whole articles. The second completed inventory has 463 definite and 135 uncertain candidates. The original paired-article recall percentages use the first human reference; second-reference assertion-capture bounds are a separate validation result. The supplied percentages are reference-specific and are not a pooled or adjudicated two-reviewer rate.

Economic observations cover annual ProQuest exports for 1900–2026, with historical and modern estimates identified separately. Historical raw exports appear as a sensitivity set. Modern outcomes retain the dated October 20, 2026 maturity and reference-availability rules. No LOC or old crisis-window analysis is pooled into the results. Original exports remain unchanged.


The author confirms that machine labels were hidden during reviewer 1's additional 150-claim batch and that both reviewers performed the original human review themselves. Reviewer 2 independently annotated the same 215 recall articles. Both reviewers practiced historical newspaper interpretation and difficult OCR; reviewer 2 also assisted with the paper. The author identifies the second recall archive as the human extraction and corrects its model-extraction metadata. Original technical metadata remains preserved. On November 7, both authors confirmed review and approval of the exported validation and adjudication decisions. Assistant-generated pass provenance remains explicit; this later approval is not independent human annotation.

The historical pipeline detects 340/532 reference forecasts in raw output and 273/532 in retained output, a net reduction of 67/340 (19.7%) relative to the raw count. Certain matches are not perfectly nested: 271 reference forecasts match both stages, 69 raw only, and two retained only. The net difference therefore does not identify 67 individually deleted forecasts. Supported-interpretation counts are 91 and eighty. These stage comparisons differ from conditional retention in the additional-verifier sample.

Supplementary Table S1 uses the same 203 covered articles and 532 original reference forecasts. Its original-reference direction groups include mixed and unclear labels, which are retained rather than silently excluded. The supported-reference sensitivity contains 319 forecasts selected through reference-exposed source checks; it is not another independent reviewer or repaired categorical inventory. The selection pattern is descriptive and may reflect target, horizon, scope and source-interpretation differences. It does not establish that filtering causes the corpus's scarcity of flat labels. The separate national-business signal checks do not establish an aggregate optimism or pessimism shift.

## November 7 approved validation

`approved_adjudications_anonymous.csv` preserves the 25 original disagreements and approved decisions; `adjudicated_inclusion.csv` reports the resulting frame-specific candidate counts before and after the extra verifier. Original reviewer agreement is measured before adjudication.

`second_reference_capture.csv` gives raw 267/463 plus up to 25 possible matches and retained 207/463 plus up to eighteen. These are identification bounds for assertion capture, without interpretation grading or new eligibility cleaning. The full 1,389-event recall log has now been officially exported and its checksum and summary reproduced locally. The identified delivery includes the source-free event log.

`additional_modern_approved_passes_anonymous.csv` and `additional_modern_pass_counts.csv` document the separate additional 100 modern candidates and both author-approved assistant passes. Their inclusion decisions coincide for 92 cases and differ for eight; no single consensus or independent-human kappa is inferred. The 100 are not pooled with the original fifty to calculate a human precision estimate.

`reviewer_specific_rescore_primary.csv` contains both original human references under deterministic outcomes. Historical eligibility is 110/250 and 111/250, with corrected gap intervals spanning zero for both. Historical and modern scoring frames remain distinct. Personal attribution appears in the identified Overleaf delivery receipt, outside this anonymous research package.

`second_reference_reassessment.csv` reports the original approved bounds, the later assistant reassessment of all 124 flagged events in 42 articles, and a strict sensitivity excluding partial overlaps. Split/merge, component, joint and repeated-reference coverage are preserved without arbitrary one-to-one assignments. The new reassessment is not an additional human review or a newly human-approved log. Eight absent original exclusion reasons are closed as not recorded by author instruction, with approved later adjudications retained.
