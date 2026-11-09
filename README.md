# LOC validation — newspaper forecast methods

You are on the **`LOC_validation` branch** of the full Bode_Econ project.
This branch develops the Library of Congress validation and methods paper.
Start with the [LOC paper plan](docs/loc/PAPER_PLAN.md),
[data status](docs/loc/DATA_STATUS.md), and
[manuscript outline](paper/loc_validation/outline.md).
The economics paper is on `Bode_Econ`; switch with `git switch Bode_Econ`.
Both branches preserve the complete project. The economics overview below
documents retained work and does not change this branch's LOC research scope.

To rebuild the LOC review using local sources:

```bash
python3 src/loc_validation.py claim-review \
  --pages data/loc/partial/pages_monthly.shard1of153.jsonl \
  --pages validation/gold_extraction/gold_pages.jsonl \
  --n 120 --seed 20260924 \
  --out validation/loc_review/generated/loc_claim_review.html
```

The available OCR is a partial collection. The existing gold is model-annotated,
and a prepared review interface is not a completed human review. Preserve these
limits when writing the methods paper.

## Retained economics project

This project studies the measurement, accuracy and predictive information of
forecasts reported in selected US newspapers. The `Bode_Econ` branch develops the
**economics submission**, using annual ProQuest claims for **1900–2010** and
the authorized, validated **2011–2026** extension, with separate period-specific
denominators. Machine-verified exports are primary and historical raw exports
provide sensitivity checks.

The central question is: **What can newspaper forecasts tell us about economic
expectations once their original meaning is respected?** Start with the
[economics submission plan](docs/publication/ECONOMICS_SUBMISSION_20261108.md).
The initial shortlist is Eastern Economic Journal, Journal of Economic Studies,
and Applied Economic Analysis.

The `LOC_validation` branch of this same repository develops the **Library of
Congress validation and methods paper**. Both branches contain the full project;
their active paper scopes differ. The
[branch workflow](docs/publication/BRANCH_WORKFLOW_20261109.md) explains the
boundary and switching commands. Historical LOC material remains on this branch
for reproduction only.

Start with the [research plan](docs/RESEARCH_PLAN.md) and
[active analysis guide](docs/PROQUEST_ANALYSIS.md).

## Project navigation

| Area | Starting point |
| --- | --- |
| Paper | [Existing full draft](Sol_paper/README.md), [economics revision plan](docs/publication/ECONOMICS_SUBMISSION_20261108.md) |
| Analysis | [Findings and interpretation](docs/PROQUEST_ANALYSIS_DEEP_DIVE.md) |
| Results | [Evidence and experiment index](data/scored/proquest/README.md) |
| Code | [Entry points by workstream](src/README.md) |
| Reproduction | [Working environment and rebuild](docs/PROQUEST_REPRODUCIBILITY.md) |
| New data | [Preparation and handoff](docs/PROQUEST_DATA_HANDOFF.md) |
| Documentation | [Documentation index](docs/README.md) |

The evidence distinguishes forecast measurement from model improvement.
Outcome definitions materially affect some conclusions; historical RNN
superiority and stable incremental predictive value have not been established.
All tested model arms, including unsuccessful candidates, remain available.
Completed ProQuest human validation and saved modern results remain part of the
paper. Earlier documents that describe them as deferred are dated records,
superseded by the [modern inclusion decision](docs/publication/MODERN_PAPER_INCLUSION_20261102.md)
and the economics submission plan.

## Running the analysis

Run commands from the repository root in a working environment installed from
`requirements-proquest-lock.txt`; do not use the broken root `.venv`.
Start with `python src/analyze_proquest.py`. Consult each analysis script's
specification before running it; versioned experiments generally refuse an
existing output directory. Derived outputs belong in `data/scored/proquest/`.
Original exports and frozen models/protocols must remain unchanged.

After code changes run:

```bash
python tests/test_offline.py
python tests/test_scoring.py
python tests/test_forecasts.py
```

Also run the relevant `tests/test_proquest*.py` checks. The reproducibility guide
covers an isolated rebuild and saved-model prediction checks.

## Historical and validation material

[LOC validation](validation/loc_review/README.md),
[gold extraction evaluation](validation/gold_extraction/PROTOCOL.md), and
[annotator comparison](validation/handgrade_newspapers/README.md) retain their
own populations and limitations. Earlier poster outputs, notebooks, LOC code
and model results remain for historical reproduction as required by AGENTS.md.
See [poster documentation](docs/POSTER.md) for that earlier project.

The [repository cleanup record](data/scored/proquest/repository_cleanup_v1/report.html)
identifies removed redundant execution artifacts, retained dependencies and
Git recovery instructions. It does not remove scientific results or rewrite history.
