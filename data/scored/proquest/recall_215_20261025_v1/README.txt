ProQuest whole-article recall review — 215 articles

Completion clarification (November 2, 2026)

Both human reviewers completed source-based recall extraction for the same 215
historical articles. The author explicitly reconfirmed: "We finished it. All
human-extracted." See human_completion_confirmation_20261102.json. The saved
numerical raw/retained comparison uses the first human reference; the second
completed human inventory is preserved separately. Do not describe human recall
review as unfinished or treat a separately missing manual filename as evidence
against the confirmed completion. Earlier status and original artifact metadata
below are retained as historical records, not current completion requirements.

Current reviewer provenance (November 1, 2026)

The author confirms that the latest exported 215-article pass was completed by
another human reviewer. Together with the author's previously confirmed original
review, this documents two human reviewers for recall on the frozen sample.
See reviewer2_human_attestation_20261101.json for the exact statement and export
identity. The separate 300-claim precision study also has an author attestation
of two human reviewers. This does not establish that the reviewer pairs were
the same people, or establish independence, blinding, adjudication or agreement.

Earlier model-extraction metadata remain unchanged in the exported artifacts;
the author's confirmation supplements the provenance and corrects the assistant's
attribution of the latest review solely to a model. No labels or results changed.

Earlier review status (October 26, 2026)

The user confirmed that they personally completed the 215-article validation.
Credit that validation to the user. Their completed decision file has not yet
been located: the original TDM human_passes directory was empty when checked.
This does not undo their reported completion or establish that the earlier
generated reference files were their decisions.

A separate source check uses the same frozen 215 article IDs and full texts.
It is now complete for all 215 articles: 640 candidate checks (323 supported,
45 excluded, 272 unresolved), plus 120 additional anchored forecast candidates
and 38 unclear additional candidates. Unresolved cases require follow-up.
The final audit verified all 215 reviews and 217 unchanged source/reference
inputs. See second_review_20261026/README.txt for the completed source-free receipt.
Its TDM outputs are under second_review_20261026/; the read-only results notebook
is ProQuest_Recall_215_Second_Review.ipynb. This pass sees the existing reference
annotations and therefore is not a blinded independent inventory. Unsupported
passages and conflicting field judgments remain unresolved. Existing references,
exports, historical receipts, and human response files are preserved.

The account below records the earlier October 25 draft and handoff, including
the status observed at that time. It is not the current status of the user's
personally completed validation.

Requested October 25, 2026. This is a new article-level validation study,
separate from the earlier retained-claim precision reviews and LOC benchmarks.

Work environment: Chrome → ProQuest TDM workbench → election_arm/
Notebook: ProQuest_Recall_215_20261025.ipynb
Results: ProQuest_Recall_215_Results.ipynb
Human interface: ProQuest_Recall_215_Human_Review.ipynb
VM output: election_arm/data/scored/proquest/recall_215_20261025_v1/

The sample frame is the unique article IDs in the 111 annual full-article
files proquest_economy_1900.jsonl through proquest_economy_2010.jsonl.
Simple random sampling without replacement uses Python random.Random(20261025)
on sorted article IDs. Sample size is 215. Sampling does not condition on
extracted claims, score eligibility, direction, or economic outcomes.
The frozen sample contains 215 of 156,436 article records and 1,287,308
characters of source text. All 215 source text hashes and dates reconcile with
the sampling frame. The VM manifest and sample are authoritative for addresses.
Source exports are unchanged. Full article text and source quotations stay in
the TDM environment. No source passages are included in this local receipt.

Status at the October 25 handoff: draft reference annotations; human review pending.
Codex prepared the study through Chrome and saved a separate manual machine
draft for the first article. The complete 215-article reference was generated
inside TDM by the proxy's gpt_4o model, which returned gpt-4o-2024-08-06.
It contains 543 draft forecast annotations with anchored source passages,
57 zero-forecast articles and 47
additional candidates with unresolved source support. Unclear boundary cases
are retained separately (50). Raw model responses and span-alignment attempts are
preserved. Whitespace-only source anchoring does not alter words; unconfirmed
passages remain unresolved. All 215 reference files were frozen before loading
the original raw/verified pipeline predictions. GPT-4o also judges the later
one-to-one comparison, so correlated reference/judge errors remain possible.
These are machine-assisted drafts, not completed human validation.
At that handoff, the user planned a later human review as a separate pass.

Inventory all definite future economic forecasts in each sampled article,
including articles with zero forecasts. Read the full available article
before recording completion. Retain unclear candidates separately. Record
source spans, forecast target, level versus growth, direction, geography,
exact horizon wording/endpoints, conditions, attribution, and uncertainty.
Do not invent an unstated horizon. Do not consult outcomes or original model
predictions while enumerating the reference forecasts. Missing/unreadable
articles remain unresolved sampled units rather than replacement draws.

Freeze the whole independent inventory before opening the original prediction
quotes. Match claims one-to-one using source evidence and semantic identity;
identical stripped labels cannot establish a claim match. Report raw extraction
and retained-pipeline detection separately. Missing stage records are unknown,
not zero predictions. Compare correct interpretation separately from detection.

Recall = matched reference forecasts / definite reference forecasts.
Interpretation-support recall additionally requires the recovered target,
direction, scope, source-supported horizon and applicable conditions to be
correct. This is not eligibility for a particular economic outcome benchmark.
Unmatched pipeline
candidates are not automatically false positives: candidate precision needs
additional adjudication. Report unclear cases, source/processing coverage and article-level bootstrap
uncertainty. Do not pool LOC, old crisis-window exports or modern articles.

Completed draft comparison

All 215 inventories and comparison files are saved in TDM. Twelve sampled
articles lack retained-stage records. The headline paired comparison therefore
uses the same 203 articles and 532 anchored reference forecasts in both stages:

Retained pipeline (primary): 273/532 detected, 51.3% (95% article bootstrap
46.61–55.70%); 80/532 with supported interpretation, 15.0% (11.26–19.23%).
Raw extraction (sensitivity): 340/532 detected, 63.9% (59.01–68.67%);
91/532 with supported interpretation, 17.1% (13.10–21.35%).

Intervals use 2,000 article resamples with seed 20261025. They do not include
annotation uncertainty or forecasts omitted by the reference. Shared reference
and matcher errors remain possible. Record presence, including an empty row,
does not establish successful processing. These are saved-output comparisons,
not a causal estimate of verification or press-wide retrieval recall.

Condition applicability was corrected after inspecting the field counts:
explicit source conditional_on=na waives the condition check, while missing or
unclear reference conditions do not. The original all-five-field diagnostic,
25/532 in each stage, remains in summary_all_five_coverage_diagnostic.json;
metric_rule_correction.json records the change. No reference or original
prediction files were changed by this correction.

Ambiguous candidate assignments remain flagged; the possible additional-match
bound uses maximum-cardinality one-to-one matching. No arbitrary match was
chosen to resolve the final article's six conflicting proposed edges.

The standard-library reproduce_saved_results.py verifies 947 frozen files,
all 215 article snapshots and all 543 source spans, and reproduces every point
estimate and bootstrap interval exactly without credentials or model calls.
Run it from any directory inside the TDM VM. Its output is reproduction_audit.json.
The three required repository suites passed 163 checks using the working
/tmp/proquest-research-20261023-venv environment; logs are in this local folder.

report.html and summary_screen_receipt.json are source-free local aggregate
receipts transcribed from the workbench display. The receipt states its rounding
and provenance; it is not a byte-identical export of TDM's canonical summary.
The canonical TDM summary SHA-256 is
a507852c2f91a209e7a94c6d5fb2680f4d716a1c0b510873dec8fa7fce3453d2.

At the October 25 handoff, human review was pending: zero human decisions had
been entered in the prepared interface. The human
notebook starts blank, requires the reviewer's actual name and exposure status,
and saves immutable passes. Draft labels remain hidden until a pass is saved.
Source text, quotations and detailed annotations remain in TDM.
