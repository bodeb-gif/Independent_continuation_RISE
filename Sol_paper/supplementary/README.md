# Source-free supporting materials

These materials accompany the anonymous manuscript. They contain no licensed article text, source quotations, author contact details, or mappings from anonymous case identifiers to ProQuest article identifiers.

| File | Use and interpretation |
| --- | --- |
| `verification_cases_anonymous.csv` | All 250 historical candidates, 249 anonymous article clusters, frozen human inclusion decisions, and additional verifier selections. An unresolved model response is retained. |
| `verification_effects.csv` | Three human-reference scenarios, including both interpretations of reviewer 1's unclear decision; main Table 1. The reproducible precision figure is supplementary. |
| `verification_tests.csv` | Six enrichment/error tests and their saved adjustments. The additional stress-adjustment column is exploratory and is not the paper's principal adjustment. |
| `field_agreement.csv` | All eleven fields for each reviewer. Denominators vary by field. Literal agreement can include not-applicable codes; reviewer 1's original current-state convention is incompatible. Main Table 2 uses four interpretable fields, not an all-fields accuracy score. |
| `archived_reference_recall.csv` | Four original-reference, paired-article results, with intervals. The main recall section reports the rates; the full table remains here. These are not the latest reviewer's estimates or an adjudicated two-human benchmark. |
| `employment_bands.csv` | Three unemployment scoring rules on the same 9,260 claims; pointwise five-year block intervals; main Table 3 and Figure 1. |
| `labor_targets.csv` | Two sign-only labor targets on common support, each compared with always-improve; main Table 3 and Figure 1. |
| `topic_estimates.csv` | Four topic estimates plus the separately weighted all-topic estimate. Its `low` and `high` columns are ordinary pointwise intervals, **not** main Table 4's adjusted intervals. |
| `topic_adjusted_intervals.csv` | Fifteen locally adjusted intervals: five populations by three temporal block lengths. Main Table 4 uses five-year rows. |
| `evidence_map.csv` | Exhibit-to-source map, with original repository-relative addresses and inferential qualifications. |
| `reproduce_figures.py` | Checks inclusion counts from anonymous cases and regenerates both figures from the supplied estimates; no API calls or fitting. |

Run `python supplementary/reproduce_figures.py` from the extracted package, using NumPy and Matplotlib. Output goes to `supplementary/reproduced_figures/`. Intervals are preserved saved estimates; this script does not recompute bootstrap distributions from confidential or unavailable source records.

Two human precision reviewers assessed the same candidate sample. The author also confirmed two human recall reviewers of 215 whole articles. The latest inventory has 463 definite and 135 uncertain candidates; no claim-level pipeline matching has been completed for it. Original archived-reference results remain separate. The paper reports the limits of that reference's recovered lineage.

All economic observations concern annual ProQuest exports for 1900–2010. Raw exports appear only as a sensitivity set. No LOC or old crisis-window analysis is pooled into the reported results. Original exports remain unchanged.

