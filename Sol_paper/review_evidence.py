"""Build source-free review exhibits, methods supplement, and portable estimator check."""
from pathlib import Path
import json, shutil, subprocess, sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DATA=ROOT/'data/scored/proquest/review_revision_20261107'
SUPP=HERE/'supplementary'

def table(caption,label,columns,rows,note,widths=None):
    spec=widths or ('X'+'r'*(len(columns)-1))
    return '\n'.join([r'\begin{table}[htbp]',r'\caption{'+caption+r'}\label{'+label+'}',r'\centering\small\setlength{\tabcolsep}{4pt}',r'\begin{tabularx}{\linewidth}{@{}'+spec+r'@{}}\toprule',' & '.join(columns)+r'\\\midrule',*[' & '.join(map(str,row))+r'\\' for row in rows],r'\bottomrule\end{tabularx}',r'\solnote{'+note+'}',r'\end{table}'])+'\n'

def assemble_review():
    f=pd.read_csv(DATA/'field_agreement.csv')
    common=f[(f.frame=='historical_1900_2010')&(f.exposure=='all')&(f.support=='both_include')]
    rows=[]
    for field,label in [('topic','Topic'),('direction','Direction'),('horizon_months','Horizon'),('scope','Scope')]:
        r=common[common.field.eq(field)].set_index('comparison')
        rows.append([label,*[f'{int(r.loc[k,"matches"])}/166' for k in ['machine_human1','machine_human2','human1_human2']]])
    text=table('Field agreement on identical human-accepted historical candidates','tab:humanbenchmark',['Field','Machine--R1','Machine--R2','R1--R2'],rows,'All 166 candidates are accepted by both reviewers. Literal field matches; unresolved fields receive zero match credit. This common support differs from the reviewer-specific before/after table and from whole-article interpretation grading.')
    (HERE/'review_agreement_tables.tex').write_text(text)
    e=pd.read_csv(DATA/'historical_estimators.csv');g=e[e.estimand.eq('gap_vs_fixed_baseline')]
    rows=[]
    for reviewer in ['reviewer1','reviewer2']:
        for estimator,label in [('human_sample_only','Human only'),('dsl','Full DSL'),('power_tuned','Power tuned')]:
            r=g[(g.reviewer==reviewer)&(g.estimator==estimator)].iloc[0]
            rows.append([reviewer[-1],label,f'{r.coefficient:.3f}',f'${100*r.estimate:+.1f}$',f'$[{100*r.low:.1f},\\,{100*r.high:.1f}]$'])
    text=table('Historical paired gap across human references and estimators','tab:humanrescore',['Reviewer','Estimator',r'$\lambda$','Gap, pp',r'95\% interval, pp'],rows,'Historical frame 175,843 retained scored candidates; 250 reviewed. Eligibility is 110 for reviewer 1 and 111 for reviewer 2. Claim weights, review-design linearized normal intervals, finite-population correction. Human labels are treated as truth; intervals omit reviewer error and generalization across business cycles. Tuning uses the paired gap directly, so its estimate need not equal separately tuned accuracy minus separately tuned baseline.','lXrrr')
    (HERE/'review_estimator_table.tex').write_text(text)
    c=pd.read_csv(DATA/'historical_coverage.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
    fig,axes=plt.subplots(1,2,figsize=(6.5,2.7),layout='constrained',gridspec_kw={'width_ratios':[1.5,1]})
    x=np.arange(len(c));labels=[str(i) if i in [1900,1940,1980,2010] else '' for i in c.decade]
    axes[0].bar(x-.18,c.verified_candidates/1000,.36,label='Retained',color='#163d50')
    axes[0].bar(x+.18,c.scored_candidates/1000,.36,label='Scored',color='#a9bdc5')
    axes[0].set(xticks=x,xticklabels=labels,ylabel='Candidates (thousands)',xlabel='Decade start');axes[0].legend(frameon=False,fontsize=8)
    axes[1].bar(x,c.reviewed_candidates,color='#163d50');axes[1].set(xticks=x,xticklabels=labels,ylabel='Reviewed candidates',xlabel='Decade start')
    fig.savefig(HERE/'figures/historical_coverage.pdf');plt.close(fig)
    shutil.copyfile(HERE/'figures/historical_coverage.pdf',SUPP/'historical_coverage.pdf')
    # Portable, anonymized numerical inputs. No article prose, IDs, or personal metadata.
    scores=pd.read_csv(DATA/'historical_review_scores.csv')[['reviewer','stratum','a','G','Y','B','mG','mY','mB']]
    scores.to_csv(SUPP/'historical_review_numeric.csv',index=False)
    for name in ['field_agreement','era_precision','era_fisher','historical_estimators','precision_planning','interpretation_waterfall','interpretation_failures','historical_coverage','block_t_sensitivity','economic_block_totals','historical_frame_cells','historical_frame_moments']:
        shutil.copyfile(DATA/(name+'.csv'),SUPP/('review_'+name+'.csv'))
    for name in ['modern_interval_diagnostics.json','three_category_skill.json']:
        shutil.copyfile(DATA/name,SUPP/('review_'+name))
    # Copy the estimator functions without local data access/import dependencies.
    src=(ROOT/'src/proquest_review_revision.py').read_text()
    functions=src[src.index('def moments('):src.index('def paired_bootstrap(')]
    portable='''"""Reproduce historical human-only, full-DSL and design-aware tuned estimates.
Run from this directory or pass its absolute path as the first argument.
Requires Python 3, NumPy, pandas and SciPy. No network or model calls.
"""\nfrom pathlib import Path\nimport sys\nimport numpy as np\nimport pandas as pd\nfrom scipy import optimize\n'''+functions+'''
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
cells=pd.read_csv(base/'review_historical_frame_cells.csv')
frame=cells.loc[cells.index.repeat(cells['count'].astype(int))].reset_index(drop=True)
frame=frame.assign(a=1.,G=1.,stratum='historical')
reviewed=pd.read_csv(base/'historical_review_numeric.csv')
expected=pd.read_csv(base/'review_historical_estimators.csv')
for reviewer,g in reviewed.groupby('reviewer'):
    sizes={'historical':(len(frame),len(g))}
    for x,estimand in [('Y','accuracy'),('B','baseline_accuracy'),('D','gap_vs_fixed_baseline')]:
        for estimator,coefficient in [('human_sample_only',0.),('dsl',1.),('power_tuned',None)]:
            result=tuned_ratio(frame,g,sizes,x,coefficient)
            r=expected[(expected.reviewer==reviewer)&(expected.estimand==estimand)&(expected.estimator==estimator)].iloc[0]
            for key in ['estimate','se','low','high','coefficient']:
                assert np.isclose(result[key],r[key],atol=1e-10), (reviewer,estimand,estimator,key)
print('Reproduced all 18 historical estimator rows and intervals.')
'''
    (SUPP/'reproduce_estimators.py').write_text(portable)
    # One editable supplement, S1 and S2 are incorporated as complete existing exhibits.
    doc=[r'\documentclass[10pt]{article}',r'\usepackage[T1]{fontenc}',r'\usepackage[margin=.8in]{geometry}',r'\usepackage{booktabs,tabularx,amsmath,microtype,pdfpages}',r'\usepackage[pdfauthor={},pdftitle={Online Resource 1: Supplementary results and methods}]{hyperref}',r'\setlength{\emergencystretch}{2em}',r'\newcommand{\solnote}[1]{\par\smallskip{\footnotesize\textit{Notes:} #1\par}}',r'\begin{document}',r'\renewcommand{\thetable}{S\arabic{table}}\setcounter{table}{2}\renewcommand{\thefigure}{S\arabic{figure}}',r'\includepdf[pages=-,pagecommand={\thispagestyle{plain}}]{supplementary/recall_direction_selection.pdf}',r'\includepdf[pages=-,pagecommand={\thispagestyle{plain}}]{supplementary/provenance_note.pdf}',r'\section*{S3. Interpretation failures and human benchmarks}']
    failures=pd.read_csv(DATA/'interpretation_failures.csv').query("stage=='verified'")
    rows=[[r.field,int(r.applicable_n),int(r.incorrect),int(r.unclear),int(r.not_assessable),int(r.correct)] for r in failures.itertuples()]
    doc.append(table('Applicable interpretation fields among 273 retained matches','tab:s3',['Field','Applicable','Incorrect','Unclear','Unassessable','Correct'],rows,'Failures overlap. All 532 reference forecasts form the supported-interpretation denominator. In a fixed target, direction, scope, horizon, condition ordering: 259 undetected; 9, 20, 52, 112 and 0 first failures; 80 fully supported. These field grades use GPT-4o-2024-08-06 matching, distinct from candidate-level human agreement.'))
    doc.append((HERE/'review_agreement_tables.tex').read_text())
    era=pd.read_csv(DATA/'era_precision.csv');rows=[]
    for era_key in ['1900_1969','1970_2010']:
        for reviewer in ['reviewer1','reviewer2']:
            a=era[(era.era==era_key)&(era.reviewer==reviewer)].set_index('stage')
            rows.append([era_key.replace('_','--'),reviewer[-1],f'{int(a.loc["before","include"])}/{int(a.loc["before","n"])}',f'{int(a.loc["after","include"])}/{int(a.loc["after","n"])}',f'{100*a.loc["before","drop_rate"]:.1f}\\%'])
    doc.append(table('Era-specific historical candidate precision','tab:era',['Era','Reviewer','Before','After','Dropped'],rows,'Unclear counts as invalid. Pre-1970 includes 45 cases, later years 205. Exploratory pre-filter Fisher p=0.0064 and 0.0078; post-filter p=0.1766 and 0.1887. No adjustment across the wider analysis or causal era claim.'))
    doc.extend([r'\clearpage\section*{S4. Ratio correction, tuning and sparse paired support}',r'''Let $h_G=aG$, $h_X=aX$ be human eligibility and numerator scores, and $m_G,m_X$ the machine equivalents. Write $H=T_H(h_G)$, $K=T_H(h_X)$, $\delta_G=T_F(m_G)-T_M(m_G)$ and $\delta_X=T_F(m_X)-T_M(m_X)$. The corrected ratio is $\theta_\lambda=(K+\lambda\delta_X)/(H+\lambda\delta_G)$. Human-only and full DSL set $\lambda=0,1$. Correctness numerators are zero outside eligibility; for the paired gap, $X=Y-B$ with both $Y$ and $B$ already incorporating eligibility.

For stratum $s$, population size $N_s$, reviewed sample $n_s$ and sampling fraction $f_s=n_s/N_s$, define the design covariance functional
\[
C(u,v)=\sum_s \frac{N_s^2(1-f_s)}{n_s}\widehat{\mathrm{Cov}}_s(u,v).
\]
At $\theta_\lambda$, set $u=h_X-\theta_\lambda h_G$ and $v=m_X-\theta_\lambda m_G$. The tuning equation is
\[
\lambda=\mathrm{clip}_{[0,1]}\left\{\frac{C(u,v)}{\sum_s N_s^2(1-f_s)S^2_{F,s}(v)/n_s}\right\},
\]
where $S^2_{F,s}$ is the known finite-frame machine-score variance. The admissible interval is shortened if necessary to keep corrected eligibility positive. The implementation solves this scalar equation numerically. No forecasting model is fitted. The plug-in standard error is $\sqrt{C(u-\lambda v,u-\lambda v)}/(H+\lambda\delta_G)$; normal intervals use 1.96 standard errors.

This is a design-aware estimating-equation sensitivity inspired by PPI++, not the independent-sample PPI++ procedure. Estimated tuning contributes only second-order uncertainty under regular asymptotics, but no finite-sample variance or coverage guarantee is asserted. With $X=Y-B$ the paired gap is tuned directly; separately tuned accuracy and baseline need not subtract to that gap. Human references are treated as truth. The portable code in Online Resource 2 reproduces all 18 original and tuned historical estimate rows from anonymous review scores and four machine-frame cells.'''])
    doc.append((HERE/'review_estimator_table.tex').read_text())
    doc.append(r'''The original modern review contains 16 eligible cases per reviewer and only one model--baseline correctness disagreement, a model loss. Equal correctness in the other 15 includes both joint successes and joint failures. Effective weighted eligible sizes are 12.2 and 12.6. Within-year paired bootstrap intervals are $[-9.6,0.0]$ and $[-10.2,0.0]$ percentage points; the normal intervals span zero. These sparse-sample calculations cannot discover unobserved discordance patterns. Additional sets A/B contain 25/27 eligible cases and 11/9 discordances; their paired-bootstrap gap intervals are $[-23.9,27.5]$ and $[-28.3,14.7]$. All use 50,000 draws, joint row resampling within year, retaining eligibility and outcome pairing; no finite-population correction is applied to the bootstrap. Online Resource 2 supplies the complete diagnostic JSON and the design-based estimates.''')
    doc.extend([r'\clearpage\section*{S5. Calendar-block uncertainty and planning}'])
    t=pd.read_csv(DATA/'block_t_sensitivity.csv');rows=[]
    for topic,label in [('all_topics','All topics'),('general_business','Business'),('markets','Markets'),('prices','Prices'),('employment','Employment')]:
        for years in [2,5,10]:
            r=t[(t.topic==topic)&(t.block_years==years)].iloc[0]
            rows.append([label,years,int(r.n_blocks),f'${100*r.estimate:+.1f}$',f'$[{100*r.low:.1f},\\,{100*r.high:.1f}]$'])
    doc.append(table('Block-t sensitivity on unchanged historical machine-score populations','tab:blockt',['Population','Years','Blocks','Gap, pp',r'Adjusted interval, pp'],rows,r'Let $d_i=hit_i-baseline_i$, $w_i$ be article-equal weights and $\hat\Delta=\sum w_i d_i/\sum w_i$. Block scores are $U_g=\sum_{i\in g}w_i(d_i-\hat\Delta)$. Variance is $[G/(G-1)]\sum_g U_g^2/(\sum_i w_i)^2$. Intervals use the $t_{G-1}$ critical value at $1-0.05/(2\cdot15)$. Calendar blocks are nonoverlapping, anchored at 1900. Approximate independence and regularity remain assumptions; this alternative is not a guarantee with few heterogeneous blocks.'))
    doc.append(r'''For planning only, scaling the present historical standard errors as $n^{-1/2}$ gives approximately 706--708 reviewed labels for a five-point 95\% half-width using the tuned estimator, 977--983 human-only and 2,114--2,166 full DSL. These are labels drawn from the retained scoring frame, including ineligible candidates. They assume unchanged composition, eligibility and surrogate quality, no reviewer error and the same sampling design. They are neither a power calculation nor a guarantee of era/topic precision. Stratification or targeted early-era recruitment requires a new probability design and weights.

For the three-category diagnostic, joint weighted frequencies have forecast rows and outcome columns ordered economic improvement (including falling unemployment), flat, economic deterioration (including rising unemployment). The score is $(\mathrm{trace}(P)-f^\top o)/(1-o^\top o)$. It retains all original categories and outcomes, including the early business proxy. The score is undefined for a degenerate observed distribution. Source-free cells in Online Resource 2 reproduce each value; no uncertainty or significance claim is attached.''')
    doc.append((HERE/'supplementary/retrieval_processing_note.tex').read_text())
    doc.append(r'\graphicspath{{figures/}{supplementary/}}')
    doc.append((HERE/'supplementary/additional_comparisons.tex').read_text())
    doc.append(r'\end{document}')
    (HERE/'OnlineResource1.tex').write_text('\n\n'.join(doc)+'\n')
    return dict(historical_estimators=18,common_human_candidates=166,source_exports_modified=False)

if __name__=='__main__':assemble_review()
