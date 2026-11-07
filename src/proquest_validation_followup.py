"""Offline validation follow-up; no manuscript edits, source prose, or service calls.

Preserves both human references. Source-span correspondences are candidates for
semantic matching, never automatic adjudication or a full recall denominator.
"""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import pandas as pd
from scipy import stats

import proquest_human_rescore as hr

BASE = Path('data/scored/proquest')
RECALL = BASE/'recall_215_20261025_v1/source_extraction_20261031/export_20261101/received'
FIELDS = ['topic', 'direction', 'price_direction', 'unemployment_direction',
          'horizon_months', 'confidence', 'voice', 'speaker_name', 'scope',
          'is_quoted_forecaster', 'current_state']
SEED = 20261107
REASON_CATEGORIES = {
    'current_or_past_conditions': ['present_conditions','present_or_past_conditions',
        'present_market_response','retrospective_market_explanation','retrospective_past_conditions',
        'present_causal_assessment','present_market_interpretation','present_vulnerability_assessment',
        'current_causal_explanation','current_conditions_only'],
    'uncommitted_or_unresolved_hypothetical': ['unresolved_hypothetical_scenario','conditional_policy_capacity'],
    'unadopted_policy_counterfactual': ['unadopted_policy_counterfactual'],
    'generic_or_nonfalsifiable': ['generic_relationship','general_nonfalsifiable_assertion',
        'nonfalsifiable_opportunity_statement','nonfalsifiable_non_economic_statement',
        'nonfalsifiable_political_optimism','generic_policy_argument','past_or_generic_causal_relationship'],
    'completed_period_or_retrospective_forecast': ['prediction_of_release_for_completed_period',
        'prediction_for_completed_period','retrospective_forecast_evaluation','retrospective_reprinted_forecast'],
    'single_company_or_investment_analysis': ['single_company_earnings_forecast',
        'single_company_investment_analysis','single_company_financial_outlook',
        'single_company_conditional_investment_analysis','single_company_investment_arithmetic'],
    'policy_action_advocacy_or_pledge': ['policy_action_prediction','policy_pledge_without_economic_forecast',
        'policy_advocacy'],
    'explicit_refusal_to_forecast': ['explicit_inability_to_forecast'],
    'non_economic_forecast': ['non_economic_forecast'],
    'performance_target_not_forecast': ['performance_target_not_forecast'],
}
REASON_MAP = {reason: category for category, reasons in REASON_CATEGORIES.items() for reason in reasons}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def category(reason):
    if reason not in REASON_MAP:
        raise ValueError('Unmapped saved reason code: '+str(reason))
    return REASON_MAP[reason]


def agreement(pairs, denominator=None):
    """Resolved-pair kappa; missing fields never receive agreement credit."""
    n = len(pairs)
    matches = sum(a == b for a, b in pairs)
    denominator = n if denominator is None else denominator
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    expected = sum(a[k]*b[k] for k in set(a)|set(b))/n**2 if n else None
    kappa = ((matches/n-expected)/(1-expected)
             if n and expected < 1 else None)
    return dict(denominator=denominator, resolved_pairs=n, matches=matches,
                agreement=matches/denominator if denominator else None,
                kappa_resolved=kappa, missing_or_uncertain=denominator-n)


def typed(value):
    return json.dumps(value, sort_keys=True)


def review_rows():
    r1 = hr.load_reviews()
    paired = json.loads((BASE/'reverify300_20261022/paired_comparison.json').read_text())
    r2 = json.loads((BASE/'reviewer2_300_v1/reviewer2_labels_frozen.json').read_text())
    by2 = {r['audit_id']: r for r in r2}
    by1 = {r['audit_id']: r for r in r1}
    assert len(by1) == len(by2) == 300 and set(by1) == set(by2)
    for r in paired:
        source = by1[r['audit_id']]
        r['exposure_batch'] = source['batch']
        r['reviewer1_label_exposure'] = 'visible' if source['batch']=='original100' else 'concealed_author_confirmed'
        assert by2[r['audit_id']]['decision'] == r['reviewer2_decision']
        for f in FIELDS:
            assert by2[r['audit_id']].get(f) == r['reviewer2'].get(f)
    alternate = deepcopy(r1)
    for r in alternate:
        saved = by2[r['audit_id']]
        r['decision'] = saved['decision']
        r['human'] = {k:saved.get(k) for k in FIELDS} if saved['decision']=='include' else None
    return r1, alternate, paired, by2


def agreement_tables(paired, out):
    output = []
    for frame in ['historical_1900_2010','modern_2011_2026']:
        full = [r for r in paired if r['sampling_frame']==frame]
        groups = [('all', full)] + [(batch,[r for r in full if r['exposure_batch']==batch])
                                    for batch in sorted({r['exposure_batch'] for r in full})]
        for batch, rows in groups:
            inclusion = [(r['reviewer1_decision'], r['reviewer2_decision']) for r in rows]
            output.append(dict(frame=frame, exposure_batch=batch, comparison='human1_vs_human2',
                               field='inclusion', support='all_candidates', **agreement(inclusion)))
            for comparison,left,right in [('machine_vs_human1','machine','reviewer1'),
                    ('machine_vs_human2','machine','reviewer2'),('human1_vs_human2','reviewer1','reviewer2')]:
                for field in FIELDS:
                    included = [r for r in rows if r[right+'_decision']=='include'
                                and (left=='machine' or r[left+'_decision']=='include')]
                    comparable = [r for r in included if not (field=='current_state' and
                                  'reviewer1' in [left,right] and r['reviewer1_current_state_incompatible'])]
                    resolved = [r for r in comparable if r[left].get(field) is not None
                                and r[right].get(field) is not None
                                and not ('reviewer2' in [left,right] and field in r['reviewer2_field_status'])]
                    pairs = [(typed(r[left][field]),typed(r[right][field])) for r in resolved]
                    output.append(dict(frame=frame, exposure_batch=batch, comparison=comparison,
                        field=field, support='joint_included' if left!='machine' else 'named_human_included',
                        incompatible_convention_excluded=len(included)-len(comparable),
                        **agreement(pairs,len(comparable))))
    pd.DataFrame(output).to_csv(out/'agreement_by_frame_batch.csv',index=False)


def exclusion_tables(paired, by2, out):
    rows=[]
    for r in paired:
        if 'exclude' not in [r['reviewer1_decision'],r['reviewer2_decision']]:
            continue
        saved = by2[r['audit_id']]
        code = saved['reason_code'] if saved['decision']=='exclude' else None
        rows.append(dict(audit_id=r['audit_id'],frame=r['sampling_frame'],
            reviewer1_decision=r['reviewer1_decision'],reviewer2_decision=r['reviewer2_decision'],
            saved_reason_code=code, category_code=category(code) if code else 'pending_source_review',
            reason_reference='reviewer2' if code else 'not_available',
            both_reviewers_exclude=r['reviewer1_decision']==r['reviewer2_decision']=='exclude',
            new_source_check_completed=False))
    table=pd.DataFrame(rows)
    assert len(table)==104 and table.saved_reason_code.notna().sum()==96
    table.to_csv(out/'exclusion_taxonomy_cases.csv',index=False)
    table.groupby(['frame','category_code','both_reviewers_exclude'],dropna=False).size().rename('n').reset_index().to_csv(out/'exclusion_taxonomy_counts.csv',index=False)
    pd.DataFrame([dict(saved_reason_code=k,category_code=v) for k,v in sorted(REASON_MAP.items())]).to_csv(out/'exclusion_reason_crosswalk.csv',index=False)


def span_correspondences(first, second):
    """Unique identical-source-span evidence, not assertion identity/adjudication.

    Requires article, hash AND offsets to agree; hash collisions caused by a
    repeated source span or compound claims are left unresolved.
    """
    def key(r):
        return (str(r['page_id']),r['quote_sha256'])
    a,b=defaultdict(list),defaultdict(list)
    for r in first:a[key(r)].append(r)
    for r in second:b[key(r)].append(r)
    pairs=[]
    for k in sorted(a.keys() & b.keys()):
        if len(a[k])==len(b[k])==1:
            x,y=a[k][0],b[k][0]
            if (int(x['start']),int(x['end']))==(int(y['source_start']),int(y['source_end'])):
                pairs.append((x,y))
    return pairs


def recall_matching(out):
    a=pd.read_csv(RECALL/'earlier_validations/original_validation.csv',dtype=str).fillna('')
    a=a[a.reference_group.eq('claims')].to_dict('records')
    b=pd.read_csv(RECALL/'categorical_claims.csv',dtype=str).fillna('').to_dict('records')
    pairs=span_correspondences(a,b)
    fields=['topic','change_type','direction','literal_direction','scope','horizon_support','horizon_months']
    rows=[]
    for x,y in pairs:
        row=dict(review_id=x['review_id'],page_id=x['page_id'],r1_candidate_id=x['candidate_id'],
                 r2_claim_id=y['claim_id'],quote_sha256=x['quote_sha256'],
                 source_start=x['start'],source_end=x['end'],
                 status='unique_exact_span_correspondence_not_semantically_adjudicated')
        row.update({f'r1_{f}':x[f] for f in fields});row.update({f'r2_{f}':y[f] for f in fields})
        row.update({f'{f}_agrees':x[f]==y[f] for f in fields})
        rows.append(row)
    pd.DataFrame(rows).to_csv(out/'recall_exact_span_correspondences.csv',index=False)
    used_a={(x['page_id'],x['candidate_id']) for x,_ in pairs};used_b={y['claim_id'] for _,y in pairs}
    unmatched=[dict(inventory='reviewer1',review_id=x['review_id'],page_id=x['page_id'],claim_id=x['candidate_id'],
                    source_start=x['start'],source_end=x['end'],quote_sha256=x['quote_sha256'],status='needs_source_matching')
               for x in a if (x['page_id'],x['candidate_id']) not in used_a]
    unmatched += [dict(inventory='reviewer2',review_id=y['review_id'],page_id=y['page_id'],claim_id=y['claim_id'],
                    source_start=y['source_start'],source_end=y['source_end'],quote_sha256=y['quote_sha256'],status='needs_source_matching')
                  for y in b if y['claim_id'] not in used_b]
    pd.DataFrame(unmatched).to_csv(out/'recall_unmatched_queue.csv',index=False)
    summary=dict(reviewer1_definite=543,reviewer2_definite=463,
        unique_exact_hash_and_offset_correspondences=len(pairs),
        unmatched_or_ambiguous_reviewer1=len(a)-len(pairs),
        unmatched_or_ambiguous_reviewer2=len(b)-len(pairs),
        matching_scope='source-span evidence only; no source semantics or new adjudication',
        full_reviewer2_pipeline_recall=None,human_recall_ceiling=None,
        reason='Remaining source assertions and pipeline links require semantic one-to-one matching in TDM; neither human inventory supplies an absolute recall ceiling.')
    write_json(out/'recall_matching_summary.json',summary)
    return summary


def clustered_direction_test(x,y,w,clusters):
    """WLS conditional-rate contrast with CR1 cluster covariance and t(G-1).

    One row per claim; calendar clusters hold articles/common outcome months
    jointly. Cross-block horizon dependence and historical selection remain.
    """
    x,y,w,clusters=map(np.asarray,(x,y,w,clusters))
    X=np.column_stack([np.ones(len(x)),x.astype(float)])
    if len(x)<=2 or len(np.unique(x))<2 or len(np.unique(clusters))<2:
        raise ValueError('Insufficient directional or cluster support')
    bread=np.linalg.inv(X.T@(w[:,None]*X))
    beta=bread@(X.T@(w*y));residual=y-X@beta
    score=X*(w*residual)[:,None]
    sums=np.array([score[clusters==c].sum(axis=0) for c in sorted(np.unique(clusters))])
    G=len(sums);cr1=G/(G-1)*(len(x)-1)/(len(x)-2)
    covariance=bread@(sums.T@sums)@bread*cr1
    se=np.sqrt(max(0.,covariance[1,1]));df=G-1
    test=beta[1]/se if se>0 else (0. if beta[1]==0 else np.inf)
    p=float(2*stats.t.sf(abs(test),df))
    critical=stats.t.ppf(.975,df)
    return dict(conditional_rise_difference=float(beta[1]),se_cluster=float(se),
        low=float(beta[1]-critical*se),high=float(beta[1]+critical*se),
        t_statistic=float(test),df=df,p_two_sided=p,n_clusters=G)


def directional_tests(out):
    scores=pd.read_csv(BASE/'descriptive/scored_claims.csv.gz',dtype={'record_id':str,'page_id':str})
    labels=pd.read_csv(BASE/'benchmark_interpretation_v2/matched_labels.csv.gz',dtype={'record_id':str})
    j=labels[labels.source_set.eq('verified')].merge(scores[['record_id','page_id','year','scorable']],on='record_id',validate='one_to_one')
    rows=[]
    for topic in ['markets','prices']:
        g=j[j.topic.eq(topic)&j.predicted_norm.isin(['improve','worsen','up','down'])&j.sign_only.isin(['improve','worsen','up','down'])].copy()
        x=g.predicted_norm.isin(['improve','up']).to_numpy();y=g.sign_only.isin(['improve','up']).to_numpy()
        for weighting in ['claim','article']:
            w=np.ones(len(g)) if weighting=='claim' else 1/g.groupby('page_id').page_id.transform('size').to_numpy()
            for years in [2,5,10]:
                result=clustered_direction_test(x,y,w,((g.year-1900)//years).to_numpy())
                rows.append(dict(topic=topic,weighting=weighting,block_years=years,
                                 n_claims=len(g),n_articles=g.page_id.nunique(),**result))
    table=pd.DataFrame(rows)
    # A visible post-hoc family: two topics x two weights x three block lengths.
    p=table.p_two_sided.to_numpy();order=np.argsort(p);adjusted=np.empty(len(p));running=0.
    for rank,index in enumerate(order):
        running=max(running,min(1.,(len(p)-rank)*p[index]));adjusted[index]=running
    table['holm_p_12_test_family']=adjusted
    table['inference']='Post hoc CR1 calendar-block covariance; t(G-1); local 12-test Holm family; conditional machine-label association'
    table.to_csv(out/'directional_cluster_tests.csv',index=False)
    # Preserve the existing band check as a verified separate-analysis table.
    bands=pd.read_csv(BASE/'benchmark_interpretation_v2/primary_comparisons.csv')
    bands=bands[bands.source_set.eq('verified')&bands.topic.isin(['prices','markets'])&bands.horizon_months.eq('all')&bands.rule.eq('original_fixed')]
    assert len(bands)==6 and bands.high.lt(0).all()
    bands.to_csv(out/'verified_price_market_band_checks.csv',index=False)


def new_modern_sample(prior,frame_counts,seed=SEED):
    """Fixed n_h, SRS without replacement within each remaining year stratum."""
    years=sorted(frame_counts)
    allocation={y:6 for y in years}
    # Four extra slots go to largest strata using counts alone, before new review.
    for y in sorted(years,key=lambda y:(-len(frame_counts[y]),y))[:4]:allocation[y]+=1
    rng=np.random.default_rng(seed);selected=[]
    for y in years:
        pool=sorted(set(frame_counts[y])-set(prior))
        take=sorted(rng.choice(pool,size=allocation[y],replace=False).tolist())
        n0=len(set(frame_counts[y])&set(prior));N=len(frame_counts[y])
        selected.extend(dict(audit_id=a,year=int(y),frame_n=N,prior_review_n=n0,
            additional_review_n=allocation[y],conditional_new_inclusion_probability=allocation[y]/len(pool),
            combined_inclusion_probability=(n0+allocation[y])/N) for a in take)
    assert len(selected)==100 and not ({r['audit_id'] for r in selected}&set(prior))
    return selected


def prepare_queues(paired,out):
    disagreement=[]
    for r in paired:
        if r['reviewer1_decision']!=r['reviewer2_decision']:
            disagreement.append(dict(audit_id=r['audit_id'],frame=r['sampling_frame'],
                reviewer1_decision=r['reviewer1_decision'],reviewer2_decision=r['reviewer2_decision'],
                adjudication_decision='',adjudicator='',status='pending_human_adjudication'))
    assert len(disagreement)==25
    pd.DataFrame(disagreement).to_csv(out/'inclusion_disagreements_pending.csv',index=False)
    # Candidate selections use labels/lineage only, never outcomes.
    scores=pd.read_csv(BASE/'descriptive/scored_claims.csv.gz',dtype={'record_id':str,'page_id':str})
    pool=scores[scores.scorable & scores.topic.eq('prices') & scores.predicted_norm.eq('down')].sort_values('record_id')
    assert len(pool)==8397
    sample=pool.sample(30,random_state=SEED).sort_values('record_id')
    addresses=[]
    export_hashes={}
    for r in sample.itertuples():
        year,line=r.record_id.split(':');path=Path(f'data/proquest/verified/pred_proquest_economy_{year}.export.jsonl')
        export_hashes.setdefault(str(path),sha(path))
        addresses.append(dict(audit_id='verified:'+r.record_id,source_path=str(path),source_line=int(line),
            source_sha256=export_hashes[str(path)],page_id=r.page_id,date=r.date,
            target_category='',down_meaning='',scope_code='',horizon_support='',reviewer='',status='pending_source_review'))
    pd.DataFrame(addresses).to_csv(out/'prices_down_30_pending.csv',index=False)
    prior={r['audit_id'] for r in paired if r['sampling_frame']=='modern_2011_2026'}
    counts={};all_records={}
    for p in sorted((Path('data/proquest/modern/20261020/verified')).glob('*.jsonl')):
        year=p.name.split('_')[-1].split('.')[0];records=[]
        export_hashes[str(p)]=sha(p)
        for line,text in enumerate(p.read_text().splitlines(),1):
            row=json.loads(text)
            if row.get('no_predictions'):continue
            a=f'verified:{year}:{line}';records.append(a)
            all_records[a]=dict(source_path=str(p),source_line=line,source_sha256=export_hashes[str(p)],
                                page_id=str(row['page_id']),date=row['date'])
        counts[year]=records
    additional=new_modern_sample(prior,counts)
    for r in additional:r.update(all_records[r['audit_id']],status='pending_human_review')
    pd.DataFrame(additional).to_csv(out/'modern_additional100_sample.csv',index=False)
    write_json(out/'source_retrieval_addresses.json',dict(
        existing300=[dict(audit_id=r['audit_id'],**{k:v for k,v in r['source_metadata'].items() if k!='audit_id'}) for r in paired],
        prices_down30=addresses,modern_additional100=additional))
    return dict(inclusion_disagreements=25,prices_down_frame=8397,prices_down_selected=30,
                new_modern_selected=100,new_modern_reviewed=0,consensus_decisions_completed=0,
                prices_source_checks_completed=0),export_hashes


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=BASE/'validation_followup_20261107')
    args=parser.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=False)
    # Written before calculations; this is post hoc, not a fresh holdout.
    write_json(out/'specification.json',dict(date='2026-11-07',seed=SEED,post_hoc=True,
        reviewers_separate=True,unchanged_scoring_rules=True,
        primary_frames=hr.SPEC['frames'],human_rescore_methods=hr.SPEC,
        new_directional_test='WLS binary conditional-rate contrast; CR1 calendar blocks 2/5/10 years, t(G-1), Holm family of 12; five-year primary interpretation',
        new_modern_sampling='100 additional candidates from retained annual frame, fixed 6 per year plus one extra in four largest count-only strata; prior 50 excluded; all labels initially blank',
        price_sampling='SRS30 from 8397 historical scored prices-down candidates; labels and lineage only; no outcomes used for selection',
        recall_matching='Only unique source hash AND offsets used to form candidate correspondences, never automatic semantic adjudication',
        paper_changes=False,service_calls=0))
    protected=[p for directory in ['Sol_paper','paper'] for p in Path(directory).rglob('*') if p.is_file() and '.DS_Store' not in p.name]
    protected += [Path('output/pdf/Sol_paper.pdf')]
    preserved={str(p):sha(p) for p in protected}
    inputs=[BASE/'reverify300_20261022/paired_comparison.json',BASE/'reviewer2_300_v1/reviewer2_labels_frozen.json',
            BASE/'human_rescore_v1/estimates.csv',RECALL/'categorical_claims.csv',RECALL/'earlier_validations/original_validation.csv']
    input_hashes={str(p):sha(p) for p in inputs}
    first,second,paired,by2=review_rows();input_hashes.update(hr.attach_exports(first));hr.attach_exports(second)
    scorers={'historical':hr.Scorer(hr.HISTORICAL_REFERENCE),'modern':hr.Scorer(hr.MODERN/'reference',hr.AS_OF)}
    frames={};checks={}
    frames['historical'],checks['historical']=hr.historical_frame(scorers['historical'])
    frames['modern'],checks['modern']=hr.modern_frame(scorers['modern'])
    tables=[];scored_primary=[]
    for reviewer,rows in [('reviewer1',first),('reviewer2',second)]:
        for variant in hr.VARIANTS:
            for frame in ['historical','modern']:
                if frame=='modern' and variant['name'] not in hr.MODERN_VARIANTS:continue
                table,reviewed=hr.run_variant(variant,frames[frame],rows,scorers,frame)
                table.insert(0,'reviewer',reviewer);tables.append(table)
                if variant['name']=='primary':
                    reviewed.insert(0,'reviewer',reviewer);scored_primary.append(reviewed)
    estimates=pd.concat(tables,ignore_index=True)
    original=pd.read_csv(BASE/'human_rescore_v1/estimates.csv')
    reproduce=estimates[estimates.reviewer.eq('reviewer1')].reset_index(drop=True)
    keys=['frame','variant','estimator','estimand']
    for col in keys:assert reproduce[col].tolist()==original[col].tolist()
    for col in ['estimate','se','low','high']:
        assert np.allclose(reproduce[col].to_numpy(float),original[col].to_numpy(float),equal_nan=True),col
    estimates.to_csv(out/'rescore_both_reviewers_estimates.csv',index=False)
    primary=pd.concat(scored_primary,ignore_index=True)
    primary.to_csv(out/'rescore_both_reviewers_claims.csv',index=False)
    agreement_tables(paired,out);exclusion_tables(paired,by2,out)
    recall=recall_matching(out);directional_tests(out)
    queues,source_hashes=prepare_queues(paired,out);input_hashes.update(source_hashes)
    assert all(sha(p)==digest for p,digest in input_hashes.items())
    assert all(sha(p)==digest for p,digest in preserved.items())
    result=dict(date='2026-11-07',input_hashes=input_hashes,protected_paper_hashes=preserved,
        paper_unchanged=True,frame_checks=checks,reviewer1_all_estimates_reproduced=True,
        recall=recall,queues=queues,original_labels_unchanged=True,
        environment=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__),
        code_sha256=sha(__file__),service_calls=0,
        source_work_status='Not performed: computer-control startup failed and no ProQuest connector was found',
        new_human_review_status='Not performed; pending actual human annotation/adjudication')
    write_json(out/'audit.json',result)
    key=estimates[estimates.variant.eq('primary')&estimates.estimator.isin(['human_sample_only','dsl'])]
    print(key[['reviewer','frame','estimator','estimand','estimate','low','high']].round(4).to_string(index=False))
    print('Saved:',out)


if __name__=='__main__':main()
