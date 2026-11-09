from pathlib import Path
import json,re,urllib.request,urllib.parse,concurrent.futures
w=Path(__file__).resolve().parent
s=(w/'before/references.tex').read_text()
tasks=[]
for chunk in re.split(r'(?=\\bibitem)',s)[1:]:
 key=re.search(r'\\bibitem\[[^\n]*?\]\{([^}]+)\}',chunk).group(1)
 u=re.search(r'\\url\{https://doi.org/([^}]+)\}',chunk)
 if u and not u.group(1).startswith('10.48550'):
  tasks.append((key,u.group(1)))
tasks.append(('ppiplus_published','10.1214/26-AOAS2215'))
def get(item):
 key,doi=item
 try:
  url='https://api.crossref.org/works/'+urllib.parse.quote(doi,safe='')
  req=urllib.request.Request(url,headers={'User-Agent':'ManuscriptReferenceAudit/1.0'})
  with urllib.request.urlopen(req,timeout=20) as r:data=json.load(r)['message']
  return key,{'doi':doi,'metadata':data,'status':'ok'}
 except Exception as e:return key,{'doi':doi,'status':'error','error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:results=dict(pool.map(get,tasks))
(w/'reference_metadata.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
for key,r in results.items():
 d=r.get('metadata',{})
 print(key,r['status'],d.get('title'),d.get('container-title'),d.get('volume'),d.get('issue'),d.get('page'),d.get('published',{}).get('date-parts'),'; '.join(x.get('family','') for x in d.get('author',[])),sep=' | ')
