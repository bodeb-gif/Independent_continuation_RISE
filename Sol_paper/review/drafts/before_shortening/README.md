# Sol paper: Quality & Quantity

**Validating newspaper forecasts: Selective verification and the economic consequences of measurement choices**

Read [the manuscript](manuscript.pdf). This is a complete anonymous author-review manuscript, rather than a paper-building template: 19 pages, six tables, two figures, and all 29 supplied references. Its approximate 6,000-word text falls within the journal's stated range. The analysis covers annual ProQuest exports for 1900–2010 only.

The paper leads with the additional verifier's measured precision gains and accepted-forecast losses, then examines annotation agreement, the qualified article-level recall evidence, and economic measurement sensitivity. The novelty claim is an empirical audit of this implemented pipeline. Established validation concepts and statistical calculations are credited as prior methods.

## Files

- `main.tex`, `references.tex`, `sn-jnl.cls`, and `figures/`: editable manuscript sources.
- `anonymous_submission.zip`: manuscript, editable LaTeX sources, and source-free supporting materials. Private worksheets and review history are excluded. This package has not been submitted.
- `supplementary/`: comparison tables, anonymized precision cases, figure reproduction code, and the evidence map.
- `review/REVIEW_LOG.md`: the three review passes, published-paper comparisons, changes made, and remaining research limitations.
- `review/drafts/`: preserved first draft for comparison.
- `author_details_private.txt`: author identities and declarations to complete before submission; excluded from the anonymous package.
- `build.py`: repository-based evidence checks, figure generation, compilation, and page rendering.

## Build

From the repository root, use a working Python environment with NumPy, Matplotlib, and PyMuPDF, plus a LaTeX installation with `pdflatex`:

```sh
python Sol_paper/build.py
```

The old repository-root `.venv` is broken. The completed build used `/tmp/proquest-research-20261023-venv/bin/python` and the installed TeX Live compiler. Derived tables, numerical checks, LaTeX logs, and page renders are in `data/scored/proquest/sol_paper_20261102/`. The script checks the hashes of all 222 annual source exports and does not modify them. It performs no new model calls, fitting, or outcome rescoring.

The ZIP compiles independently with `pdflatex main.tex` (run three times). Its supplementary figure script runs from the extracted directory without the source repository. A complete rerun of the historical research requires the repository and authorized source access; the ZIP reproduces the displayed figures and verifies precision counts from the supplied source-free cases.

## Before submission

The authors must approve the manuscript and complete the private identity, funding, contributions, competing-interest, ethics, reviewer-provenance, and data-access information. The latest recall inventory is explicitly a second **human** review. It remains unmatched to the pipeline, so the paper does not fabricate a second recall rate or an adjudicated two-reviewer reference. The older quantitative recall comparison is clearly qualified.

The review passes found no further substantive correction within the checked evidence. They are assistant-led editorial and numerical checks, not independent peer review or a guarantee of publication. Research limitations remain stated in the manuscript.

