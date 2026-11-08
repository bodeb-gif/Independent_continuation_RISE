"""Source-only TDM follow-up reader and categorical manual-response store.

Run ONLY inside the authorized TDM workbench. Never export this executed
notebook, article text, quotes, or free-text reasons. No network/model calls.
"""
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path
import re

CHOICES={
 'decision':{'include','exclude','unclear'},
 'reason_category':{'genuine_forecast','current_or_past_conditions',
    'uncommitted_or_unresolved_hypothetical','unadopted_policy_counterfactual',
    'generic_or_nonfalsifiable','completed_period_or_retrospective_forecast',
    'single_company_or_investment_analysis','policy_action_advocacy_or_pledge',
    'explicit_refusal_to_forecast','non_economic_forecast',
    'performance_target_not_forecast','advertisement_or_fiction','other','unclear'},
 'target_category':{'aggregate_price_level','inflation_rate','commodity_or_sector_price',
    'foreign_price_or_currency','single_asset_price','not_forecast','ambiguous_or_other'},
 'down_meaning':{'level_decrease','less_inflation','relative_price','unclear','not_applicable'},
 'scope':{'national','regional','foreign','industry','unclear'},
 'horizon_support':{'explicit','inferable','absent','unclear'},
 'topic':{'general_business','prices','markets','employment','other','unclear'},
 'direction':{'improve','worsen','no_change','unclear'},
 'price_direction':{'up','down','stable','na'},
 'unemployment_direction':{'up','down','stable','na'},
 'horizon_months':{6,12,'vague'},
 'confidence':{'assertive','hedged'},
 'voice':{'journalist','expert','official','layperson','unclear'},
 'is_quoted_forecaster':{True,False},
 'current_state':{'good','bad','mixed','na'},
 'process':{'both_humans_agree','third_human_adjudication',
    'original_reviewer_adjudication','assistant_source_check'},
 'grade':{'correct','incorrect','unclear','not_assessable'},
 'relation':{'same_assertion','distinct_assertion','unclear'},
}
MODERN_FIELDS=['decision','reason_category','topic','direction','price_direction',
 'unemployment_direction','horizon_months','confidence','voice','scope',
 'is_quoted_forecaster','current_state']
TASK_FIELDS={
 'adjudication':['decision','reason_category','process'],
 'exclusion':['decision','reason_category'],
 'prices':['decision','target_category','down_meaning','scope','horizon_support'],
 'modern':MODERN_FIELDS,
}


def validate_response(task,answers):
    """No unknown fields or free prose can enter the categorical export."""
    fields=TASK_FIELDS[task]
    if set(answers)!=set(fields):raise ValueError('Use exactly these fields: '+','.join(fields))
    for field in fields:
        # A source review can leave an interpretation unresolved. In particular,
        # excluded candidates must not acquire invented confidence/voice labels
        # merely to satisfy a form. The decision and reason remain mandatory.
        if task=='modern' and field not in {'decision','reason_category'} and answers[field] is None:
            continue
        # Type-sensitive enums prevent e.g. 1 replacing a boolean.
        if not any(type(answers[field]) is type(v) and answers[field]==v for v in CHOICES[field]):
            raise ValueError('Invalid category for '+field)
    return dict(answers)


def sha(data):return hashlib.sha256(data).hexdigest()


def notebook_source_sha(data):
    """Bind executable code and review instructions, allowing runtime state."""
    notebook=json.loads(data)
    cells=[dict(cell_type=c['cell_type'],source=''.join(c['source']))
           for c in notebook['cells']]
    return sha(json.dumps(cells,sort_keys=True,ensure_ascii=False).encode())


def verify_workpack(root,manifest):
    for name,digest in manifest['files'].items():
        content=(Path(root)/name).read_bytes()
        if sha(content)==digest:continue
        expected=manifest.get('notebook_sources_sha256',{}).get(name)
        if name.endswith('.ipynb') and expected and notebook_source_sha(content)==expected:
            continue
        raise ValueError('Changed workpack '+name)


class Workspace:
    def __init__(self,project,pack_dir):
        self.project=Path(project).resolve();self.root=Path(pack_dir).resolve()
        self.pack=json.loads((self.root/'workpack.json').read_text())
        manifest=json.loads((self.root/'manifest.json').read_text())
        verify_workpack(self.root,manifest)
        self.sources={};self.claim_sources={};self.events=self.root/'responses_vm_only'
        self.events.mkdir(exist_ok=True)
        self.address={r['audit_id']:r for r in self.pack['addresses']}
        self.tasks=self.pack['tasks']

    def _recover_claim(self,audit_id):
        if audit_id in self.claim_sources:return self.claim_sources[audit_id]
        r=self.address[audit_id];year=audit_id.split(':')[1]
        verified=self.project/'data/verified'/f'pred_proquest_economy_{year}.jsonl'
        content=verified.read_bytes();expected_count=r['frozen_record_count']
        lines=[x for x in content.splitlines() if x.strip()]
        if len(lines)<expected_count:raise ValueError('Source shard shorter than original export')
        reconstructed=b''.join((json.dumps({k:v for k,v in json.loads(line).items()
                  if k not in {'quote','claim_text'}})+'\n').encode() for line in lines[:expected_count])
        if sha(reconstructed)!=r['source_sha256']:raise ValueError('Original export prefix hash differs; do not match by labels')
        row=json.loads(lines[int(r['source_line'])-1])
        if str(row['page_id'])!=str(r['page_id']) or row['date']!=r['date']:
            raise ValueError('Source article identity mismatch')
        quote=row.get('quote') or row.get('claim_text')
        if not isinstance(quote,str) or not quote.strip():raise ValueError('Source quote unavailable')
        text=self._article(r['page_id'],year,r['date'])
        result=dict(audit_id=audit_id,quote=quote,article=text,page_id=str(r['page_id']),
                    date=r['date'],source_sha256=sha(content),quote_sha256=sha(quote.encode()))
        self.claim_sources[audit_id]=result;return result

    def _article(self,page_id,year,date):
        page_id=str(page_id)
        if page_id in self.sources:return self.sources[page_id]
        file=self.project/'data/raw'/f'proquest_economy_{year}.jsonl'
        before=file.stat();hits=[]
        with file.open() as f:
            for line in f:
                if not line.strip():continue
                row=json.loads(line)
                if str(row.get('page_id'))==page_id:hits.append(row)
        after=file.stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
            raise ValueError('Source shard changed during read')
        if len(hits)!=1 or hits[0].get('date')!=date:raise ValueError('Article retrieval is missing or ambiguous')
        text=hits[0].get('ocr_text')
        if not isinstance(text,str) or not text.strip():raise ValueError('Full source text missing')
        self.sources[page_id]=text;return text

    def show_claim(self,task,index):
        """No machine attributes, economic outcomes, or other reviewer labels."""
        from IPython.display import HTML,display
        case=self.tasks[task][index];audit_id=case['audit_id'];source=self._recover_claim(audit_id)
        display(HTML('<h3>'+html.escape(task+' '+audit_id)+'</h3><p>'+html.escape(source['date'])+
           '</p><blockquote>'+html.escape(source['quote'])+'</blockquote><pre style="white-space:pre-wrap">'+
           html.escape(source['article'])+'</pre>'))
        if task=='adjudication':
            # Prior votes are legitimate inputs to adjudication, not blind new review.
            print('Prior votes:',case['reviewer1_decision'],case['reviewer2_decision'])
        print('Required response fields:',TASK_FIELDS[task])
        return audit_id

    def save(self,task,audit_id,reviewer,answers,annotator_type='human'):
        if annotator_type not in {'human','assistant'}:raise ValueError('Declare human or assistant explicitly')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',reviewer):raise ValueError('Use an identifier, not source text')
        if audit_id not in {r['audit_id'] for r in self.tasks[task]}:raise ValueError('Case outside fixed queue')
        answers=validate_response(task,answers)
        if annotator_type=='assistant' and task=='adjudication' and answers['process']!='assistant_source_check':
            raise ValueError('Assistant source checks are not human consensus')
        if annotator_type=='human' and task=='adjudication' and answers['process']=='assistant_source_check':
            raise ValueError('Declare the actual human adjudication process')
        source=self._recover_claim(audit_id)
        path=self.events/f'{task}_{reviewer}_{audit_id.replace(":","_")}.json'
        event=dict(task=task,audit_id=audit_id,reviewer=reviewer,annotator_type=annotator_type,
            saved_utc=datetime.now(timezone.utc).isoformat(),answers=answers,
            quote_sha256=source['quote_sha256'],source_sha256=source['source_sha256'])
        with path.open('x') as f:json.dump(event,f,indent=2);f.write('\n')
        return str(path)

    def show_recall_article(self,index):
        from IPython.display import HTML,display
        article=self.pack['recall_articles'][index]
        text=self._article(article['page_id'],article['date'][:4],article['date'])
        if sha(text.encode())!=article['text_sha256']:raise ValueError('Recall source text hash changed')
        display(HTML('<h3>'+html.escape(article['review_id'])+'</h3><pre style="white-space:pre-wrap">'+html.escape(text)+'</pre>'))
        for inventory in ['recall_first','recall_second']:
            print(inventory)
            for claim in self.pack[inventory]:
                if claim['review_id']!=article['review_id']:continue
                start=int(claim.get('start',claim.get('source_start')))
                end=int(claim.get('end',claim.get('source_end')))
                quote=text[start:end]
                if sha(quote.encode())!=claim['quote_sha256']:
                    print('Unverified span: inspect full article; do not automatically match',claim.get('claim_id',claim.get('candidate_id')))
                else:
                    display(HTML('<p><b>'+html.escape(claim.get('claim_id',claim.get('candidate_id')))+
                                 '</b> '+html.escape(quote)+'</p>'))
        return article['review_id']

    def save_recall_relation(self,second_id,first_id,relation,reviewer,annotator_type='human'):
        if relation not in CHOICES['relation']:raise ValueError('Invalid relation code')
        if annotator_type not in {'human','assistant'}:raise ValueError('Declare human or assistant')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',reviewer):raise ValueError('Invalid reviewer ID')
        a={r['claim_id']:r for r in self.pack['recall_second']}
        if second_id not in a:raise ValueError('Unknown reviewer-2 claim')
        candidates=[r for r in self.pack['recall_first'] if r['review_id']==a[second_id]['review_id']]
        offered={r['candidate_id'] for r in candidates}
        if first_id is not None and first_id not in offered:raise ValueError('Match must belong to same source article')
        if relation=='same_assertion' and first_id is None:raise ValueError('A match needs a reference ID')
        event=dict(task='recall_relation',second_id=second_id,first_id=first_id,relation=relation,
            review_id=a[second_id]['review_id'],reviewer=reviewer,annotator_type=annotator_type,
            saved_utc=datetime.now(timezone.utc).isoformat())
        path=self.events/f'recall_{reviewer}_{second_id}.json'
        with path.open('x') as f:json.dump(event,f,indent=2);f.write('\n')
        return str(path)

    def configure_baseline(self,path):
        """Point at the existing source-bearing baseline_vm_only.json in TDM."""
        self.baseline=json.loads(Path(path).read_text())
        for article in self.pack['recall_articles']:
            if str(article['page_id']) not in self.baseline:
                raise ValueError('Recall article absent from baseline store')

    def show_pipeline_candidates(self,index):
        from IPython.display import HTML,display
        article=self.pack['recall_articles'][index]
        baseline=self.baseline[str(article['page_id'])]
        for stage in ['raw','verified']:
            print(stage,'records_present=',baseline[stage+'_present'])
            for c in baseline[stage]:
                display(HTML('<p><b>'+html.escape(c['candidate_id'])+'</b> '+
                    html.escape(c.get('quote',c.get('claim_text','[inspect source candidate store]')))+'</p>'))

    def save_pipeline_match(self,second_id,stage,candidate_id,grades,reviewer,annotator_type='human'):
        claims={r['claim_id']:r for r in self.pack['recall_second']}
        if second_id not in claims or stage not in {'raw','verified'}:
            raise ValueError('Unknown claim or stage')
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',reviewer):raise ValueError('Invalid reviewer ID')
        if annotator_type not in {'human','assistant'}:raise ValueError('Declare annotator type')
        if set(grades)!={'target','direction','scope','horizon','condition'}:
            raise ValueError('Grade all five meaning fields')
        if any(g not in CHOICES['grade'] for g in grades.values()):raise ValueError('Unknown meaning grade')
        claim=claims[second_id];baseline=self.baseline[str(claim['page_id'])]
        offered={r['candidate_id'] for r in baseline[stage]}
        present=baseline[stage+'_present']
        if candidate_id is not None and (not present or candidate_id not in offered):
            raise ValueError('Candidate unavailable in this article and stage')
        if candidate_id is None and any(g!='not_assessable' for g in grades.values()):
            raise ValueError('A missing match has no assessable interpretation')
        # One pipeline candidate cannot count as multiple distinct source assertions.
        for file in self.events.glob('pipeline_*.json'):
            previous=json.loads(file.read_text())
            if (candidate_id is not None and previous['reviewer']==reviewer and
                previous['stage']==stage and previous['candidate_id']==candidate_id):
                raise ValueError('Pipeline candidate already assigned; leave ambiguous cases unresolved')
        event=dict(task='pipeline_match',second_id=second_id,stage=stage,candidate_id=candidate_id,
            stage_present=bool(present),field_validity=grades,review_id=claim['review_id'],
            reviewer=reviewer,annotator_type=annotator_type,
            saved_utc=datetime.now(timezone.utc).isoformat())
        path=self.events/f'pipeline_{reviewer}_{second_id}_{stage}.json'
        with path.open('x') as f:json.dump(event,f,indent=2);f.write('\n')
        return str(path)

    def export_categorical(self,destination):
        """Exports only validated enums, identifiers, hashes and counts."""
        events=[json.loads(p.read_text()) for p in sorted(self.events.glob('*.json'))]
        # Do not accept externally modified response files with hidden prose.
        common={'task','reviewer','annotator_type','saved_utc'}
        for event in events:
            if event['task']=='recall_relation':
                allowed=common|{'second_id','first_id','relation','review_id'}
                if set(event)!=allowed:raise ValueError('Unexpected recall export fields')
                if event['relation'] not in CHOICES['relation']:raise ValueError('Unknown relation')
                if event['second_id'] not in {r['claim_id'] for r in self.pack['recall_second']}:
                    raise ValueError('Unknown claim ID')
            elif event['task']=='pipeline_match':
                allowed=common|{'second_id','stage','candidate_id','stage_present','field_validity','review_id'}
                if set(event)!=allowed:raise ValueError('Unexpected pipeline export fields')
                if event['stage'] not in {'raw','verified'}:raise ValueError('Unknown pipeline stage')
                if event['second_id'] not in {r['claim_id'] for r in self.pack['recall_second']}:
                    raise ValueError('Unknown recall claim ID')
                if event['candidate_id'] is not None and not re.fullmatch(r'(raw|verified):[0-9]{4}:[0-9]+',event['candidate_id']):
                    raise ValueError('Invalid pipeline candidate ID')
                if set(event['field_validity'])!={'target','direction','scope','horizon','condition'}:
                    raise ValueError('Unexpected field-validity export fields')
                if any(v not in CHOICES['grade'] for v in event['field_validity'].values()):
                    raise ValueError('Unknown meaning grade')
            else:
                if set(event)!=common|{'audit_id','answers','quote_sha256','source_sha256'}:
                    raise ValueError('Unexpected export fields')
                validate_response(event['task'],event['answers'])
            if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',event['reviewer']):raise ValueError('Invalid reviewer ID')
            if event['annotator_type'] not in {'human','assistant'}:raise ValueError('Unknown annotator type')
            datetime.fromisoformat(event['saved_utc'])
            if 'quote_sha256' in event:
                if any(not re.fullmatch('[0-9a-f]{64}',event[k]) for k in ['quote_sha256','source_sha256']):
                    raise ValueError('Invalid hash; do not export source prose')
                if event['audit_id'] not in {r['audit_id'] for r in self.tasks[event['task']]}:
                    raise ValueError('Unknown audit ID')
            if event['task']=='recall_relation':
                second=next(r for r in self.pack['recall_second'] if r['claim_id']==event['second_id'])
                offered={r['candidate_id'] for r in self.pack['recall_first'] if r['review_id']==second['review_id']}
                if event['first_id'] is not None and event['first_id'] not in offered:
                    raise ValueError('Invalid original reference ID')
        result=dict(schema='proquest-followup-categorical-v1',events=events,
            new_human_records=sum(e['annotator_type']=='human' for e in events),
            assistant_records=sum(e['annotator_type']=='assistant' for e in events),
            source_prose_included=False,full_recall_estimate_computed=False,
            warning='Incomplete responses do not supply consensus or full reviewer-2 pipeline recall')
        with Path(destination).open('x') as f:json.dump(result,f,indent=2);f.write('\n')
        return dict(records=len(events),sha256=sha(Path(destination).read_bytes()))
