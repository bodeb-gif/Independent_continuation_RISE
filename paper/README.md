# ProQuest paper workspace

**November 8, 2026:** this repository now targets an economics submission.
Use the [economics revision plan](../docs/publication/ECONOMICS_SUBMISSION_20261108.md)
to adapt the existing `Sol_paper/` draft. The Quality & Quantity and JCSS
packages below are preserved working versions, not the current journal choice.
The LOC methods paper uses the `LOC_validation` branch of this same repository.

The new complete **Quality & Quantity** manuscript is in
[`Sol_paper`](../Sol_paper/README.md), with an anonymous PDF, editable sources,
supporting tables, and an iterative review record. It includes the annual
1900–2026 ProQuest claims and completed historical and modern human validation.
The earlier JCSS work described below is retained.

This folder holds the paper on economic forecasts reported in selected US
newspapers, 1900–2026. The current Journal of Computational Social Science
author-review draft includes the two-reviewer, 300-claim audit, additional
verification-pass comparisons, and separate historical and modern analyses.

- [Current PDF](../output/pdf/jcss_submission.pdf)
- [Editable manuscript](manuscript/low_cost_extraction.tex)
- [Self-contained Overleaf ZIP](../output/overleaf/jcss_submission.zip)
- [Submission details still needed](submission/jcss/READINESS.md)
- [Ranked findings and paper-building template](planning/jcss_ranked_findings_template.md)
- [Quality & Quantity template and ranked outline](planning/quality_quantity_template.md)

The author selected Quality & Quantity for the new template on November 1.
Start with its ranked outline and the anonymous author-year manuscript skeleton
under `paper/templates/quality_quantity/`. Author identities and declarations
are prepared in a separate private portal worksheet. The earlier JCSS template
remains an alternative; the existing canonical manuscript is unchanged.

The abstract combines corpus and descriptive audit totals. The paper excludes
LOC material and has shortened appendices. Earlier outlines and the old split
Overleaf package are retained as superseded drafts, not the submission version.
Build the current package with `scripts/build_jcss_package.py`.

Prepared October 19: [source-review interface](../data/scored/proquest/source_review_pilot_v1/review.html)
and [review guide](../validation/proquest_review/README.md),
[15-study literature comparison](references/literature.md), and
[evidence map for writing](planning/evidence_map.md). The
[evidence browser](../data/scored/proquest/writing_evidence_v1/report.html)
links proposed exhibits to exact saved result rows and their limitations.

| Folder | Contents |
| --- | --- |
| [manuscript](manuscript/low_cost_extraction.tex) | Current manuscript and earlier outlines |
| [planning](planning/concept.md) | Paper question, scope and proposed contribution |
| [references](references/literature.md) | Expanded comparison with inspection levels and primary sources |
| [figures](figures/README.md) | Figure index with canonical generated files |
| [tables](tables/README.md) | Table index with result roles and limitations |

The [publication plan](../docs/PROQUEST_PUBLICATION_PLAN.md) covers the proposed
publication route. The [latest analysis](../docs/PROQUEST_ANALYSIS_DEEP_DIVE.md)
includes results produced after the manuscript outline and should guide any
later revision. Current evidence concerns measurement sensitivity and uncertain
incremental predictive value; it does not establish RNN superiority.

## Where the supporting work lives

- [Methods and protocols](../docs/publication/README.md): analysis specification,
  source review, polarization and the frozen modern-evaluation procedure.
- [Analysis documentation](../docs/README.md): findings, execution and data handoff.
- [Results index](../data/scored/proquest/README.md): primary evidence, exploratory
  analyses, model candidates and reproducibility checks.
- [Code index](../src/README.md): entry points grouped by purpose.

Generated tables, figures and model files remain under `data/scored/proquest/`
at their recorded paths. Use those canonical outputs rather than maintaining
independent copies in this folder. Future publication-specific figures and
tables can be placed in the corresponding subfolders with provenance links.

The three writing files were relocated without substantive edits. Their former
paths in `docs/publication/` point here; [organization.json](organization.json)
records the move and hashes. Frozen protocol files and source exports were not moved.
