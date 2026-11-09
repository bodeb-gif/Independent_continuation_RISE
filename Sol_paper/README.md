# Sol paper: Quality & Quantity

**Validating LLM-extracted newspaper forecasts: From source coverage to economic evaluation**

Read [the manuscript](manuscript.pdf). The current anonymous manuscript is **7,085 words including references** (5,798 excluding references), 19 pages, with five main tables, two main figures, 45 cited references, a 171-word abstract, and separate numbered online resources. The November 8 concision revision reduces the previous 11,276-word inclusive count by 37.2%. Counts include the abstract, prose, headings, captions, table text and notes; symbolic mathematics and separate online resources are excluded. These are explicit editorial counting conventions, not an assumed journal rule. The analysis retains the historical and modern validation frames and all numerical results.

The [journal's guidance](https://link.springer.com/journal/11135/submission-guidelines) reports an average of approximately 7,500 words and a 5,000–10,000-word range. The author subsequently requested a 7,000–7,500-word target to remove repetition; the current inclusive count meets it. The earlier historical-only versions are preserved in `review/drafts/`.

The paper reports human validation of 250 historical and 150 modern candidates, with the original 50 and additional 100 modern candidates reported separately, completed recall extraction on 215 historical articles, and economic scoring of 175,855 historical and 56,886 mature modern claims. Historical and modern results retain their own sampling denominators and use the same scoring definitions. The contribution is an empirical audit of this pipeline, using established validation concepts and statistical methods.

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

Bode Bosell is the sole author and corresponding author; Diego Mardian is acknowledged for validation and manuscript help. The private worksheet contains the confirmed affiliation, email, funding, competing-interest, contribution and ethics information. The author must approve the revised manuscript before actual submission. **Both human recall extraction reviews are complete for the same 215 articles.** The numerical raw/retained recall comparison uses the first human reference. The second completed inventory is reported separately; the paper does not pool the inventories into an adjudicated denominator. The November 7 integration adds second-reference assertion-capture bounds from the complete exported matching log, rather than inferring them from inventory totals. See `supplementary/human_recall_completion.csv` for the reconciled completion counts.

The November 5 evidence audit corrected a material omission: the saved human-rescore result. Only 44.0% of sampled scored historical claims remain eligible national forecasts; the design-based corrected gap is −1.8 points [−16.6, 12.9]. This now qualifies the abstract, results and conclusion. The revision also distinguishes directional association from losing to a constant baseline, adds horizon robustness and human agreement, and discloses the outstanding provenance gaps. See [the critique response](review/CRITIQUE_RESPONSE_20261105.md).

`revision_evidence.py`, invoked by the build, reproduces the added source-free tables and exploratory directional block intervals from saved labels. It makes no model calls or changes to source exports. The pre-revision manuscript is preserved under `data/scored/proquest/sol_paper_revision_20261105/`. These are assistant-led checks, not independent peer review.

`selection_evidence.py`, also invoked by the build, checks the frozen November 7 extension and independently counts direction groups from its source-matched reference cases. It produces [Supplementary Table S1](supplementary/recall_direction_selection.pdf), the aggregate CSVs and a separate paired-signal check. Retained detection is 33.3% for no-change forecasts, compared with 53.5% for improvement and 52.8% for deterioration; the text treats the pattern as exploratory and does not attribute it causally to filtering. The saved certain matches are not perfectly nested, so the 67-detection difference is described as a net reduction. Prior manuscript sources, PDF and submission ZIP are preserved under `data/scored/proquest/sol_paper_selection_revision_20261107/before/`. Source exports and previous analysis results remain unchanged.


## November 7 validation and adjudication integration

Bode Bosell and Diego Mardian reviewed and approved the exported validation and adjudication decisions, as explicitly confirmed by Bode on November 7. The author further clarifies that these were the fresh human form responses. Original assistant/demo export metadata is preserved alongside the author confirmation in `data/scored/proquest/validation_integration_20261107/author_confirmation.json`. The source export ZIP, all 131 manifest entries, and incoming Overleaf ZIP are preserved and hash checked. Earlier pending-status snapshots are historical records, superseded for author approval by this confirmation.

`validation_evidence.py`, invoked by the build, derives approved inclusion adjudications, separate second-reference recall bounds, the additional 100 modern candidates' two approved passes, and both original reviewers' human-rescore estimates. The exported sets are recorded as completed fresh human responses by Bode and Diego. Both response sets remain separate without assuming a set-to-person mapping or a consensus for eight differing modern answers. The full 1,389-event recall JSON is now local, officially exported with the original checksum. All 124 flagged events in 42 articles have a later assistant source reassessment, reported separately from the approved original log. The original two-reviewer agreement and reviewer-specific scores remain intact. The previous paper and package are saved under `validation_integration_20261107/before/`.

The identified updated Overleaf delivery in Downloads includes the named approval receipt and analysis. Its manuscript retains reviewer numbering; the research build continues to generate a separate anonymous submission package.

The [completion record](../data/scored/proquest/validation_completion_20261107/STATUS.md) documents the eight original reasons closed as not recorded, author-attested archive correction, full-log receipt, new source-check sensitivities and repaired live human form. The form technical check is complete. The exported fresh human responses are already completed; the blank repaired QA copy does not require repeat entry. Reproduce source-free recall summaries with `python src/proquest_validation_completion.py` before building.

`src/proquest_fresh_human_responses.py` reruns inclusion and all four existing modern deterministic-scoring variants using the completed additional 100-case response sets. Their sampling frame is the 91,068 remaining retained candidates after excluding the original fifty. The frame-specific outputs are in `validation_completion_20261107/fresh_human_analysis/`; both primary corrected baseline-gap intervals include zero. No pooled consensus is inferred.

## Earlier submission presentation revision

The anonymous Overleaf ZIP includes the editable framework, Supplementary Note S2 and complete source-free recall decision log. The private author worksheet is supplied separately. The revised abstract has 188 words and six keywords; regular-weight mathematical minus signs are verified in the PDF. Eleven added methods references were checked against primary bibliographic sources; all 41 references are cited. Word counting merges included TeX sources, and all seven existing table datasets remain unchanged. See `review/SUBMISSION_FIXES_20261107.md`.

## November 8 journal comparison and revision

[The comparison and rating](review/QUALITY_QUANTITY_COMPARISON_20261108.md) examines five published *Quality & Quantity* papers on human validation and automated text analysis. The revision clarifies the research question and three contributions, adds the relevant journal literature, makes Table 1 explicit about inferential boundaries, distinguishes joint recovery from interpretation support among detections, and provides guidance for applying the framework to another study. It removes a peripheral survey-comparison paragraph and its four references. The 204-word abstract identifies the AI-assisted matching audit directly. Scientific results, sampling frames, and source exports are unchanged.

The assessment is an assistant's editorial judgment: 7.0/10 before and 7.5/10 after, not an acceptance probability or independent peer review. The original manuscript and package, source/evidence hashes, build and test logs, standalone package check, and visual-review record are in `data/scored/proquest/quality_quantity_benchmark_20261107/` (the task began November 7 and finished November 8). All 97 offline, 33 scoring, and 33 forecast checks pass. The current anonymous ZIP compiles independently with matching PDF text. No submission has been made.

## November 8 retrieval and processing audit

The original TDM parser, batch, verifier and modern run logs were located and read. Citation exports now join all historical raw IDs and all modern retained IDs to the saved datasets, whose queries are the same. The original processing files explain all 9,715 historical and 2,128 modern retained-export article gaps. The modern gap consists of 2,063 rejected-only articles and 65 unpropagated no-prediction records. The historical raw export excludes one article that failed after retries; its later 42 candidates and 17 retained claims remain outside the frozen analysis. Filtering only that article from the current TDM exports reproduces all 222 frozen historical files byte-for-byte.

Methods and Online Resource 1, Sect. S6, report the recovered flow and distinguish it from archive/query recall. Modern source and code hashes match the frozen manifest. Exact backend model snapshots and complete historical prompt/deployment histories remain incompletely documented. The manuscript has 9,688 words; source exports, saved human responses, scoring rules and numerical conclusions are unchanged. The prior manuscript is preserved under `data/scored/proquest/submission_readiness_20261108/before/`.

The [submission-readiness report](../data/scored/proquest/submission_readiness_20261108/submission_readiness.txt) records the remaining practical steps. The current Overleaf ZIP is copied to Downloads after build, anonymity, standalone compilation and visual checks. No journal submission has been made.


## November 8 concision revision

The paper now follows one argument through selection, completeness, meaning and economic evaluation. Repeated framework definitions, denominator explanations and result recaps were removed; literature and methods were consolidated. The detailed before/after field, directional-association and modern topic tables, plus the historical coverage figure, now appear in Online Resource 1, Sect. S7. Its source is generated from `supplementary/additional_comparisons.tex` and included in Online Resource 2. The framework figure now correctly reports the recovered historical query and retrieval counts. All three numbered online resources remain available.

The main paper has 7,063 words including 1,285 reference words, compared with 11,276 before this edit. The pre-edit source, PDF, package and evidence hashes are preserved under `data/scored/proquest/sol_paper_concision_20261108/before/`. All 290 frozen source and numerical evidence files are unchanged. The 19-page manuscript and eight-page supplement render cleanly and compile independently from the anonymous ZIP, with identical extracted PDF text and no LaTeX warnings. The portable reproduction scripts and all 97 offline, 33 scoring and 33 forecast checks pass. The current Overleaf ZIP and manuscript PDF are in Downloads.


## November 8 final correctness and presentation audit

The current paper is 7,085 words including references (5,798 excluding), with a 171-word abstract, six keywords, 45 cited references and 19 pages. The audit corrects the description of the human-horizon rule: the strict sensitivity excludes vague human codes, without independently establishing exact source-supported endpoints. It also defines abbreviations, clarifies the raw-export denominator, updates PPI++ to its 2026 published citation, alphabetizes references, and gives the eight-page supplement consistent numbering and Figure S1. The framework stays with the introduction.

All 48 direct displayed-result comparisons, the portable reproduction scripts and all 163 required repository checks pass. All 290 frozen source and numerical evidence files remain unchanged. Main and supplementary PDFs compile independently from the final package with matching extracted text and no warnings; all final pages were visually inspected. See `data/scored/proquest/final_paper_audit_20261108/audit_report.txt` and the receipts there. The checked files replace the copies in Downloads.
