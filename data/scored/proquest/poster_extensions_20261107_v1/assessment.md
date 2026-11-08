# What these extensions add to the Quality & Quantity paper

November 7, 2026. These are exploratory analyses of previously inspected data,
not a new holdout. No manuscript, human label, source export or saved primary
estimate has been changed. The original human-reference and matching
qualifications in the paper remain applicable.

## Most useful finding: detection does not preserve every direction equally

On the original reference's 532 forecasts in 203 articles with both stage
records, certain detection is:

| Original reference direction | Reference forecasts | Raw detected | Retained detected | Retained among raw-detected |
| --- | ---: | ---: | ---: | ---: |
| Improvement | 230 | 149 (64.8%) | 123 (53.5%) | 122/149 (81.9%) |
| Deterioration | 252 | 160 (63.5%) | 133 (52.8%) | 132/160 (82.5%) |
| No change | 42 | 26 (61.9%) | 14 (33.3%) | 14/26 (53.8%) |

Mixed and unclear directions account for the other eight reference forecasts
and remain in the full tables. The retained deterioration-minus-improvement
detection difference is -0.7 percentage points, with a pointwise 95% joint
article-bootstrap interval of [-9.8, 8.7]. The data do not establish equivalent
detection, but they do not identify a systematic pessimism/optimism selection
effect. The larger descriptive loss of no-change forecasts is potentially more
relevant to the paper's existing observation that flat machine labels are rare.

The supported-reference sensitivity has the same ordering: retained detection
is 95/153 (62.1%) for improvement, 78/136 (57.4%) for deterioration and 9/24
(37.5%) for no change. Among raw-detected forecasts, the respective retained
fractions are 87.2%, 86.7% and 60.0%. This sensitivity is reference-exposed,
not another independent human review, and its original categorical labels have
not been repaired. These comparisons do not prove that filtering causes the
full corpus's flat-label scarcity; target, horizon, scope and reference-label
composition can differ between groups.

Supported interpretation is 47/230 (20.4%) for improvement and 30/252 (11.9%)
for deterioration in retained output. Their difference is -8.5 points
[-15.0, -1.9] under the original reference, but -8.0 points [-19.0, 2.9] in the
supported-reference sensitivity. These are pointwise exploratory intervals
across many inspected contrasts. Interpretation requires all saved support
criteria, so this is not an isolated direction-label error rate or evidence of
intentional directional bias.

## Aggregate optimism: no established signal shift

Restricting to the 160 original-reference national business forecasts with
readable directions, net direction is -0.006 in the reference, -0.028 among
106 raw-detected forecasts and -0.080 among 88 retained-detected forecasts.
The retained-minus-reference difference is -0.073 [-0.201, 0.052]. The
fixed-reference-article-weight sensitivity gives -0.143 [-0.302, 0.011].
Both are inconclusive. The all-scope business sensitivity has a different
point-estimate direction under claim weighting, strengthening the reason not
to announce a stable aggregate optimism bias.

These signals use original reference labels to isolate which forecasts are
detected. They are not the complete machine-output signal: false positives are
outside the reference denominator. Machine-versus-reference annotation
comparisons on identical readable matches are supplied separately and also
have intervals spanning zero. A complete correction of the corpus-wide
expectations series is not identified by these calculations.

## Economic conditions: useful negative evidence, limited modern support

In the historical candidate sample, 67 reviewed candidates were printed in
recession months and 183 in expansion months. Reviewer 1 accepts 49/67
(73.1%) and 128/183 (69.9%); reviewer 2 accepts 48/67 (71.6%) and 123/183
(67.2%). Recession-minus-expansion differences are +3.2 points [-9.4, 15.4]
and +4.4 points [-8.1, 17.1], respectively. There is no clear evidence of lower
candidate inclusion during recessions. This does not establish state-invariant
errors or identify a causal recession effect.

Topic, direction, scope and coarse-horizon comparisons condition on each
reviewer's inclusion. Their primary article-bootstrap state-contrast
intervals all include zero. The horizon point estimates favor recession
months, and five-year-block intervals differ from the article intervals;
do not select the resampling scheme that produces a preferred conclusion.

The modern sample contains 48 candidates in recorded expansion months, none
in recorded recession months, and two in August 2026 beyond the frozen USREC
snapshot's coverage. Those two remain unknown. No modern recession contrast
can be estimated from this sample. Weighted modern overall inclusion
reproduces 73.4% for reviewer 1; the weighting frame is 91,118 retained
candidates, not the 56,886 mature scored claims. Historical and modern
candidate frames are never pooled.

## Disagreement: a definition issue, not a new ProQuest result

The poster definition, `1 - abs(net direction)`, gives 1 to both unanimous
no-change forecasts and a 50/50 improvement/deterioration split. Three-category
Gini gives 0 and 0.75, respectively. Directional balance conditional on a
nonflat forecast is undefined and 1, respectively.

The existing ProQuest panel already uses normalized three-category Gini, and
this extension reproduces that measure exactly. Only eleven historical or
modern observed newspaper/topic/month cells with at least two articles are
entirely flat. The counterexample is therefore a construct-validity warning,
not evidence that this edge case dominates the data. All cells, support
counts and descriptive correlations are exported, with historical and modern
months sliced separately. These comparisons do not adjudicate speaker
identity, contradictory forecasts or predictive performance.

## Matching qualification that matters for the existing wording

The saved original-reference matches are not perfectly nested across stages:
271 reference forecasts have a certain match at both stages, 69 have a certain
raw match without a certain retained match, and two have a certain retained
match without a certain raw match. Thus 340 minus 273 equals a **net reduction
of 67 detections**, not necessarily 67 individually identified deleted
forecasts. Both retained-only matches have no listed ambiguous raw candidates.
The original export does not establish why this occurs; no source match was
reassigned or repaired. The case table retains both addresses and all
ambiguity lists. Differences describe saved stage outputs, not a causal
verification effect.

Before revising the paper's statement that the production filter "loses 67"
forecasts, use "retained-stage detections are 67 fewer than raw detections"
or reconcile these two source assertions in the licensed environment. The
aggregate recall percentages themselves reproduce exactly.

## Recommended manuscript use

Use a compact supplementary selection table, with a short addition to the
recall discussion. Suggested prose, subject to author review:

> An exploratory breakdown by original-reference direction gives similar
> retained detection for forecasts of improvement (123/230, 53.5%) and
> deterioration (133/252, 52.8%), but lower detection for no-change forecasts
> (14/42, 33.3%). The same ordering appears in the reference-exposed supported
> subset. This pattern suggests that recovery can change the mix of forecast
> categories, although differing targets, horizons and source interpretations
> prevent attributing the imbalance to filtering alone. Aggregate changes in
> the reference-aligned national business signal remain inconclusive.

Keep the state audit and disagreement diagnostics in the supplement. They
bound interpretation rather than establish a new predictive contribution.
Preserve the failed or inconclusive comparisons alongside the more suggestive
selection pattern; do not replace the main paper's human-rescore correction or
economic scoring results with these subgroup estimates.

## Files

- `report.html` and `report.md`: readable methods, support and results.
- `recall_groups.csv`, `recall_contrasts.csv`: original-reference and supported-subset estimates.
- `signal_composition.csv`, `signal_contrasts.csv`: reference-aligned signal changes and paired annotation checks.
- `state_groups.csv`, `state_contrasts.csv`: separate frames, human references and sampling weights.
- `disagreement_cells.csv.gz`, `disagreement_summary.csv`, `disagreement_correlations.csv`: complete measure audit.
- `recall_cases.csv`, `candidate_cases.csv`: source-free categorical cases and lineage.
- `specification.json`, `quality_checks.json`, `manifest.json`: analysis scope, identity checks and immutable-input provenance.

The manuscript and submission package are unchanged. This assessment is a
curated interpretation of the saved estimates, not additional human validation.
