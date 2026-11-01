"""Reproduce exported recall metrics without source text, credentials, or service calls."""
import hashlib, json, random, sys
from pathlib import Path
from collections import Counter
FIELDS = ('target', 'direction', 'scope', 'horizon', 'condition')
STAGES = ('raw', 'verified')

def maximum_matches(edges):
    """Cardinality only; never use an arbitrary maximizing assignment as a label."""
    assigned = {}
    def visit(ref, seen):
        for candidate in sorted(set(edges.get(ref, []))):
            if candidate in seen:
                continue
            seen.add(candidate)
            if candidate not in assigned or visit(assigned[candidate], seen):
                assigned[candidate] = ref
                return True
        return False
    return sum(visit(ref, set()) for ref in sorted(edges))

def interpretation(row, unconditional=False):
    return row.get('candidate_id') is not None and all(
        row['field_validity'].get(k) == 'correct' for k in FIELDS if k != 'condition') and (
            unconditional or row['field_validity'].get('condition') == 'correct')

def metric(rows, stage, selection):
    available = [r for r in rows if r[stage + '_present']]
    chosen = [(r, c) for r in available for c in r['claims'] if selection(c)]
    denominator = len(chosen)
    matched = sum(c[stage]['candidate_id'] is not None for r, c in chosen)
    supported = sum(interpretation(c[stage], c['unconditional']) for r, c in chosen)
    upper = 0
    for article in available:
        edges = {}
        for claim in article['claims']:
            if selection(claim):
                entry = claim[stage]
                edges[claim['reference_id']] = entry['uncertain_candidate_ids'] + (
                    [entry['candidate_id']] if entry['candidate_id'] is not None else [])
        upper += maximum_matches(edges)
    unknown = sum(selection(c) for r in rows if not r[stage + '_present'] for c in r['claims'])
    total = denominator + unknown
    return {'articles_with_stage_records': len(available), 'reference_forecasts': denominator,
            'detected': matched, 'supported_interpretations': supported,
            'detection_recall': matched / denominator if denominator else None,
            'interpretation_recall': supported / denominator if denominator else None,
            'possible_detection_including_ambiguous': upper,
            'possible_detection_recall_upper': upper / denominator if denominator else None,
            'missing_stage_articles': len(rows) - len(available),
            'reference_forecasts_in_missing_articles': unknown,
            'processing_identification_bounds': [matched / total, (matched + unknown) / total] if total else [None, None]}

def bootstrap(rows, selection, seed=20261027, reps=2000):
    """Joint article resampling for raw/retained and their paired differences."""
    cells = {stage: [] for stage in STAGES}
    for article in rows:
        claims = [c for c in article['claims'] if selection(c)]
        for stage in STAGES:
            assert article[stage + '_present'], 'Bootstrap requires common record coverage'
            cells[stage].append((len(claims), sum(c[stage]['candidate_id'] is not None for c in claims),
                sum(interpretation(c[stage], c['unconditional']) for c in claims)))
    samples = {stage: {'detection': [], 'interpretation': []} for stage in STAGES}
    differences = {'detection': [], 'interpretation': []}
    rng = random.Random(seed)
    n = len(rows)
    for _ in range(reps):
        indices = [rng.randrange(n) for __ in range(n)]
        values = {}
        for stage in STAGES:
            den, det, inter = [sum(cells[stage][i][j] for i in indices) for j in range(3)]
            if not den:
                break
            values[stage] = {'detection': det / den, 'interpretation': inter / den}
        if len(values) == 2:
            for key in differences:
                differences[key].append(values['verified'][key] - values['raw'][key])
                for stage in STAGES:
                    samples[stage][key].append(values[stage][key])
    def interval(values):
        values = sorted(values)
        return [values[int((len(values)-1)*q)] for q in (.025, .975)] if values else [None, None]
    return {'unit': 'article', 'replicates': reps, 'seed': seed,
            'stage_intervals': {s: {k: interval(v) for k, v in d.items()} for s, d in samples.items()},
            'verified_minus_raw_intervals': {k: interval(v) for k, v in differences.items()},
            'scope': 'Article sampling only; annotation, matching, and reference-selection uncertainty are not included.'}

def validate_export(value):
    forbidden = {'quote', 'evidence_quote', 'ocr_text', 'article_text', 'claim_text', 'reason', 'review_issue',
                 'horizon_wording', 'conditional_on', 'attribution', 'corrected_claim', 'annotation'}
    def walk(obj):
        if isinstance(obj, dict):
            assert not forbidden.intersection(obj), 'Source prose or annotation notes in export'
            for item in obj.values():
                walk(item)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)
    walk(value)
    assert len(value['articles']) == 215 and len({r['review_id'] for r in value['articles']}) == 215
    assert len(value['candidate_checks']) == 640 and len(value['additional_candidates']) == 120
    assert len(value['additional_unclear_candidates']) == 38
    assert value['source_article_text_exported'] is False and value['quotation_text_exported'] is False
    assert value['annotation_reason_prose_exported'] is False

EXPORT_NAME = 'proquest_recall215_comparison_20261027.json'

root = Path(__file__).resolve().parent
path = Path(sys.argv[1]) if len(sys.argv) > 1 else root / EXPORT_NAME
raw = path.read_bytes()
expected = json.loads((root / 'export_manifest.json').read_text())
assert hashlib.sha256(raw).hexdigest() == expected['sha256'], 'Export checksum mismatch'
value = json.loads(raw)
validate_export(value)
for name, expected_profile in value['profiles'].items():
    rows = value['expanded_reference_articles'] if name == 'expanded_supported_reference_exploratory' else value['articles']
    select = (lambda c: True) if name == 'original_reference' else (lambda c: c['review_decision'] == 'supported')
    paired = [r for r in rows if r['raw_present'] and r['verified_present']]
    assert len(paired) == expected_profile['paired_articles']
    for stage in STAGES:
        assert metric(paired, stage, select) == expected_profile['paired'][stage], (name, stage, 'paired metrics')
        assert metric(rows, stage, select) == expected_profile['all_available'][stage], (name, stage, 'available metrics')
    boot = expected_profile['bootstrap']
    assert bootstrap(paired, select, seed=boot['seed'], reps=boot['replicates']) == boot, (name, 'intervals')
assert dict(Counter(c['decision'] for c in value['candidate_checks'])) == value['review_counts']
added = Counter()
stages = {s: Counter() for s in STAGES}
by_article = {r['review_id']:r for r in value['articles']}
for addition in value['additional_candidates']:
    c = addition['comparison']
    if c is None:
        added['not_assessed'] += 1
        continue
    added[c['forecast_validity'] + '_' + c['reference_relation']] += 1
    if c['forecast_validity'] == 'include' and c['reference_relation'] == 'new':
        for stage in STAGES:
            stages[stage]['new_included_candidates'] += 1
            if by_article[addition['review_id']][stage + '_present']:
                stages[stage]['assessable_candidates'] += 1
                stages[stage]['detected'] += c[stage]['candidate_id'] is not None
                stages[stage]['ambiguous_candidate_assignments'] += bool(c[stage]['uncertain_candidate_ids'])
            else:
                stages[stage]['missing_stage_records'] += 1
assert dict(added) == value['additional_candidate_reconciliation']
assert {s:dict(v) for s,v in stages.items()} == value['additional_candidate_detection']
paired = [r for r in value['articles'] if r['raw_present'] and r['verified_present']]
for stage in STAGES:
    accepted = [c for r in paired for c in r['claims'] if c['review_decision'] == 'supported']
    uncertain = [c for r in paired for c in r['claims'] if c['review_decision'] == 'unclear']
    a, m = len(accepted), sum(c[stage]['candidate_id'] is not None for c in accepted)
    um = sum(c[stage]['candidate_id'] is not None for c in uncertain)
    un = len(uncertain) - um
    calculated = {'accepted_reference':a, 'uncertain_reference':len(uncertain), 'accepted_detected':m,
        'uncertain_detected_under_saved_certain_matches':um,
        'membership_bounds_holding_saved_certain_matches_fixed':[m/(a+un) if a+un else None,
            (m+um)/(a+um) if a+um else None]}
    assert calculated == value['reference_membership_sensitivity'][stage]
print(json.dumps({'passed': True, 'articles': len(value['articles']),
    'candidate_checks': len(value['candidate_checks']), 'additional_candidates': len(value['additional_candidates']),
    'profiles_reproduced': list(value['profiles']), 'all_point_metrics_and_intervals_identical': True,
    'service_calls': 0, 'source_text_required': False}, indent=2))
