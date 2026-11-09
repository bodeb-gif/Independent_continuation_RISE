# LOC validation and methods branch

`LOC_validation` is the Library of Congress validation/methods branch of this
project. `Bode_Econ` is the economics submission branch of the same repository.
Both retain the full project, including all existing ProQuest work and source
exports. This branch changes the active research scope, not the preserved data.
Start with `docs/loc/PAPER_PLAN.md`, `docs/loc/DATA_STATUS.md`, and
`paper/loc_validation/outline.md`. See `docs/publication/BRANCH_WORKFLOW_20261109.md`.

Use LOC newspaper forecasts and OCR for extraction and interpretation methods.
Do not pool ProQuest claims, outcome estimates, validation responses, or sample
denominators into the LOC paper. Keep existing ProQuest code, data, manuscripts,
and completed human validation intact for the economics branch. Its scope and
modern inclusion decision remain recorded in `docs/publication/`.

Keep source exports unchanged. Write derived LOC analysis into `data/scored/loc/`
with input hashes and explicit denominators. Read JSONL by physical file lines;
Unicode line separators inside quoted text must not split records. Do not
automatically deduplicate claims without source-level evidence.

Existing model-annotated gold, consensus coding, and prepared review interfaces
must retain their actual provenance; they are not independent completed human
validation. Old crisis-window data are development material only, not the new
paper's evaluation population. The available monthly OCR shard is partial.

Define a page sampling frame before estimating recall; include pages where no
claims were extracted. Keep first-pass human labels independent and blind to
model outputs. Report matching rules, unmatched cases, exclusions, and uncertainty
clustered by source page. Model-reference coverage is not human recall.

If economic scoring is used as a methods diagnostic, use deterministic outcomes,
explicit targets and horizons, time-block evaluation, and only print-time model
features. Retrospective window annotations and verifier prose are not features.
Do not infer a forecast's meaning from its later outcome or pool LOC results into
the ProQuest economics paper.

The old repo-root `.venv` is broken; do not use it. After code changes, run
`tests/test_offline.py`, `tests/test_scoring.py`, `tests/test_forecasts.py`, and
`tests/test_loc_validation.py` in a working environment.
