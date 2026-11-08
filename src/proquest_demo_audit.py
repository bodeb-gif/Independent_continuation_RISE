"""Audit example coverage without treating AI demonstrations as human evidence."""
from collections import Counter
import json
from pathlib import Path

from proquest_followup_tdm import MODERN_FIELDS,validate_response

TRANSCRIPTION_NOTE='Transcription of exact category tuples entered in TDM; not byte-identical remote export'


def expected_cases(pack):
    for task in ['modern','adjudication','exclusion']:
        ids=[r['audit_id'] for r in pack['tasks'][task]]
        if len(ids)!=len(set(ids)):raise ValueError('Repeated fixed sample case')
    if {r['audit_id'] for r in pack['tasks']['modern']} & {r['audit_id'] for r in pack['tasks']['adjudication']}:
        raise ValueError('New modern sample overlaps the earlier disagreement sample')
    cases={(task,row['audit_id']) for task in ['modern','adjudication'] for row in pack['tasks'][task]}
    cases.update(('exclusion',row['audit_id']) for row in pack['tasks']['exclusion']
                 if row['category_code']=='pending_source_review')
    return cases


def audit_demonstration(value,pack,reviewer):
    required={'model','reviewer','annotator_type','source_prose_included','provenance','events'}
    if set(value)!=required:raise ValueError('Unexpected demonstration metadata fields')
    if value['model']!='gpt-6.1-sol' or value['reviewer']!=reviewer:raise ValueError('Wrong demonstration identity')
    if value['annotator_type']!='assistant' or value['source_prose_included'] is not False:
        raise ValueError('Demonstrations are assistant examples without source prose')
    if value['provenance']!=TRANSCRIPTION_NOTE:raise ValueError('Preserve transcription provenance')
    expected=expected_cases(pack);by_case={}
    for event in value['events']:
        if set(event)!={'task','audit_id','reviewer','annotator_type','answers'}:raise ValueError('Unexpected event fields')
        if event['reviewer']!=reviewer or event['annotator_type']!='assistant':raise ValueError('Wrong event identity')
        key=(event['task'],event['audit_id'])
        if key not in expected or key in by_case:raise ValueError('Unknown or repeated case')
        answer=validate_response(event['task'],event['answers'])
        if event['task']=='adjudication' and answer['process']!='assistant_source_check':
            raise ValueError('AI examples cannot supply a human adjudication process')
        if event['task']=='modern' and answer['decision']=='exclude':
            if any(answer[k] is not None for k in MODERN_FIELDS if k not in {'decision','reason_category'}):
                raise ValueError('Excluded examples must not acquire invented interpretation labels')
        if answer['decision']=='include' and answer['reason_category']!='genuine_forecast':
            raise ValueError('Inclusion needs a consistent reason')
        by_case[key]=answer
    if set(by_case)!=expected:raise ValueError('Demonstration case coverage is incomplete')
    for task,audit_id in expected:
        if task=='exclusion':
            a=by_case[task,audit_id];b=by_case['adjudication',audit_id]
            if (a['decision'],a['reason_category'])!=(b['decision'],b['reason_category']):
                raise ValueError('Same-source reason assessment differs from its recommendation')
    return dict(model=value['model'],reviewer=reviewer,records=len(by_case),
                task_counts=dict(Counter(task for task,_ in by_case)),human_records=0,
                categorical_coverage_complete=True,source_judgment_quality_certified_by_audit=False,
                inference_scope='AI demonstration only; excluded from human-validation estimates')


def compare_demonstrations(first,second,pack):
    """Illustrative differences only, never human inter-rater reliability."""
    audit_demonstration(first,pack,'sol61_demo_a');audit_demonstration(second,pack,'sol61_demo_b')
    left={(e['task'],e['audit_id']):e['answers'] for e in first['events']}
    right={(e['task'],e['audit_id']):e['answers'] for e in second['events']}
    records=[]
    for key in sorted(left):
        a,b=left[key],right[key]
        records.append(dict(task=key[0],audit_id=key[1],demo_a_decision=a['decision'],
            demo_b_decision=b['decision'],decision_agrees=a['decision']==b['decision'],
            differing_fields=','.join(k for k in a if a[k]!=b[k]),annotator_type='assistant',
            period='historical_1900_2010' if int(key[1].split(':')[1])<=2010 else 'modern_2011_2026'))
    return records


def main():
    import argparse,csv
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first',type=Path,required=True);parser.add_argument('--second',type=Path,required=True)
    parser.add_argument('--pack',type=Path,required=True);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    first=json.loads(args.first.read_text());second=json.loads(args.second.read_text());pack=json.loads(args.pack.read_text())
    audits=[audit_demonstration(first,pack,'sol61_demo_a'),audit_demonstration(second,pack,'sol61_demo_b')]
    rows=compare_demonstrations(first,second,pack)
    args.out.mkdir(exist_ok=False)
    (args.out/'audit.json').write_text(json.dumps(dict(demonstrations=audits,
        model='gpt-6.1-sol',human_reviews_added=0,used_in_human_validation=False,
        exposure_note='Viewing these same-case example labels before human review creates AI-label exposure.'),indent=2)+'\n')
    with (args.out/'example_differences_CONTAINS_AI_LABELS.csv').open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


if __name__=='__main__':main()
