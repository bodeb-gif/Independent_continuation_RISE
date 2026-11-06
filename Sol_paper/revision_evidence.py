"""Reproduce the November 5 manuscript additions from saved evidence, offline.

No source exports, scores or human labels are changed. Directional associations
are exploratory and use joint five-year block resampling, not iid PT p-values.
"""
from pathlib import Path
import hashlib
import json
import shutil

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'data/scored/proquest'
OUT = BASE / 'sol_paper_20261102'
SUPP = HERE / 'supplementary'


def assemble_revision():
    names = ['human_rescore_v1/estimates.csv', 'human_rescore_v1/summary.json',
             'human_rescore_v1/specification.json',
             'benchmark_interpretation_v2/primary_comparisons.csv',
             'benchmark_interpretation_v2/matched_labels.csv.gz',
             'descriptive/scored_claims.csv.gz',
             'verification_pass_audit_20261022/summary.json',
             'source_review_additional150_v1/summary.json',
             'sol_paper_revision_20261105/reviewer_confirmation.json']
    hashes = {n: hashlib.sha256((BASE/n).read_bytes()).hexdigest() for n in names}
    estimates = pd.read_csv(BASE/names[0])
    primary = estimates[estimates.frame.eq('historical') & estimates.variant.eq('primary')]
    s = primary[primary.estimator.eq('human_sample_only')].set_index('estimand')
    assert np.isclose(s.loc['share_scorable', 'estimate'], .44)
    assert np.isclose(primary[primary.estimator.eq('dsl') & primary.estimand.eq('gap_vs_fixed_baseline')].estimate.iloc[0], -.018415704505000074)
    # All saved variants remain available; their own frames/weights are explicit.
    estimates.to_csv(OUT/'human_rescore_estimates.csv', index=False)
    spec = json.loads((BASE/names[2]).read_text())
    (SUPP/'human_rescore_methods.json').write_text(json.dumps(spec, indent=2)+'\n')
    audit = json.loads((BASE/names[6]).read_text())
    agreement = []
    for frame in ['historical_1900_2010', 'modern_2011_2026']:
        d = audit['groups'][frame]
        agreement.append(dict(frame=frame, measure='inclusion', **d['human_decision_agreement']))
    pd.DataFrame(agreement).to_csv(OUT/'human_agreement.csv', index=False)
    comparisons = pd.read_csv(BASE/names[3])
    narrower = comparisons[comparisons.source_set.eq('verified') & comparisons.topic.isin(['markets','prices']) & comparisons.horizon_months.eq('all') & comparisons.rule.eq('original_fixed')]
    assert len(narrower) == 6 and (narrower.high < 0).all()
    narrower.to_csv(OUT/'stated_horizon_topics.csv', index=False)
    scored = pd.read_csv(BASE/names[5], dtype={'page_id':str})
    scored = scored[scored.scorable].copy()
    composition = []
    for topic, g in [('all_topics', scored)] + list(scored.groupby('topic')):
        composition.append(dict(topic=topic, n_claims=len(g),
            numeric_machine_horizon=int(g.horizon_basis.eq('stated').sum()),
            inferred_or_default_horizon=int((~g.horizon_basis.eq('stated')).sum()),
            recession_proxy=int(g.basis.eq('NBER proxy').sum())))
    pd.DataFrame(composition).to_csv(OUT/'historical_scoring_composition.csv', index=False)
    labels = pd.read_csv(BASE/names[4])
    joined = labels[labels.source_set.eq('verified')].merge(scored[['record_id','page_id','year','horizon_basis']], on='record_id', validate='one_to_one')
    assert len(scored) == 175855
    assert len(joined[joined.topic.eq('markets')]) == 25546
    assert len(joined[joined.topic.eq('prices')]) == 22531
    result = []
    block_rows = []
    rng = np.random.default_rng(20261105)
    for topic in ['markets', 'prices']:
        g = joined[joined.topic.eq(topic)].copy()
        directional = ['up','improve','down','worsen']
        g = g[g.predicted_norm.isin(directional) & g.sign_only.isin(directional)].copy()
        g['pred_up'] = g.predicted_norm.isin(['up','improve'])
        g['actual_up'] = g.sign_only.isin(['up','improve'])
        g['block'] = (g.year-1900)//5
        for weighting in ['claim','article']:
            w = np.ones(len(g)) if weighting == 'claim' else 1/g.groupby('page_id').page_id.transform('size').to_numpy()
            g['tp'] = w * (g.pred_up & g.actual_up)
            g['fn'] = w * (~g.pred_up & g.actual_up)
            g['fp'] = w * (g.pred_up & ~g.actual_up)
            g['tn'] = w * (~g.pred_up & ~g.actual_up)
            aggregate = g.groupby('block')[['tp','fn','fp','tn']].sum()
            for block, cells in aggregate.iterrows():
                block_rows.append(dict(topic=topic, weighting=weighting,
                    block_start=1900+int(block)*5, **cells.to_dict()))
            blocks = aggregate.to_numpy()
            tp, fn, fp, tn = blocks.sum(axis=0)
            def skill(values):
                a,b,c,d = values.T
                return a/(a+b)+d/(c+d)-1
            draws = rng.integers(0,len(blocks),(20000,len(blocks)))
            boot = skill(blocks[draws].sum(axis=1))
            low, high = np.quantile(boot[np.isfinite(boot)], [.025,.975])
            result.append(dict(topic=topic, weighting=weighting, n_claims=len(g),
                n_articles=g.page_id.nunique(), n_blocks=len(blocks),
                tp=tp, fn=fn, fp=fp, tn=tn,
                forecast_up_share=(tp+fp)/(tp+fn+fp+tn),
                outcome_up_share=(tp+fn)/(tp+fn+fp+tn),
                outcome_up_given_forecast_up=tp/(tp+fp),
                outcome_up_given_forecast_down=fn/(fn+tn),
                true_skill=skill(blocks.sum(axis=0).reshape(1,4))[0], low=low, high=high,
                inference='Exploratory pointwise five-year block percentile interval; 20000 draws; no iid PT p-value'))
    pd.DataFrame(result).to_csv(OUT/'directional_association.csv', index=False)
    pd.DataFrame(block_rows).to_csv(OUT/'directional_blocks.csv', index=False)
    modern = json.loads((BASE/names[7]).read_text())['modern_design_weighted']
    assert np.isclose(modern['inclusion_fraction'], .7339192036699664)
    assert hashes == {n: hashlib.sha256((BASE/n).read_bytes()).hexdigest() for n in names}
    receipt = dict(input_hashes=hashes, model_calls=0, fitted_models=0,
                   original_inputs_unchanged=True, directional_bootstrap_seed=20261105,
                   code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   modern_reviewer1_weighted_inclusion=modern['inclusion_fraction'])
    (OUT/'revision_numeric_audit.json').write_text(json.dumps(receipt, indent=2)+'\n')
    for n in ['human_rescore_estimates.csv','human_agreement.csv','stated_horizon_topics.csv',
              'historical_scoring_composition.csv','directional_association.csv','directional_blocks.csv']:
        shutil.copyfile(OUT/n, SUPP/n)
    return receipt
