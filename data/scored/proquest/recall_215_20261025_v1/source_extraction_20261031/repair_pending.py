"""Complete pending source inventories with explicit schema-error feedback.

Run only after runner.py exits. Prior validation and pipeline labels stay hidden.
Completed articles are never overwritten. Every repair response is preserved.
"""
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import runner as r

def main():
    study=root.parent
    sample=r.read(study/'sample.json')
    sources=r.read(study/'sources_vm_only.json')
    frozen=r.read(root/'specification.json')['original_input_hashes']
    assert r.original_hashes(study,root)==frozen
    pending=[row for row in sample if not (root/'articles'/(row['review_id']+'.json')).exists()]
    print('Pending articles:',len(pending),flush=True)
    if '--run' not in sys.argv:
        return
    reminder='\nStrict output schema: '+json.dumps({k:sorted(v) for k,v in r.ENUMS.items()})
    reminder+='\nUse unclear when uncertain; topic can be other. Never use unsupported numeric horizons. Missing/unclear source horizons have null horizon_months. Return complete JSON, preserving verbatim quotations.'
    repair_prompt=r.PROMPT+reminder
    repair_spec={'repair_runner_sha256':r.sha(__file__),
        'base_runner_sha256':r.sha(root/'runner.py'),
        'prompt_sha256':hashlib.sha256(repair_prompt.encode()).hexdigest(),
        'method':'model_extraction','prior_reference_labels_supplied':False,
        'feedback':'Only this pass own invalid response and deterministic validation error.',
        'original_input_hashes':frozen}
    specpath=root/'repair_specification.json'
    if specpath.exists():
        assert r.read(specpath)==repair_spec
    else:
        r.save(specpath,repair_spec)
    sys.path.insert(0,str(Path.cwd()))
    import extract_gpt as eg
    base,keypath,_=eg.discover_config('gpt_sample.txt')
    credential=Path(keypath).read_text().strip()
    for row in pending:
        text=sources[row['page_id']]['ocr_text']
        assert hashlib.sha256(text.encode()).hexdigest()==row['text_sha256']
        messages=[{'role':'system','content':repair_prompt},{'role':'user','content':json.dumps({
            'article_id':row['page_id'],'printed':row['date'],
            'publisher':row['publisher'],'article_text':text})}]
        # Give feedback only on a complete response from this new source-only pass.
        for old in sorted((root/'attempts').glob(row['review_id']+'_*.json'),reverse=True):
            raw=r.read(old)['response']
            choice=raw['choices'][0]
            if choice.get('finish_reason')!='stop': continue
            content=choice['message']['content']
            try:
                r.normalize(json.loads(content),text)
            except (ValueError,TypeError,KeyError) as error:
                messages.extend([{'role':'assistant','content':content},
                    {'role':'user','content':'Your reply failed validation: '+str(error)+
                     '. Correct the schema using the strict allowed values above. Re-read the supplied source, and return the whole inventory. Do not guess missing source information.'}])
            break
        for attempt in range(6):
            stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')
            payload={'model':'gpt_4o','temperature':0,'max_tokens':12000,
                     'response_format':{'type':'json_object'},'messages':messages}
            encoded=json.dumps(payload).encode()
            try:
                request=urllib.request.Request(base.rstrip('/')+'/chat/completions',data=encoded,
                    headers={'Authorization':'Bearer '+credential,'Content-Type':'application/json'})
                with urllib.request.urlopen(request,timeout=180) as response:
                    raw=json.load(response)
                r.save(root/'attempts'/(row['review_id']+'_'+stamp+'.json'),{
                    'request_sha256':hashlib.sha256(encoded).hexdigest(),
                    'repair_specification_sha256':r.sha(specpath),'response':raw})
                choice=raw['choices'][0]
                if choice.get('finish_reason')!='stop': raise ValueError('Incomplete model response')
                content=choice['message']['content']
                try:
                    result=r.normalize(json.loads(content),text)
                except (ValueError,TypeError,KeyError) as error:
                    messages.extend([{'role':'assistant','content':content},
                        {'role':'user','content':'Correct this deterministic schema error and return the complete inventory: '+str(error)}])
                    raise
                result.update(review_id=row['review_id'],page_id=row['page_id'],
                    text_sha256=row['text_sha256'],saved_utc=stamp,
                    provenance={'method':'model_extraction','requested_model':'gpt_4o',
                        'returned_model':raw.get('model'),'prior_labels_supplied':False,
                        'repair_specification_sha256':r.sha(specpath)})
                r.save(root/'articles'/(row['review_id']+'.json'),result)
                summary=r.summarize(root,sample,True)
                print('Repaired '+row['review_id']+'; completed '+str(summary['completed_articles'])+'/215',flush=True)
                break
            except urllib.error.HTTPError as error:
                detail=error.read().decode(errors='replace')
                r.save(root/'errors'/(row['review_id']+'_'+stamp+'.json'),{'http_status':error.code,'detail':detail})
                daily=any(w in detail.lower() for w in ('cost/day','token/day','tokens/day','per-day','per day','daily','day-rate'))
                print('Repair HTTP '+str(error.code),flush=True)
                if error.code in (401,403) or (error.code==429 and daily):
                    raise SystemExit('Service limit; results preserved')
                time.sleep(45)
            except (ValueError,TypeError,KeyError) as error:
                r.save(root/'errors'/(row['review_id']+'_'+stamp+'.json'),{'error_type':type(error).__name__,'message':str(error)[:250]})
                print('Repair validation: '+str(error),flush=True)
                time.sleep(3)
    unchanged=r.original_hashes(study,root)==frozen
    assert unchanged
    summary=r.summarize(root,sample,unchanged)
    print(json.dumps(summary,indent=2),flush=True)
    if summary['status']!='complete': sys.exit(2)

if __name__=='__main__': main()
