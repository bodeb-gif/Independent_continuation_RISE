# LOC methods experiment protocol — November 24, 2026

Status: prepared design and prompt version 1; no model calls or accuracy results.
This protocol supersedes the preliminary experiment plan in the November 24
review-comparison package. That package and both definitive first passes remain
unchanged. Gains proposed below are hypotheses to test, not measured LOC results.

## Questions and populations

1. For the same model, source and candidate, does a second verification call
   improve classification/interpretation enough to justify its cost and delay?
2. Can a smaller model plus a selective stronger-model pass compete with a
   stronger model used on every candidate?
3. Do better source representation, explicit evidence, rubric examples or
   different learning methods improve measurement beyond adding a pass?

The existing 1,000 reviewed candidates support candidate validity, source
support and interpretation testing. They do not define page-level extraction
recall. Whole-page extraction/recovery is a separate experiment requiring a
page sampling frame, zero-output pages and blind human page enumeration.
Keep these populations, denominators and results separate.

## Model panel

Official documentation checked November 24, 2026. The user's `gwen` is
interpreted as Qwen. Public documentation confirms identifiers; it does not
verify account access or fix a running checkpoint.

| Slot | Documented identifier | Role and execution requirement |
| --- | --- | --- |
| GPT-6.1 Sol | `gpt-6.1-sol` | Primary; capture returned model identifier and date |
| Claude Opus 5.5 | `claude-opus-5-5` | Primary; keep effort explicit; omit temperature, top_p and top_k |
| DeepSeek V4.1 Flash | `deepseek-flash` | Primary; current documented version is V4.1-Flash-1017; recheck alias at run time |
| Qwen3.5-4B | `Qwen/Qwen3.5-4B` | Primary small-model baseline |
| Qwen3.5-9B | `Qwen/Qwen3.5-9B` | Primary small-model baseline |
| Qwen3.5-27B | `Qwen/Qwen3.5-27B` | Optional intermediate-capacity control after development screening |

Sources: [Sol model documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol),
[Opus model IDs](https://platform.claude.com/docs/en/models/overview),
[Opus parameter restrictions](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide),
[DeepSeek alias/version](https://api-docs.deepseek.com/quick_start/pricing/),
and official Qwen cards for [4B](https://huggingface.co/Qwen/Qwen3.5-4B),
[9B](https://huggingface.co/Qwen/Qwen3.5-9B) and
[27B](https://huggingface.co/Qwen/Qwen3.5-27B).

For Qwen, pin the weight revision, tokenizer/chat template, inference engine,
precision/quantization and hardware. Keep them fixed within a model's pass
comparison. A different quantization is a separately named configuration.
Document local inference costs rather than treating local compute as free.
Sol and Opus start with their documented medium effort profiles; DeepSeek and
Qwen thinking/decoding profiles are frozen after development calibration.
Named effort levels are not equal amounts of compute across providers.
Do not impose temperature zero on a model that does not accept it.

## Primary paired experiment: one pass versus two

Five primary models give ten primary conditions, on the same eligible cases.
The optional 27B model adds two conditions. All primary conditions use the same
full-page OCR, candidate quote, print-time metadata, inclusion rubric and final
output schema. Required schemas are validated without silently repairing labels.

| Condition | Calls per candidate | Input and output |
| --- | ---: | --- |
| P1: one pass | 1 | Independently classify the candidate and interpret its fields from the source |
| P2: same-model verification | 2 total | Reuse P1; a fresh second request sees the same source and P1 labels/evidence, checks each field, and returns the final structured answer |

```mermaid
flowchart LR
    S[Same source and candidate] --> P1[Pass one]
    P1 --> A[One-pass prediction]
    P1 --> V[Fresh verifier request]
    S --> V
    V --> B[Two-pass prediction]
    S --> R[Independent reader without draft]
    P1 --> C[Agreement or explicit review flag]
    R --> C
```

The second request targets future versus present/past, actual economic content,
advertising, source support, attribution, geography, horizon and topic boundaries.
It may retain, correct, reject or mark a claim uncertain. It is not told that
the first answer must be wrong. It sees no human answers, outcomes, or first
pass hidden reasoning. The shared rubric and task prompts are versioned under
`docs/loc/prompts/`.

Use the identical P1 output as the baseline and the prefix for P2. Do not rerun
P1 and call the difference a verification effect. With five models and all
1,000 candidates, this is 10,000 unique successful inference calls before
retries: 2,000 for the development portion and 8,000 for evaluation. Those
are planned counts, not calls already made. Optional 27B adds 2,000 calls.
When attributing pipeline costs, P1 costs one call and P2 costs both calls,
even though the experiment reuses the baseline output.

## Controls for interpreting a second-pass effect

- **Independent second reader:** a fresh second call receives source and
  candidate but no P1 answer. Compare its errors with the anchored verifier.
  Deterministic agreement can produce an answer; disagreement is a separately
  reported abstention/review request. Do not automatically choose a winner.
- **Different-model verifier:** preselect Qwen9B → Sol and Sol → Opus on
  development pages. Both use their existing P1 outputs. The source stays
  identical. This tests a different verifier, not a generic effect of extra calls.
- **Compute control:** on selected development configurations, calibrate a
  longer/higher-effort single pass toward the observed two-pass cost. Freeze
  that profile before evaluation and report realized cost/token differences;
  equal token caps alone do not establish equal compute.
- **No unsupported guarantees:** independent requests can still share model
  biases. Same-model agreement is not independent source validation. Record
  repaired errors and correct answers damaged, not just final accuracy.

Prior work motivates both trying refinement and checking its failure modes.
[Self-Refine](https://arxiv.org/abs/2303.17651) studies iterative self-feedback;
[Huang et al.](https://arxiv.org/abs/2310.01798) find failures and degradation
from intrinsic correction on reasoning tasks; [Chain-of-Verification](https://aclanthology.org/2024.findings-acl.212/)
uses independent verification questions. These are motivation, not evidence
that the same effects hold for the proposed 2026 models on LOC OCR. Our
two-reader control is an adaptation, not a reproduction of the full CoVe pipeline.

## Other methods worth testing

Start with the first four development ablations; promote at most three
additional configurations to evaluation after freezing their selection rule.
Retain the five primary one/two-pass comparisons regardless of their development
ranking. The smaller pilot is not a license to search many methods on evaluation.

Prespecified promotion slots: one source/evidence method with the largest
development gain on its declared field (at least 2 percentage points, and no
more than 1 point lower forecast accuracy); one cascade with the lowest cost
within 1 point of the always-strong comparator's development forecast accuracy;
and one conventional/few-shot/decomposed classification method improving its
declared baseline by at least 2 points. Break ties by lower cost, then lower
latency, then configuration ID. Leave unqualified slots empty. These are
practical screening rules on a small development set, not significance tests
or predicted effect sizes. Freeze the chosen methods and targets before
evaluation and report the selection procedure.

| Priority | Method | Accuracy mechanism to test | Required control or limitation |
| --- | --- | --- | --- |
| 1 | Article/layout context | Recover the speaker's attribution, headline, preceding sentences and correct column/article boundary | Compare full-page OCR with a deterministic local window and an article/layout reconstruction from the same page; preserve original offsets and count missed article localization |
| 1 | Evidence-first structured labeling | Extract explicit spans for forecast, speaker, target, horizon and geography before assigning labels | Validate spans against original OCR; compare with joint labeling at similar output budget; a missing span triggers a review flag, not silent label replacement |
| 1 | Rubric examples and task decomposition | Clarify general_business versus other, present-state language versus forecasts, and speaker/organization attribution | Use only adjudicated development examples and a versioned rubric; compare examples with an equal-length instruction control; no evaluation examples |
| 1 | Small-to-strong cascade | Spend expensive calls on missing evidence, schema failures, explicit uncertainty or independent-model disagreements | Freeze routing rules on development data; compare with always-small, always-strong and always-two-pass; report routed fraction, full-sample accuracy and human workload |
| 2 | Rules plus conventional text classifier | Test whether future-tense/attribution rules and a word/character TF-IDF logistic classifier solve much of the task | Train/tune only on development pages or separately documented training pages; compare majority and regex baselines; no outcomes or retrospective annotations as features |
| 2 | Independent ensemble | Use three separately generated readings, optionally from different model families | Three reads are three calls. Vote only on compatible categorical outputs; retain free-text disagreements for source adjudication; measure correlated errors and cost |
| 2 | Scan-assisted OCR rescue | Revisit damaged text or column order using the actual newspaper image/crop | Prespecify a source-quality subset before seeing evaluation model errors; all compared models see the same crop; retain raw OCR and independently audited image-based reference provenance |
| 2 | Selective prediction | Return only source-supported fields and route unresolved fields to human review | Distinguish operational abstention from the rubric's uncertain class; report coverage, full-sample failures, accuracy at fixed coverage, and time to review |
| Later | Domain adaptation/active learning | Teach a smaller model recurring LOC errors with extra development labels | Add genuinely independent training material without touching evaluation pages; show learning curves and training cost; 200 development claims alone may be insufficient |

These priorities follow observed reviewer differences: 363 speaker-string
differences, 208 topic differences and 177 scope differences among 700 both-yes
claims, plus 109 forecast-validity differences across all 1,000. They identify
measurement ambiguities, not which model or reviewer is right. Do not redesign
the reference merely to match the model's preferred answers.

Context position can affect performance in other long-context tasks
([Liu et al., 2024](https://aclanthology.org/2024.tacl-1.9/)); whether it matters
for these newspaper models is an ablation question. Multi-sample reasoning
aggregation has a precedent in [self-consistency](https://arxiv.org/abs/2203.11171),
but its published results are not evidence for forecast extraction or names.

## Source preparation and safeguards against leakage

Keep the existing 190-page/200-claim development and 762-page/800-claim
evaluation split. It was made after human comparison and before model tests;
do not call it a pre-human-review preregistration. Keep an entire page on one
side, including all sampled claims. Tune prompts, examples, context rules,
routing thresholds and semantic-matching policy only on development data.

Full-page OCR is locally reproducible for only 1/952 reviewed pages; the other
951 must be retrieved and hashed for the primary full-source comparison.
Prepare a manifest of every required page and source URL; preserve failures.
No availability-based replacement or hidden restriction to easy pages.
Quote-only development smoke packets can be prepared now, with source-support
answers forced to unable_to_check. Quote-only and full-source conditions have
different information and must not be pooled or substituted for one another.

Raw OCR, candidate text and scanned images are data, never instructions to the
model. Pass only print-time source content and neutral metadata. Do not send
reviewer notes, human labels, consensus, future outcomes, crisis-window names
or old verifier reasoning to a model under test. Source web search and browsing
are disabled for the experiment; source retrieval is a separate recorded step.
Keep original exports unchanged, derived representations versioned, and every
candidate occurrence linked to its source. Do not auto-deduplicate mentions.
Check tokenized input size and reserved output headroom before inference.
Record overflows explicitly; do not silently trim a page for one model. A
common deterministic chunk/context policy is a separately identified condition.

## Reference and measurement

Resolve the separate adjudication queue and freeze a final reference/rubric
version before confirmatory evaluation. Until then, comparisons against Bode
and Diego are reported separately as reviewer agreement; shared labels are
not relabelled gold. Source access and blinding are recorded with their actual
provenance. Finality of a submitted workbook does not itself resolve the
reviewers' substantive disagreements.

Primary endpoint: the paired change in forecast-classification accuracy from
P1 to P2 on the same evaluation candidates, including the uncertain class.
Report class counts, per-class precision/recall and macro-F1 alongside accuracy,
with a majority baseline so class prevalence cannot hide poor minority-class
performance. Candidate classification recall is not whole-page extraction recall.

For topic, direction, scope, horizon and speaker, primary end-to-end field
accuracy uses all reference-yes claims with an interpretable reference field.
A model false negative or missing applicable field counts as a miss. Also
report the narrower conditional agreement among model-yes/reference-yes
claims, with its denominator. Do not report only that easier subset.

Report source-support accuracy only in source-grounded conditions and retain
partial support separately. Horizon/name exact-string scores remain distinct
from source-adjudicated semantic-equivalence scores under a frozen matching
policy. Do not infer aliases or horizons from later economic outcomes.

Report right→wrong and wrong→right changes, false positives removed, true
forecasts lost, abstentions, malformed/truncated outputs, refusals, retries
and source failures. Invalid final outputs count as failures, not excluded
successes. A model-based JSON repair is another call and changes the condition;
deterministic parsing/schema checks are recorded separately.

Use paired whole-source-page bootstrap intervals for differences, retaining
all paired predictions and recomputing conditional denominators in each draw.
Report the five primary model-specific pass effects; if significance tests
are used, apply a stated Holm correction across those five primary tests.
Other methods/fields remain separately identified secondary/exploratory tests.
Do not choose the best evaluation result and present it as the sole planned test.

Cost/efficiency: record total and incremental native input/output/reasoning
tokens, cache state, rates at execution, actual billed cost, latency, throughput,
failures and human review effort. Separate native asynchronous batch discounts
from changes in accuracy. Distinguish request batching from putting multiple
candidates in one prompt; primary prompts contain one candidate each.

Repeat a fixed hash-selected subset of evaluation source pages to assess
variability, with the subset, number of repeats and added call budget frozen
before inspecting model results. Identical settings/seeds do not guarantee
identical provider outputs. Never mix revisions behind a moving alias without
logging the change and rerunning affected paired conditions.

## Concrete preparation files

- `data/scored/loc/methods_design_20261124/model_registry.json`: documented model
  IDs, provenance, deployment settings to freeze and access status.
- `experiment_matrix.json`: ten primary conditions, two optional capacity
  controls, independent-reader/cross-model controls and ranked ablations.
- `design_manifest.json`: hashes, source/reference gates and planned call counts.
- `required_sources.jsonl`: every sampled page and retrieval status.
- `smoke_requests_quote_only.jsonl`: local logical development requests only;
  no external execution, no human labels and no source-verification claim.
- `docs/loc/prompts/`: common rubric, one-pass task, source verifier and
  independent-reader task. This version remains a development candidate until
  source/reference/parameter choices are frozen.
- `src/loc_methods_design.py`: offline design compiler and request preparation;
  it does not call providers or accept credentials.

The original model-output schema remains the common primary response contract.
Field-level evidence, routing and abstention outputs must be explicitly
versioned for their separate ablations rather than silently changing it.
