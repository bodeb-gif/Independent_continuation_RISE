# Supporting materials for the named Yale manuscript

The manuscript identifies three numbered resources:

- **Online Resource 1:** supplementary direction-selection table (S1), human annotation provenance (S2), interpretation failures and human benchmarks (S3), ratio estimators and sparse modern support (S4), calendar-block uncertainty and precision planning (S5), retrieval/processing reconciliation (S6), and additional coverage, field, directional and modern topic comparisons (S7).
- **Online Resource 2:** source-free numerical data, categorical validation summaries, archived prompts, file index and portable reproduction scripts. `FILE_INDEX.csv` maps each packaged file to its purpose. All frame, weighting, variant, and uncertainty columns must be retained when interpreting a row.
- **Online Resource 3:** the full 1,389-event AI-performed recall matching log, its summary, original assertion-capture bounds and the separate 124-event reassessment. The original log is author-approved; the separate AI reassessment has not received separate human approval.

## Reproduction

Extract Online Resource 2 into one directory. Install Python 3, NumPy, pandas, SciPy and Matplotlib, then run:

```sh
python reproduce_estimators.py
python reproduce_review_checks.py
python reproduce_figures.py
```

The first script reproduces all 18 human-only, full-DSL and power-tuned historical estimates and intervals from anonymous numerical review scores and the known four-cell machine-frame table. The second reproduces the 15 block-t intervals and three-category scores, verifies interpretation and planning arithmetic, and rebuilds the coverage figure. The third checks historical and modern verification counts, direction-selection arithmetic and directional block intervals, and reproduces the measurement figure. It also produces the optional precision plot, which is excluded from the manuscript's Overleaf figures because it is unused there.

Compile `OnlineResource1.tex` with pdflatex twice to rebuild the supplementary PDF; its compiled S1 and S2 input exhibits are supplied under `supplementary/`.

## Scope and interpretation

Historical analyses use annual ProQuest verified exports for 1900-2010, with raw exports as sensitivity data. Modern 2011-2026 estimates use separate denominators and the October 20, 2026 outcome-maturity rules. No LOC or old crisis-window analysis is pooled into these results. Original source exports and labels remain unchanged.

The human-corrected historical frame contains 175,843 scored candidates after pilot exclusion; the original modern review targets 91,118 retained candidates, and the additional 100-case modern review targets the conditional 91,068-candidate frame. The mature modern machine-outcome population contains 56,886 claims. These denominators answer different questions.

Human reviewers completed the candidate reviews and both 215-article inventories. Reviewer 1 is the author and saw machine labels for the first 100 historical candidate cases. The two additional modern form response sets are from the same two reviewers; their set-to-person mapping and independence are unrecorded. Eight differences remain separate in set-specific analyses. The short provenance note in Online Resource 1 distinguishes author confirmations from a directly written reviewer statement, which is unavailable in the checked records.

Original-reference recall uses 532 forecasts on 203 articles with both stage records. First-reference matches and interpretation grades use GPT-4o-2024-08-06. Second-reference matching uses OpenAI Codex, with the exact runtime model snapshot unrecorded. AI matching against human inventories is distinct from human annotation. Neither reference is a known recall ceiling.

Human-corrected accuracy concerns genuine national forecasts among retained scoring candidates. Completeness is diagnosed separately and is not propagated into those economic estimates. No unrestricted accuracy claim for newspaper forecasts generally is identified.

These files contain no licensed article text, source quotations or author contact details. Source-level interpretation and raw-export reproduction require authorized ProQuest TDM access. No anonymous repository URL has yet been established.
