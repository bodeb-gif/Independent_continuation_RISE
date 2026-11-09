from pathlib import Path
import zipfile,subprocess,json,hashlib,re,sys
import fitz
ROOT=Path(__file__).resolve().parents[4]
W=Path(__file__).resolve().parent
P=ROOT/'Sol_paper'
TEX='/Library/TeX/texbin/pdflatex'
stand=W/'standalone';stand.mkdir(exist_ok=True)
with zipfile.ZipFile(P/'anonymous_submission.zip') as z:
 assert z.testzip() is None
 z.extractall(stand)
supp=stand/'replication';supp.mkdir(exist_ok=True)
with zipfile.ZipFile(stand/'OnlineResource2.zip') as z:
 assert z.testzip() is None
 z.extractall(supp)
def plain(path):
 with fitz.open(path) as doc:return '\n'.join(' '.join(page.get_text().split()) for page in doc)
results={}
for directory,name,runs,reference in [(stand,'main',3,P/'manuscript.pdf'),(supp,'OnlineResource1',2,P/'OnlineResource1.pdf')]:
 for i in range(runs):
  proc=subprocess.run([TEX,'-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=directory,capture_output=True,text=True)
  (W/f'standalone_{name}_{i+1}.log').write_text(proc.stdout+proc.stderr)
  assert proc.returncode==0,(name,proc.returncode)
 log=(directory/(name+'.log')).read_text()
 warnings=[line for line in log.splitlines() if 'Overfull' in line or 'undefined' in line or 'LaTeX Warning' in line]
 assert not warnings,warnings
 assert plain(directory/(name+'.pdf'))==plain(reference),name
 results[name]={'runs':runs,'pdf_text_matches':True,'warnings':warnings}
for script in ['reproduce_estimators.py','reproduce_review_checks.py','reproduce_figures.py']:
 proc=subprocess.run([sys.executable,script],cwd=supp,capture_output=True,text=True)
 (W/('portable_'+script+'.log')).write_text(proc.stdout+proc.stderr)
 assert proc.returncode==0,(script,proc.stderr)
 results[script]={'returncode':proc.returncode,'output':proc.stdout.strip()}
results['zip_sha256']=hashlib.sha256((P/'anonymous_submission.zip').read_bytes()).hexdigest()
(W/'standalone_receipt.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
