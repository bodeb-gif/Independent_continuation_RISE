"""Assemble VM-only claim files and a readable results notebook after auditing."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parent
subprocess.run([sys.executable,str(root/'audit.py')],check=True)
summary=json.loads((root/'summary.json').read_text())
audit=json.loads((root/'audit.json').read_text())
sample=json.loads((root.parent/'sample.json').read_text())
groups={'claims':[],'unclear_candidates':[]}
for row in sample:
    value=json.loads((root/'articles'/(row['review_id']+'.json')).read_text())
    for group,records in groups.items():
        for i,claim in enumerate(value[group],1):
            records.append({'review_id':row['review_id'],'page_id':row['page_id'],
                'date':row['date'],'publisher':row['publisher'],
                'claim_id':row['review_id']+('-S' if group=='claims' else '-U')+str(i).zfill(3),
                'provenance':value['provenance'],**claim})
assert len(groups['claims'])==summary['counts']['definite_forecasts']
assert len(groups['unclear_candidates'])==summary['counts']['unclear_candidates']
for name,records in groups.items():
    path=root/('claims_vm_only.jsonl' if name=='claims' else 'unclear_vm_only.jsonl')
    text=''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in records)
    if path.exists():
        assert path.read_text()==text
    else:
        with path.open('x') as f:f.write(text)
    assert [json.loads(s) for s in path.read_text().splitlines()]==records
    assert len({r['claim_id'] for r in records})==len(records)
nbpath=Path.cwd()/'ProQuest_Recall_215_Source_Extraction_20261031.ipynb'
nb=json.loads(nbpath.read_text())
cell={'cell_type':'markdown','metadata':{'source_extraction_final_summary':True},'source':[
    '## Completed results\n',
    f"**{summary['completed_articles']}/215 articles; {len(groups['claims'])} extracted forecast claims; {len(groups['unclear_candidates'])} uncertain candidates.**\n\n",
    f"Audit passed. All {audit['original_files_unchanged']:,} earlier study files are unchanged.\n\n",
    'This is a separate model extraction pass alongside Bode’s existing human validation. It is not adjudicated gold, and no new recall estimate has been calculated.\n\n',
    'Full targets, supporting quotations, attribution, conditions and source positions are in `'+str(root.relative_to(Path.cwd()))+'/claims_vm_only.jsonl`. Uncertain candidates are in `unclear_vm_only.jsonl`; article inventories and raw responses are preserved in `articles/` and `attempts/`. These source-bearing files stay in TDM.\n\n',
    'The source-free `categorical_claims.csv` and `article_summary.csv` provide controlled labels and counts. No label-based deduplication was applied.\n']}
nb['cells']=[c for c in nb['cells'] if not c.get('metadata',{}).get('source_extraction_final_summary')]
nb['cells'].insert(1,cell)
if not any(c.get('metadata',{}).get('source_extraction_viewer') for c in nb['cells']):
    nb['cells'].append({'cell_type':'code','execution_count':None,
        'metadata':{'source_extraction_viewer':True},'outputs':[],
        'source':['# Optional: change review_id to inspect an article within TDM.\n',
            "review_id = 'PQ-R215-001'\n",
            "article = json.loads((root/'articles'/(review_id+'.json')).read_text())\n",
            "print(json.dumps(article, indent=2, ensure_ascii=False))\n"]})
nbpath.write_text(json.dumps(nb,indent=2)+'\n')
hashes={name:hashlib.sha256((root/name).read_bytes()).hexdigest()
        for name in ('summary.json','audit.json','claims_vm_only.jsonl','unclear_vm_only.jsonl',
                     'categorical_claims.csv','article_summary.csv')}
(root/'final_output_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
print('VM-only consolidated files verified; results notebook ready.')
print(json.dumps(hashes,indent=2))
