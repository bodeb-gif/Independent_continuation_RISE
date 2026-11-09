"""Audit displayed LaTeX numbers against the frozen source-free numerical tables."""
from pathlib import Path
import re,json
import numpy as np
import pandas as pd
W=Path(__file__).resolve().parent
P=W.parents[3]/'Sol_paper'
S=P/'supplementary'
main=(P/'main.tex').read_text()+'\n'+(P/'review_agreement_tables.tex').read_text()+'\n'+(P/'review_estimator_table.tex').read_text()
supp=(S/'additional_comparisons.tex').read_text()
checks=[]
def table(source,label):
 for t in re.findall(r'\\begin\{table\}.*?\\end\{table\}',source,re.S):
  if r'\label{'+label+'}' in t:return t
 raise AssertionError(label)
def values(t,label):
 line=next(line for line in t.splitlines() if line.startswith(label+' &'))
 return [float(x.replace(',','')) for x in re.findall(r'[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?',line.split(' &',1)[1])]
def check(name,actual,expected,digits=None):
 if digits is not None:expected=[round(float(x),digits) for x in expected]
 assert len(actual)==len(expected) and np.allclose(actual,expected,atol=1e-10,rtol=0),(name,actual,expected)
 checks.append({'check':name,'displayed':actual,'expected':[float(x) for x in expected]})
def csv(name):return pd.read_csv(S/name)
t=table(main,'tab:precision');h=csv('verification_effects.csv').set_index('scenario');m=csv('modern_verification_effects.csv').set_index('reviewer')
rs=[h.loc['reviewer1_unclear_false'],h.loc['reviewer2'],m.loc['reviewer1'],m.loc['reviewer2']]
for label,num,den in [('Accepted before','valid_before','n'),('Accepted after','valid_after','kept')]:check(label,values(t,label),[float(r[k]) for r in rs for k in [num,den]])
for label,key in [('Precision before','precision_before'),('Precision after','precision_after'),('Gain, percentage points','precision_gain'),('Accepted retention','valid_retention')]:check(label,values(t,label),[100*r[key] for r in rs],1)
for label,key in [('Invalid removed','invalid_removed'),('Accepted lost','valid_lost')]:check(label,values(t,label),[float(r[key]) for r in rs])
check('Precision gain intervals',values(t,'95\\% interval for gain'),[100*r[k] for r in rs[:2] for k in ['precision_gain_low','precision_gain_high']],1)
t=table(main,'tab:employment');b=csv('employment_bands.csv').set_index('regime');a=csv('labor_targets.csv').set_index('variant')
for label,r in [('Original unemployment band',b.loc['original']),('Duration-scaled band',b.loc['duration_scaled']),('Unemployment sign only',b.loc['sign_only']),('Payroll employment sign only',a.loc['alternative_sign'])]:check(label,values(t,label),[100*r[k] for k in ['hit_rate','fixed_baseline','gap_vs_fixed','low','high']],1)
t=table(main,'tab:topics');a=csv('topic_estimates.csv').set_index('topic');b=csv('topic_adjusted_intervals.csv').query('block_years==5').set_index('topic')
labels=[('Business','general_business'),('Markets','markets'),('Prices','prices'),('Employment','employment'),('All topics','all_topics')]
for label,key in labels:check('Historical '+label,values(t,label),[100*a.loc[key,k] for k in ['hit_rate','fixed_baseline','gap_vs_fixed']]+[100*b.loc[key,k] for k in ['low','high']],1)
t=table(main,'tab:humanbenchmark');d=csv('review_field_agreement.csv');d=d[(d.frame=='historical_1900_2010')&(d.exposure=='all')&(d.support=='both_include')]
for label,key in [('Topic','topic'),('Direction','direction'),('Horizon','horizon_months'),('Scope','scope')]:
 x=d[d.field==key].set_index('comparison');check('Human field '+label,values(t,label),[float(x.loc[c,k]) for c in ['machine_human1','machine_human2','human1_human2'] for k in ['matches','n']])
t=table(main,'tab:humanrescore');d=csv('review_historical_estimators.csv').query("estimand=='gap_vs_fixed_baseline'")
for line in t.splitlines():
 if not re.match('[12] &',line):continue
 c=line.split('&');reviewer='reviewer'+c[0].strip();est={'Human only':'human_sample_only','Full DSL':'dsl','Power tuned':'power_tuned'}[c[1].strip()];r=d[(d.reviewer==reviewer)&(d.estimator==est)].iloc[0]
 actual=[float(x) for x in re.findall(r'[-+]?\d+(?:\.\d+)?','&'.join(c[2:]))]
 check(reviewer+' '+est,actual,[round(r.coefficient,3),round(100*r.estimate,1),round(100*r.low,1),round(100*r.high,1)])
t=table(supp,'tab:modern');d=csv('modern_economic_comparisons.csv').set_index('topic')
for label,key in labels:check('Modern '+label,values(t,label),[d.loc[key,'n_claims']]+[round(100*d.loc[key,k],1) for k in ['hit_rate','fixed_baseline','gap_vs_fixed']])
t=table(supp,'tab:directional');d=csv('directional_association.csv').query("weighting=='claim'").set_index('topic')
for label,key,scale,digits in [('Directional claims','n_claims',1,0),('Forecasts predicting a rise','forecast_up_share',100,1),('Outcomes that rise','outcome_up_share',100,1),('Rise after an up forecast','outcome_up_given_forecast_up',100,1),('Rise after a down forecast','outcome_up_given_forecast_down',100,1),('True-skill statistic','true_skill',1,3)]:check(label,values(t,label),[scale*d.loc[k,key] for k in ['markets','prices']],digits)
check('Directional intervals',values(t,'Pointwise 95\\% interval'),[d.loc[t,k] for t in ['markets','prices'] for k in ['low','high']],3)
t=table(supp,'tab:fields');d=csv('field_agreement.csv')
for label,key in [('Topic','topic'),('Direction','direction'),('Horizon','horizon_months'),('Scope','scope')]:
 expected=[]
 for reviewer in ['reviewer1','reviewer2']:
  r=d[(d.reviewer==reviewer)&(d.field==key)].iloc[0]
  expected.extend([r[k] for k in ['before_matches','before_n','after_matches','after_n']])
 check('Before/after '+label,values(t,label),expected)
# Narrative anchors that shortening could silently change.
tests=csv('verification_tests.csv').query("test=='classification_error_mcnemar'")
if len(tests)==0:tests=csv('verification_tests.csv')[csv('verification_tests.csv').test.str.contains('mcnemar')]
check('Holm McNemar p values',[.0576,.00094],[round(float(tests.set_index('scenario').loc['reviewer1_unclear_false','holm_6']),4),round(float(tests.set_index('scenario').loc['reviewer2','holm_6']),5)])
d=csv('human_rescore_estimates.csv');r=d[(d.frame=='historical')&(d.variant=='horizon_strict')&(d.estimator=='human_sample_only')&(d.estimand=='share_scorable')].iloc[0]
check('Strict horizon retained count and share',[48,19.2],[r.n_human_scorable,round(100*r.estimate,1)])
d=csv('additional_modern_fresh_human_rescore.csv')
for set_,nums in [('a',[25,26.4,2.4,-24.8,29.6]),('b',[27,28.2,-6.3,-29.2,16.6])]:
 x=d[(d.response_set==set_)&(d.estimator=='human_sample_only')].set_index('estimand');g=x.loc['gap_vs_fixed_baseline']
 check('Additional modern '+set_,nums,[g.n_human_scorable,round(100*x.loc['share_scorable','estimate'],1)]+[round(100*g[k],1) for k in ['estimate','low','high']])
(W/'numeric_display_audit.json').write_text(json.dumps({'checks':checks,'count':len(checks),'passed':True},indent=2)+'\n')
print('Passed',len(checks),'displayed row and narrative comparisons against frozen evidence.')
