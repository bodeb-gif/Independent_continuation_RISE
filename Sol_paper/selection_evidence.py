"""Assemble the November 7 selection addition from frozen exploratory results.

No model calls, fitting, new statistical tests or changes to source matching.
Only aggregate source-free tables enter the anonymous submission package.
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BASE = REPO/'data/scored/proquest'
SOURCE = BASE/'poster_extensions_20261107_v1'
OUT = BASE/'sol_paper_20261102'
AUDIT = BASE/'sol_paper_selection_revision_20261107'
SUPP = HERE/'supplementary'
DIRECTIONS = ['improve', 'worsen', 'no_change', 'mixed', 'unclear']


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ratio(n, d):
    return n/d if d else np.nan


def selection_tables(cases):
    """Count fixed reference members and source matches, preserving nonnesting."""
    paired = cases[cases.raw_present & cases.verified_present].copy()
    if paired.reference_id.duplicated().any():
        raise ValueError('Duplicate reference identity')
    if not set(paired.direction).issubset(DIRECTIONS):
        raise ValueError('Unexpected original-reference direction')
    rows, overlap = [], []
    for population, subset in [('original_reference', paired),
                               ('supported_subset_sensitivity', paired[paired.reference_review.eq('supported')])]:
        for direction in DIRECTIONS+['all']:
            g = subset if direction == 'all' else subset[subset.direction.eq(direction)]
            n, raw, retained = len(g), int(g.raw_detected.sum()), int(g.verified_detected.sum())
            both = int((g.raw_detected.eq(1) & g.verified_detected.eq(1)).sum())
            rows.append(dict(population=population, direction=direction, reference_forecasts=n,
                             reference_articles=int(g.review_id.nunique()), raw_detected=raw,
                             raw_detection_rate=ratio(raw, n), retained_detected=retained,
                             retained_detection_rate=ratio(retained, n), raw_and_retained_detected=both,
                             retention_among_raw_detected=ratio(both, raw)))
        overlap.append(dict(population=population, reference_forecasts=len(subset),
                            reference_articles=int(subset.review_id.nunique()),
                            both=int((subset.raw_detected.eq(1) & subset.verified_detected.eq(1)).sum()),
                            raw_only=int((subset.raw_detected.eq(1) & subset.verified_detected.eq(0)).sum()),
                            retained_only=int((subset.raw_detected.eq(0) & subset.verified_detected.eq(1)).sum()),
                            neither=int((subset.raw_detected.eq(0) & subset.verified_detected.eq(0)).sum()),
                            net_detection_reduction=int(subset.raw_detected.sum()-subset.verified_detected.sum())))
    return pd.DataFrame(rows), pd.DataFrame(overlap)


def fraction(n, d):
    return rf'{int(n)}/{int(d)} ({100*n/d:.1f}\%)' if d else '---'


def table_document(table, overlap):
    labels = dict(improve='Improvement', worsen='Deterioration', no_change='No change', mixed='Mixed', unclear='Unclear', all='All directions')
    text = [r'\documentclass[10pt]{article}', r'\usepackage[a4paper,margin=0.7in]{geometry}',
            r'\usepackage[T1]{fontenc}', r'\usepackage{booktabs,tabularx,microtype}',
            r'\usepackage[pdfauthor={},pdftitle={Supplementary Table S1}]{hyperref}',
            r'\setlength{\parindent}{0pt}', r'\setlength{\emergencystretch}{2em}',
            r'\begin{document}', r'\thispagestyle{empty}',
            r'{\large\bfseries Supplementary Table S1. Forecast recovery by original-reference direction}\par\medskip',
            r'Descriptive comparison of saved raw and retained ProQuest outputs on 203 historical articles with both stage records. Direction groups use the first human reference\textquotesingle s original categorical labels.\par\medskip']
    for population, title in [('original_reference', 'A. Original reference (532 forecasts)'),
                               ('supported_subset_sensitivity', 'B. Reference-exposed supported subset (319 forecasts)')]:
        text.extend([r'{\bfseries '+title+r'}\par\smallskip',
                     r'\begin{tabularx}{\linewidth}{@{}Xrrrr@{}}\toprule',
                     r'Direction & Reference $n$ & Raw detected & Retained detected & Retained among raw\\\midrule'])
        for row in table[table.population.eq(population)].itertuples():
            if row.direction == 'all':
                text.append(r'\midrule')
            text.append(f'{labels[row.direction]} & {row.reference_forecasts} & '+
                        fraction(row.raw_detected, row.reference_forecasts)+' & '+
                        fraction(row.retained_detected, row.reference_forecasts)+' & '+
                        fraction(row.raw_and_retained_detected, row.raw_detected)+r'\\')
        text.extend([r'\bottomrule\end{tabularx}\par\medskip'])
    text.extend([
        r'{\small\textit{Notes.} Detection means a saved certain source match; it does not require correct target, direction, scope, horizon or condition labels. Retained among raw uses only forecasts with certain matches at both stages in its numerator. Certain matches are not perfectly nested. For the original reference, 271 forecasts match both stages, 69 raw only, two retained only and 190 neither. The 67-detection difference is a net reduction, not an established count of individually deleted forecasts. Twelve other sampled articles lack retained-stage records; their eleven reference forecasts remain outside this paired comparison and are not coded as missed.\par\smallskip',
        r'Panel B selects original reference candidates through reference-exposed support checks. It is not an independent reviewer or a repair of the original categorical labels. Targets, horizons, scope and source interpretation can differ across direction groups. Counts are descriptive, with no significance or causal filtering claim. Mixed and unclear labels remain in the denominators.\par\smallskip',
        r'A separate reference-aligned national business signal check is inconclusive: the retained-minus-reference net-direction difference is $-0.073$, with a pointwise 95\% joint article-bootstrap interval of [$-0.201$, $0.052$]. The fixed-reference-article-weight sensitivity is $-0.143$ [$-0.302$, $0.011$]. These intervals use 5,000 joint resamples, condition on the saved reference and matching, omit reviewer and matching uncertainty, and provide no project-wide multiplicity protection. The source-free companion CSV retains the five-year-block sensitivity. This is not a correction of the complete machine-output signal, which also includes false positives.}',
        r'\end{document}'])
    return '\n'.join(text)+'\n'


def assemble_selection():
    manifest = json.loads((SOURCE/'manifest.json').read_text())
    names = ['recall_cases.csv', 'recall_groups.csv', 'signal_contrasts.csv', 'specification.json', 'quality_checks.json']
    inputs = {name: sha(SOURCE/name) for name in names}
    assert all(inputs[name] == manifest['output_sha256'][name] for name in names)
    assert all(sha(REPO/name) == digest for name, digest in manifest['input_sha256'].items())
    cases = pd.read_csv(SOURCE/'recall_cases.csv', dtype={'page_id': str})
    table, overlap = selection_tables(cases)
    original = table[table.population.eq('original_reference')].set_index('direction')
    assert [(int(original.loc[d, 'reference_forecasts']), int(original.loc[d, 'raw_detected']), int(original.loc[d, 'retained_detected']))
            for d in ['improve', 'worsen', 'no_change']] == [(230, 149, 123), (252, 160, 133), (42, 26, 14)]
    assert original.loc['all', 'reference_forecasts'] == 532
    assert overlap.iloc[0][['both', 'raw_only', 'retained_only', 'neither']].tolist() == [271, 69, 2, 190]
    # Independently counted categories must reproduce the saved exploratory table.
    groups = pd.read_csv(SOURCE/'recall_groups.csv')
    for row in table[~table.direction.eq('all')].itertuples():
        for stage, count in [('raw', row.raw_detected), ('verified', row.retained_detected)]:
            saved = groups[groups.population.eq(row.population) & groups.grouping.eq('direction') &
                           groups.group.eq(row.direction) & groups.stage.eq(stage) & groups.metric.eq('detection')].iloc[0]
            assert saved.denominator_claims == row.reference_forecasts and saved.numerator_sum == count
    signal = pd.read_csv(SOURCE/'signal_contrasts.csv')
    signal = signal[signal.population.eq('national_business') & signal.metric.eq('net_direction') &
                    signal.contrast.eq('verified_detected_minus_reference')].copy()
    assert len(signal) == 2 and (signal.article_low < 0).all() and (signal.article_high > 0).all()
    for name, frame in [('recall_direction_selection.csv', table), ('recall_stage_overlap.csv', overlap),
                        ('recall_selection_signal_check.csv', signal)]:
        frame.to_csv(OUT/name, index=False)
        shutil.copyfile(OUT/name, SUPP/name)
    document = table_document(table, overlap)
    (SUPP/'recall_direction_selection.tex').write_text(document)
    build = AUDIT/'supplementary_latex'
    build.mkdir(parents=True, exist_ok=True)
    compiler = shutil.which('pdflatex') or '/Library/TeX/texbin/pdflatex'
    for i in range(2):
        result = subprocess.run([compiler, '-interaction=nonstopmode', '-halt-on-error',
                                 f'-output-directory={build}', 'recall_direction_selection.tex'],
                                cwd=SUPP, capture_output=True, text=True)
        (build/f'run-{i+1}.txt').write_text(result.stdout+result.stderr)
        if result.returncode:
            raise RuntimeError('Supplementary table compilation failed')
    log = (build/'recall_direction_selection.log').read_text()
    warnings = [line for line in log.splitlines() if any(x in line for x in ['Overfull', 'undefined', 'LaTeX Warning'])]
    if warnings:
        raise ValueError(warnings)
    shutil.copyfile(build/'recall_direction_selection.pdf', SUPP/'recall_direction_selection.pdf')
    assert inputs == {name: sha(SOURCE/name) for name in names}
    receipt = dict(input_sha256=inputs, source_input_hashes_verified=len(manifest['input_sha256']),
                   original_reference_forecasts=532, supported_subset_forecasts=319,
                   original_counts_reproduced=True, source_matches_unchanged=True,
                   model_calls=0, fitted_models=0, new_statistical_tests=0,
                   supplementary_latex_warnings=warnings, code_sha256=sha(__file__))
    (AUDIT/'selection_numeric_audit.json').write_text(json.dumps(receipt, indent=2)+'\n')
    return receipt
