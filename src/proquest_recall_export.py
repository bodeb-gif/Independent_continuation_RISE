"""Package the completed categorical recall comparison for ProQuest export.

Run in TDM after the comparison finishes. This does not make service calls or
submit anything; the package is sent through the normal results channel.
"""
import argparse
import ast
import csv
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import zipfile


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def csv_file(path, rows, fields):
    with Path(path).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_comparator(path):
    spec = importlib.util.spec_from_file_location('recall_comparator', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def package(export_path):
    export_path = Path(export_path)
    out = export_path.parent
    value = json.loads(export_path.read_text())
    manifest = json.loads((out / 'export_manifest.json').read_text())
    assert manifest['export_ready'] and value['comparison_complete'], 'Comparison is incomplete'
    assert sha(export_path) == manifest['sha256'], 'Changed categorical export'
    comparator_path = out / 'comparator.py'
    assert sha(comparator_path) == manifest['comparator_sha256'], 'Changed comparator'
    module = load_comparator(comparator_path)
    module.validate_export(value)

    # Copy only the pure quantitative functions into a standalone offline script.
    source = comparator_path.read_text()
    tree = ast.parse(source)
    required = {'maximum_matches', 'interpretation', 'metric', 'bootstrap', 'validate_export'}
    functions = [ast.get_source_segment(source, n) for n in tree.body
                 if isinstance(n, ast.FunctionDef) and n.name in required]
    assert len(functions) == len(required)
    header = ('"""Reproduce exported recall metrics without source text, credentials, or service calls."""\n'
              'import hashlib, json, random, sys\nfrom pathlib import Path\nfrom collections import Counter\n'
              f'FIELDS = {module.FIELDS!r}\nSTAGES = {module.STAGES!r}\n\n')
    footer = '''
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
'''
    portable = out / 'reproduce_export.py'
    portable.write_text(header + '\n\n'.join(functions) + '\n\nEXPORT_NAME = ' + repr(export_path.name) + '\n' + footer)
    audit_run = subprocess.run([sys.executable, str(portable)], text=True, capture_output=True, check=True)
    audit = json.loads(audit_run.stdout)
    (out / 'portable_reproduction_audit.json').write_text(json.dumps(audit, indent=2) + '\n')

    metric_rows = []
    for name, profile in value['profiles'].items():
        for cohort in ('paired', 'all_available'):
            for stage, m in profile[cohort].items():
                intervals = profile['bootstrap']['stage_intervals'][stage] if cohort == 'paired' else {}
                for kind, numerator, rate in [('detection', 'detected', 'detection_recall'),
                                               ('interpretation', 'supported_interpretations', 'interpretation_recall')]:
                    ci = intervals.get(kind, [None, None])
                    metric_rows.append({'reference_set': name, 'cohort': cohort, 'stage': stage, 'measure': kind,
                        'article_records': m['articles_with_stage_records'], 'denominator': m['reference_forecasts'],
                        'numerator': m[numerator], 'recall': m[rate], 'ci95_low': ci[0], 'ci95_high': ci[1],
                        'missing_stage_articles': m['missing_stage_articles'],
                        'reference_forecasts_in_missing_articles': m['reference_forecasts_in_missing_articles']})
    csv_file(out / 'recall_metrics.csv', metric_rows, list(metric_rows[0]))
    check_rows = [{**{k: c[k] for k in ('review_id', 'candidate_id', 'reference_group', 'decision')},
                   **c['field_review']} for c in value['candidate_checks']]
    csv_file(out / 'reference_checks.csv', check_rows,
             ['review_id', 'candidate_id', 'reference_group', 'decision', 'target', 'change_type', 'direction', 'scope', 'horizon', 'condition'])
    matches = []
    for article in value['expanded_reference_articles']:
        for claim in article['claims']:
            for stage in module.STAGES:
                entry = claim[stage]
                present = article[stage + '_present']
                matches.append({'review_id': article['review_id'], 'page_id': article['page_id'], 'date': article['date'],
                    'reference_id': claim['reference_id'], 'review_decision': claim['review_decision'], 'stage': stage,
                    'stage_records_present': present, 'detected': entry['candidate_id'] is not None if present else None,
                    'candidate_id': entry['candidate_id'], 'uncertain_candidate_ids': json.dumps(entry['uncertain_candidate_ids']),
                    'unconditional': claim['unconditional'], **entry['field_validity']})
    csv_file(out / 'forecast_matches.csv', matches, list(matches[0]))
    additional_rows = []
    for row in value['additional_candidates']:
        c = row['comparison']
        additional_rows.append({'review_id': row['review_id'], 'additional_id': row['additional_id'],
            'forecast_validity': c['forecast_validity'], 'reference_relation': c['reference_relation'],
            'duplicate_reference_id': c['duplicate_reference_id'],
            'raw_candidate_id': c['raw']['candidate_id'], 'verified_candidate_id': c['verified']['candidate_id']})
    csv_file(out / 'additional_candidates.csv', additional_rows, list(additional_rows[0]))

    def pct(x):
        return 'n/a' if x is None else f'{100*x:.1f}%'
    def cell(profile, stage, measure='detection'):
        metric_name = 'detection_recall' if measure == 'detection' else 'interpretation_recall'
        number_name = 'detected' if measure == 'detection' else 'supported_interpretations'
        m = profile['paired'][stage]
        low, high = profile['bootstrap']['stage_intervals'][stage][measure]
        return f'{m[number_name]}/{m["reference_forecasts"]} = <b>{pct(m[metric_name])}</b><br><small>95% interval {pct(low)} to {pct(high)}</small>'
    labels = {'original_reference':'Original whole-article inventory', 'supported_reference_subset':'Supported reference subset',
              'expanded_supported_reference_exploratory':'Supported + distinct new forecasts (exploratory)'}
    page = ['<!doctype html><meta charset="utf-8"><title>ProQuest recall comparison</title>',
        '<style>body{font:16px system-ui;max-width:1100px;margin:35px auto;padding:0 24px;color:#172b3a}table{border-collapse:collapse;width:100%;margin:24px 0}td,th{text-align:left;padding:14px;border-bottom:1px solid #dce1e5}small{color:#576776}li{margin:10px 0}.note{background:#f0f5f8;padding:16px;border-radius:8px}</style>',
        '<h1>4o-mini recall: 215-article comparison</h1><p>Original validation: Bode. October 27, 2026.</p>',
        '<p class="note">203 articles have both raw and retained output records. Twelve lack retained records and remain unknown. All reference sets use the same frozen 4o-mini outputs. Article text, quotations, and free-text annotation notes remain in ProQuest.</p>',
        '<h2>Detection recall</h2><table><tr><th>Reference set</th><th>Raw extraction</th><th>Retained pipeline</th></tr>']
    for name, profile in value['profiles'].items():
        page.append(f'<tr><td>{labels[name]}</td><td>{cell(profile,"raw")}</td><td>{cell(profile,"verified")}</td></tr>')
    page += ['</table><p>Intervals use 2,000 joint article resamples, seed 20261027. They describe article sampling and exclude annotation and matching uncertainty.</p>',
             '<h2>Supported interpretation recall</h2><p>Detection is separate from correctly recovered target, direction, scope, source-supported horizon and applicable conditions.</p>',
             '<table><tr><th>Reference set</th><th>Raw extraction</th><th>Retained pipeline</th></tr>']
    for name, profile in value['profiles'].items():
        page.append(f'<tr><td>{labels[name]}</td><td>{cell(profile,"raw","interpretation")}</td><td>{cell(profile,"verified","interpretation")}</td></tr>')
    page += ['</table><h2>Additional-candidate reconciliation</h2><pre>' + html.escape(json.dumps(value['additional_candidate_reconciliation'], indent=2)) + '</pre>',
             '<h2>Reference uncertainty</h2><p>272 prior candidate checks remain unresolved. The supported subset and expanded exploratory reference do not settle those cases. Changes across reference sets change the denominator; they do not change the original model outputs.</p>',
             '<p>Stage differences describe saved outputs, not a causal verification effect or press-wide retrieval recall. These are extraction measures, not accuracy against realized economic outcomes.</p>',
             '<h2>Methods and limitations</h2><ul>']
    page += ['<li>' + html.escape(x) + '</li>' for x in value['limitations']]
    page += ['</ul><p>Use reproduce_export.py to reproduce every exported point estimate and interval without credentials, source text or service calls.</p>']
    (out / 'report.html').write_text('\n'.join(page))
    (out / 'README.txt').write_text('''ProQuest recall comparison - October 27, 2026

Original validation is credited to Bode, on his confirmation.
The same frozen 215 annual ProQuest articles (1900-2010) are compared with
the original 4o-mini raw extraction and retained pipeline outputs.

Open report.html for the readable comparison. recall_metrics.csv contains
all exact counts, rates, and paired article-bootstrap intervals. The JSON
contains categorical case records, matching uncertainty, missing-record
bounds, and reference-membership sensitivity. No source article text,
quotations, targets in free text, conditions in prose, or annotation reasons
are included. Those remain in the licensed ProQuest environment.

The main paired comparison uses 203 articles. Twelve have no retained records;
absence is unknown, not an automatically missed forecast. Record presence,
including an empty row, does not establish successful processing.

Original inventory: 532 forecasts within paired coverage.
Supported subset: 319 forecasts within paired coverage.
Expanded exploratory reference: 379 forecasts within paired coverage.
The latter adds distinct qualifying supplemental candidates after source
identity reconciliation; it is not a newly blinded gold reference.
All 272 unresolved prior candidate checks remain explicit. Changing reference
membership is not an improvement or deterioration in the unchanged model.

The 120 additional candidates were reconciled as 61 include/new,
21 include/duplicate, 2 include/unclear identity, 7 exclude/new,
1 exclude/duplicate, and 28 exclude/unclear identity. Sixty of the 61 distinct
new included forecasts have paired stage coverage. Supplemental reconciliation
sees the baseline candidates and does not supply an independent gold standard.

Raw is the extraction sensitivity set; retained is primary. Ambiguous matches
are not arbitrarily assigned, and upper counts use maximum-cardinality
one-to-one matching. Stage differences describe saved outputs, not a causal
verification effect. These are extraction measures, not economic-outcome
forecast accuracy or press-wide retrieval recall.

Run from the unzipped folder:
    python reproduce_export.py
This verifies the export checksum, all point estimates, all missing-record and
ambiguous-matching bounds, and all 2,000-resample intervals for all three
reference sets. No source text, credentials or model calls are required.
portable_reproduction_audit.json records the successful TDM check.

ProQuest export workflow documentation:
https://about.proquest.com/globalassets/proquest/files/toolkits/tdm-quick-guide-2022-nov.pdf
Derived results are submitted through the workspace results channel for email
delivery. Submission and delivery are distinct; email delivery is not assumed.
''')
    names = [export_path.name, 'report.html', 'recall_metrics.csv', 'reference_checks.csv',
             'forecast_matches.csv', 'additional_candidates.csv', 'reproduce_export.py',
             'portable_reproduction_audit.json', 'export_manifest.json', 'README.txt']
    files = {name: {'bytes': (out / name).stat().st_size, 'sha256': sha(out / name)} for name in names}
    package_manifest = {'schema':'proquest-recall215-package-v1', 'files':files,
        'source_article_text_included':False, 'quotations_included':False, 'annotation_reason_prose_included':False,
        'offline_reproduction_passed':True, 'articles':215, 'candidate_checks':640, 'additional_candidates':120}
    (out / 'package_manifest.json').write_text(json.dumps(package_manifest, indent=2) + '\n')
    archive = out / 'proquest_recall215_comparison_20261027.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED) as zipped:
        for name in names + ['package_manifest.json']:
            zipped.write(out / name, arcname=name)
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None
        assert set(zipped.namelist()) == set(names + ['package_manifest.json'])
    receipt = {'filename':archive.name, 'bytes':archive.stat().st_size, 'sha256':sha(archive),
               'files':len(names)+1, 'source_prose_excluded':True, 'offline_reproduction_passed':True}
    (out / 'package_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt, indent=2))
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export_path', type=Path)
    package(parser.parse_args().export_path)
