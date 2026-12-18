# LOC method switches

Implemented November 24, 2026 in `src/loc_method_switches.py`. This adds
executable request preparation, result processing, source checks and local
baselines to the earlier design compiler. It does not call model providers.
Native adapters, exact serving profiles and final evaluation references remain
separate prerequisites. Original review, comparison and design packages remain
unchanged; new derived artifacts belong under `data/scored/loc/method_switches_20261124/`.

## Switches

| Argument | Implemented choices | What changes |
| --- | --- | --- |
| `--context` | `quote_only`, `full`, `window`, `article` | Actual visible source text and its original-page offsets |
| `--window-radius` | positive character count, default 1200 | Window on either side of a unique complete normalized candidate span |
| `--locator-failure` | `full`, `error` | Explicitly logged full-page fallback, or a blocked localization failure; ambiguous occurrences are not arbitrarily selected |
| `--evidence` | `minimal`, `field_spans` | Version 2 schema can require a separate source span/status for all seven fields; gate calls require two |
| `--guard` | `off`, `flag` | Checks always remain diagnostic; `flag` also supplies span problems to routing/abstention, without rewriting labels |
| `--labeling` | `joint`, `decomposed` | One joint response, or a forecast/support gate followed by interpretation when the gate is yes |
| `--passes` | `1`, `2`, `3` | Declared maximum calls per case; three is accepted only for an explicit three-reader ensemble |
| `--review` | `verify`, `independent` | Second call sees source and draft, or a fresh source reading with no draft |
| `--routing` | `always`, `flagged` | Every case gets a second pass, or only cases with schema/uncertainty/support problems; optional span checks are controlled by `--guard` |
| `--verifier-model` | registered model key | Same-model verification by default, or a selected second model |
| `--few-shot` | nonnegative example count | Deterministic lexical retrieval from a separately supplied adjudicated development pool, excluding the target source page |
| `--scan-assisted` | flag | Attach a supplied, page-bound PNG/JPEG after file, page and SHA-256 verification |
| `--ensemble` | `off`, `three_same`, `three_mixed` | Three distinct indexed source readings; categorical majority, but no majority alias matching for free text |
| `--ensemble-models` | three distinct model keys | Required for `three_mixed` |
| `--abstain` | `off`, `flagged` | Operational review status separate from original predicted labels and the rubric's `uncertain` class |
| `--baseline-method` | `regex`, `majority`, `tfidf` | Offline forecast-validity predictions, using candidate text only |
| `--cv` | flag | Page-grouped cross-validation within adjudicated development data for supervised baselines |

Configurations that would hide extra calls are rejected. Decomposition requires
two calls and no extra verifier; a valid negative/uncertain gate stops after
one call with interpretation fields mechanically set to null. A positive gate
gets one interpretation call, which may correct the gate if warranted. An
unparseable gate can use the second call as an explicitly recorded independent
repair attempt. That attempt is not called anchored verification.
`--second-model` is an alias for `--verifier-model` and can also select the
second-stage interpreter in the decomposed condition.

Three readers require `--passes 3`. Independent two-reader comparisons require
two unconditional readings. Unsupported combinations do not silently multiply
calls. Every supplied result needs a distinct run ID and the exact visible
context/examples contract hash. A verifier's draft projection omits narrative
ambiguity notes. Independent requests have no draft or parent answer in their
model messages. Reusing a response is not an independent reading.

The first request is identical across one-pass and two-pass configurations
when their information, prompt and schema conditions match. Request IDs permit
sharing that actual first result. Context, examples or image changes alter the
contract hash, and old results are rejected. Native model/version/settings
provenance must still be attached and frozen by the eventual provider adapter.

## Examples

List available switches:

```bash
python3 src/loc_method_switches.py catalog
```

Prepare a source-based two-pass selective cascade. Newly retrieved source OCR
can be supplied as a page JSONL overlay; the original exports are not modified.

```bash
python3 src/loc_method_switches.py prepare \
  --context window --evidence field_spans --guard flag \
  --passes 2 --routing flagged --verifier-model sol_6_1 \
  --model qwen_3_5_9b --pages data/scored/loc/retrieved/pages.jsonl \
  --out data/scored/loc/method_switches_20261124/cascade_first
```

For quote-only plumbing tests, omit `--pages`, select `--context quote_only`,
and use minimal evidence. This condition cannot establish OCR support. Field
span grounding and scan attachment are rejected in quote-only mode.

Given actual parsed first-pass results, schedule the next stage using the
identical switches, source overlays and example manifests:

```bash
python3 src/loc_method_switches.py next \
  --context window --evidence field_spans --guard flag \
  --passes 2 --routing flagged --verifier-model sol_6_1 \
  --model qwen_3_5_9b --pages data/scored/loc/retrieved/pages.jsonl \
  --results data/scored/loc/runs/first_results.jsonl \
  --out data/scored/loc/method_switches_20261124/cascade_second
```

`finish` consumes all recorded readings for the condition and returns final
or operational-review records. It refuses missing, duplicated or undeclared
calls rather than counting them as successful predictions. It does not score
accuracy or adjudicate human disagreements.

Run the fixed local regex baseline on all 200 development candidates:

```bash
python3 src/loc_method_switches.py baseline \
  --baseline-method regex --split development \
  --out data/scored/loc/method_switches_20261124/development_regex
```

For `majority`/`tfidf`, supply an actual adjudicated development reference file
with `--references`. Use `--cv` for development comparisons; training and target
pages may not overlap in ordinary prediction mode. The TF-IDF classifier uses
word/character n-grams and fixed logistic-regression settings, not outcomes,
reviewer prose or retrospective annotations. A single-class or otherwise
unfit training fold is recorded as failure, not silently replaced by a better
method. The regex and conventional classifiers predict validity only; they
do not invent interpretation labels or source support.

## Input contracts

All JSONL is read by physical file lines. Unicode line separators inside
quoted text remain inside the record. Candidate IDs are joined to the frozen
model-input frame; duplicate quotations and separate source mentions remain.

- **OCR overlay:** `--pages` reads `page_id` and `ocr_text` from each page.
  Conflicting OCR versions are rejected; prepare a separately named source
  variant when studying re-OCR. Every supplied overlay is hashed in the manifest.
- **Article spans:** `--articles` rows have exactly `claim_id`, `page_id`,
  `ocr_sha256`, `start`, `end`, `provenance`, `source_ref`. Offsets are original
  OCR Python Unicode-code-point offsets. Supplied source-only segmentation is
  not described as independent validation. No blank-line heuristic is relabelled
  a known article boundary.
- **Scan assets:** `--scans` rows have exactly `page_id`, `image_id`, `path`,
  `sha256`, `media_type`, `provenance`. The supplied PNG/JPEG may be a separately
  documented crop; this module does not edit or repair it. File decoding/hash
  checks establish asset identity, not whether the image's text supports a
  forecast. Image evidence retains an explicit reference-review flag. Local
  paths remain attachment metadata outside the model's text messages.
- **Adjudicated examples/training:** `--references` rows have exactly
  `claim_id`, `page_id`, `reference_kind` (`human_adjudicated`),
  `reference_version`, `adjudicator`, `context_sha256`, `prediction`.
  Every referenced ID/page must belong to development. Examples must match
  the supplied visible source condition; their context hash is the canonical
  hash of `{"case": view["case"], "scan_sha256": image_hash_or_null}`.
  Example predictions must match the active output schema. Notes are removed
  from the demonstration projection. No template, first pass, model gold or
  shared-label file is automatically converted into adjudication.
- **Model results:** `--results` accepts `claim_id`, `contract_sha256`,
  `run_id`, `model_key`, `phase`, `reader_index`, `prediction`, optionally
  `error`. These are parsed model receipts, not reviewer records. A failed
  parse can have a null prediction. Result files must cover the selected split
  and cases only. Native raw responses and usage/cost records should be kept
  separately by the provider adapter; a result's declared provenance is not
  independent authentication of an inference run.

The reference file's declaration/provenance is preserved, not independently
audited by the loader. For supervised validity-only training, only its
`is_forecast` label enters the classifier. Few-shot demonstrations are an
explicit development-label condition: target/evaluation labels and original
reviewer notes remain excluded. This qualifies the general no-human-label
rule for the deliberately requested, versioned few-shot arm only.

## Evidence and abstention

Output v2 extends the original schema with actual context mode and, when
requested, per-field evidence. OCR evidence must match exact raw characters
and offsets in the text the model actually saw. Seeing a valid string elsewhere
on the full page does not validate evidence outside the supplied window.
Repeated normalized matches trigger an explicit fallback or localization
failure. A partial excerpt cannot establish absence from the whole page.

Mechanical support is separate from semantic correctness: a literal span does
not prove that it is a forecast or that attribution is correct. Image geometry
and provenance do not mechanically verify the transcription of image text.
Checks log flags and may trigger routing/abstention; they never overwrite raw
predicted or human labels. `uncertain` remains a predicted rubric category,
while `abstained_fields`/`needs_human_review` are separate operational outputs.
Higher accuracy on a smaller answered subset is not full-sample improvement.

Two readers must agree to answer a field. With three readers, categorical
fields may use a strict majority, but speaker and horizon text require exact
unanimity. There is no automatic alias matching or extra LLM reconciliation
call. If forecast existence is disputed, interpretation applicability remains
unresolved. Keep the raw readings and report coverage, failures, model-call
receipts and human review effort with every comparison.

## Outputs and current execution status

Each command writes `requests.jsonl`, `outputs.jsonl`, `blocked_cases.jsonl`
and `manifest.json`, plus the executed code snapshot, under a new output
directory. Helper-code and input hashes and Python version are recorded.
Nonempty directories are
not overwritten. Full split size and any explicit `--limit` selection are
reported separately. Missing pages/articles/scans/examples/results remain
in the blocked ledger, with explicit denominators. Preparation does not replace
unavailable data or execute model requests.

Development currently has 200 claims with no local page OCR. Quote-only
preparation and the local regex baseline can execute; full/window/article,
scan-assisted and source-grounded evidence arms require actual source material.
Few-shot/supervised arms require separately completed adjudication. The
independent first-pass workbooks and earlier comparison/design packages are
preserved. Run records are functional preparation or unscored local predictions,
not human validation, model accuracy results, or extraction recall.
