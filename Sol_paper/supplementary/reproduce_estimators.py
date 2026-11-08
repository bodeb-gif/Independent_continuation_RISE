"""Reproduce historical human-only, full-DSL and design-aware tuned estimates.
Run from this directory or pass its absolute path as the first argument.
Requires Python 3, NumPy, pandas and SciPy. No network or model calls.
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy import optimize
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
