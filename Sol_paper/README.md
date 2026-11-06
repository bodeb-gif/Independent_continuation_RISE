# Sol paper: Quality & Quantity

**Validating newspaper forecasts extracted by a large language model: Selection, recovered meaning, and economic evaluation**

Read [the manuscript](manuscript.pdf). The revised anonymous manuscript is **7,208 words**, 21 pages including references, with seven tables, one figure, and thirty references. The November 5 revision incorporates the verified critique and the author's reviewer-provenance clarification. The count includes the abstract, prose, headings, captions, table text, and notes; it excludes references and symbolic mathematics. The analysis covers annual ProQuest exports for **1900–2026**, including the author's completed modern validation under the same method.

The [journal's guidance](https://link.springer.com/journal/11135/submission-guidelines) reports an average of approximately 7,500 words and a 5,000–10,000-word range. The author allowed exceeding 5,000 words to include important results without padding. The earlier historical-only versions are preserved in `review/drafts/`.

The paper reports human validation of 250 historical and 50 modern candidates by two reviewers, completed recall extraction on 215 historical articles, and economic scoring of 175,855 historical and 56,886 mature modern claims. Historical and modern results retain their own sampling denominators and use the same scoring definitions. The contribution is an empirical audit of this pipeline, using established validation concepts and statistical methods.

## Files

- `main.tex`, `references.tex`, `sn-jnl.cls`, and `figures/`: editable manuscript sources.
- `anonymous_submission.zip`: manuscript, editable LaTeX sources, and source-free supporting materials. Private worksheets and review history are excluded. This package has not been submitted.
- `supplementary/`: comparison tables, anonymized precision cases, figure reproduction code, and the evidence map.
- `review/REVIEW_LOG.md`: the original checks, shortening, human-recall correction, and inclusion of validated modern claims.
- `review/drafts/`: preserved first draft for comparison.
- `author_details_private.txt`: author identities and declarations to complete before submission; excluded from the anonymous package.
- `build.py`: repository-based evidence checks, figure generation, compilation, and page rendering.

## Build

From the repository root, use a working Python environment with NumPy, pandas, Matplotlib, PyMuPDF and xlrd, plus a LaTeX installation with `pdflatex`:

```sh
python Sol_paper/build.py
```

The old repository-root `.venv` is broken. The completed build used `/tmp/proquest-research-20261023-venv/bin/python` and the installed TeX Live compiler, including `texcount`. Derived tables, numerical checks, LaTeX logs, word count, and page renders are in `data/scored/proquest/sol_paper_20261102/`. The script checks all 222 historical and sixteen modern source-export hashes. It performs no new model calls or fitting, reproduces every saved modern hit/miss label using the unchanged outcome function, and derives the matched constant-direction baseline. Source exports, existing outcome files, and frozen references remain unchanged.

The ZIP compiles independently with `pdflatex main.tex` (run three times). Its supplementary script runs from the extracted directory without the source repository. A complete research rerun requires the repository and authorized source access; the ZIP reproduces the figures and verifies historical and modern precision counts from the supplied source-free cases.

## Before submission

The authors must approve the manuscript and complete the private identity, funding, contributions, competing-interest, ethics, reviewer-provenance, and data-access information. **Both human recall extraction reviews are complete for the same 215 articles.** The numerical raw/retained recall comparison uses the first human reference. The second completed inventory is reported separately; the paper does not pool the inventories into an adjudicated denominator or infer an additional reviewer-specific percentage from inventory totals. See `supplementary/human_recall_completion.csv` for the reconciled completion counts.

The November 5 evidence audit corrected a material omission: the saved human-rescore result. Only 44.0% of sampled scored historical claims remain eligible national forecasts; the design-based corrected gap is −1.8 points [−16.6, 12.9]. This now qualifies the abstract, results and conclusion. The revision also distinguishes directional association from losing to a constant baseline, adds horizon robustness and human agreement, and discloses the outstanding provenance gaps. See [the critique response](review/CRITIQUE_RESPONSE_20261105.md).

`revision_evidence.py`, invoked by the build, reproduces the added source-free tables and exploratory directional block intervals from saved labels. It makes no model calls or changes to source exports. The pre-revision manuscript is preserved under `data/scored/proquest/sol_paper_revision_20261105/`. These are assistant-led checks, not independent peer review.

