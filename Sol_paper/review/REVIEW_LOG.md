# Manuscript review record — November 2, 2026

These are successive assistant-led checks with deliberately different questions. They are not independent reviewers, an adjudication of human labels, or a claim that no future reviewer could find an issue. The first draft is preserved in `drafts/v1_main.tex` and `drafts/v1_manuscript.pdf`.

## Pass 1: skeptical review of the first complete draft

**Question:** Does the central problem occur in the studied system, and does the claimed contribution exceed the evidence?

The manuscript documents observed inclusion errors, unchanged attributes, fixed-band scoring, coarse horizons, and an unemployment fallback in this pipeline. It attributes the broad validation principles and statistical tools to prior work. It does not claim a novel theorem or imply that an unspecified research community uses a defective rule.

Corrections made:

- Replaced a vague outcome-data citation with the separate production, CPI, and unemployment sources actually used.
- Removed the discussion of simulation circularity. It was irrelevant to this empirical audit and risked repeating the conceptual confusion identified by the user. No claim that recovering a sample statistic prevents assessment against a generating population parameter remains.
- Tightened the introduction's unit of inference to the implemented pipeline and recovered corpus.
- Kept the sign reversal as a reversal of the economic **point estimate**, explicitly stating that both sign-only labor intervals span zero.

The main finding is selective enrichment in the reviewed sample, not a population-wide precision estimate, proof of optimal filtering, or a new forecasting model.

## Pass 2: journal comparison, denominator audit, and figure readability

**Question:** Does the presentation resemble actual Quality & Quantity research papers, and can each important numerical claim be traced to the appropriate support?

Consulted the [current submission guidelines](https://link.springer.com/journal/11135/submission-guidelines) and the journal's current anonymous-submission notice. The manuscript uses an anonymous Springer author-year source, a 150–250-word abstract, six keywords, numbered sections, and separate methods, results, discussion, and conclusion. Identity and declaration details are kept in a private worksheet for portal completion. The journal's seven-day figure concerns first decision, not a promised publication date.

Inspected two openly accessible published papers, including their full-text structure and PDF pages:

- [Weber, Felderer, and Kreider (2026)](https://link.springer.com/article/10.1007/s11135-026-03088-z), “Question characteristics and their effect on measurement quality: Lessons learned from European Social Survey.” Inspected the opening and an interior conceptual/table page. Its numbered hierarchy, author-year references, explicit definitions, and separation of study design from findings informed the comparison.
- [Navarro Manotas et al. (2026)](https://link.springer.com/article/10.1007/s11135-026-03087-0), “Measuring digital payment transformation in small retail businesses: mixed-method evidence from blockchain adoption in Colombia.” Inspected the opening and an interior descriptive-table page. The comparison covered abstract/keywords placement, numbered headings, table captions, and definition of measurement units. Its substantive conclusions were not imported into this study.

These examples were used for structure, not to imitate publisher branding or imply that a submission must duplicate a typeset production PDF. Two additional journal records were accessible only at abstract level and were not treated as fully inspected formatting exemplars.

Numerical checks reproduce the 250 historical cases, 249 articles, 214 retained cases, both reviewers' accepted counts and losses, and 233 inclusion agreements. Main field counts reconcile to frozen summaries. All 222 annual-export hashes match the frozen source record. Matched employment comparisons have the same 9,260 claims; topic gaps reconcile to their accuracy and baseline values. Adjusted price and market intervals remain negative at each saved block length. The displayed recall numerators and the 532-forecast denominator reconcile to the original paired-article comparison.

Corrections made:

- Enlarged figure lettering for readability at manuscript width.
- Added all eleven field summaries to the supporting materials, with the incompatible current-state convention and not-applicable matching caveats retained.
- Limited the recall supplement to the four original-reference paired results actually displayed, avoiding silent mixing with exploratory reference sets.
- Included the separately weighted all-topic estimate in the supporting table, alongside all four topic estimates.
- Kept ordinary topic intervals and locally adjusted intervals in distinctly named files with explicit instructions about Table 6.

## Pass 3: fresh conclusion-to-evidence read and final production check

**Question:** If a skeptical reader starts at the conclusion, is every claim supported without quietly changing its denominator, target, comparator, or scope?

Rechecked the abstract, conclusion, six tables, two figures, and source-free supporting materials against the evidence map. The paper preserves two human precision references and the author's confirmation of two human recall reviewers. It does not relabel the latest reviewer as a model. It also does not manufacture a second recall estimate from an unmatched inventory. Reference-conditioned detection, supported interpretation, annotation agreement, and economic accuracy remain distinct.

The prior-paper failure modes were checked directly: no undocumented practice is the target of criticism; no established derivation is advertised as new; no claim equates sample-statistic recovery with population-parameter recovery; and a higher accuracy under an alternative outcome is not called proof that this alternative is substantively correct.

The remaining production correction was minor: reduced bibliography item spacing so that the last reference no longer occupies a nearly empty extra page. The final manuscript is 19 pages. All manuscript pages were visually inspected; the changed final bibliography pages were inspected again. No clipping, overlap, broken references, or unreadable figure labels was found. LaTeX reports no overfull boxes, undefined citations, or LaTeX warnings. All 29 supplied references are cited, and PDF author metadata is empty.

Required repository checks passed in the working environment: `tests/test_offline.py` (97), `tests/test_scoring.py` (33), and `tests/test_forecasts.py` (33). The manuscript build also passes its evidence assertions without new model calls, fitting, rescoring, or source-export changes.

## Stopping point and genuine remaining limitations

No further substantive correction was identified within the inspected evidence. Continuing to polish wording would now have diminishing returns. This does not eliminate the following disclosed research limitations:

- The latest recall inventory still requires source-grounded matching; the original reference has incompletely recovered manual lineage.
- The precision sample is conditional on scored, previously retained candidates and reviewer exposure differs.
- Economic labels retain source-interpretation uncertainty and benchmark mismatch; bootstrap intervals do not solve those problems.
- The results were previously explored; local multiplicity adjustments do not reconstruct an untouched holdout.
- Authors must verify and approve the manuscript, declarations, source access arrangements, and reviewer provenance before submission.

These limitations determine what the paper can claim; they are not concealed as minor typographical issues.

## Revision requested by the author: 5,000 words

The author requested substantial shortening, then specified a 5,000-word target. The journal's current length guidance was checked again: approximately 7,500 words on average, with a stated 5,000–10,000-word range. The revised manuscript targets the lower end.

The count is **exactly 5,000 words**, using `texcount -sum=1,1,1,0,0,0,0 -brief main.tex` with explicit table and table-note parsing directives. This includes the abstract, prose, headings, captions, table text, and notes; references and symbolic mathematics are excluded. Applying identical rules to the preserved longer draft gives 6,294 words, a reduction of 1,294 words (20.6%). Page count falls from nineteen to sixteen, including the references.

The introduction, literature discussion, review protocol, discussion, and conclusion were tightened. Repeated explanations of selective filtering and measurement validity were consolidated. The duplicate precision figure and corpus-count table were removed; the full recall interval table remains in the supporting materials, with rates and limitations retained in the main text. Four tables and the economic-sensitivity figure remain. All 29 supplied references remain cited.

The substantive numerical results and original exports are unchanged. The revision preserves accepted-forecast losses, the distinction between candidate retention and source-level recall, different reviewer exposure, the unmatched latest human recall inventory, uncertainty spanning zero in the labor-target comparisons, and the conditional scope of the price and market findings. The conclusion does not introduce a new theorem, undocumented practice, or simulation-circularity claim.

All sixteen revised PDF pages were visually inspected. No clipping, overlap, broken citations, or illegible figure labels was found. The evidence map and supporting-material descriptions were renumbered to match the shorter paper. The previous nineteen-page version is preserved in `drafts/before_shortening/`. The anonymous package and repository build receipts are regenerated for this revision.
