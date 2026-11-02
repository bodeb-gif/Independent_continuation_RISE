Ranked findings paper-building template
Prepared November 1, 2026.

Start with paper/planning/jcss_ranked_findings_template.md in the repository.
It ranks the findings, explains their evidentiary limits, gives section word
budgets, and maps every result to canonical evidence. This directory contains
an editable manuscript skeleton with starter prose, saved numerical examples,
and bracketed writing fields. It is not a completed submission.

Provisional venue: Journal of Computational Social Science (Springer Nature).
Official author instructions: https://link.springer.com/journal/42001/submission-guidelines
Homepage checked November 1, 2026: https://link.springer.com/journal/42001
The homepage lists a 57-day median to first decision. The author's intended
seven-day journal has not been identified. First decision is distinct from
publication. Check venue-specific instructions before submitting elsewhere.

main.tex uses the locally retained Springer Nature sn-jnl.cls, copied unchanged
from paper/overleaf/jcss_submission/sn-jnl.cls. The two-column iicol setting,
numbered references, declarations, and abstract/keyword prompts follow the
checked JCSS instructions. The class copy is included for a standalone build.

To use in Overleaf, upload the ZIP, select main.tex as the main document, and
compile using pdfLaTeX. Replace every bracketed field; insert verified cited
literature, final exhibits, reviewer-specific recall matching, and confirmed
author/declaration details. Table numbering will update as exhibits are added.

To build locally from this directory with TeX Live:
  pdflatex -interaction=nonstopmode -halt-on-error main.tex
  pdflatex -interaction=nonstopmode -halt-on-error main.tex

The separate PDF preview is output/pdf/jcss_ranked_findings_template.pdf.
The self-contained source ZIP is output/overleaf/jcss_ranked_findings_template.zip.
No canonical manuscript, source export, numerical analysis, or frozen review
artifact was altered to prepare this template. The active economic scope is
annual historical ProQuest 1900-2010, verified primary and raw sensitivity.
