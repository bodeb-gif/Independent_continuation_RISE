"""Reproduce the paper's full 150-candidate modern inclusion estimates.

Run from any directory with Python 3. No dependencies or network are required.
Only files beside this script are written; frozen inputs remain unchanged.
Response sets A/B are paired with reviewers 1/2 to match the author's supplied
87/90 accepted totals. This mapping does not rewrite the earlier provenance.
"""
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
BASE = ROOT / 'data/scored/proquest'
INPUTS = {
    'original': BASE / 'reverify300_20261022/paired_comparison.json',
    'original_design': BASE / 'source_review_additional150_v1/manifest.json',
    'additional_design': BASE / 'validation_followup_20261107/modern_additional100_sample.csv',
    'a': BASE / 'validation_resolution_20261107/demonstrations/sol61_a/categorical_transcription.json',
    'b': BASE / 'validation_resolution_20261107/demonstrations/sol61_b/categorical_transcription_corrected_candidate.json',
    'confirmation': BASE / 'validation_completion_20261107/fresh_human_response_confirmation.json',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(name):
    return json.loads(INPUTS[name].read_text())


def write_csv(name, rows):
    with (OUT / name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in INPUTS.values()}
    confirmation = read_json('confirmation')
    assert confirmation['fresh_human_form_responses_author_confirmed'] is True
    for name in ['a', 'b']:
        p = INPUTS[name]
        assert digest(p) == confirmation['input_sha256'][str(p.relative_to(ROOT))]

    original = [r for r in read_json('original')
                if r['sampling_frame'] == 'modern_2011_2026']
    assert len(original) == len({r['audit_id'] for r in original}) == 50
    responses = {}
    for name in ['a', 'b']:
        events = [e for e in read_json(name)['events'] if e['task'] == 'modern']
        responses[name] = {e['audit_id']: e['answers']['decision'] for e in events}
        assert len(events) == len(responses[name]) == 100
    assert responses['a'].keys() == responses['b'].keys()
    assert not {r['audit_id'] for r in original} & responses['a'].keys()

    with INPUTS['additional_design'].open(newline='') as stream:
        sample = list(csv.DictReader(stream))
    assert len(sample) == 100
    assert {r['audit_id'] for r in sample} == responses['a'].keys()
    strata = {}
    for r in sample:
        year = int(r['year'])
        design = tuple(int(r[k]) for k in ['frame_n', 'prior_review_n', 'additional_review_n'])
        if year in strata:
            assert strata[year] == design
        strata[year] = design
        N, n0, n1 = design
        assert abs(float(Fraction(n1, N - n0)) - float(r['conditional_new_inclusion_probability'])) < 1e-14
        assert abs(float(Fraction(n0 + n1, N)) - float(r['combined_inclusion_probability'])) < 1e-14
        # Either selected initially or selected from the remaining candidates.
        assert Fraction(n0, N) + (1 - Fraction(n0, N)) * Fraction(n1, N - n0) == Fraction(n0 + n1, N)
    assert set(strata) == set(range(2011, 2027))
    assert sum(N for N, _, _ in strata.values()) == 91118
    initial_design = read_json('original_design')['strata']
    for year, (N, n0, n1) in strata.items():
        assert initial_design[str(year)] == {'frame_n': N, 'sample_n': n0}
        assert sum(int(r['audit_id'].split(':')[1]) == year for r in original) == n0
        assert sum(int(r['year']) == year for r in sample) == n1

    rows = [dict(audit_id=r['audit_id'], batch='original_50',
                 reviewer1=r['reviewer1_decision'], reviewer2=r['reviewer2_decision']) for r in original]
    rows += [dict(audit_id=aid, batch='additional_100', reviewer1=responses['a'][aid],
                  reviewer2=responses['b'][aid]) for aid in sorted(responses['a'])]
    categories = ['include', 'exclude', 'unclear']
    weighted = [Fraction(0), Fraction(0)]
    weight_sum = Fraction(0)
    for r in rows:
        year = int(r['audit_id'].split(':')[1])
        N, n0, n1 = strata[year]
        w = Fraction(N, n0 + n1)
        r.update(year=year, frame_n=N, original_n=n0, additional_n=n1,
                 combined_inclusion_probability=float(1 / w), weight=float(w))
        weight_sum += w
        for i in range(2):
            label = r[f'reviewer{i+1}']
            assert label in categories
            weighted[i] += w * (label == 'include')
    assert weight_sum == 91118
    marginals = [Counter(r[f'reviewer{i+1}'] for r in rows) for i in range(2)]
    assert [m['include'] for m in marginals] == [87, 90]
    n = len(rows)
    agreement = sum(r['reviewer1'] == r['reviewer2'] for r in rows)
    assert n == 150 and agreement == 134
    observed = Fraction(agreement, n)
    expected = sum(Fraction(marginals[0][c] * marginals[1][c], n*n) for c in categories)
    kappa = (observed - expected) / (1 - expected)
    estimates = [dict(reviewer=i+1, accepted=marginals[i]['include'], n_reviewed=n,
                      unweighted_precision=marginals[i]['include']/n,
                      weighted_accepted_total=float(weighted[i]), frame_n=int(weight_sum),
                      weighted_precision=float(weighted[i]/weight_sum),
                      weighted_precision_exact=str(weighted[i]/weight_sum)) for i in range(2)]
    contingency = [dict(reviewer1=a, **{b: sum(r['reviewer1'] == a and r['reviewer2'] == b for r in rows)
                                     for b in categories}) for a in categories]
    year_rows = [dict(year=y, frame_n=N, original_n=n0, additional_n=n1, combined_n=n0+n1,
                      weight=float(Fraction(N, n0+n1)),
                      reviewer1_accepted=sum(r['year'] == y and r['reviewer1'] == 'include' for r in rows),
                      reviewer2_accepted=sum(r['year'] == y and r['reviewer2'] == 'include' for r in rows))
                 for y, (N, n0, n1) in sorted(strata.items())]
    write_csv('paired_labels_with_weights.csv', rows)
    write_csv('year_strata.csv', year_rows)
    write_csv('weighted_precision.csv', estimates)
    write_csv('kappa_contingency.csv', contingency)
    result = dict(n_reviewed=n, frame_n=int(weight_sum), precision=estimates,
                  agreement_count=agreement, observed_agreement=float(observed),
                  chance_agreement=float(expected), kappa=float(kappa), kappa_exact=str(kappa),
                  decision_marginals=[dict(m) for m in marginals],
                  precision_method='Sum over years of N_y times accepted_y/(n0_y+n1_y), divided by 91,118.',
                  combined_probability='n0_y/N_y + (1-n0_y/N_y)*n1_y/(N_y-n0_y) = (n0_y+n1_y)/N_y',
                  kappa_method='Unweighted categorical Cohen kappa; include/exclude/unclear remain separate.',
                  unclear_precision_rule='Unclear counts as not accepted; all 150 remain in the denominator.',
                  response_mapping='A paired with original reviewer 1; B with original reviewer 2, matching author-supplied 87/90 totals. Earlier confirmation leaves individual mapping unspecified.',
                  historical_modern_pooled=False, source_exports_modified=False,
                  input_sha256=hashes, reproduction_script_sha256=digest(Path(__file__)))
    for path, sha in hashes.items():
        assert digest(ROOT / path) == sha
    (OUT / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    replacement = (
        r'On the 150 modern candidates, they agree on 134 decisions (89.3\%; '
        + rf'$\kappa={float(kappa):.4f}$, with unclear treated as its own category).' + '\n\n'
        + r'Weighting each candidate by the inverse of its combined inclusion probability '
        + r'across the two sampling rounds gives estimated inclusion precision for the full '
        + rf'modern frame of {100*estimates[0]["weighted_precision"]:.1f}\% for reviewer 1 '
        + rf'and {100*estimates[1]["weighted_precision"]:.1f}\% for reviewer 2.' + '\n')
    (OUT / 'replacement.tex').write_text(replacement)
    print(replacement)
    print('Exact kappa:', kappa)
    print('Weighted precision:', [e['weighted_precision'] for e in estimates])


if __name__ == '__main__':
    main()
