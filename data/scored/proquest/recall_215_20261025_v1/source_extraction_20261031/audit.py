"""Offline verification inside TDM, with no service calls or source export."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import runner as r

study=root.parent
spec=r.read(root/'specification.json')
sample=r.read(study/'sample.json')
sources=r.read(study/'sources_vm_only.json')
assert r.original_hashes(study,root)==spec['original_input_hashes']
assert r.sha(root/'runner.py')==spec['runner_sha256']
assert r.sha(root/'expected_sample.json')==spec['expected_sample_sha256']
counts=Counter()
for row in sample:
    result=r.read(root/'articles'/(row['review_id']+'.json'))
    assert result['review_id']==row['review_id'] and result['page_id']==row['page_id']
    text=sources[row['page_id']]['ocr_text']
    assert hashlib.sha256(text.encode()).hexdigest()==row['text_sha256']==result['text_sha256']
    attempt=r.read(root/'attempts'/(row['review_id']+'_'+result['saved_utc']+'.json'))
    raw=attempt['response']; choice=raw['choices'][0]
    assert choice['finish_reason']=='stop'
    normalized=r.normalize(json.loads(choice['message']['content']),text)
    assert normalized=={k:result[k] for k in ('article_complete','claims','unclear_candidates')}
    assert result['provenance']['method']=='model_extraction'
    assert result['provenance']['prior_labels_supplied'] is False
    assert result['provenance']['returned_model']==raw.get('model')
    claims=result['claims']
    counts['definite_forecasts']+=len(claims)
    counts['unclear_candidates']+=len(result['unclear_candidates'])
    counts['zero_forecast_articles']+=not claims
    counts['numeric_source_horizons']+=sum(c['horizon_months'] is not None for c in claims)
    counts['repeated_source_spans_retained']+=len(claims)-len({(c['source_span']['start'],c['source_span']['end']) for c in claims})
summary=r.read(root/'summary.json')
assert summary['status']=='complete' and summary['completed_articles']==len(sample)==215
assert dict(counts)==summary['counts'] and summary['original_inputs_unchanged'] is True
audit={'passed':True,'articles':len(sample),'counts':dict(counts),
       'original_files_unchanged':len(spec['original_input_hashes']),
       'all_saved_responses_and_source_spans_reproduced':True,'service_calls':0,
       'returned_models':sorted({r.read(p)['provenance']['returned_model'] for p in (root/'articles').glob('*.json')})}
print(json.dumps(audit,indent=2))
path=root/'audit.json'
if path.exists():
    assert r.read(path)==audit
else:
    r.save(path,audit)
