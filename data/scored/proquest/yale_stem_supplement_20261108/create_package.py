"""Build a named admissions copy from the checked journal manuscript; do not change analysis."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,zipfile
import fitz
ROOT=Path(__file__).resolve().parents[4]
W=Path(__file__).resolve().parent
SOURCE=ROOT/'Sol_paper'
P=SOURCE/'yale_stem'
TEX='/Library/TeX/texbin/pdflatex'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source_names=['main.tex','references.tex','evaluation_framework.tex','review_agreement_tables.tex','review_estimator_table.tex','sn-jnl.cls','manuscript.pdf','OnlineResource1.tex','OnlineResource1.pdf','OnlineResource2.zip','OnlineResource3.zip','anonymous_submission.zip','author_details_private.txt']
before={n:sha(SOURCE/n) for n in source_names}
P.mkdir(exist_ok=True);(P/'figures').mkdir(exist_ok=True);(P/'supplementary').mkdir(exist_ok=True)
for name in ['references.tex','evaluation_framework.tex','review_agreement_tables.tex','review_estimator_table.tex','sn-jnl.cls','OnlineResource3.zip']:
 shutil.copy2(SOURCE/name,P/name)
for name in ['measurement.pdf','historical_coverage.pdf']:shutil.copy2(SOURCE/'figures'/name,P/'figures'/name)
s=(SOURCE/'main.tex').read_text()
s=s.replace('pdfauthor={},pdfsubject={Anonymous research manuscript}','pdfauthor={Bode Bosell},pdfsubject={Research manuscript prepared for the Yale STEM Research Supplement}')
s=s.replace(r'\begin{document}',r'''% Compact the title-page spacing to keep the named contribution statement together.
\usepackage{etoolbox}
\makeatletter
\patchcmd{\@maketitle}{\vskip21pt}{\vskip0pt}{}{\errmessage{Title top-spacing patch failed}}
\patchcmd{\@maketitle}{\vskip24pt}{\vskip8pt}{}{\errmessage{Title contact-spacing patch failed}}
\patchcmd{\@maketitle}{\vskip24pt}{\vskip8pt}{}{\errmessage{Title abstract-spacing patch failed}}
\patchcmd{\@maketitle}{\vskip36pt}{\vskip12pt}{}{\errmessage{Title bottom-spacing patch failed}}
\patchcmd{\@maketitle}{Corresponding author(s). E-mail(s):}{Corresponding author:}{}{\errmessage{Author label patch failed}}
\makeatother
\begin{document}''',1)
s=s.replace(r'\author{Anonymous manuscript}',r'''\author*{\fnm{Bode}\sur{Bosell}}
\email{bodeb@bu.edu}
\affil{\orgname{Boston University}, \orgaddress{\city{Boston}, \state{Massachusetts}, \country{USA}}}''')
s=s.replace(r'\maketitle'+'\n'+r'\unboldmath',r'''\maketitle
\unboldmath
\input{contributor_statement}
\clearpage''',1)
s=s.replace('Reviewer 1 is the author; reviewer 2 is a collaborator.','Reviewer 1 is Bode Bosell (Boston University), the author; reviewer 2 is Diego Mardian (Arizona State University).',1)
s=s.replace(r'\textbf{Contributions and acknowledgments.} The sole author led the research and manuscript. Identifying details are supplied privately for submission.','')
(P/'main.tex').write_text(s)
(P/'contributor_statement.tex').write_text(r'''\begin{minipage}{\linewidth}
\small
\textbf{Author contribution}\par\smallskip
Bode Bosell led the conceptualization, methodology, software, formal analysis, investigation, validation, data curation, visualization, and manuscript writing and revision. Computational assistance is disclosed in the manuscript.\par\medskip
\textbf{Acknowledgments}\par\smallskip
The author thanks \textbf{Diego Mardian} (Arizona State University) for human annotation and validation of newspaper forecasts and for comments on the manuscript. The author also thanks \textbf{Vincent Wang} and \textbf{Jeremy Liu} (Boston University) for their contributions to the project.
\end{minipage}
''')
# Name the two human reviewers in the provenance exhibit without reattributing any AI log.
supp=(SOURCE/'OnlineResource1.tex').read_text().replace('pdfauthor={}','pdfauthor={Bode Bosell}')
(P/'OnlineResource1.tex').write_text(supp)
provenance=(SOURCE/'supplementary/provenance_note.tex').read_text()
provenance=provenance.replace('The two human reviewers completed candidate annotation,','Bode Bosell (Boston University; reviewer 1) and Diego Mardian (Arizona State University; reviewer 2) completed candidate annotation,',1)
(P/'supplementary/provenance_note.tex').write_text(provenance)
shutil.copy2(SOURCE/'supplementary/recall_direction_selection.pdf',P/'supplementary/recall_direction_selection.pdf')
B=W/'latex';B.mkdir(exist_ok=True)
def compile_at(cwd,name,runs):
 for i in range(runs):
  r=subprocess.run([TEX,'-interaction=nonstopmode','-halt-on-error',f'-output-directory={B}',name+'.tex'],cwd=cwd,capture_output=True,text=True)
  (W/f'{name}-run-{i+1}.log').write_text(r.stdout+r.stderr)
  assert r.returncode==0,(name,'compile failed')
 log=(B/(name+'.log')).read_text()
 warnings=[l for l in log.splitlines() if 'Overfull' in l or 'undefined' in l or 'LaTeX Warning' in l]
 assert not warnings,(name,warnings)
 return B/(name+'.pdf')
shutil.copy2(compile_at(P/'supplementary','provenance_note',2),P/'supplementary/provenance_note.pdf')
shutil.copy2(compile_at(P,'OnlineResource1',2),P/'OnlineResource1.pdf')
shutil.copy2(compile_at(P,'main',3),P/'manuscript.pdf')
# Keep all numerical replication inputs and the categorical decision log unchanged.
with zipfile.ZipFile(SOURCE/'OnlineResource2.zip') as z:entries={n:z.read(n) for n in z.namelist()}
entries['OnlineResource1.tex']=(P/'OnlineResource1.tex').read_bytes()
entries['provenance_note.tex']=(P/'supplementary/provenance_note.tex').read_bytes()
entries['provenance_note.pdf']=(P/'supplementary/provenance_note.pdf').read_bytes()
entries['supplementary/provenance_note.pdf']=(P/'supplementary/provenance_note.pdf').read_bytes()
entries['README.txt']=entries['README.txt'].replace(b'Anonymous source-free replication archive.',b'Source-free replication archive accompanying the named Yale manuscript.')
entries['README.md']=entries['README.md'].replace(b'# Anonymous supporting materials',b'# Supporting materials for the named Yale manuscript',1)
with zipfile.ZipFile(P/'OnlineResource2.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n,data in sorted(entries.items()):z.writestr(n,data)
(P/'README.txt').write_text('''Yale STEM Research Supplement - editable named manuscript

Open main.tex in Overleaf and select pdfLaTeX; compile at least twice.
The manuscript.pdf in this package is the compiled research paper.

Author: Bode Bosell, Boston University.
Acknowledged contributors: Diego Mardian (Arizona State University),
Vincent Wang and Jeremy Liu (Boston University).
The opening page states the author contribution and acknowledgments.
Methods identifies Bode and Diego as reviewers 1 and 2.
The scientific results and computational-assistance disclosure are retained.

OnlineResource1.pdf contains supplementary results and methods.
OnlineResource2.zip contains source-free replication data and scripts.
OnlineResource3.zip contains the categorical recall matching log and sensitivity.
To rebuild OnlineResource1.pdf, compile supplementary/provenance_note.tex
with its output in supplementary/, then compile OnlineResource1.tex twice.
The supplied OnlineResource1.pdf is already compiled.

Yale's research supplement form accepts a research paper, abstract or poster
and asks applicants to explain their own contributions to collaborative work:
https://admissions.yale.edu/supplementary
Use the compiled PDF as the research-paper attachment; this ZIP is for editing.
No admission application has been submitted by this workflow.
''')
# Verify names, metadata, references, labels, and disallowed private contacts.
d=fitz.open(P/'manuscript.pdf');text='\n'.join(page.get_text() for page in d)
names=['Bode Bosell','Diego Mardian','Vincent Wang','Jeremy Liu']
assert all(name in d[0].get_text() for name in names),'All names must be visible on the opening page'
assert all(name in text for name in names)
assert d.metadata['author']=='Bode Bosell'
assert 'Anonymous manuscript' not in text and 'Identifying details are supplied privately' not in text
private_contacts=['diegomardian10@gmail.com','vzwang33@gmail.com','jeremy26@bu.edu']
assert not any(x in text for x in private_contacts)
for name in ['references.tex','evaluation_framework.tex','review_agreement_tables.tex','review_estimator_table.tex']:
 assert sha(P/name)==before[name]
# No body changes other than the recorded reviewer identification and attribution.
orig=(SOURCE/'main.tex').read_text();a=orig[orig.index(r'\section{Introduction}'):orig.index(r'\section*{Statements and declarations}')]
b=s[s.index(r'\section{Introduction}'):s.index(r'\section*{Statements and declarations}')]
b=b.replace('Reviewer 1 is Bode Bosell (Boston University), the author; reviewer 2 is Diego Mardian (Arizona State University).','Reviewer 1 is the author; reviewer 2 is a collaborator.')
assert a==b
counter='/Library/TeX/texbin/texcount'
r=subprocess.run([counter,'-merge','-incbib','-sum=1,1,1,0,0,0,0','-brief','main.tex'],cwd=P,capture_output=True,text=True,check=True)
words=int(re.search(r'^(\d+): File:',r.stdout,re.M).group(1));assert 7000<=words<=7500
receipt={'author':'Bode Bosell','acknowledged_contributors':names[1:],'all_names_on_first_page':True,'words_including_references':words,'pages':len(d),'scientific_body_unchanged_except_named_reviewers':True,'journal_source_hashes_unchanged':True,'private_contributor_emails_excluded':True,'source_hashes':before,'pdf_sha256':sha(P/'manuscript.pdf')}
# Render all pages for visual verification.
R=W/'rendered';R.mkdir(exist_ok=True)
for i,page in enumerate(d,1):page.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(R/f'main-{i}.png')
d.close()
with fitz.open(P/'OnlineResource1.pdf') as doc:
 for i,page in enumerate(doc,1):page.get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(R/f'supplement-{i}.png')
files=[p for p in P.rglob('*') if p.is_file() and p.suffix in ['.tex','.cls','.pdf','.zip','.txt']]
Z=W/'Bode_Bosell_Yale_STEM_Overleaf_2026-11-08.zip'
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(files):z.write(p,p.relative_to(P).as_posix())
assert before=={n:sha(SOURCE/n) for n in source_names}
receipt['zip_sha256']=sha(Z);receipt['project_directory']=str(P)
(W/'build_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='source_hashes'},indent=2))
