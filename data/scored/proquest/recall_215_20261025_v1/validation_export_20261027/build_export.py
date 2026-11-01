"""Run inside TDM to export the two saved review sets without source prose."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import io
import json
import re
import zipfile

study = Path('data/scored/proquest/recall_215_20261025_v1')
out = study / 'validation_export_20261027'
out.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dump = lambda obj: (json.dumps(obj, indent=2, ensure_ascii=True, allow_nan=False) + '\n').encode()
original, second, inputs, omitted = [], [], {}, Counter()
categorical = ('topic', 'change_type', 'direction', 'literal_direction', 'price_direction',
               'unemployment_direction', 'scope', 'horizon_support', 'confidence', 'voice')


def labels(c):
    result = {}
    if not isinstance(c, dict):
        return dict(annotation_format='prose_only_not_exported')
    for key in categorical:
        if key not in c:
            continue
        value = c[key]
        if value is None or (isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,40}', value)):
            result[key] = value
        else:
            omitted[key] += 1
    for key in ('horizon_months', 'start', 'end', 'is_quoted_forecaster'):
        if key in c and (c[key] is None or isinstance(c[key], (int, float, bool))):
            result[key] = c[key]
    if isinstance(c.get('quote'), str):
        result['quote_sha256'] = hashlib.sha256(c['quote'].encode()).hexdigest()
    return result


def span(c):
    if not isinstance(c, dict):
        return None
    value = c.get('source_span')
    if not isinstance(value, dict):
        return None
    return {k: value[k] for k in ('start', 'end') if isinstance(value.get(k), int)}


for sample in read(study / 'sample.json'):
    rid = sample['review_id']
    a = study / 'reference' / (rid + '.json')
    b = study / 'second_review_20261026/articles' / (rid + '.json')
    ref, review = read(a), read(b)
    assert ref['review_id'] == review['review_id'] == rid
    assert str(ref['page_id']) == str(review['page_id'])
    for p in (a, b):
        inputs[str(p.relative_to(study))] = sha(p)
    candidates = []
    for group in ('claims', 'unclear_candidates', 'unresolved_candidates'):
        for index, c in enumerate(ref.get(group, []), 1):
            candidates.append(dict(candidate_id=f'{group}:{index}', reference_group=group, **labels(c)))
    original.append(dict(review_id=rid, page_id=ref['page_id'], text_sha256=ref['text_sha256'],
                         complete=ref.get('complete'), reference_model=ref.get('reference_model'), candidates=candidates))
    checks = []
    for c in review['checks']:
        assert c['decision'] in {'supported', 'revise', 'exclude', 'unclear'}
        assert set(c['fields'].values()) <= {'supported', 'revise', 'unclear', 'not_applicable'}
        checks.append(dict(candidate_id=c['candidate_id'], decision=c['decision'], fields=c['fields'],
                           source_span=span(c), corrected_labels=labels(c.get('corrected_claim') or {})))
    assert {c['candidate_id'] for c in candidates} == {c['candidate_id'] for c in checks}
    second.append(dict(review_id=rid, page_id=review['page_id'], text_sha256=review['text_sha256'],
        article_complete=review['article_complete'], checks=checks,
        additional_candidates=[dict(additional_id=f'additional:{i}', **labels(c), source_span=span(c))
            for i, c in enumerate(review['missed_forecasts'], 1)],
        unclear_additional=[dict(unclear_id=f'unclear:{i}', **labels(c), source_span=span(c))
            for i, c in enumerate(review['unclear_candidates'], 1)]))

assert len(original) == len(second) == 215
counts = Counter(c['reference_group'] for a in original for c in a['candidates'])
decisions = Counter(c['decision'] for a in second for c in a['checks'])
assert counts == {'claims': 543, 'unclear_candidates': 50, 'unresolved_candidates': 47}
assert decisions == {'supported': 323, 'exclude': 45, 'unclear': 272}
assert sum(len(a['additional_candidates']) for a in second) == 120
assert sum(len(a['unclear_additional']) for a in second) == 38
assert all(sha(study / p) == value for p, value in inputs.items())
human_files = [p for p in (study / 'human_passes').rglob('*') if p.is_file()]
assert not human_files, 'A manual pass now exists: inspect and include it before exporting.'
meta = dict(original_validation_credit='Bode', author_confirmed_personal_completion=True,
    separate_manual_decision_file_located=False, source_text_included=False, quotations_included=False,
    annotation_reason_prose_included=False, sample_size=215)
files = {
    'original_validation.json': dump(dict(schema='proquest-original-reference-categorical-v1', **meta,
        candidate_counts=counts, articles=original)),
    'second_validation.json': dump(dict(schema='proquest-second-source-review-categorical-v1', **meta,
        blinded_inventory=False, decision_counts=decisions, articles=second)),
}
for name, rows in [('original_validation.csv', [dict(review_id=a['review_id'], page_id=a['page_id'], **c)
                  for a in original for c in a['candidates']]),
                 ('second_validation.csv', [dict(review_id=a['review_id'], page_id=a['page_id'],
                   candidate_id=c['candidate_id'], decision=c['decision'],
                   **{f'field_{k}':v for k,v in c['fields'].items()}) for a in second for c in a['checks']])]:
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=sorted({k for r in rows for k in r}))
    writer.writeheader()
    writer.writerows(rows)
    files[name] = stream.getvalue().encode()
comparison = study / 'compare_4omini_20261027/proquest_recall215_comparison_20261027.zip'
assert sha(comparison) == '96d8c1b86b26f749febb4955e26c449f2a91f13896bfbc4187ba0a2d28b937df'
files[comparison.name] = comparison.read_bytes()
files['input_hashes.json'] = dump(inputs)
files['README.txt'] = b'''Two saved ProQuest 215-article validation sets

Original validation credited to Bode, on his confirmation of personal completion.
The original saved reference contains 543 definite forecasts, 50 unclear candidates,
and 47 candidates with unresolved source support. Original categorical annotations
are in original_validation.json and original_validation.csv.

The second source review covers all 215 articles and checks the same 640 candidates:
323 supported, 45 excluded, and 272 unresolved. It also proposes 120 additional
forecasts and 38 unclear additional candidates. This pass saw the original reference;
it is not a blinded inventory or a completed adjudicated gold standard.
Its decisions, field judgments, source offsets and additional candidates are in
second_validation.json; second_validation.csv is the flat candidate-check table.

A distinct saved manual decision file has not been located. human_passes was empty
at export. The user's confirmation is preserved without treating that empty folder
as evidence that the user did not perform the review. Original service model metadata
is retained where available. No original file or historical record was modified.

The included comparison ZIP contains the exact previously exported 4o-mini recall
comparison, additional-candidate reconciliation, uncertainty bounds, and offline
reproduction script. Missing retained-stage records remain unknown for 12 articles.
The expanded reference is exploratory; 272 original checks remain unresolved.

Source articles, quotations, free-text targets, geographic names, conditions,
attributions and annotation reasons remain inside the licensed TDM workspace.
This export preserves controlled labels, IDs, hashes, counts and source offsets.
Missing categorical keys are not inferred. Any noncontrolled labels omitted from
this export are counted in bundle_manifest.json. Input hashes permit reconciliation
with the untouched full annotations inside TDM.
'''
manifest = dict(schema='proquest-two-validations-export-v1', **meta, original_counts=counts,
    second_decision_counts=decisions, additional_candidates=120, unclear_additional=38,
    noncontrolled_labels_omitted=dict(omitted), original_inputs_unchanged=True,
    files={name: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest()) for name,data in files.items()})
files['bundle_manifest.json'] = dump(manifest)
archive = out / 'proquest_recall215_both_validations_20261027.zip'
assert not archive.exists(), 'Refusing to overwrite an existing export.'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name, data in files.items():
        assert z.read(name) == data
receipt = dict(filename=archive.name, bytes=archive.stat().st_size, sha256=sha(archive),
               files=len(files), articles_per_validation=215, candidate_rows_per_validation=640,
               source_prose_excluded=True, original_inputs_unchanged=True,
               separate_manual_decision_file_located=False, submission_status='prepared')
(out / 'prepared_receipt.json').write_bytes(dump(receipt))
print(json.dumps(receipt, indent=2))
