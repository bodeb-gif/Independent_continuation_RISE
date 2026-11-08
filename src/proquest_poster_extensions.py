"""Offline exploratory audit of selection, economic state and disagreement.

Uses saved ProQuest human references and source-evidenced matches only. Never
calls models, changes exports, pools review frames, or fits a forecasting model.
Run from repository root with a working research environment, not .venv.
"""
import argparse
import hashlib
import html
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from proquest_recall_compare import interpretation, maximum_matches

BASE = Path('data/scored/proquest')
RECALL = BASE/'recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations'
COMPARISON = RECALL/'comparison/proquest_recall215_comparison_20261027.json'
REFERENCE = RECALL/'original_validation.json'
PAIRS = BASE/'verification_pass_audit_20261022/paired_labels.json'
META = BASE/'reviewer2_300_v1/sample_metadata.json'
DEFAULT_OUT = BASE/'poster_extensions_20261107_v1'
DIRECTIONS = {'improve': 1, 'worsen': -1, 'no_change': 0}
INPUTS = {}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    path = Path(path)
    INPUTS[str(path)] = digest(path)
    return json.loads(path.read_text())


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def read_csv(path, **kwargs):
    INPUTS[str(path)] = digest(path)
    return pd.read_csv(path, **kwargs)


class Exports:
    """Immutable source-local row addresses, never label-based pairing."""
    def __init__(self):
        self.cache = {}

    def get(self, address, date, page_id, expected_hash=None):
        source, year, line = address.split(':')
        if source not in {'raw', 'verified'}:
            raise ValueError('Unexpected source address')
        if not 1900 <= int(year) <= 2026 or int(line) < 1:
            raise ValueError('Address outside annual ProQuest scope')
        if int(year) > 2010:
            if source != 'verified':
                raise ValueError('Modern raw claims are outside this audit')
            directory = Path('data/proquest/modern/20261020/verified')
        else:
            directory = Path('data/proquest')/source
        path = directory/f'pred_proquest_economy_{year}.export.jsonl'
        if path not in self.cache:
            content = path.read_bytes()
            INPUTS[str(path)] = hashlib.sha256(content).hexdigest()
            self.cache[path] = content.splitlines()
        if expected_hash is not None and INPUTS[str(path)] != expected_hash:
            raise ValueError('Source hash differs from sampling metadata')
        row = json.loads(self.cache[path][int(line)-1])
        if (str(row.get('page_id')) != str(page_id) or row.get('date') != date
                or row.get('source') != 'proquest' or row.get('no_predictions')):
            raise ValueError('Source address does not identify the expected claim')
        return row


def load_states():
    result = {}
    for frame, path in [('historical', Path('data/reference/proquest/fred_USREC.csv')),
                        ('modern', BASE/'modern_analysis_v1/reference/fred_USREC.csv')]:
        data = read_csv(path)
        months = pd.to_datetime(data.iloc[:, 0]).dt.to_period('M')
        series = pd.Series(pd.to_numeric(data.USREC, errors='raise').to_numpy(), index=months)
        if series.index.has_duplicates or not series.dropna().isin([0, 1]).all():
            raise ValueError('Invalid frozen USREC chronology')
        result[frame] = series
    return result


def state_at(date, series):
    value = series.get(pd.Period(date, 'M'), np.nan)
    return 'unknown' if pd.isna(value) else 'recession' if value == 1 else 'expansion'


def recall_rows(comparison, reference):
    """Join documented common enumeration and verify source identity hashes.

    Both exporting functions enumerate the same reference['claims'] list.
    Candidate-check hashes independently verify the categorical member of that
    enumeration. Neither a second inventory nor matching labels supplies a join.
    """
    articles = {a['review_id']: a for a in reference['articles']}
    checks = {(r['review_id'], r['candidate_id']): r for r in comparison['candidate_checks']}
    if len(articles) != len(reference['articles']) or len(checks) != len(comparison['candidate_checks']):
        raise ValueError('Duplicate reference/check identity')
    output = []
    if set(articles) != {a['review_id'] for a in comparison['articles']}:
        raise ValueError('Reference and matching article coverage differ')
    for article in comparison['articles']:
        ref = articles[article['review_id']]
        if str(ref['page_id']) != str(article['page_id']) or ref['text_sha256'] != article['article_sha256']:
            raise ValueError('Reference article identity differs')
        candidates = [c for c in ref['candidates'] if c['reference_group'] == 'claims']
        if len(candidates) != len(article['claims']):
            raise ValueError('Reference claim counts differ')
        for i, (labels, match) in enumerate(zip(candidates, article['claims']), 1):
            cid = f'claims:{i}'
            check = checks[(article['review_id'], cid)]
            if (labels['candidate_id'] != cid or not labels.get('quote_sha256')
                    or labels['quote_sha256'] != check['reference_quote_sha256']
                    or match['review_decision'] != check['decision']):
                raise ValueError('Reference enumeration/hash evidence differs')
            row = {k: article[k] for k in ['review_id', 'page_id', 'date', 'raw_present', 'verified_present']}
            row.update(reference_id=match['reference_id'], reference_candidate_id=cid,
                       reference_quote_sha256=labels['quote_sha256'],
                       reference_review=match['review_decision'],
                       conditionality='unconditional' if match['unconditional'] else 'conditional_or_unspecified')
            for field in ['direction', 'topic', 'scope', 'horizon_support', 'horizon_months']:
                row[field] = labels.get(field, 'missing')
            for stage in ['raw', 'verified']:
                entry = match[stage]
                row[f'{stage}_candidate_id'] = entry['candidate_id']
                row[f'{stage}_detected'] = int(entry['candidate_id'] is not None)
                row[f'{stage}_interpreted'] = int(interpretation(entry, match['unconditional']))
                row[f'{stage}_possible_ids'] = entry['uncertain_candidate_ids'] + (
                    [entry['candidate_id']] if entry['candidate_id'] is not None else [])
            output.append(row)
    data = pd.DataFrame(output)
    if data.reference_id.duplicated().any():
        raise ValueError('Duplicate saved reference identity')
    return data


class Resampling:
    """Common article and five-year-block draws for every paired estimate."""
    def __init__(self, units, draws=5000, seed=20261107, stratify=False):
        self.units = units.reset_index(drop=True).copy()
        if self.units.unit.duplicated().any():
            raise ValueError('Bootstrap units must be unique')
        self.index = pd.Index(self.units.unit)
        self.draws = draws
        self.units['block'] = (pd.to_datetime(self.units.date).dt.year//5*5).astype(str)
        rng = np.random.default_rng(seed)
        self.article = np.zeros((draws, len(units)), dtype=float)
        strata = self.units.stratum if stratify else pd.Series('all', index=self.units.index)
        for _, indices in strata.groupby(strata).groups.items():
            indices = np.asarray(list(indices))
            self.article[:, indices] = rng.multinomial(len(indices), np.full(len(indices), 1/len(indices)), size=draws)
        self.block_ids = pd.Index(sorted(self.units.block.unique()))
        self.block = rng.multinomial(len(self.block_ids), np.full(len(self.block_ids), 1/len(self.block_ids)), size=draws)

    def counts(self, rows, values):
        series = pd.Series(np.asarray(values, float), index=rows.unit).groupby(level=0).sum()
        return series.reindex(self.index, fill_value=0.).to_numpy()

    def ratio(self, rows, numerator, denominator):
        n, d = self.counts(rows, numerator), self.counts(rows, denominator)
        a = safe_divide(self.article@n, self.article@d)
        table = pd.DataFrame({'block': self.units.block, 'n': n, 'd': d}).groupby('block').sum().reindex(self.block_ids)
        b = safe_divide(self.block@table.n.to_numpy(), self.block@table.d.to_numpy())
        return (float(n.sum()/d.sum()) if d.sum() else np.nan), a, b


def safe_divide(numerator, denominator):
    numerator, denominator = np.asarray(numerator, float), np.asarray(denominator, float)
    return np.divide(numerator, denominator, out=np.full_like(numerator, np.nan), where=denominator != 0)


def interval(values, prefix):
    good = np.asarray(values)[np.isfinite(values)]
    low, high = np.quantile(good, [.025, .975]) if len(good) else (np.nan, np.nan)
    return {prefix+'_low': low, prefix+'_high': high, prefix+'_valid_draws': len(good)}


def estimate(resampling, rows, numerator, denominator, **info):
    point, a, b = resampling.ratio(rows, numerator, denominator)
    eligible = rows.loc[np.asarray(denominator) != 0]
    n = len(eligible)
    support = dict(denominator_claims=n, numerator_sum=float(np.sum(numerator)),
                   denominator_sum=float(np.sum(denominator)),
                   n_articles=eligible.unit.nunique(), n_months=eligible.date.str[:7].nunique(),
                   n_blocks=pd.to_datetime(eligible.date).dt.year.floordiv(5).nunique())
    record = dict(**info, **support, estimate=point, **interval(a, 'article'), **interval(b, 'block'))
    record['sparse'] = n < 20 or support['n_articles'] < 5
    record['few_blocks'] = support['n_blocks'] < 5
    return record, (point, a, b)


def difference(left, right, **info):
    return dict(**info, estimate=left[0]-right[0],
                **interval(left[1]-right[1], 'article'), **interval(left[2]-right[2], 'block'))


def recall_analysis(data, articles, spec):
    paired = data[data.raw_present & data.verified_present].copy()
    paired['unit'] = paired.review_id
    units = pd.DataFrame([dict(unit=a['review_id'], date=a['date']) for a in articles
                          if a['raw_present'] and a['verified_present']])
    resampling = Resampling(units, **spec)
    rows, contrasts = [], []
    for population, subset in [('original_reference', paired),
                               ('supported_subset_sensitivity', paired[paired.reference_review.eq('supported')])]:
        groups = [('overall', 'all', subset)]
        for field in ['direction', 'topic', 'scope', 'horizon_support', 'conditionality', 'economic_state']:
            groups.extend((field, str(value), g) for value, g in subset.groupby(field, dropna=False))
        for field, value, group in groups:
            info = dict(population=population, grouping=field, group=value)
            computed = {}
            for stage in ['raw', 'verified']:
                for metric, column in [('detection', 'detected'), ('interpretation', 'interpreted')]:
                    row, result = estimate(resampling, group, group[f'{stage}_{column}'], np.ones(len(group)),
                                           **info, stage=stage, metric=metric)
                    computed[stage, metric] = result
                    if metric == 'detection':
                        # Cardinality-only bound, not a maximizing assignment.
                        upper = 0
                        for _, article in group.groupby('review_id'):
                            edges = {r['reference_id']: r[f'{stage}_possible_ids'] for r in article.to_dict('records')}
                            upper += maximum_matches(edges)
                        row.update(possible_detection_upper=upper, possible_detection_upper_rate=upper/len(group))
                    rows.append(row)
            for metric in ['detection', 'interpretation']:
                contrasts.append(difference(computed['verified', metric], computed['raw', metric],
                                            **info, contrast='verified_minus_raw', metric=metric))
            row, result = estimate(resampling, group, group.raw_detected*group.verified_detected,
                                   group.raw_detected, **info, stage='verified_given_raw', metric='detection_retention')
            row.update(raw_detected_verified_missing=int((group.raw_detected.eq(1) & group.verified_detected.eq(0)).sum()),
                       verified_detected_raw_missing=int((group.raw_detected.eq(0) & group.verified_detected.eq(1)).sum()))
            rows.append(row)
        for field, left, right in [('direction', 'worsen', 'improve'),
                                   ('economic_state', 'recession', 'expansion')]:
            leftg, rightg = subset[subset[field].eq(left)], subset[subset[field].eq(right)]
            for stage, metric, ncol, dcol in [
                ('raw', 'detection', 'raw_detected', None),
                ('verified', 'detection', 'verified_detected', None),
                ('raw', 'interpretation', 'raw_interpreted', None),
                ('verified', 'interpretation', 'verified_interpreted', None),
                ('verified_given_raw', 'detection_retention', None, 'raw_detected')]:
                results = []
                for g in [leftg, rightg]:
                    n = g[ncol] if ncol else g.raw_detected*g.verified_detected
                    d = g[dcol] if dcol else np.ones(len(g))
                    results.append(resampling.ratio(g, n, d))
                contrasts.append(difference(*results, population=population, grouping=field,
                                            group=f'{left}_minus_{right}', contrast='between_groups', stage=stage, metric=metric,
                                            left_n=len(leftg), right_n=len(rightg)))
    return paired, resampling, pd.DataFrame(rows), pd.DataFrame(contrasts)


def composition_analysis(data, resampling):
    rows, contrasts = [], []
    for population, selected in [('national_business', data.topic.eq('general_business') & data.scope.eq('national')),
                                  ('all_scope_business_sensitivity', data.topic.eq('general_business'))]:
        subset = data[selected & data.direction.isin(DIRECTIONS)].copy()
        for weighting in ['claim', 'fixed_reference_article']:
            base_weight = (np.ones(len(subset)) if weighting == 'claim' else
                           1/subset.groupby('unit').unit.transform('size').to_numpy())
            stage_results = {}
            for stage, selected_stage in [('reference', np.ones(len(subset))),
                                           ('raw_detected', subset.raw_detected.to_numpy()),
                                           ('verified_detected', subset.verified_detected.to_numpy())]:
                weights = base_weight*selected_stage
                signals = {'net_direction': subset.direction.map(DIRECTIONS).to_numpy(),
                           **{label+'_share': subset.direction.eq(label).astype(int).to_numpy() for label in DIRECTIONS}}
                for metric, values in signals.items():
                    info = dict(population=population, weighting=weighting, stage=stage, metric=metric)
                    row, result = estimate(resampling, subset, values*weights, weights, **info)
                    rows.append(row)
                    stage_results[stage, metric] = result
            for metric in signals:
                for left, right in [('raw_detected', 'reference'), ('verified_detected', 'reference'),
                                    ('verified_detected', 'raw_detected')]:
                    contrasts.append(difference(stage_results[left, metric], stage_results[right, metric],
                                                population=population, weighting=weighting, metric=metric,
                                                contrast=f'{left}_minus_{right}'))
            # Compare reference and machine labels on identical certainly matched observations.
            for stage in ['raw', 'verified']:
                common = subset[f'{stage}_detected'].eq(1) & subset[f'{stage}_machine_direction'].isin(DIRECTIONS)
                g = subset[common]
                weights = base_weight[common]
                r = resampling.ratio(g, g.direction.map(DIRECTIONS)*weights, weights)
                m = resampling.ratio(g, g[f'{stage}_machine_direction'].map(DIRECTIONS)*weights, weights)
                contrasts.append(difference(m, r, population=population, weighting=weighting,
                                            metric='net_direction', contrast=f'{stage}_machine_minus_reference_same_matches',
                                            n_common=len(g), n_detected=int(subset[f'{stage}_detected'].sum()),
                                            unreadable_machine_directions=int((subset[f'{stage}_detected'].eq(1) & ~common).sum())))
    return pd.DataFrame(rows), pd.DataFrame(contrasts)


def horizon_category(value):
    if value is None:
        return None
    try:
        value = float(value)
    except (ValueError, TypeError):
        return 'vague' if value == 'vague' else None
    return '6' if 4 <= value <= 8 else '12' if 9 <= value <= 15 else 'vague'


def field_match(row, who, field):
    left, right = row['machine'].get(field), row[who].get(field)
    if left is None or right is None or (who == 'reviewer2' and field in row['reviewer2_field_status']):
        return 0
    if field == 'horizon_months':
        return int(horizon_category(left) is not None and str(right) == horizon_category(left))
    return int(left == right)


def candidate_rows(pairs, metadata, exports, states):
    meta = {r['audit_id']: r for r in metadata}
    if len(meta) != len(metadata) or set(meta) != {r['audit_id'] for r in pairs} or len(pairs) != 300:
        raise ValueError('Candidate review identities differ')
    rows = []
    for pair in pairs:
        r = meta[pair['audit_id']]
        if r['date'] != pair['publication_date']:
            raise ValueError('Review dates differ')
        source = exports.get(pair['audit_id'], r['date'], r['page_id'], r['source_sha256'])
        if not all(source.get(k) == v for k, v in pair['machine'].items()):
            raise ValueError('Saved machine labels differ from source export')
        frame = 'historical' if int(r['date'][:4]) <= 2010 else 'modern'
        expected_frame = 'historical_1900_2010' if frame == 'historical' else 'modern_2011_2026'
        if pair['sampling_frame'] != expected_frame:
            raise ValueError('Review frame differs from publication date')
        row = dict(audit_id=pair['audit_id'], unit=str(r['page_id']), page_id=str(r['page_id']),
                   date=r['date'], frame=frame, stratum=r['date'][:4],
                   weight=1. if frame == 'historical' else 1/float(r['inclusion_probability']),
                   economic_state=state_at(r['date'], states[frame]), batch=pair['batch'])
        for who in ['reviewer1', 'reviewer2']:
            row[who+'_include'] = int(pair[who+'_decision'] == 'include')
            for field in ['topic', 'direction', 'scope', 'horizon_months']:
                row[f'{who}_{field}_match'] = field_match(pair, who, field)
        rows.append(row)
    return pd.DataFrame(rows)


def state_analysis(data, spec):
    rows, contrasts = [], []
    for frame, subset in data.groupby('frame'):
        units = subset[['unit', 'date', 'stratum']].drop_duplicates('unit')
        resampling = Resampling(units, stratify=frame == 'modern', **spec)
        for who in ['reviewer1', 'reviewer2']:
            for metric in ['inclusion', 'topic', 'direction', 'scope', 'horizon_months']:
                computed = {}
                for state in ['all', 'expansion', 'recession', 'unknown']:
                    g = subset if state == 'all' else subset[subset.economic_state.eq(state)]
                    d = np.ones(len(g)) if metric == 'inclusion' else g[who+'_include'].to_numpy()
                    n = g[who+'_include'].to_numpy() if metric == 'inclusion' else g[f'{who}_{metric}_match'].to_numpy()*d
                    row, result = estimate(resampling, g, n*g.weight, d*g.weight,
                                           frame=frame, reviewer=who, metric=metric, state=state)
                    row['numerator_claims'] = int(n.sum())
                    row['unweighted_rate'] = float(n.sum()/d.sum()) if d.sum() else np.nan
                    rows.append(row)
                    computed[state] = result
                contrasts.append(difference(computed['recession'], computed['expansion'], frame=frame,
                                            reviewer=who, metric=metric, contrast='recession_minus_expansion'))
    return pd.DataFrame(rows), pd.DataFrame(contrasts)


def disagreement_measures(positive, flat, negative):
    positive, flat, negative = np.broadcast_arrays(np.asarray(positive, float), np.asarray(flat, float), np.asarray(negative, float))
    if not np.all(np.isfinite([positive, flat, negative])) or np.any(np.array([positive, flat, negative]) < -1e-10):
        raise ValueError('Invalid direction shares')
    if not np.allclose(positive+flat+negative, 1.):
        raise ValueError('Direction shares do not sum to one')
    return dict(poster_disagreement=1-np.abs(positive-negative),
                three_category_gini=1.5*(1-positive**2-flat**2-negative**2),
                opposing_direction_balance=safe_divide(2*np.minimum(positive, negative), positive+negative),
                flat_share=flat)


def disagreement_analysis():
    panels = []
    for frame, path, start, end in [
        ('historical', BASE/'monthly_information/newspaper_topic_month.csv.gz', 1900, 2010),
        ('modern', BASE/'modern_analysis_v1/newspaper_topic_month.csv.gz', 2011, 2026)]:
        data = read_csv(path)
        year = pd.to_datetime(data.month).dt.year
        data = data[year.between(start, end) & data.observed.eq(True)].copy()
        if data.duplicated(['month', 'paper', 'topic']).any():
            raise ValueError('Duplicate panel cells')
        measures = disagreement_measures(data.positive_share, data.flat_share, data.negative_share)
        for name, values in measures.items():
            data[name] = values
        if not np.allclose(data.disagreement, data.three_category_gini):
            raise ValueError('Saved panel Gini does not reproduce')
        data['frame'] = frame
        data['primary_support'] = data.n_articles >= 2
        panels.append(data)
    data = pd.concat(panels, ignore_index=True)
    summary, correlations = [], []
    for (frame, topic), group in data.groupby(['frame', 'topic']):
        for support, g in [('at_least_two_articles', group[group.primary_support]), ('all_observed_sensitivity', group)]:
            info = dict(frame=frame, topic=topic, support=support, n_cells=len(g),
                        n_months=g.month.nunique(), n_papers=g.paper.nunique())
            summary.append(dict(**info, all_flat_cells=int(g.flat_share.eq(1).sum()),
                                all_one_direction_cells=int((g.positive_share.eq(1) | g.negative_share.eq(1)).sum()),
                                both_up_and_down_cells=int((g.positive_share.gt(0) & g.negative_share.gt(0)).sum()),
                                mean_flat_share=g.flat_share.mean(),
                                mean_poster=g.poster_disagreement.mean(), mean_gini=g.three_category_gini.mean()))
            measures = ['poster_disagreement', 'three_category_gini', 'opposing_direction_balance', 'flat_share']
            for i, left in enumerate(measures):
                for right in measures[i+1:]:
                    common = g[[left, right]].dropna()
                    corr = common[left].corr(common[right], method='spearman') if common[left].nunique() > 1 and common[right].nunique() > 1 else np.nan
                    correlations.append(dict(**info, left=left, right=right, n_common=len(common), spearman=corr))
    examples = pd.DataFrame([dict(example=name, positive_share=p, flat_share=f, negative_share=n)
                             for name, p, f, n in [('all improve', 1, 0, 0), ('all flat', 0, 1, 0),
                                                   ('half improve, half worsen', .5, 0, .5),
                                                   ('equal three directions', 1/3, 1/3, 1/3)]])
    for key, values in disagreement_measures(examples.positive_share, examples.flat_share, examples.negative_share).items():
        examples[key] = values
    return data, pd.DataFrame(summary), pd.DataFrame(correlations), examples


def fmt(value, percent=True):
    if pd.isna(value):
        return 'unavailable'
    return f'{100*value:.1f}%' if percent else f'{value:.3f}'


def render_report(out, audit, recall, recall_contrasts, composition, signal_contrasts, state, state_contrasts,
                  measure_summary, examples):
    overall = recall[(recall.population == 'original_reference') & (recall.grouping == 'overall')]
    by_direction = recall[(recall.population == 'original_reference') & (recall.grouping == 'direction') &
                          (recall.metric == 'detection')]
    signal = composition[(composition.population == 'national_business') & (composition.weighting == 'claim') &
                         (composition.metric == 'net_direction')]
    compact_state = state[state.metric.eq('inclusion') & ~state.state.eq('all')].copy()
    lines = ['# ProQuest extensions motivated by the earlier poster', '',
             'Exploratory analysis, November 7, 2026. No new extraction, human review, prediction-model fitting or source edits.', '',
             '## Selection and source recovery', '',
             f"All {audit['recall_reference_forecasts']} original reference forecasts are linked to their original categorical inventory using documented enumeration and candidate quote hashes. The main comparison uses {audit['paired_articles']} articles and {audit['paired_reference_forecasts']} forecasts. Missing-stage articles remain unknown.", '',
             'The direction groups use the original reference labels. They can include disputed source interpretations; the saved supported-reference subset is supplied separately as a reference-exposed sensitivity. These groups do not turn the inventory into an adjudicated gold standard.', '',
             '```text', overall[['stage', 'metric', 'numerator_sum', 'denominator_claims', 'estimate', 'article_low', 'article_high']].to_string(index=False), '```', '',
             '### Detection by original reference direction', '', '```text',
             by_direction[['group', 'stage', 'numerator_sum', 'denominator_claims', 'estimate', 'article_low', 'article_high']].to_string(index=False), '```', '',
             '### National business signal on reference-aligned forecasts', '',
             'Net direction ranges from -1 (all deterioration) to +1 (all improvement). These are reference-label signals on detected subsets, not the complete machine-output signal. They omit false-positive machine candidates and do not estimate newspaper-population expectations.', '',
             '```text', signal[['stage', 'denominator_claims', 'n_articles', 'estimate', 'article_low', 'article_high']].to_string(index=False), '```', '',
             'Paired signal differences, fixed-reference-article weights, an all-scope sensitivity and machine-minus-reference directions on identical readable matches are retained in the CSV tables. Fixed reference-article weights do not fill missing signals with neutral forecasts.', '',
             '## Errors and economic conditions', '',
             'Economic state is publication-month recession status in a frozen, retrospective USREC chronology. It is an audit grouping, never a historical predictor. Unknown months remain unknown. Historical and modern frames and both human references remain separate.', '',
             '```text', compact_state[['frame', 'reviewer', 'state', 'numerator_claims', 'denominator_claims', 'n_articles', 'n_blocks', 'estimate', 'article_low', 'article_high', 'sparse']].to_string(index=False), '```', '',
             'Historical rates describe reviewed candidates. Modern rates use recorded inverse inclusion-probability weights; unweighted rates and counts are also exported. Field comparisons condition on inclusion by that reviewer. Horizon-category agreement uses the existing coarse review convention; it is not exact endpoint agreement or the original literal horizon-agreement table.', '',
             '## What disagreement measures', '', '```text', examples.to_string(index=False), '```', '',
             'The poster measure confounds a balance of opposing directions with unanimous no change. Three-category Gini describes category diversity; opposing-direction balance describes balance among directional forecasts and is undefined when all are flat. These measures address different constructs. The saved ProQuest panel already uses three-category Gini; this extension diagnoses the poster definition, not a new correction to the panel.', '',
             'Panel comparisons slice historical and modern months separately. Counts concern observed exported cells, not the share of all newspaper coverage. Different speakers, targets or horizons can legitimately produce different directions; these diagnostics do not establish contradictory assertions.', '',
             '## Uncertainty and manuscript use', '',
             'All intervals are pointwise descriptive percentile intervals from 5,000 joint resamples. Primary intervals resample articles; modern candidate resampling preserves year strata. Five-year calendar-block sensitivities use a different uncertainty model. Sparse cells and cells with fewer than five blocks are flagged. No multiplicity-adjusted discovery or p-value is asserted. Intervals condition on the existing references, matches and coverage and omit reviewer and matching uncertainty.', '',
             'The best manuscript use is a short, explicitly exploratory selection diagnostic if the signal comparison is sufficiently supported. State differences require cautious interpretation because economic state, era, target mix and extraction difficulty are not experimentally separated. A modern recession subgroup may represent very few articles or episodes. Do not infer a recession effect from claim counts.', '',
             'The unchanged paper and its existing estimates remain primary. Read `assessment.md` for the numerical interpretation after review. Rebuild into a new directory with:', '',
             '```sh', '/tmp/proquest-research-20261023-venv/bin/python src/proquest_poster_extensions.py --out data/scored/proquest/poster_extensions_rerun', '```', '',
             'The original specification is copied to every new run; existing outputs are never overwritten. `manifest.json` records all inputs, code and output hashes.']
    (out/'report.md').write_text('\n'.join(lines)+'\n')
    tables = [('Recall by original direction', by_direction), ('Reference-aligned national business signal', signal),
              ('Candidate inclusion by economic state', compact_state), ('Disagreement counterexamples', examples),
              ('Panel support', measure_summary)]
    document = ['<!doctype html><meta charset="utf-8"><title>ProQuest measurement extensions</title>',
                '<style>body{font:16px/1.5 system-ui;max-width:1200px;margin:40px auto;padding:0 24px;color:#203543}table{border-collapse:collapse;font-size:12px;display:block;overflow:auto}td,th{padding:6px;border-bottom:1px solid #ccd5dc;text-align:left}img{max-width:100%}pre{white-space:pre-wrap}</style>',
                '<h1>Selection, economic state and disagreement</h1>',
                '<p>Exploratory ProQuest audit, November 7, 2026. Historical and modern frames are separate. No source exports or manuscript changed.</p>',
                '<p><a href="report.md">Full methods and interpretation</a> | <a href="assessment.md">Numerical assessment</a> | <a href="specification.json">Saved specification</a> | <a href="manifest.json">Provenance</a></p>',
                '<img src="selection_and_state.png" alt="Detection by reference direction and candidate inclusion by economic state">']
    for title, table in tables:
        document.extend([f'<h2>{html.escape(title)}</h2>', table.to_html(index=False, float_format=lambda x: f'{x:.4f}')])
    document.append('<p>Pointwise article-cluster intervals condition on fixed source references and matching. Sparse groups and limited cycle support prevent strong state-effect claims. See report.md and all CSVs for denominator and sensitivity details.</p>')
    (out/'report.html').write_text('\n'.join(document))


def plot_results(out, recall, state):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), layout='constrained')
    g = recall[(recall.population == 'original_reference') & (recall.grouping == 'direction') &
               (recall.metric == 'detection') & recall.group.isin(['improve', 'worsen', 'no_change'])]
    labels = [x for x in ['improve', 'worsen', 'no_change'] if x in set(g.group)]
    for stage, color, offset in [('raw', '#2274a5', -.12), ('verified', '#bb5535', .12)]:
        s = g[g.stage.eq(stage)].set_index('group').reindex(labels)
        axes[0].errorbar(np.arange(len(labels))+offset, 100*s.estimate,
                        yerr=100*np.array([s.estimate-s.article_low, s.article_high-s.estimate]),
                        fmt='o', capsize=3, color=color, label=stage)
    axes[0].set(xticks=np.arange(len(labels)), xticklabels=labels, ylim=(0, 100),
                ylabel='Certain detection / reference forecasts (%)', title='Historical recall by reference direction')
    axes[0].legend(frameon=False)
    s = state[state.metric.eq('inclusion') & state.frame.eq('historical') & state.state.isin(['expansion', 'recession'])]
    for who, color, offset in [('reviewer1', '#2274a5', -.12), ('reviewer2', '#bb5535', .12)]:
        g = s[s.reviewer.eq(who)].set_index('state').reindex(['expansion', 'recession'])
        axes[1].errorbar(np.arange(2)+offset, 100*g.estimate,
                        yerr=100*np.array([g.estimate-g.article_low, g.article_high-g.estimate]),
                        fmt='o', capsize=3, color=color, label=who)
    axes[1].set(xticks=[0, 1], xticklabels=['Expansion', 'Recession'], ylim=(0, 100),
                ylabel='Human inclusion among reviewed candidates (%)', title='Historical candidate inclusion by print-month state')
    axes[1].legend(frameon=False)
    fig.suptitle('Exploratory measurement diagnostics; pointwise 95% article-cluster intervals', fontsize=12)
    fig.savefig(out/'selection_and_state.png', dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    specification_path = DEFAULT_OUT/'specification.json'
    specification = read(specification_path)
    # The initial folder is allowed to contain its pre-analysis specification only.
    if args.out.exists() and (args.out != DEFAULT_OUT or {p.name for p in args.out.iterdir()} != {'specification.json'}):
        raise FileExistsError('Output exists; choose a new directory')
    args.out.mkdir(parents=True, exist_ok=True)
    if args.out != DEFAULT_OUT:
        (args.out/'specification.json').write_bytes(specification_path.read_bytes())
    common = dict(draws=specification['uncertainty']['draws'], seed=specification['uncertainty']['seed'])
    # Hash the two exporters that document the source-reference enumeration join.
    for p in [Path('src/proquest_recall_compare.py'),
              BASE/'recall_215_20261025_v1/validation_export_20261027/build_export.py']:
        INPUTS[str(p)] = digest(p)
    comparison, reference = read(COMPARISON), read(REFERENCE)
    # Verify the received categorical export against its saved delivery manifest.
    export_manifest = read(COMPARISON.parent/'export_manifest.json')
    if digest(COMPARISON) != export_manifest['sha256']:
        raise ValueError('Changed recall comparison export')
    data = recall_rows(comparison, reference)
    states, exports = load_states(), Exports()
    data['economic_state'] = [state_at(d, states['historical']) for d in data.date]
    for stage in ['raw', 'verified']:
        directions = []
        for row in data.to_dict('records'):
            address = row[f'{stage}_candidate_id']
            original = exports.get(address, row['date'], row['page_id']) if address else {}
            directions.append(original.get('direction'))
        data[f'{stage}_machine_direction'] = directions
        for _, group in data.groupby('review_id'):
            ids = group[f'{stage}_candidate_id'].dropna()
            if ids.duplicated().any():
                raise ValueError('Saved certain matches are not one-to-one')
    paired, resampling, recall, recall_contrasts = recall_analysis(data, comparison['articles'], common)
    if len(data) != 543 or len(resampling.units) != 203 or len(paired) != 532:
        raise ValueError('Original reference support does not reproduce manuscript')
    if paired.raw_detected.sum() != 340 or paired.verified_detected.sum() != 273 or paired.raw_interpreted.sum() != 91 or paired.verified_interpreted.sum() != 80:
        raise ValueError('Original recall totals do not reproduce manuscript')
    composition, signal_contrasts = composition_analysis(paired, resampling)
    candidates = candidate_rows(read(PAIRS), read(META), exports, states)
    if candidates.frame.value_counts().to_dict() != {'historical': 250, 'modern': 50}:
        raise ValueError('Candidate frame denominators differ')
    state, state_contrasts = state_analysis(candidates, common)
    panel, measure_summary, correlations, examples = disagreement_analysis()
    audit = dict(recall_articles=len(comparison['articles']), recall_reference_forecasts=len(data),
                 paired_articles=len(resampling.units), paired_reference_forecasts=len(paired),
                 missing_stage_articles=12, forecasts_in_missing_stage_articles=len(data)-len(paired),
                 reference_identity_checks=len(data), source_certain_match_checks=int(data.raw_detected.sum()+data.verified_detected.sum()),
                 candidate_source_checks=len(candidates), candidate_frames=candidates.frame.value_counts().to_dict(),
                 original_recall_totals_reproduced=True, saved_panel_gini_reproduced=True,
                 model_fits=0, model_calls=0, licensed_source_prose_exported=False)
    # Lists of possible IDs remain JSON strings in the case table.
    cases = data.copy()
    for stage in ['raw', 'verified']:
        cases[f'{stage}_possible_ids'] = cases[f'{stage}_possible_ids'].map(json.dumps)
    tables = {'recall_cases.csv': cases, 'recall_groups.csv': recall, 'recall_contrasts.csv': recall_contrasts,
              'signal_composition.csv': composition, 'signal_contrasts.csv': signal_contrasts,
              'candidate_cases.csv': candidates, 'state_groups.csv': state, 'state_contrasts.csv': state_contrasts,
              'disagreement_cells.csv.gz': panel, 'disagreement_summary.csv': measure_summary,
              'disagreement_correlations.csv': correlations, 'disagreement_examples.csv': examples}
    for name, table in tables.items():
        table.to_csv(args.out/name, index=False)
    write_json(args.out/'quality_checks.json', audit)
    plot_results(args.out, recall, state)
    render_report(args.out, audit, recall, recall_contrasts, composition, signal_contrasts, state,
                  state_contrasts, measure_summary, examples)
    # Verify read-only inputs did not change during execution.
    if not all(digest(path) == expected for path, expected in INPUTS.items()):
        raise ValueError('An input changed during analysis')
    write_json(args.out/'manifest.json', dict(status='complete', input_sha256=INPUTS,
               code_sha256=digest(__file__), output_sha256={p.name: digest(p) for p in args.out.iterdir() if p.is_file()},
               uncertainty='Pointwise exploratory; fixed references and matching; no project-wide multiplicity correction'))
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
