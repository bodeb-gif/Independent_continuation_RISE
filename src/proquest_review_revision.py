"""Exploratory methodological checks prompted by the November 7 review.

Source exports and original labels remain unchanged. Power tuning is a finite-
frame, design-aware estimating-equation sensitivity inspired by PPI++; it is
reported alongside both original estimators, never selected by result sign.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

import proquest_human_rescore as hr
import proquest_validation_followup as vf
import proquest_recall_compare as rc

BASE=Path('data/scored/proquest')
OUT=BASE/'review_revision_20261107'
PAIRED=BASE/'reverify300_20261022/paired_comparison.json'
RECALL=BASE/'recall_215_20261025_v1/source_extraction_20261031/export_20261101/received/earlier_validations/comparison/proquest_recall215_comparison_20261027.json'
SEED=20261107


def save(name, value):
    if isinstance(value,pd.DataFrame):value.to_csv(OUT/name,index=False)
    else:(OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def moments(frame, reviewed, sizes):
    frame=frame.assign(D=frame.Y-frame.B)
    reviewed=reviewed.assign(D=reviewed.Y-reviewed.B,mD=reviewed.mY-reviewed.mB)
    return frame,reviewed


def design_cov(u,v,strata,sizes):
    total=0.
    for s in sizes:
        mask=np.asarray(strata)==s;N,n=sizes[s]
        total+=N*N*(1-n/N)/n*np.cov(np.asarray(u)[mask],np.asarray(v)[mask],ddof=1)[0,1]
    return float(total)


def tuned_ratio(frame, reviewed, sizes, x='D', coefficient=None):
    """Scalar ratio score a*(X-theta*G); finite-population machine totals known.

    The optimal coefficient is estimated from design-weighted score covariance
    and the *known full-frame* predictor-score variance, clipped to [0,1].
    Estimated-coefficient uncertainty is second order asymptotically; these
    plug-in normal intervals make no finite-sample efficiency guarantee.
    """
    frame,reviewed=moments(frame,reviewed,sizes)
    a=reviewed.a.to_numpy(float);strata=reviewed.stratum.to_numpy()
    d=np.array([sizes[s][0]/sizes[s][1] for s in strata])
    hg=a*reviewed.G.to_numpy(float);hx=a*reviewed[x].to_numpy(float)
    mg=a*reviewed.mG.to_numpy(float);mx=a*reviewed['m'+x].to_numpy(float)
    HG=float(d@hg);HX=float(d@hx)
    deltaG=float((frame.a*frame.G).sum()-d@mg)
    deltaX=float((frame.a*frame[x]).sum()-d@mx)
    if HG<=0:raise ValueError('No estimated eligible population')
    max_lam=1. if deltaG>=0 else min(1.,(HG/-deltaG)*(1-1e-9))
    def evaluate(lam):
        denominator=HG+lam*deltaG
        if denominator<=0:raise ValueError('Nonpositive corrected eligibility denominator')
        theta=(HX+lam*deltaX)/denominator
        u=hx-theta*hg;v=mx-theta*mg
        var=design_cov(u-lam*v,u-lam*v,strata,sizes)/denominator**2
        return theta,float(np.sqrt(max(0.,var))),u,v,denominator
    if coefficient is None:
        def optimal(lam):
            theta,_,u,v,_=evaluate(lam);Vp=0.
            for s,(N,n) in sizes.items():
                f=frame[frame.stratum.eq(s)]
                pred=(f.a*(f[x]-theta*f.G)).to_numpy(float)
                Vp+=N*N*(1-n/N)/n*np.var(pred,ddof=1)
            cov=design_cov(u,v,strata,sizes)
            return float(np.clip(cov/Vp if Vp>1e-20 else 0.,0.,max_lam))
        f=lambda lam:lam-optimal(lam)
        lam=float(optimize.brentq(f,0.,max_lam,xtol=1e-12))
    else:
        lam=float(coefficient)
        if not 0<=lam<=max_lam:raise ValueError('Invalid tuning coefficient')
    theta,se,u,v,denominator=evaluate(lam)
    return dict(estimate=theta,se=se,low=theta-1.96*se,high=theta+1.96*se,
                coefficient=lam,estimated_eligible_total=denominator,
                human_machine_score_correlation=float(np.corrcoef(u,v)[0,1]) if np.std(v)>0 and np.std(u)>0 else None)


def paired_bootstrap(reviewed,sizes,reps=50000,seed=SEED):
    """Whole reviewed rows sampled jointly within year; eligibility may vary."""
    rng=np.random.default_rng(seed);D=np.zeros(reps);G=np.zeros(reps)
    d0=g0=0.;discordances=Counter();eligible_weights=[]
    for s,(N,n) in sizes.items():
        g=reviewed[reviewed.stratum.eq(s)];assert len(g)==n
        weights=g.a.to_numpy(float)*N/n
        y=g.G.to_numpy(float);z=(g.Y-g.B).to_numpy(float)
        indices=rng.integers(0,n,size=(reps,n))
        D+=(weights*z)[indices].sum(axis=1);G+=(weights*y)[indices].sum(axis=1)
        d0+=float(weights@z);g0+=float(weights@y)
        discordances.update(map(int,z[y==1]));eligible_weights.extend(weights[y==1])
    valid=G>0;values=D[valid]/G[valid];lo,hi=np.quantile(values,[.025,.975])
    ew=np.asarray(eligible_weights)
    return dict(estimate=d0/g0,bootstrap_low=float(lo),bootstrap_high=float(hi),
                replicates=reps,nonpositive_denominator_draws=int((~valid).sum()),
                n_eligible=int(len(ew)),effective_eligible_n=float(ew.sum()**2/(ew@ew)),
                paired_discordance_counts={str(k):int(v) for k,v in sorted(discordances.items())},
                note='Exploratory within-year paired percentile bootstrap; tiny strata and unobserved discordance patterns limit coverage; finite-population correction omitted.')


def field_tables(paired):
    rows=[]
    fields=['topic','direction','horizon_months','scope','confidence','voice',
            'price_direction','unemployment_direction','is_quoted_forecaster','speaker_name','current_state']
    for frame in ['historical_1900_2010','modern_2011_2026']:
        allrows=[r for r in paired if r['sampling_frame']==frame]
        for exposure,group in [('all',allrows),('visible',[r for r in allrows if r['reviewer1_label_exposure']=='visible']),('concealed',[r for r in allrows if r['reviewer1_label_exposure']!='visible'])]:
            if not group:continue
            for support in ['reviewer_specific','both_include']:
                for comparison,left,right in [('machine_human1','machine','reviewer1'),('machine_human2','machine','reviewer2'),('human1_human2','reviewer1','reviewer2')]:
                    selected=[r for r in group if r[right+'_decision']=='include' and
                              (left=='machine' or r[left+'_decision']=='include') and
                              (support!='both_include' or r['reviewer1_decision']==r['reviewer2_decision']=='include')]
                    for field in fields:
                        matches=resolved=0
                        for r in selected:
                            invalid=(field=='current_state' and 'reviewer1' in [left,right] and r['reviewer1_current_state_incompatible']) or ('reviewer2' in [left,right] and field in r['reviewer2_field_status'])
                            a=r[left].get(field);b=r[right].get(field)
                            if invalid or a is None or b is None:continue
                            resolved+=1;matches+=vf.typed(a)==vf.typed(b)
                        rows.append(dict(frame=frame,exposure=exposure,support=support,comparison=comparison,field=field,n=len(selected),resolved=resolved,matches=matches,agreement=matches/len(selected) if selected else None))
    return pd.DataFrame(rows)


def era_tables(paired):
    rows=[];fisher=[]
    h=[r for r in paired if r['sampling_frame']=='historical_1900_2010']
    for era,group in [('1900_1969',[r for r in h if int(r['publication_date'][:4])<1970]),('1970_2010',[r for r in h if int(r['publication_date'][:4])>=1970])]:
        for reviewer in ['reviewer1','reviewer2']:
            for stage in ['before','after']:
                g=[r for r in group if stage=='before' or r['new_keep'] is not False]
                c=Counter(r[reviewer+'_decision'] for r in g)
                rows.append(dict(era=era,reviewer=reviewer,stage=stage,n=len(g),include=c['include'],exclude=c['exclude'],unclear=c['unclear'],precision=c['include']/len(g),original_n=len(group),dropped=sum(r['new_keep'] is False for r in group),drop_rate=sum(r['new_keep'] is False for r in group)/len(group)))
    for reviewer in ['reviewer1','reviewer2']:
        for stage in ['before','after']:
            cells=[r for r in rows if r['reviewer']==reviewer and r['stage']==stage]
            table=[[r['include'],r['n']-r['include']] for r in cells]
            result=stats.fisher_exact(table)
            fisher.append(dict(reviewer=reviewer,stage=stage,p_unadjusted=float(result.pvalue),odds_ratio=float(result.statistic),status='Exploratory era contrast, no causal or project-wide significance claim'))
    return pd.DataFrame(rows),pd.DataFrame(fisher)


def interpretation_tables():
    d=json.loads(RECALL.read_text());articles=[a for a in d['articles'] if a['raw_present'] and a['verified_present']]
    waterfall=[];failures=[]
    for stage in ['raw','verified']:
        n=det=supported=0;first=Counter();overlap=Counter();statuses={f:Counter() for f in rc.FIELDS}
        for a in articles:
            for c in a['claims']:
                n+=1;e=c[stage]
                if e['candidate_id'] is None:first['undetected']+=1;continue
                det+=1;bad=[]
                for f in rc.FIELDS:
                    if f=='condition' and c['unconditional']:continue
                    grade=e['field_validity'].get(f,'not_assessable');statuses[f][grade]+=1
                    if grade!='correct':bad.append(f);overlap[f]+=1
                if not bad:supported+=1;first['supported']+=1
                else:first[bad[0]]+=1
        assert n==532 and sum(first.values())==532
        assert (det,supported)==({'raw':(340,91),'verified':(273,80)}[stage])
        for category in ['undetected',*rc.FIELDS,'supported']:
            waterfall.append(dict(stage=stage,first_failure=category,count=first[category],reference_n=n,detected_n=det,failure_order='target,direction,scope,horizon,condition; ordered diagnostic, not causal attribution'))
        for f in rc.FIELDS:
            failures.append(dict(stage=stage,field=f,detected_n=det,applicable_n=sum(statuses[f].values()),incorrect=statuses[f]['incorrect'],unclear=statuses[f]['unclear'],not_assessable=statuses[f]['not_assessable'],correct=statuses[f]['correct'],any_failure=overlap[f]))
    return pd.DataFrame(waterfall),pd.DataFrame(failures)


def peirce_score(cells):
    """Multicategory Peirce score; rows forecast, columns observed."""
    p=np.asarray(cells,dtype=float)
    if p.shape!=(3,3) or (p<0).any() or p.sum()<=0:raise ValueError('Invalid contingency table')
    p=p/p.sum();f=p.sum(axis=1);o=p.sum(axis=0)
    return float((np.trace(p)-f@o)/(1-o@o)) if 1-o@o>1e-12 else None


def economic_diagnostics(h):
    """Existing machine interpretation, unchanged outcome/support, no predictors."""
    rows=[];blocks=[];skills=[]
    mapping={'up':0,'improve':0,'flat':1,'stable':1,'no_change':1,'down':2,'worsen':2}
    for topic,g in [('all_topics',h)]+list(h.groupby('topic')):
        g=g.copy();w=1/g.groupby('page_id').page_id.transform('size').to_numpy()
        d=(g.hit-g.fixed_baseline_hit).to_numpy(float);theta=float(w@d/w.sum())
        for years in [2,5,10]:
            group=(g.year.to_numpy()-1900)//years
            ag=pd.DataFrame({'block':group,'score':w*(d-theta),'weight':w,'gap_total':w*d}).groupby('block').sum()
            G=len(ag);se=float(np.sqrt(G/(G-1)*(ag.score**2).sum())/w.sum())
            critical=float(stats.t.ppf(1-.05/(2*15),G-1))
            rows.append(dict(topic=topic,block_years=years,n_claims=len(g),n_articles=g.page_id.nunique(),n_blocks=G,estimate=theta,se=se,low=theta-critical*se,high=theta+critical*se,method='CR1 nonoverlapping calendar-block score variance; t_(blocks-1); Bonferroni family=15; exploratory'))
            for block,r in ag.iterrows():blocks.append(dict(topic=topic,block_years=years,block_start=1900+int(block)*years,**r.to_dict()))
        pred=g.predicted_norm.map(mapping);actual=g.realized.map(mapping)
        # A falling unemployment rate means improving economic conditions.
        # Harmonize this orientation before pooling economic topics.
        employment=g.topic.eq('employment')
        for labels,codes in [(g.predicted_norm,pred),(g.realized,actual)]:
            codes.loc[employment & labels.eq('down')]=0
            codes.loc[employment & labels.eq('up')]=2
        assert pred.notna().all() and actual.notna().all()
        cells=np.zeros((3,3));np.add.at(cells,(pred.to_numpy(int),actual.to_numpy(int)),w)
        skills.append(dict(period='historical',topic=topic,n_claims=len(g),n_articles=g.page_id.nunique(),peirce=peirce_score(cells),weighting='equal article within population',cells=cells.tolist()))
    save('block_t_sensitivity.csv',pd.DataFrame(rows));save('economic_block_totals.csv',pd.DataFrame(blocks));save('three_category_skill.json',skills)
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    r1,r2,paired,_=vf.review_rows()
    save('field_agreement.csv',field_tables(paired));era,fisher=era_tables(paired);save('era_precision.csv',era);save('era_fisher.csv',fisher)
    wf,failures=interpretation_tables();save('interpretation_waterfall.csv',wf);save('interpretation_failures.csv',failures)
    h=pd.read_csv(hr.HISTORICAL_SCORES,dtype={'record_id':str,'page_id':str},low_memory=False)
    h=h[h.scorable].copy();assert len(h)==175855
    economic_diagnostics(h)
    inventory=json.loads((BASE/'inventory.json').read_text())['verified']['claims_by_decade']
    reviews=Counter(int(r['publication_date'][:4])//10*10 for r in paired if r['sampling_frame']=='historical_1900_2010')
    save('historical_coverage.csv',pd.DataFrame([dict(decade=int(k),verified_candidates=v,scored_candidates=int(h.decade.eq(int(k)).sum()),reviewed_candidates=reviews[int(k)]) for k,v in inventory.items()]))
    pilot={r['audit_id'].removeprefix('verified:') for r in json.loads(hr.PILOT.read_text())['records']}
    hf=h[~h.record_id.isin(pilot)].copy();assert len(hf)==175843
    frame=hf.assign(G=1.,Y=hf.hit,B=hf.fixed_baseline_hit,a=1.,stratum='historical')[['record_id','stratum','a','G','Y','B']]
    frame.groupby(['Y','B']).size().rename('count').reset_index().to_csv(OUT/'historical_frame_cells.csv',index=False)
    reviewed=pd.read_csv(BASE/'validation_followup_20261107/rescore_both_reviewers_claims.csv',dtype={'record_id':str,'stratum':str})
    estimates=[];planning=[];replication=[]
    for reviewer in ['reviewer1','reviewer2']:
        g=reviewed[reviewed.reviewer.eq(reviewer)&reviewed.frame.eq('historical')].reset_index(drop=True)
        sizes={'historical':(len(frame),len(g))}
        old=hr.design_estimates(frame,g,sizes)
        for x,label in [('Y','accuracy'),('B','baseline_accuracy'),('D','gap_vs_fixed_baseline')]:
            for estimator,coefficient in [('human_sample_only',0.),('dsl',1.),('power_tuned',None)]:
                result=tuned_ratio(frame,g,sizes,x,coefficient)
                if coefficient is not None:
                    row=old[old.estimator.eq(estimator)&old.estimand.eq(label)].iloc[0]
                    assert abs(result['estimate']-row.estimate)<1e-12 and abs(result['se']-row.se)<1e-12
                estimates.append(dict(reviewer=reviewer,estimand=label,estimator=estimator,n_reviewed=len(g),n_eligible=int(g.G.sum()),**result))
                if x=='D':planning.append(dict(reviewer=reviewer,estimator=estimator,current_n=len(g),current_se=result['se'],target_halfwidth_pp=5.,illustrative_n=int(np.ceil(len(g)*(1.96*result['se']/.05)**2)),assumptions='Current composition, eligibility and surrogate quality fixed; approximate n^-1/2 scaling; excludes reviewer error and historical generalization'))
        replication.append(g)
    save('historical_estimators.csv',pd.DataFrame(estimates));save('precision_planning.csv',pd.DataFrame(planning))
    # Source-free census moments suffice to reproduce all tuning coefficients.
    frame.assign(D=frame.Y-frame.B).groupby('stratum')[['a','G','Y','B','D']].agg(['sum','var']).to_csv(OUT/'historical_frame_moments.csv')
    boots=[]
    for reviewer in ['reviewer1','reviewer2']:
        g=reviewed[reviewed.reviewer.eq(reviewer)&reviewed.frame.eq('modern')].reset_index(drop=True)
        manifest=json.loads((hr.REVIEW2/'manifest.json').read_text())['strata']
        sizes={str(s):(int(manifest[str(s)]['frame_n']),int(n)) for s,n in g.stratum.value_counts().items()}
        boots.append(dict(sample='original50',response=reviewer,**paired_bootstrap(g,sizes)))
    fresh=pd.read_csv(BASE/'validation_completion_20261107/fresh_human_analysis/reviewed_rescored.csv',dtype={'stratum':str})
    tasks=json.loads((BASE/'validation_followup_20261107/tdm_workpack/workpack.json').read_text())['tasks']['modern']
    Ns={str(t['year']):int(t['frame_n'])-int(t['prior_review_n']) for t in tasks}
    for response in ['a','b']:
        g=fresh[fresh.response_set.eq(response)].reset_index(drop=True)
        sizes={str(s):(Ns[str(s)],int(n)) for s,n in g.stratum.value_counts().items()}
        boots.append(dict(sample='additional100',response=response,**paired_bootstrap(g,sizes)))
    save('modern_interval_diagnostics.json',boots)
    pd.concat(replication).to_csv(OUT/'historical_review_scores.csv',index=False)
    frame.groupby('stratum')[['a','G','Y','B']].sum().to_csv(OUT/'historical_frame_totals.csv')
    save('numeric_audit.json',dict(source_exports_unchanged=True,original_historical_estimators_reproduced=True,no_forecasting_model_fits=True,code_sha256=hr.digest(__file__),input_sha256={str(p):hr.digest(p) for p in [PAIRED,RECALL,hr.HISTORICAL_SCORES,hr.PILOT,BASE/'validation_followup_20261107/rescore_both_reviewers_claims.csv',BASE/'validation_completion_20261107/fresh_human_analysis/reviewed_rescored.csv']}))
    print(pd.DataFrame(estimates).query("estimand=='gap_vs_fixed_baseline'").to_string(index=False));print(era.to_string(index=False));print(failures.to_string(index=False));print(json.dumps(boots,indent=2))


if __name__=='__main__':main()
