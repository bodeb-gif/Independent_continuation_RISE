"""Compile two LOC claim reviews without adjudicating their disagreements.

Run from the repository root. JSONL is read by physical lines, retaining Unicode
line separators inside strings. The source workbooks and imported responses are
immutable inputs. Agreement describes the submitted reviewers, not correctness.
"""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data/scored/loc/review1000_20261113'
FIELDS = ['human_is_forecast', 'human_quote_support', 'human_topic',
          'human_direction', 'human_scope', 'human_horizon_text', 'human_speaker_name']
INTERPRETATION = FIELDS[2:]
TEXT_FIELDS = set(FIELDS[-2:])
ALLOWED = {
    'human_is_forecast': {'yes', 'no', 'uncertain'},
    'human_quote_support': {'verbatim', 'OCR_variation', 'partial', 'not_found', 'unable_to_check'},
    'human_topic': {'general_business', 'prices', 'employment', 'markets', 'other', 'unclear'},
    'human_direction': {'improve', 'worsen', 'no_change', 'unclear'},
    'human_scope': {'national', 'regional', 'local', 'international', 'unclear'},
    'human_source_checked': {'OCR', 'scan', 'both', 'unable_to_access'},
}


def read_jsonl(path):
    with Path(path).open(encoding='utf-8') as stream:
        for number, line in enumerate(stream, 1):
            if line.strip():
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f'{path}:{number}: {error}') from error


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unique_by_id(rows, name):
    result = {}
    for row in rows:
        key = row.get('claim_id')
        if not key or key in result:
            raise ValueError(f'{name}: missing or duplicated claim_id {key}')
        result[key] = row
    return result


def validate_responses(manifest, responses, reviewer):
    if set(manifest) != set(responses):
        raise ValueError(f'{reviewer}: missing {len(set(manifest)-set(responses))}, '
                         f'unexpected {len(set(responses)-set(manifest))} claim IDs')
    for key, row in responses.items():
        source = manifest[key]
        if row.get('reviewer') != reviewer or row.get('page_id') != source['page_id']:
            raise ValueError(f'{reviewer}: reviewer or source-page mismatch for {key}')
        if row.get('claim_source_line') != source['source_line']:
            raise ValueError(f'{reviewer}: source-line mismatch for {key}')
        for field, allowed in ALLOWED.items():
            value = row.get(field)
            required = field in FIELDS[:2] or field == 'human_source_checked' or row['human_is_forecast'] == 'yes'
            if value not in allowed and (required or value not in (None, '')):
                raise ValueError(f'{reviewer}: invalid/missing {field} for {key}')
        if row['human_is_forecast'] == 'yes':
            if any(not isinstance(row.get(f), str) or not row[f].strip() for f in INTERPRETATION):
                raise ValueError(f'{reviewer}: incomplete interpretation for {key}')
        elif any(row.get(f) not in (None, '') for f in INTERPRETATION):
            raise ValueError(f'{reviewer}: interpretation present for a non-yes decision {key}')


def statistics(counts, categorical=True):
    total = sum(counts.values())
    if not total:
        return {'n': 0, 'agreed': 0, 'agreement': None, 'kappa': None}
    agreed = sum(n for (a, b), n in counts.items() if a == b)
    left, right = Counter(), Counter()
    for (a, b), n in counts.items():
        left[a] += n
        right[b] += n
    chance = sum(left[k] * right[k] for k in left) / total**2
    kappa = (agreed / total - chance) / (1 - chance) if categorical and chance < 1 else None
    return {'n': total, 'agreed': agreed, 'agreement': agreed / total, 'kappa': kappa}


def percentile(values, p):
    values = sorted(values)
    if not values:
        return None
    position = (len(values) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(values) - 1)
    return values[lower] + (values[upper] - values[lower]) * (position - lower)


def cluster_intervals(page_counts, pages, repetitions, seed, categorical):
    """Resample whole source pages from the full paired sample, including pages
    with no applicable labels for a conditional field. No rowwise bootstrap.
    """
    draws = {'agreement': [], 'kappa': []}
    if len(pages) < 2 or repetitions < 1:
        return {key: {'low': None, 'high': None, 'valid_replicates': 0} for key in draws}
    rng = random.Random(seed)
    for _ in range(repetitions):
        weights = Counter(rng.choices(pages, k=len(pages)))
        counts = Counter()
        for page, weight in weights.items():
            for pair, n in page_counts.get(page, {}).items():
                counts[pair] += weight * n
        values = statistics(counts, categorical)
        for key in draws:
            if values[key] is not None:
                draws[key].append(values[key])
    return {key: {'low': percentile(v, .025), 'high': percentile(v, .975),
                  'valid_replicates': len(v)} for key, v in draws.items()}


def compare_field(paired, field, repetitions=2000, seed=20261124):
    conditional = field in INTERPRETATION
    eligible = [row for row in paired if not conditional or
                row['bode']['human_is_forecast'] == row['diego']['human_is_forecast'] == 'yes']
    eligible_ids = {row['claim_id'] for row in eligible}
    pages = sorted({row['page_id'] for row in paired})
    page_counts = defaultdict(Counter)
    for row in eligible:
        page_counts[row['page_id']][(row['bode'][field], row['diego'][field])] += 1
    counts = Counter()
    for page in page_counts.values():
        counts.update(page)
    result = statistics(counts, field not in TEXT_FIELDS)
    result.update({
        'field': field, 'eligibility': 'both reviewers say yes' if conditional else 'all matched claims',
        'excluded_not_both_yes': len(paired) - len(eligible),
        'excluded_claim_ids': [row['claim_id'] for row in paired if row['claim_id'] not in eligible_ids],
        'eligible_pages': len(page_counts), 'full_paired_pages': len(pages),
        'disagreed': result['n'] - result['agreed'],
        'kappa_note': 'nominal, unweighted' if field not in TEXT_FIELDS else 'not calculated for free text',
        'intervals': cluster_intervals(page_counts, pages, repetitions, seed, field not in TEXT_FIELDS),
        'confusion': [{'bode': a, 'diego': b, 'count': n} for (a, b), n in sorted(counts.items())],
    })
    if field in TEXT_FIELDS:
        normalize = lambda s: ' '.join(s.casefold().split())
        normalized_n = sum(normalize(row['bode'][field]) == normalize(row['diego'][field]) for row in eligible)
        result['case_whitespace_agreed'] = normalized_n
        result['case_whitespace_agreement'] = normalized_n / len(eligible) if eligible else None
        result['normalization_note'] = 'Diagnostic only: Unicode whitespace folding and casefold; no semantic matching or label replacement.'
    return result


def compile_pairs(manifest, bode, diego):
    """Keep every sampled record, including repeated quotes and source mentions."""
    validate_responses(manifest, bode, 'Bode')
    validate_responses(manifest, diego, 'Diego')
    result = []
    for source in sorted(manifest.values(), key=lambda r: r['source_line']):
        key = source['claim_id']
        a, b = bode[key], diego[key]
        applicable = FIELDS if a['human_is_forecast'] == b['human_is_forecast'] == 'yes' else FIELDS[:2]
        differences = [f for f in applicable if a[f] != b[f]]
        reasons = ['disagreement:' + field for field in differences]
        if 'uncertain' in (a['human_is_forecast'], b['human_is_forecast']):
            reasons.append('uncertain_forecast')
        if any(r['human_quote_support'] in ('partial', 'not_found', 'unable_to_check') for r in (a, b)):
            reasons.append('source_support_requires_review')
        if any(r['human_source_checked'] == 'unable_to_access' for r in (a, b)):
            reasons.append('source_unavailable')
        result.append({**source, 'bode': a, 'diego': b,
                       'effective_review_status': {'Bode': 'definitive', 'Diego': 'definitive_user_confirmed'},
                       'different_fields': differences, 'review_reasons': reasons,
                       'reference_status': 'requires_adjudication' if reasons else 'reviewers_agree_not_adjudicated',
                       'shared_labels': {f: a[f] if f in applicable and a[f] == b[f] else None for f in FIELDS}})
    return result


def adjudication_items(paired):
    result = []
    for row in paired:
        fields = list(row['different_fields'])
        both_yes = row['bode']['human_is_forecast'] == row['diego']['human_is_forecast'] == 'yes'
        forecast_review = 'human_is_forecast' in fields or 'uncertain_forecast' in row['review_reasons']
        if 'uncertain_forecast' in row['review_reasons'] and 'human_is_forecast' not in fields:
            fields.append('human_is_forecast')
        if forecast_review and not both_yes:
            fields.extend(INTERPRETATION)
        if any(reason in row['review_reasons'] for reason in ['source_support_requires_review','source_unavailable']):
            fields.append('source_support_review')
        for field in fields:
            input_field = 'human_quote_support' if field == 'source_support_review' else field
            result.append({'item_id':row['claim_id'] + ':' + field,
                           'claim_id':row['claim_id'], 'page_id':row['page_id'],
                           'quote':row['quote'], 'field':field,
                           'bode_label':row['bode'].get(input_field), 'diego_label':row['diego'].get(input_field),
                           'applies_when':'final forecast is yes' if field in INTERPRETATION else 'always',
                           'task_reason':'conditional interpretation after forecast adjudication' if field in INTERPRETATION and not both_yes else 'disagreement or source/uncertainty flag',
                           'bode_notes':row['bode'].get('human_notes'), 'diego_notes':row['diego'].get('human_notes'),
                           'review_reasons':'; '.join(row['review_reasons']),
                           'issue_url':row.get('issue_url'), 'ocr_url':row.get('ocr_url'),
                           'final_label':None, 'source_evidence':None, 'adjudicator':None,
                           'adjudication_note':None})
    return result


def write_jsonl(path, rows):
    with Path(path).open('w', encoding='utf-8') as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + '\n')


def write_csv(path, rows, fields):
    with Path(path).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', type=Path, default=BASE)
    parser.add_argument('--out', type=Path, default=ROOT / 'data/scored/loc/comparison_20261124')
    parser.add_argument('--bootstrap', type=int, default=2000)
    parser.add_argument('--seed', type=int, default=20261124)
    args = parser.parse_args()
    if args.bootstrap < 1:
        parser.error('--bootstrap must be positive')
    inputs = {
        'sample': args.base / 'sample_manifest.jsonl', 'sampling': args.base / 'sampling.json',
        'confirmation': args.base / 'review_status_confirmation_20261124.json',
        'bode': args.base / 'reviews/bode_20261117/responses.jsonl',
        'diego': args.base / 'reviews/diego_draft_20261124/responses.jsonl',
    }
    confirmation = json.loads(inputs['confirmation'].read_text())
    if confirmation.get('reviewer_status', {}).get('Diego') != 'definitive':
        raise ValueError('Definitive Diego review confirmation is required')
    sampling = json.loads(inputs['sampling'].read_text())
    inputs['monthly_claims'] = ROOT / sampling['claim_input']
    if sha256(inputs['monthly_claims']) != sampling['claim_input_sha256']:
        raise ValueError('Monthly source export hash changed')
    for name, folder in [('bode','bode_20261117'), ('diego','diego_draft_20261124')]:
        report_path = args.base / 'reviews' / folder / 'import_report.json'
        report = json.loads(report_path.read_text())
        inputs[name + '_report'] = report_path
        raw_path = ROOT / report['archived_path']
        inputs[name + '_workbook'] = raw_path
        if sha256(raw_path) != report['workbook_sha256'] or sha256(inputs[name]) != report['responses_sha256']:
            raise ValueError(f'{name}: imported review hash changed')
        if report['sample_manifest_sha256'] != sha256(inputs['sample']):
            raise ValueError(f'{name}: sample hash changed')
        if confirmation['workbook_sha256'][report['reviewer']] != report['workbook_sha256']:
            raise ValueError(f'{name}: confirmation does not identify this workbook')
    manifest = unique_by_id(read_jsonl(inputs['sample']), 'sample')
    bode = unique_by_id(read_jsonl(inputs['bode']), 'Bode')
    diego = unique_by_id(read_jsonl(inputs['diego']), 'Diego')
    paired = compile_pairs(manifest, bode, diego)
    metrics = [compare_field(paired, field, args.bootstrap, args.seed) for field in FIELDS]
    queue = adjudication_items(paired)

    # Explicitly audit the available shard instead of equating reviewer-reported
    # source access with reproducible local OCR availability.
    pages_path = ROOT / 'data/loc/partial/pages_monthly.shard1of153.jsonl'
    inputs['available_ocr_shard'] = pages_path
    pages = {}
    for page in read_jsonl(pages_path):
        if not isinstance(page.get('ocr_text'), str):
            raise ValueError('Missing source OCR text')
        if page['page_id'] in pages and pages[page['page_id']]['ocr_text'] != page['ocr_text']:
            raise ValueError('Conflicting source OCR')
        pages[page['page_id']] = page
    page_counts = Counter(row['page_id'] for row in paired)
    coverage = [{'page_id':page, 'sample_claims':n, 'local_ocr_available':page in pages,
                 'ocr_sha256':hashlib.sha256(pages[page]['ocr_text'].encode()).hexdigest() if page in pages else None}
                for page, n in sorted(page_counts.items())]
    args.out.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.out / 'compiled_reviews.jsonl', paired)
    write_jsonl(args.out / 'adjudication_queue.jsonl', queue)
    write_csv(args.out / 'adjudication_queue.csv', queue, list(queue[0]) if queue else
              ['item_id','claim_id','field','final_label','source_evidence','adjudicator','adjudication_note'])
    write_csv(args.out / 'source_coverage.csv', coverage, ['page_id','sample_claims','local_ocr_available','ocr_sha256'])
    flat = [{'claim_id':r['claim_id'], 'page_id':r['page_id'], 'source_line':r['source_line'],
             'quote':r['quote'], 'reference_status':r['reference_status'],
             'different_fields':'; '.join(r['different_fields']), 'review_reasons':'; '.join(r['review_reasons']),
             **{who + '_' + field:r[who].get(field) for who in ['bode','diego']
                for field in FIELDS + ['human_source_checked','human_notes']}} for r in paired]
    write_csv(args.out / 'compiled_reviews.csv', flat, list(flat[0]))
    write_jsonl(args.out / 'shared_labels_not_gold.jsonl', [
        {'claim_id':r['claim_id'],'page_id':r['page_id'],'reference_status':r['reference_status'],
         'provenance':'exact reviewer agreement only; not adjudicated',
         'labels':r['shared_labels'],'review_reasons':r['review_reasons']} for r in paired])
    # No reference labels, model interpretations, or reviewer notes enter inputs.
    model_inputs = [{'claim_id':r['claim_id'],'page_id':r['page_id'],'date':r.get('date'),
                     'publisher':r.get('publisher'),'candidate_quote':r['quote'],
                     'issue_url':r.get('issue_url'),'ocr_url':r.get('ocr_url'),
                     'ocr_text':pages.get(r['page_id'],{}).get('ocr_text'),
                     'source_ocr_available':r['page_id'] in pages,
                     'allowed_input_modes':['quote_only','full_page_ocr'] if r['page_id'] in pages else ['quote_only'],
                     'run_mode_must_be_declared':True}
                    for r in paired]
    write_jsonl(args.out / 'model_inputs.jsonl', model_inputs)
    ordered_pages = sorted(page_counts, key=lambda page:hashlib.sha256(f'{args.seed}\0{page}'.encode()).hexdigest())
    dev_pages = set(ordered_pages[:max(1, len(ordered_pages)//5)])
    split_rows = [{'page_id':page,'split':'development' if page in dev_pages else 'evaluation',
                   'sample_claims':page_counts[page]} for page in sorted(page_counts)]
    write_csv(args.out / 'split_manifest.csv',split_rows,['page_id','split','sample_claims'])
    for split in ['development','evaluation']:
        write_jsonl(args.out / f'model_inputs_{split}.jsonl',[
            row for row in model_inputs if (row['page_id'] in dev_pages) == (split=='development')])
    report = {
        'created_date':'2026-11-24','paired_claims':len(paired),'paired_source_pages':len(page_counts),
        'reviewer_status':confirmation['reviewer_status'],
        'both_yes':sum(r['bode']['human_is_forecast']==r['diego']['human_is_forecast']=='yes' for r in paired),
        'claims_with_label_disagreement':sum(bool(r['different_fields']) for r in paired),
        'claims_requiring_adjudication':sum(bool(r['review_reasons']) for r in paired),
        'claims_with_identical_labels_and_no_source_flags':sum(not r['review_reasons'] for r in paired),
        'adjudication_items':len(queue),
        'review_reason_counts':dict(Counter(reason for r in paired for reason in r['review_reasons'])),
        'forecast_pair_counts':metrics[0]['confusion'], 'metrics':metrics,
        'local_ocr_pages':sum(r['local_ocr_available'] for r in coverage),
        'local_ocr_claims':sum(r['sample_claims'] for r in coverage if r['local_ocr_available']),
        'missing_ocr_pages':sum(not r['local_ocr_available'] for r in coverage),
        'split':{'created_date':'2026-11-24','timing':'after human-label comparison, before model experiments',
                 'rule':'Sort source pages by SHA256(seed + NUL + page_id); first floor(20% of pages) development, remainder evaluation',
                 'seed':args.seed,'development_pages':len(dev_pages),'evaluation_pages':len(page_counts)-len(dev_pages),
                 'development_claims':sum(page_counts[p] for p in dev_pages),
                 'evaluation_claims':sum(n for p,n in page_counts.items() if p not in dev_pages)},
        'bootstrap':{'replicates':args.bootstrap,'seed':args.seed,'unit':'whole source page',
                     'interval':'95% percentile, linearly interpolated',
                     'frame':'all paired source pages; conditional field eligibility recomputed within each resample',
                     'scope':'approximate uncertainty for paired sampled candidates; no finite-population correction'},
        'input_hashes':{name:{'path':str(p),'sha256':sha256(p)} for name,p in inputs.items()},
        'code_sha256':sha256(__file__),
        'limitations':['Agreement is not adjudicated correctness; no automatic resolution or majority vote.',
                       'Original response review_stage values are historical; confirmation determines effective definitive status.',
                       'User identifies the two intended independent reviewers; workbooks and receipt alone do not audit blinding or source inspection.',
                       'Interpretation metrics condition on both reviewers saying yes; excluded cases are explicitly listed.',
                       'Free-text equality is strict; case/whitespace folding is diagnostic, not semantic agreement.',
                       'Recall/recovery cannot be estimated from extractor-selected candidate claims.',
                       'Missing local source OCR must be obtained before full-sample source-grounded model tests.',
                       'No model experiments or ProQuest analyses were run.'],
    }
    generated = ['compiled_reviews.jsonl','compiled_reviews.csv','adjudication_queue.jsonl',
                 'adjudication_queue.csv','source_coverage.csv','shared_labels_not_gold.jsonl',
                 'model_inputs.jsonl','model_inputs_development.jsonl','model_inputs_evaluation.jsonl',
                 'split_manifest.csv']
    report['output_hashes'] = {name:sha256(args.out / name) for name in generated}
    (args.out / 'comparison_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print(json.dumps({key:report[key] for key in ['paired_claims','paired_source_pages','both_yes',
        'claims_with_label_disagreement','claims_requiring_adjudication','claims_with_identical_labels_and_no_source_flags',
        'adjudication_items','local_ocr_pages','local_ocr_claims']},indent=2))
    for metric in metrics:
        print(metric['field'], metric['agreed'], '/', metric['n'], 'kappa=',metric['kappa'])


if __name__ == '__main__':
    main()
