"""Package existing categorical 215-article results inside ProQuest TDM."""
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

out = Path(__file__).resolve().parent
root = out.parent
study = root.parent
sha = lambda data: hashlib.sha256(data).hexdigest()
read = lambda path: json.loads(path.read_text())
dump = lambda obj: (json.dumps(obj, indent=2, allow_nan=False) + '\n').encode()
subprocess.run([sys.executable, str(root / 'audit.py')], check=True)
expected = read(root / 'final_output_hashes.json')
for name, digest in expected.items():
    assert sha((root / name).read_bytes()) == digest, name
sample = read(study / 'sample.json')
assert len(sample) == len({r['review_id'] for r in sample}) == 215
columns = ['review_id', 'page_id', 'claim_id', 'topic', 'change_type', 'direction',
           'literal_direction', 'scope', 'horizon_support', 'horizon_months',
           'source_start', 'source_end', 'source_anchor_mode', 'quote_sha256']
claims = list(csv.DictReader((root / 'categorical_claims.csv').open()))
articles = list(csv.DictReader((root / 'article_summary.csv').open()))
assert list(claims[0]) == columns
assert list(articles[0]) == ['review_id', 'page_id', 'date', 'forecasts', 'unclear']
assert len(claims) == 463 and len(articles) == 215
assert sum(int(a['forecasts']) for a in articles) == 463
assert sum(int(a['unclear']) for a in articles) == 135
assert {a['review_id'] for a in articles} == {r['review_id'] for r in sample}
uncertain, provenance, input_hashes = [], [], {}
for row in sample:
    path = root / 'articles' / (row['review_id'] + '.json')
    result = read(path)
    assert result['review_id'] == row['review_id']
    assert str(result['page_id']) == str(row['page_id'])
    assert result['text_sha256'] == row['text_sha256']
    input_hashes[str(path.relative_to(study))] = sha(path.read_bytes())
    p = result['provenance']
    assert p['method'] == 'model_extraction' and p['prior_labels_supplied'] is False
    provenance.append(dict(review_id=row['review_id'], page_id=row['page_id'],
        text_sha256=row['text_sha256'], article_complete=result['article_complete'],
        saved_utc=result['saved_utc'], method=p['method'],
        returned_model=p['returned_model'], prior_labels_supplied=False))
    for index, candidate in enumerate(result['unclear_candidates'], 1):
        span = candidate.get('source_span') or {}
        uncertain.append(dict(review_id=row['review_id'], page_id=row['page_id'],
            candidate_id=row['review_id'] + '-U' + str(index).zfill(3),
            quote_sha256=sha(candidate['quote'].encode()) if isinstance(candidate.get('quote'), str) else None,
            source_start=span.get('start'), source_end=span.get('end')))
assert len(uncertain) == 135
for row in claims:
    assert len(row['quote_sha256']) == 64
    assert row['topic'] in {'general_business', 'prices', 'employment', 'markets', 'other'}
    assert row['change_type'] in {'level', 'growth_rate', 'event_occurrence', 'other', 'unclear'}
    assert row['direction'] in {'improve', 'worsen', 'no_change', 'unclear'}
    assert row['literal_direction'] in {'rise', 'fall', 'flat', 'event', 'no_event', 'unclear'}
    assert row['scope'] in {'national', 'regional', 'foreign', 'industry', 'unclear'}
    assert row['horizon_support'] in {'explicit', 'inferable', 'absent', 'unclear'}
    assert row['source_anchor_mode'] in {'exact', 'whitespace'}
    assert row['horizon_months'] == '' or int(row['horizon_months']) > 0
previous = study / 'validation_export_20261027/proquest_recall215_both_validations_20261027.zip'
assert sha(previous.read_bytes()) == '4e9540215530c6bdb02e7b4b90ff0417874eea5038b7c83c6f29365a8a507a8f'
files = {name: (root / name).read_bytes() for name in
         ('categorical_claims.csv', 'article_summary.csv', 'summary.json', 'audit.json', 'final_output_hashes.json')}
files[previous.name] = previous.read_bytes()
files['uncertain_candidates.json'] = dump(uncertain)
files['article_provenance.json'] = dump(provenance)
files['input_hashes.json'] = dump(input_hashes)
files['README.txt'] = b'''ProQuest 215-article saved results export, November 1, 2026

The newest source-only model pass covers all 215 frozen annual 1900-2010 articles:
463 definite forecast annotations and 135 uncertain candidates. 107 articles
have zero definite forecasts. Categorical claim labels, source offsets and quote
hashes are in categorical_claims.csv; all articles are in article_summary.csv.
uncertain_candidates.json preserves all uncertain candidate IDs, quote hashes
and available source offsets, without exporting their reasons or source prose.
article_provenance.json preserves the model identity and source text hashes.
Six repeated source spans are retained. No labels were deduplicated.

This newest pass is model extraction (gpt-4o-2024-08-06), not a human review or an
independent gold standard. Its extractor received source text, print date and
publisher, without earlier reference labels or pipeline predictions. The
controller had seen earlier aggregate summaries. Eleven articles required
schema-error repair using only this pass's own replies. Correlated omissions
remain possible. No new matching or recall estimate was calculated.

The nested proquest_recall215_both_validations_20261027.zip is the byte-identical
previously prepared package of the original reference, second source review,
and 4o-mini recall comparison. It preserves their distinct provenance and
uncertainty. The second source review saw the reference and is not blinded.
Original validation is credited to Bode on his confirmation. The absence of a
separate manual file is an artifact-location limitation, not evidence about
whether a human performed a review. No new human review is asserted here.

Source articles, quotations, free-text targets, conditions, attribution and
annotation reasons remain inside TDM. Original inputs and older packages are
unchanged. This package exports only categorical research results, IDs, hashes,
offsets, aggregate methods and counts. No paid/model service calls were made.

bundle_manifest.json records hashes for every packaged member. The TDM export
receipt separately records upload and round-trip checksum verification;
submission does not itself establish email delivery.
'''
manifest = dict(schema='proquest-recall215-saved-results-v1',
    prepared_utc=datetime.now(timezone.utc).isoformat(), articles=215,
    definite_forecasts=463, uncertain_candidates=135, source_prose_included=False,
    newest_pass_method='model_extraction', original_inputs_unchanged=True,
    files={n: dict(bytes=len(b), sha256=sha(b)) for n, b in files.items()})
files['bundle_manifest.json'] = dump(manifest)
archive = out / 'proquest_recall215_saved_results_20261101.zip'
assert not archive.exists(), 'Refusing to overwrite an existing export'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        z.writestr(name, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == set(files)
    for name, data in files.items():
        assert z.read(name) == data
assert all(sha((root / n).read_bytes()) == h for n, h in expected.items())
assert all(sha((study / n).read_bytes()) == h for n, h in input_hashes.items())
receipt = dict(filename=archive.name, bytes=archive.stat().st_size,
    sha256=sha(archive.read_bytes()), files=len(files), articles=215,
    definite_forecasts=463, uncertain_candidates=135, source_prose_excluded=True,
    original_inputs_unchanged=True, submission_status='prepared')
(out / 'prepared_receipt.json').write_bytes(dump(receipt))
print(json.dumps(receipt, indent=2))
