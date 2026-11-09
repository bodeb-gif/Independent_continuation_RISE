"""Recompute the primary human-only and full DSL results for all 150 modern cases.

Run from any directory using a working ProQuest Python environment. Outputs are
written beside this script; source exports and prior results remain unchanged.
"""
from collections import Counter
import json
import os
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'src'))

import numpy as np
import pandas as pd
import proquest_fresh_human_responses as fresh
import proquest_human_rescore as hr
import proquest_review_revision as revision
import proquest_validation_followup as followup

BASE = ROOT / 'data/scored/proquest'


def main():
    paths = [
        hr.REVIEW1 / 'human_comparison_reconciled.json',
        hr.REVIEW2 / 'pack.json', hr.REVIEW2 / 'comparison.json',
        hr.REVIEW2 / 'manifest.json',
        BASE / 'reverify300_20261022/paired_comparison.json',
        BASE / 'reviewer2_300_v1/reviewer2_labels_frozen.json',
        BASE / 'validation_followup_20261107/tdm_workpack/workpack.json',
        BASE / 'validation_followup_20261107/rescore_both_reviewers_claims.csv',
        BASE / 'validation_completion_20261107/fresh_human_analysis/reviewed_rescored.csv',
        BASE / 'validation_completion_20261107/fresh_human_response_confirmation.json',
        hr.MODERN / 'claim_outcomes.csv.gz', hr.MODERN_PACKAGE / 'manifest.json',
        OUT / 'paired_labels_with_weights.csv',
    ]
    exports = BASE / 'validation_resolution_20261107/demonstrations'
    responses = {
        'a': exports / 'sol61_a/categorical_transcription.json',
        'b': exports / 'sol61_b/categorical_transcription_corrected_candidate.json',
    }
    paths.extend(responses.values())
    hashes = {str(p): hr.digest(p) for p in paths}
    confirmation = json.loads(paths[9].read_text())
    assert confirmation['fresh_human_form_responses_author_confirmed'] is True
    for p in responses.values():
        assert hr.digest(p) == confirmation['input_sha256'][str(p.relative_to(ROOT))]

    original1, original2, _, _ = followup.review_rows()
    tasks = json.loads(paths[6].read_text())['tasks']['modern']
    tasks = {t['audit_id']: t for t in tasks}
    scorer = hr.Scorer(hr.MODERN / 'reference', hr.AS_OF)
    frame, checks = hr.modern_frame(scorer)
    for r in scorer.references.values():
        hashes[r['file']] = r['sha256']
    prior_scores = pd.read_csv(paths[7], dtype={'stratum': str, 'page_id': str})
    new_scores = pd.read_csv(paths[8], dtype={'stratum': str, 'page_id': str})
    paired_labels = pd.read_csv(paths[12]).set_index('audit_id')
    variant = next(v for v in hr.VARIANTS if v['name'] == 'primary')
    all_estimates, all_claims, diagnostics, summaries, year_totals = [], [], [], {}, []

    for reviewer, name, original in [('reviewer1', 'a', original1), ('reviewer2', 'b', original2)]:
        original = [r for r in original if r['frame'] == 'modern']
        assert len(original) == 50
        events = json.loads(responses[name].read_text())['events']
        additional = fresh.response_rows(events, tasks)
        reviews = original + additional
        assert len(reviews) == len({r['audit_id'] for r in reviews}) == 150
        for r in reviews:
            assert r['decision'] == paired_labels.loc[r['audit_id'], reviewer]
        hashes.update(hr.attach_exports(reviews))
        estimates, claims = hr.run_variant(variant, frame, reviews, {'modern': scorer}, 'modern')
        claims = claims.reset_index(drop=True)
        # Recompute from frozen human labels, then verify both saved scoring sets.
        saved = pd.concat([
            prior_scores[prior_scores.reviewer.eq(reviewer) & prior_scores.frame.eq('modern')],
            new_scores[new_scores.response_set.eq(name)],
        ]).set_index('audit_id')
        assert len(saved) == len(claims) == 150
        for col in ['G', 'Y', 'B', 'mG', 'mY', 'mB']:
            np.testing.assert_array_equal(claims[col], saved.loc[claims.audit_id, col])
        assert claims.loc[claims.G.eq(0), ['Y', 'B']].eq(0).all().all()
        n = Counter(claims.stratum)
        N = frame.stratum.value_counts().to_dict()
        sizes = {s: (N[s], n[s]) for s in sorted(n)}
        for s, (Nh, nh) in sizes.items():
            assert nh == paired_labels.year.eq(int(s)).sum()
        claims['review_weight'] = claims.stratum.map(lambda s: sizes[s][0] / sizes[s][1])
        np.testing.assert_allclose(claims.review_weight.sum(), 91118, rtol=0, atol=1e-8)
        estimates.insert(0, 'reviewer', reviewer)
        all_estimates.append(estimates)
        for estimator, coefficient in [('human_sample_only', 0.), ('dsl', 1.)]:
            direct = revision.tuned_ratio(frame.assign(a=1.), claims, sizes, coefficient=coefficient)
            row = estimates[estimates.estimator.eq(estimator) & estimates.estimand.eq('gap_vs_fixed_baseline')].iloc[0]
            for key in ['estimate', 'se', 'low', 'high']:
                np.testing.assert_allclose(direct[key], row[key], rtol=0, atol=1e-12)
        gap = claims.Y - claims.B
        discordant = claims.G.eq(1) & gap.ne(0)
        eligibility = estimates[estimates.estimator.eq('human_sample_only') & estimates.estimand.eq('share_scorable')].iloc[0]
        assert int(claims.G.sum()) == (41 if reviewer == 'reviewer1' else 43)
        summaries[reviewer] = dict(
            n_reviewed=150, n_eligible=int(claims.G.sum()),
            weighted_eligibility=float(eligibility.estimate),
            discordant_cases=int(discordant.sum()), forecast_only_correct=int(gap.gt(0).sum()),
            comparator_only_correct=int(gap.lt(0).sum()),
            gap_estimates=estimates[estimates.estimand.eq('gap_vs_fixed_baseline') & estimates.estimator.isin(['human_sample_only', 'dsl'])]
                [['estimator', 'estimate', 'se', 'low', 'high']].to_dict('records'))
        diagnostics.append(dict(reviewer=reviewer, sample='pooled150', **revision.paired_bootstrap(claims, sizes)))
        for s, group in claims.groupby('stratum'):
            year_totals.append(dict(reviewer=reviewer, year=s, frame_n=N[s], sample_n=n[s],
                                    eligible=int(group.G.sum()), forecast_correct=int(group.Y.sum()),
                                    comparator_correct=int(group.B.sum()),
                                    discordant=int(group.Y.ne(group.B).sum())))
        claims.insert(0, 'reviewer', reviewer)
        all_claims.append(claims)

    pd.concat(all_estimates, ignore_index=True).to_csv(OUT / 'human_scoring150_estimates.csv', index=False)
    pd.concat(all_claims, ignore_index=True).to_csv(OUT / 'human_scoring150_claims.csv', index=False)
    pd.DataFrame(year_totals).to_csv(OUT / 'human_scoring150_year_totals.csv', index=False)
    frame.groupby('stratum')[['G', 'Y', 'B']].sum().to_csv(OUT / 'human_scoring150_machine_totals.csv')
    (OUT / 'human_scoring150_bootstrap.json').write_text(json.dumps(diagnostics, indent=2) + '\n')
    assert all(hr.digest(p) == sha for p, sha in hashes.items())
    result = dict(
        reviewers=summaries, frame_checks=checks, as_of=hr.AS_OF,
        weighting='Each reviewed case has inverse combined inclusion weight N_y/n_y; n_y is original plus additional sample size.',
        precision_method='Human-only and full DSL ratios, primary claim weighting; unchanged deterministic eligibility/outcomes.',
        interval_method='Stratified ratio linearization; finite-population correction; estimate +/- 1.96 standard errors.',
        full_dsl='Machine full-frame total plus weighted human-minus-machine residual total, then divide corrected difference by corrected eligibility.',
        bootstrap_method='50,000 whole-row paired resamples within publication year; human-only percentile intervals; no finite-population correction.',
        source_exports_unchanged=True, frozen_scores_reproduced=True, historical_modern_pooled=False,
        response_mapping='A paired with original reviewer 1 and B with original reviewer 2, matching supplied 87/90 inclusion and 41/43 eligible totals.',
        input_sha256=hashes, code_sha256=hr.digest(Path(__file__)),
        method_code_sha256={str(Path(m.__file__).relative_to(ROOT)): hr.digest(m.__file__)
                            for m in [hr, fresh, revision, followup]},
        limits='Intervals condition on this fixed frame and treat human labels as truth. They omit reviewer error; sparse discordances and unavailable bootstrap patterns limit inference.')
    (OUT / 'human_scoring150_results.json').write_text(json.dumps(result, indent=2) + '\n')
    s1, s2 = summaries['reviewer1'], summaries['reviewer2']
    h1, d1 = s1['gap_estimates']
    h2, d2 = s2['gap_estimates']

    def pp(x):
        return f'{100*x:+.1f}'

    paragraph = (
        'Human scoring of the modern review rests on even fewer cases. Of the 150 modern candidates, '
        '41 are eligible for scoring under reviewer 1 and 43 under reviewer 2, or '
        + f"{100*s1['weighted_eligibility']:.1f}\\% and {100*s2['weighted_eligibility']:.1f}\\% "
        + 'of the modern frame after weighting. Forecast and comparator correctness differ in only '
        + f"{s1['discordant_cases']} cases for reviewer 1 and {s2['discordant_cases']} for reviewer 2; "
        + 'only those cases contribute to the human-only gap numerator. '
        + f"Human-only estimates put the gap at ${pp(h1['estimate'])}$ points $[{pp(h1['low'])},\\,{pp(h1['high'])}]$ "
        + f"for reviewer 1 and ${pp(h2['estimate'])}$ points $[{pp(h2['low'])},\\,{pp(h2['high'])}]$ for reviewer 2. "
        + f"Full DSL gives ${pp(d1['estimate'])}$ and ${pp(d2['estimate'])}$ points, with intervals of "
        + f"$[{pp(d1['low'])},\\,{pp(d1['high'])}]$ and $[{pp(d2['low'])},\\,{pp(d2['high'])}]$, respectively.\n")
    (OUT / 'human_scoring150_replacement.tex').write_text(paragraph)
    print(paragraph)
    print(json.dumps(diagnostics, indent=2))


if __name__ == '__main__':
    main()
