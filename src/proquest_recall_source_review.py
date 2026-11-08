"""Source-only manual recall comparison inside authorized TDM.

No service calls or automatic semantic matches. Quotations and panels stay in
TDM. Only controlled decisions, original IDs, hashes and counts can be exported.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re


def digest(value):return hashlib.sha256(value.encode()).hexdigest()


def recover_quote(text, row, archived_quote):
    """Verify the archived quote, distinguishing normalization from bad spans."""
    if not isinstance(archived_quote,str) or digest(archived_quote)!=row['quote_sha256']:
        raise ValueError('Archived quotation does not match the frozen inventory')
    start=row.get('start',row.get('source_start'))
    end=row.get('end',row.get('source_end'))
    try:start,end=int(start),int(end)
    except (TypeError,ValueError):start,end=-1,-1
    if 0<=start<end<=len(text):
        span=text[start:end]
        if digest(span)==row['quote_sha256']:
            return dict(quote=archived_quote,start=start,end=end,anchor='exact')
        if ' '.join(span.split())==' '.join(archived_quote.split()):
            return dict(quote=archived_quote,start=start,end=end,anchor='whitespace')
    occurrences=list(re.finditer(re.escape(archived_quote),text))
    if len(occurrences)==1:
        match=occurrences[0]
        return dict(quote=archived_quote,start=match.start(),end=match.end(),anchor='relocated_exact')
    # Do not silently promote fuzzy or repeated passages to certain identity.
    return dict(quote=archived_quote,start=start,end=end,
                anchor='repeated_or_unresolved_inspect_article')


def maximum_cardinality(edges):
    """Bound ambiguous matches; an arbitrary maximizing pairing is not a label."""
    assigned={}
    def visit(reference,seen):
        for candidate in sorted(set(edges.get(reference,[]))):
            if candidate in seen:continue
            seen.add(candidate)
            if candidate not in assigned or visit(assigned[candidate],seen):
                assigned[candidate]=reference;return True
        return False
    return sum(visit(reference,set()) for reference in sorted(edges))


def summarize_links(first,second,events):
    """Annotation overlap and export capture, with uncertainty kept explicit."""
    by_second={r['claim_id']:r for r in second};total=len(by_second)
    relations=[e for e in events if e['task']=='recall_relation']
    paired=[e for e in relations if e['status']=='same_assertion']
    reserved={(e['review_id'],e['first_id']) for e in paired}
    edges={}
    for event in relations:
        if event['status'] not in {'unclear','split_or_merge'}:continue
        offered=event['possible_first_ids'] or [r['candidate_id'] for r in first
            if r['review_id']==event['review_id']]
        edges[event['second_id']]=[event['review_id']+':'+x for x in offered
            if (event['review_id'],x) not in reserved]
    relation_complete=len(relations)==total and {e['second_id'] for e in relations}==set(by_second)
    result=dict(second_inventory_size=total,first_inventory_size=len(first),
        relation_records=len(relations),relation_review_complete=relation_complete,
        certain_one_to_one_overlap=len(paired),
        possible_additional_one_to_one_overlap=maximum_cardinality(edges),
        unresolved_or_split_merge=sum(e['status'] in {'unclear','split_or_merge'} for e in relations),
        human_recall_ceiling=None,stages={})
    if relation_complete:
        upper=len(paired)+maximum_cardinality(edges)
        result['annotation_overlap_bounds']=dict(
            relative_to_first=[len(paired)/len(first),upper/len(first)] if first else None,
            relative_to_second=[len(paired)/total,upper/total] if total else None)
    for stage in ['raw','verified']:
        rows=[e for e in events if e['task']=='pipeline_recall' and e['stage']==stage]
        matched=[e for e in rows if e['status']=='matched']
        reserved={e['candidate_id'] for e in matched};edges={}
        for event in rows:
            if event['status']=='unclear':
                edges[event['second_id']]=[x for x in event['possible_candidate_ids'] if x not in reserved]
        missing=sum(e['status']=='not_observed' for e in rows)
        complete=len(rows)==total and {e['second_id'] for e in rows}==set(by_second)
        record=dict(records=len(rows),complete=complete,certain_matches=len(matched),
            no_match_in_observed_output=sum(e['status']=='no_match' for e in rows),
            unclear=sum(e['status']=='unclear' for e in rows),not_observed=missing,
            possible_additional_observed_matches=maximum_cardinality(edges),
            interpretation_recovery_assessed=False)
        if complete and total:
            record['certain_frozen_export_capture']=len(matched)/total
            record['capture_identification_bounds']=[len(matched)/total,
                (len(matched)+maximum_cardinality(edges)+missing)/total]
            observed=total-missing
            record['match_share_conditional_on_stage_record']=len(matched)/observed if observed else None
        result['stages'][stage]=record
    result['full_review_complete']=relation_complete and all(x['complete'] for x in result['stages'].values())
    result['limitations']=[
        'Assistant semantic assessments, not additional human reviews.',
        'Neither inventory establishes forecasts missed by both reviewers or an absolute human recall ceiling.',
        'Bounds describe uncertain one-to-one annotation alignment; split/merge cases are retained.',
        'Frozen-export capture does not prove successful processing of every sampled article.',
        'Missing-stage records are unobserved, not model failures; interpretation recovery is not graded here.']
    return result


class RecallSourceReview:
    def __init__(self,workspace,study,output,reviewer='codex_semantic_resolution'):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,50}',reviewer):raise ValueError('Invalid reviewer ID')
        self.w=workspace;self.study=Path(study);self.output=Path(output);self.reviewer=reviewer
        self.output.mkdir(exist_ok=True)
        self.articles={a['review_id']:a for a in self.w.pack['recall_articles']}
        if any(not 1900<=int(a['date'][:4])<=2010 for a in self.articles.values()):
            raise ValueError('The recall inventory must remain in its historical annual sampling frame')
        self.first={(r['review_id'],r['candidate_id']):r for r in self.w.pack['recall_first']}
        self.second={r['claim_id']:r for r in self.w.pack['recall_second']}
        if (len(self.articles)!=len(self.w.pack['recall_articles']) or
            len(self.first)!=len(self.w.pack['recall_first']) or
            len(self.second)!=len(self.w.pack['recall_second'])):
            raise ValueError('Repeated inventory identity; do not deduplicate records silently')
        for row in [*self.first.values(),*self.second.values()]:
            if str(row['page_id'])!=str(self.articles[row['review_id']]['page_id']):
                raise ValueError('Inventory article identity differs from its frozen sample')
        snapshot=json.loads((self.study/'sources_vm_only.json').read_text())
        for article in self.articles.values():
            text=snapshot[str(article['page_id'])]['ocr_text']
            if digest(text)!=article['text_sha256']:raise ValueError('Article snapshot changed')
            self.w.sources[str(article['page_id'])]=text
        self.w.configure_baseline(self.study/'baseline_vm_only.json')
        self.original_quotes={};self.artifact_hashes={};self.lineage_verified=False
        self.active=[a for a in self.w.pack['recall_articles'] if any(
            r['review_id']==a['review_id'] for r in self.second.values())]

    def verify_pipeline_lineage(self):
        groups={}
        for pid,baseline in self.w.baseline.items():
            for stage in ['raw','verified']:
                for candidate in baseline[stage]:
                    groups.setdefault(candidate['source_file'],{}).setdefault(
                        int(candidate['source_line']),[]).append((pid,candidate))
        checked=0
        for name,rows in groups.items():
            match=re.fullmatch(r'data/(?:predictions|verified)/pred_proquest_economy_(\d{4})\.jsonl',name)
            if not match or not 1900<=int(match[1])<=2010:
                raise ValueError('Pipeline candidate is outside the historical annual corpus')
            last=max(rows);seen=set()
            with (self.w.project/name).open() as stream:
                for number,line in enumerate(stream,1):
                    if number in rows:
                        for pid,candidate in rows[number]:
                            if digest(line)!=candidate['source_record_sha256']:
                                raise ValueError('Pipeline source record changed: '+candidate['candidate_id'])
                            if str(json.loads(line)['page_id'])!=pid:raise ValueError('Article mismatch')
                            checked+=1
                        seen.add(number)
                    if number>=last:break
            if seen!=set(rows):raise ValueError('Pipeline source file is shorter than the frozen record')
        self.lineage_verified=True
        return dict(source_articles=len(self.articles),pipeline_records=checked)

    def quotation(self,row,inventory):
        rid=row['review_id'];article=self.articles[rid]
        text=self.w.sources[str(article['page_id'])]
        key=(inventory,rid)
        if key not in self.original_quotes:
            if inventory=='first':
                path=self.study/'reference'/(rid+'.json')
            elif inventory=='second':
                path=self.study/'source_extraction_20261031/articles'/(rid+'.json')
            else:raise ValueError('Unknown inventory')
            content=path.read_bytes();value=json.loads(content)
            self.artifact_hashes[str(path.relative_to(self.study))]=hashlib.sha256(content).hexdigest()
            if str(value['page_id'])!=str(article['page_id']):raise ValueError('Reference article differs')
            if value.get('text_sha256')!=article['text_sha256']:raise ValueError('Reference text differs')
            self.original_quotes[key]=value
        value=self.original_quotes[key]
        if inventory=='first':
            group,number=row['candidate_id'].split(':');original=value[group][int(number)-1]
        else:
            number=int(row['claim_id'].rsplit('-S',1)[1]);original=value['claims'][number-1]
        result=recover_quote(text,row,original['quote'])
        # Free-text annotation intent is displayed only in TDM to distinguish
        # different targets asserted within the same quoted passage.
        result['intent']={k:original[k] for k in
            ['target','geography','horizon_wording','conditional_on','condition','attribution']
            if k in original}
        return result

    def panel(self,index,compact=True):
        if not self.lineage_verified:raise ValueError('Verify pipeline lineage first')
        article=self.active[index];rid=article['review_id']
        parts=[str(index)+' '+rid+' '+article['date']];groups={}
        def add(tag,quote):
            quote=' '.join(quote.split())
            if compact:groups.setdefault(quote,[]).append(tag)
            else:parts.append(tag+' '+quote)
        for inventory,rows in [('first',self.first.values()),('second',self.second.values())]:
            for row in rows:
                if row['review_id']!=rid:continue
                quote=self.quotation(row,inventory)
                identity=row.get('candidate_id',row.get('claim_id'))
                fields=','.join(str(row.get(k,'')) for k in
                               ['topic','literal_direction','scope','horizon_months'])
                tag=inventory+' '+identity+' ['+fields+'; '+quote['anchor']+']'
                if quote['intent']:tag+=' intent='+json.dumps(quote['intent'])
                add(tag,quote['quote'])
        baseline=self.w.baseline[str(article['page_id'])]
        for stage in ['raw','verified']:
            parts.append(stage+' RECORD_PRESENT '+str(baseline[stage+'_present']))
            for number,candidate in enumerate(baseline[stage],1):
                fields=','.join(str(candidate.get(k,'')) for k in
                    ['topic','direction','price_direction','unemployment_direction','scope','horizon_months'])
                add(stage+'['+str(number)+'] '+candidate['candidate_id']+' ['+fields+']',candidate['quote'])
        if compact:
            # Identical displayed wording is printed once for reading only.
            # All annotation/candidate IDs remain distinct; nothing is matched
            # or deduplicated by this grouping.
            parts.extend('\n'.join(tags)+'\nPASSAGE '+quote for quote,tags in groups.items())
        return '\n\n'.join(parts)

    def context(self,second_id,radius=450):
        row=self.second[second_id];quote=self.quotation(row,'second')
        text=self.w.sources[str(row['page_id'])]
        if quote['anchor']=='repeated_or_unresolved_inspect_article':return text
        return text[max(0,quote['start']-radius):quote['end']+radius]

    def _write(self,name,event):
        event=dict(event,reviewer=self.reviewer,annotator_type='assistant',
                   saved_utc=datetime.now(timezone.utc).isoformat())
        with (self.output/name).open('x') as stream:json.dump(event,stream,indent=2);stream.write('\n')
        return event

    def relation(self,second_id,first_id=None,status='same_assertion',possible_first_ids=()):
        if status not in {'same_assertion','distinct_assertion','unclear','split_or_merge'}:
            raise ValueError('Unknown relation category')
        second=self.second[second_id];rid=second['review_id']
        offered={r['candidate_id'] for r in self.first.values() if r['review_id']==rid}
        if first_id is not None and first_id not in offered:raise ValueError('Wrong source article')
        if not set(possible_first_ids)<=offered:raise ValueError('Wrong possible source IDs')
        if (status=='same_assertion')!=(first_id is not None):raise ValueError('Certain pairing requires one ID')
        if status=='distinct_assertion' and possible_first_ids:raise ValueError('A distinct assertion has no possible match')
        if first_id is not None:
            for file in self.output.glob('relation_*.json'):
                old=json.loads(file.read_text())
                if old['review_id']==rid and old['first_id']==first_id:
                    raise ValueError('Certain pairing already used; inspect split/merge or duplicate assertions')
        return self._write('relation_'+second_id+'.json',dict(task='recall_relation',second_id=second_id,
            review_id=rid,first_id=first_id,status=status,possible_first_ids=list(possible_first_ids),
            reference_quote_sha256=second['quote_sha256']))

    def pipeline(self,second_id,stage,candidate_id=None,status='matched',possible_candidate_ids=()):
        if not self.lineage_verified:raise ValueError('Verify lineage before saving pipeline matches')
        if stage not in {'raw','verified'}:raise ValueError('Unknown pipeline stage')
        if status not in {'matched','no_match','unclear','not_observed'}:raise ValueError('Unknown match category')
        second=self.second[second_id];rid=second['review_id']
        baseline=self.w.baseline[str(second['page_id'])];present=baseline[stage+'_present']
        offered={c['candidate_id'] for c in baseline[stage]}
        if (status=='matched')!=(candidate_id is not None):raise ValueError('Certain match requires one ID')
        if candidate_id is not None and candidate_id not in offered:raise ValueError('Wrong candidate')
        if not set(possible_candidate_ids)<=offered:raise ValueError('Wrong possible candidates')
        if (status=='not_observed')!= (not present):raise ValueError('Preserve missing-stage coverage')
        if status in {'matched','no_match','not_observed'} and possible_candidate_ids:
            raise ValueError('Possible IDs belong only to an unclear case')
        if status=='unclear' and not possible_candidate_ids:
            raise ValueError('List possible candidates for an unclear pipeline match')
        if candidate_id is not None:
            for file in self.output.glob('pipeline_*.json'):
                old=json.loads(file.read_text())
                if old['stage']==stage and old['candidate_id']==candidate_id:
                    raise ValueError('Candidate already assigned; do not count it twice')
        return self._write('pipeline_'+second_id+'_'+stage+'.json',dict(task='pipeline_recall',
            second_id=second_id,review_id=rid,stage=stage,stage_present=bool(present),
            candidate_id=candidate_id,status=status,possible_candidate_ids=list(possible_candidate_ids),
            reference_quote_sha256=second['quote_sha256']))

    def save_article(self,index,choices):
        """Record explicit operator choices, not automatic quote/label matches.

        One triple per displayed second-inventory ID, sorted by its S-number:
        (first claims:N number, raw displayed index, verified displayed index).
        Zero means no observed match; a list gives explicitly possible indices.
        First-inventory split/merge choices can instead be a dict with status
        and possible fields. Every selected index is resolved to its original ID.
        Repeating an identical save is safe; changing a saved choice is rejected.
        """
        article=self.active[index];rid=article['review_id']
        rows=sorted((r for r in self.second.values() if r['review_id']==rid),key=lambda r:r['claim_id'])
        if len(choices)!=len(rows):raise ValueError('Supply one explicit triple per reference annotation')
        baseline=self.w.baseline[str(article['page_id'])];plan=[]
        for row,choice in zip(rows,choices):
            if len(choice)!=3:raise ValueError('Supply first/raw/verified choices')
            first,raw,verified=choice;sid=row['claim_id']
            if type(first) is int and first>=0:
                relation=dict(first_id='claims:'+str(first) if first else None,
                    status='same_assertion' if first else 'distinct_assertion',possible_first_ids=[])
            else:
                status=first['status'] if isinstance(first,dict) else 'unclear'
                options=first['possible'] if isinstance(first,dict) else first
                if not isinstance(options,list) or any(type(x) is not int or x<=0 for x in options):
                    raise ValueError('Unclear first-reference choices need positive candidate numbers')
                relation=dict(first_id=None,status=status,possible_first_ids=['claims:'+str(x) for x in options])
            plan.append(('relation',sid,relation))
            for stage,selection in [('raw',raw),('verified',verified)]:
                def candidate(number):
                    if type(number) is not int or not 1<=number<=len(baseline[stage]):raise ValueError('Wrong displayed index')
                    return baseline[stage][number-1]['candidate_id']
                if type(selection) is int and selection>=0:
                    entry=dict(candidate_id=candidate(selection) if selection else None,
                        status='matched' if selection else ('no_match' if baseline[stage+'_present'] else 'not_observed'),
                        possible_candidate_ids=[])
                elif isinstance(selection,list):
                    entry=dict(candidate_id=None,status='unclear',possible_candidate_ids=[candidate(x) for x in selection])
                else:raise ValueError('Choose a displayed index, zero, or explicit possible indices')
                plan.append((stage,sid,entry))
        created=0
        for kind,sid,fields in plan:
            name=('relation_'+sid if kind=='relation' else 'pipeline_'+sid+'_'+kind)+'.json'
            path=self.output/name
            if path.exists():
                old=json.loads(path.read_text())
                if any(old.get(k)!=v for k,v in fields.items()):raise ValueError('Saved judgment differs; preserve an explicit amendment')
                continue
            if kind=='relation':self.relation(sid,**fields)
            else:self.pipeline(sid,kind,**fields)
            created+=1
        return dict(article=rid,reference_annotations=len(rows),new_records=created)

    def export(self,destination,require_complete=True):
        if Path(destination).parent.resolve()==self.output.resolve():
            raise ValueError('Write categorical exports outside the event store')
        events=[json.loads(f.read_text()) for f in sorted(self.output.glob('*.json'))]
        common={'task','reviewer','annotator_type','saved_utc','second_id','review_id','reference_quote_sha256'}
        seen=set();paired=set();assigned=set()
        for event in events:
            if event['reviewer']!=self.reviewer or event['annotator_type']!='assistant':
                raise ValueError('Unexpected reviewer or annotator type')
            datetime.fromisoformat(event['saved_utc'])
            second=self.second[event['second_id']];rid=second['review_id']
            if event['review_id']!=rid or event['reference_quote_sha256']!=second['quote_sha256']:
                raise ValueError('Changed reference identity')
            if not re.fullmatch(r'[0-9a-f]{64}',event['reference_quote_sha256']):raise ValueError('Invalid reference hash')
            if event['task']=='recall_relation':
                if set(event)!=common|{'first_id','status','possible_first_ids'}:raise ValueError('Unexpected fields')
                offered={r['candidate_id'] for r in self.first.values() if r['review_id']==rid}
                if event['status'] not in {'same_assertion','distinct_assertion','unclear','split_or_merge'}:
                    raise ValueError('Unknown category')
                if (event['status']=='same_assertion')!=(event['first_id'] is not None):raise ValueError('Invalid certain match')
                if event['first_id'] is not None and event['first_id'] not in offered:raise ValueError('Unknown ID')
                if not set(event['possible_first_ids'])<=offered:raise ValueError('Unknown possible IDs')
                if event['status']=='distinct_assertion' and event['possible_first_ids']:raise ValueError('Invalid distinct relation')
                key=('relation',event['second_id'])
                if event['first_id'] is not None:
                    assignment=(rid,event['first_id'])
                    if assignment in paired:raise ValueError('Duplicate certain reference assignment')
                    paired.add(assignment)
            elif event['task']=='pipeline_recall':
                if set(event)!=common|{'stage','stage_present','candidate_id','status','possible_candidate_ids'}:
                    raise ValueError('Unexpected fields')
                stage=event['stage']
                if stage not in {'raw','verified'}:raise ValueError('Unknown stage')
                baseline=self.w.baseline[str(second['page_id'])]
                offered={c['candidate_id'] for c in baseline[stage]}
                present=bool(baseline[stage+'_present'])
                if type(event['stage_present']) is not bool or event['stage_present']!=present:raise ValueError('Changed coverage')
                if event['status'] not in {'matched','no_match','unclear','not_observed'}:raise ValueError('Unknown category')
                if (event['status']=='matched')!=(event['candidate_id'] is not None):raise ValueError('Invalid certain match')
                if (event['status']=='not_observed')!=(not present):raise ValueError('Invalid missing-stage record')
                if event['candidate_id'] is not None and event['candidate_id'] not in offered:raise ValueError('Unknown ID')
                if not set(event['possible_candidate_ids'])<=offered:raise ValueError('Unknown possible IDs')
                if event['status']!='unclear' and event['possible_candidate_ids']:raise ValueError('Unexpected possible IDs')
                if event['status']=='unclear' and not event['possible_candidate_ids']:raise ValueError('Missing possible IDs')
                key=('pipeline',event['second_id'],stage)
                if event['candidate_id'] is not None:
                    assignment=(stage,event['candidate_id'])
                    if assignment in assigned:raise ValueError('Duplicate certain pipeline assignment')
                    assigned.add(assignment)
            else:raise ValueError('Unknown event type')
            if key in seen:raise ValueError('Duplicate review record')
            seen.add(key)
        summary=summarize_links(list(self.first.values()),list(self.second.values()),events)
        if require_complete and not summary['full_review_complete']:raise ValueError('Review is incomplete')
        value=dict(schema='proquest-manual-semantic-recall-v1',source_prose_included=False,
                   annotator_type='assistant',events=events,summary=summary,
                   source_artifact_sha256=self.artifact_hashes)
        with Path(destination).open('x') as stream:json.dump(value,stream,indent=2);stream.write('\n')
        return dict(records=len(events),sha256=digest(Path(destination).read_text()),
                    full_review_complete=summary['full_review_complete'])
