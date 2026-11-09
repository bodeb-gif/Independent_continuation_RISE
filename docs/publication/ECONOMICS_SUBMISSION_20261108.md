# Economics submission — November 8, 2026

November 9 clarification: `Bode_Econ` and `LOC_validation` are branches of this
same project, not separate repositories. Both retain the full project contents.
See [branch workflow](BRANCH_WORKFLOW_20261109.md).

This is the active publication direction authorized by the author. It supersedes
the methods-first journal sequence in the older publication plan. The existing
`Sol_paper/` draft, its revisions, and all completed ProQuest validation remain
the starting evidence. This document does not claim that the manuscript has
already been rewritten or that a journal has been selected for submission.

## Economic question and contribution

**What can newspaper forecasts tell us about economic expectations once their
original meaning is respected?** A working title is *Economic Expectations in
Selected U.S. Newspapers, 1900–2026: Interpretation and Forecast Performance*.

Lead with expectations reported to newspaper readers, the information those
reports contain, and the economic interpretation of forecast performance.
Distinguish quoted expectations from a newspaper's own endorsement. Extraction
and human validation establish what is being measured; they support the
economic argument throughout the paper. The corrected results leave substantial
uncertainty about overall accuracy. Do not turn measurement sensitivity into a
claim of superior forecasting or generalize the sampled newspapers to all US
expectations.

The primary empirical comparison should connect source-faithful targets,
directions, and horizons to matched economic outcomes and simple alternatives.
Explain which apparent conclusions change with interpretation and which remain
supported. Downturn expectations are a possible focused economic result, not a
promised finding. Keep incremental macroeconomic prediction secondary unless a
stable result survives the existing time-block checks and uncertainty.

## Corpus and evidence retained

| Evidence | Location and role |
| --- | --- |
| Historical primary, 1900–2010 | `data/proquest/verified/`; annual exports unchanged |
| Historical sensitivity | `data/proquest/raw/`; same deterministic scoring rules |
| Modern primary, 2011–2026 | `data/proquest/modern/20261020/verified/`; use saved eligibility and outcome-maturity rules |
| Modern saved results | `data/scored/proquest/modern_analysis_v1/`; retain period-specific denominators |
| Human validation and current estimates | `Sol_paper/`, its review evidence, and the corresponding versioned `data/scored/proquest/` runs; retain original reviewer judgments and provenance |
| Scope decision | [Modern inclusion](MODERN_PAPER_INCLUSION_20261102.md); completed modern validation does not require repeat approval |

Use the current manuscript's evidence receipts to identify the latest analysis;
the original inventory's raw hit rate is not a substitute for corrected paper
estimates. Whole-article recall and candidate validation have different frames.
Historical and modern denominators must remain explicit. LOC claims, page
counts, model fits, and old crisis-window estimates do not enter these results.
Do not deduplicate stripped labels without claim-level evidence or use verifier
prose and retrospective annotations as features.

## Economics revision structure

1. Introduce reported expectations as an economic object; identify the question,
   closest substantive predecessors, and the defensible contribution.
2. Explain newspaper coverage, sampling, speakers, and the two periods. Show
   the difference between expectations in the record and population beliefs.
3. Define economic targets, horizons, information at print time, deterministic
   outcomes, matched baselines, and dependence-aware uncertainty.
4. Present the focused economic comparisons with source interpretation and human
   validation beside the estimates they qualify.
5. Discuss what these comparisons imply for historical expectations and the
   limits of newspaper forecasts as economic evidence.
6. Put extensive extraction engineering, model searches, and supplementary
   diagnostics in the supplement. Retain enough validation in the main text to
   make the economic estimates credible.

## Journal shortlist

The author's initial shortlist is **Eastern Economic Journal, Journal of
Economic Studies, and Applied Economic Analysis**. Fit assessments below are
editorial judgments, not assurances of acceptance. Publisher sources were
checked on November 8, 2026; some blocked pages were available through official
publisher search excerpts. Confirm submission conditions when choosing a venue.

| Journal | Submission emphasis | Source |
| --- | --- | --- |
| Eastern Economic Journal | Readable empirical economics of general interest; explain what the press record reveals about expectations | [Scope](https://link.springer.com/journal/41302/aims-and-scope) |
| Journal of Economic Studies | Expectations, applied macroeconomics, and the economic implications of interpretation | [Scope](https://www.emerald.com/jes/pages/about) |
| Applied Economic Analysis | One focused quantitative economic question; a concise empirical argument supported by validation | [Scope](https://www.emerald.com/aea/pages/about), [author information](https://www.emeraldgrouppublishing.com/journal/aea) |
| Atlantic Economic Journal | An accessible empirical finding about expectations and forecast evaluation | [Scope](https://link.springer.com/journal/11293/aims-and-scope) |
| Applied Economics | Economic significance, relevant theory, and appropriate econometric comparisons | [Journal information](https://www.tandfonline.com/journals/raec20) |
| Journal of Forecasting | Consequences of target, horizon, and source interpretation for forecast evaluation | [Scope](https://onlinelibrary.wiley.com/page/journal/1099131x/homepage/productinformation.html) |
| Journal of Macroeconomics | An ambitious conditional route if a substantive downturn-expectations finding survives measurement uncertainty | [Mathy–Stekler precedent supplied by the author](https://www.sciencedirect.com/science/article/pii/S0164070416301446); full article not rechecked in this split |

Applied Economic Analysis's official author information lists no author APC
and a maximum of 7,000 words, making it particularly relevant to the author's
budget. Atlantic Economic Journal lists separate submission and publication
fees; inspect its [fee schedule](https://www.iaes.org/publications/atlantic-economic-journal/aej-submission-and-publication-fees/)
before prioritizing it. Preserve the preference for low mandatory costs; this
plan does not select optional paid open access or authorize spending.

## Relationship to the LOC paper

The `LOC_validation` branch owns the separate question of recovering and validating
forecast claims from LOC newspaper pages. Shared methods should be attributed
and versions recorded. ProQuest validation remains necessary here and is not
transferred to LOC. Neither paper inherits the other's sample size or validation
claims. The LOC project is not a relabelled copy of the ProQuest manuscript.
