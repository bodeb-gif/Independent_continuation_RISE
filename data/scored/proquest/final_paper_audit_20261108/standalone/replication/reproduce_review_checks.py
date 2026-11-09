"""Verify review exhibits and reproduce block-t intervals/three-category scores.
Run inside the extracted Online Resource 2 directory. No network or model calls.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats
base=Path(__file__).resolve().parent
blocks=pd.read_csv(base/'review_economic_block_totals.csv')
expected=pd.read_csv(base/'review_block_t_sensitivity.csv')
for (topic,years),g in blocks.groupby(['topic','block_years']):
    point=g.gap_total.sum()/g.weight.sum();G=len(g)
    assert abs(g.score.sum())<1e-7
    se=np.sqrt(G/(G-1)*(g.score**2).sum())/g.weight.sum()
    critical=stats.t.ppf(1-.05/(2*15),G-1)
    e=expected[(expected.topic==topic)&(expected.block_years==years)].iloc[0]
    assert np.allclose([point,se,point-critical*se,point+critical*se],[e.estimate,e.se,e.low,e.high])
for r in json.loads((base/'review_three_category_skill.json').read_text()):
    p=np.asarray(r['cells']);p/=p.sum();f=p.sum(axis=1);o=p.sum(axis=0)
    assert np.isclose((np.trace(p)-f@o)/(1-o@o),r['peirce'])
f=pd.read_csv(base/'review_field_agreement.csv')
assert (f.matches<=f.resolved).all() and (f.resolved<=f.n).all()
assert np.allclose(f.agreement,f.matches/f.n)
wf=pd.read_csv(base/'review_interpretation_waterfall.csv')
for stage,g in wf.groupby('stage'):
    assert g['count'].sum()==532
    assert int(g.loc[g.first_failure.eq('supported'),'count'].iloc[0])=={'raw':91,'verified':80}[stage]
coverage=pd.read_csv(base/'review_historical_coverage.csv')
assert coverage.verified_candidates.sum()==274070
assert coverage.scored_candidates.sum()==175855
assert coverage.reviewed_candidates.sum()==250
p=pd.read_csv(base/'review_precision_planning.csv')
assert np.array_equal(p.illustrative_n,np.ceil(p.current_n*(1.96*p.current_se/.05)**2))
# Reproduce the coverage figure from the exact released populations.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
fig,axes=plt.subplots(1,2,figsize=(6.5,2.7),layout='constrained',gridspec_kw={'width_ratios':[1.5,1]})
x=np.arange(len(coverage));labels=[str(i) if i in [1900,1940,1980,2010] else '' for i in coverage.decade]
axes[0].bar(x-.18,coverage.verified_candidates/1000,.36,label='Retained',color='#163d50')
axes[0].bar(x+.18,coverage.scored_candidates/1000,.36,label='Scored',color='#a9bdc5')
axes[0].set(xticks=x,xticklabels=labels,ylabel='Candidates (thousands)',xlabel='Decade start');axes[0].legend(frameon=False,fontsize=8)
axes[1].bar(x,coverage.reviewed_candidates,color='#163d50');axes[1].set(xticks=x,xticklabels=labels,ylabel='Reviewed candidates',xlabel='Decade start')
out=base/'reproduced_figures';out.mkdir(exist_ok=True)
fig.savefig(out/'historical_coverage.pdf');plt.close(fig)
print('Verified all 15 block-t intervals, three-category scores, field tables, interpretation decomposition, era counts and planning arithmetic; reproduced coverage figure.')
