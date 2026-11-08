"""Analyze author-confirmed fresh human responses, preserving original metadata.

The additional 100 modern candidates were sampled from the annual retained
frame after excluding the prior 50. Report that conditional frame explicitly.
Response sets remain separate: individual set mapping/independence and a single
consensus for differing answers are not inferred. No source or model calls.
"""
from collections import Counter
import json
from pathlib import Path

import pandas as pd
import proquest_human_rescore as hr

BASE=Path('data/scored/proquest')
COMP=BASE/'validation_completion_20261107'
OUT=COMP/'fresh_human_analysis'


def response_rows(events, tasks):
    modern=[e for e in events if e['task']=='modern']
    assert len(modern)==len({e['audit_id'] for e in modern})==100
    rows=[]
    source_cache={}
    for e in modern:
        aid=e['audit_id'];task=tasks[aid];_,year,line=aid.split(':')
        p=Path(task['source_path'])
        if p not in source_cache:
            content=p.read_bytes()
            source_cache[p]=(hr.hashlib.sha256(content).hexdigest(),content.splitlines())
        digest,lines=source_cache[p]
        assert digest==task['source_sha256'], aid
        b=lines[int(line)-1]
        machine=json.loads(b)
        assert machine['date']==task['date'] and str(machine['page_id'])==task['page_id']
        rows.append(dict(audit_id=aid,year=int(year),line=int(line),record_id=f'{year}:{line}',
            frame='modern',stratum=year,batch='fresh_modern_100',decision=e['answers']['decision'],
            human=e['answers'],machine=machine))
    return rows


def conditional_frame(frame, prior_ids, tasks):
    assert len(prior_ids)==50 and len(tasks)==100
    ids={a.removeprefix('verified:') for a in prior_ids}
    assert ids<=set(frame.record_id)
    result=frame[~frame.record_id.isin(ids)].copy()
    assert len(result)==len(frame)-50==91068
    assert not ids & {a.removeprefix('verified:') for a in tasks}
    N=result.stratum.value_counts().to_dict()
    n=Counter(str(t['year']) for t in tasks.values())
    for t in tasks.values():
        year=str(t['year'])
        assert N[year]==int(t['frame_n'])-int(t['prior_review_n'])
        assert n[year]==int(t['additional_review_n'])
        assert abs(n[year]/N[year]-float(t['conditional_new_inclusion_probability']))<1e-14
    return result


def main():
    OUT.mkdir(exist_ok=True)
    att=COMP/'fresh_human_response_confirmation.json'
    assert json.loads(att.read_text())['fresh_human_form_responses_author_confirmed'] is True
    workpack=BASE/'validation_followup_20261107/tdm_workpack/workpack.json'
    tasks={t['audit_id']:t for t in json.loads(workpack.read_text())['tasks']['modern']}
    prior=hr.load_reviews();prior_ids={r['audit_id'] for r in prior if r['frame']=='modern'}
    scorer=hr.Scorer(hr.MODERN/'reference',hr.AS_OF)
    full,checks=hr.modern_frame(scorer)
    frame=conditional_frame(full,prior_ids,tasks)
    inputs={str(p):hr.digest(p) for p in [att,workpack,hr.REVIEW2/'manifest.json',hr.MODERN/'claim_outcomes.csv.gz',
        hr.REVIEW1/'human_comparison_reconciled.json',hr.REVIEW2/'pack.json',
        hr.REVIEW2/'comparison.json',hr.MODERN_PACKAGE/'manifest.json']}
    for r in scorer.references.values():inputs[r['file']]=r['sha256']
    results=[];counts=[];primary=[]
    for label,name in [('a','sol61_a/categorical_transcription.json'),('b','sol61_b/categorical_transcription_corrected_candidate.json')]:
        path=BASE/'validation_resolution_20261107/demonstrations'/name
        inputs[str(path)]=hr.digest(path)
        rows=response_rows(json.loads(path.read_text())['events'],tasks)
        inputs.update(hr.attach_exports(rows))
        N=frame.stratum.value_counts().to_dict();n=Counter(r['stratum'] for r in rows)
        for decision in ['include','exclude','unclear']:
            selected=[r for r in rows if r['decision']==decision]
            total=sum(N[r['stratum']]/n[r['stratum']] for r in selected)
            counts.append(dict(response_set=label,decision=decision,n_candidates=100,n=len(selected),
                conditional_frame_n=len(frame),weighted_share=total/len(frame),
                provenance='Author-confirmed fresh human form responses; original assistant-labelled export retained'))
        for variant in hr.VARIANTS:
            if variant['name'] not in hr.MODERN_VARIANTS:continue
            table,reviewed=hr.run_variant(variant,frame,rows,{'modern':scorer},'modern')
            table.insert(0,'response_set',label)
            table['frame_scope']='Remaining retained candidates after excluding prior 50; conditional on prior sample'
            results.append(table)
            if variant['name']=='primary':
                reviewed.insert(0,'response_set',label);primary.append(reviewed)
    pd.DataFrame(counts).to_csv(OUT/'inclusion.csv',index=False)
    estimates=pd.concat(results,ignore_index=True);estimates.to_csv(OUT/'estimates.csv',index=False)
    reviewed=pd.concat(primary,ignore_index=True);reviewed.to_csv(OUT/'reviewed_rescored.csv',index=False)
    # Source-free anonymous supplementary results need no article/claim address.
    selected=estimates[(estimates.variant=='primary') & estimates.estimator.isin(['human_sample_only','dsl'])]
    selected.to_csv(OUT/'primary_estimates.csv',index=False)
    assert all(hr.digest(p)==digest for p,digest in inputs.items())
    audit=dict(fresh_human_responses_author_confirmed=True,response_sets=2,candidates_per_set=100,
        full_modern_frame_n=len(full),conditional_frame_n=len(frame),prior_candidates_excluded=50,
        independence_or_individual_set_mapping_inferred=False,consensus_inferred=False,
        historical_modern_pooled=False,original_exports_modified=False,no_new_model_fits=True,
        as_of=hr.AS_OF,scoring_rules='Unchanged deterministic modern outcome and horizon rules',
        frame_checks=checks,primary_human_scorable={str(k):int(g.G.sum()) for k,g in reviewed.groupby('response_set')},
        input_sha256=inputs,code_sha256=hr.digest(__file__),
        limits=['Conditional-frame estimates are not pooled 150-case results.',
                'Human response attribution is based on author clarification; original technical metadata is preserved.',
                'No fresh independent-review reliability claim or forced consensus.',
                'Ratio corrections may be unstable; no substantive accuracy claim is inferred solely from DSL.'])
    (OUT/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(pd.DataFrame(counts).to_string(index=False))
    print(selected[['response_set','estimand','estimator','estimate','low','high']].round(4).to_string(index=False))


if __name__=='__main__':main()
