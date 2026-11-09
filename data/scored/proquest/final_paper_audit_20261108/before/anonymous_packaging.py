"""Create numbered reviewer resources and recursively audit identity-bearing content."""
from pathlib import Path
import io,json,hashlib,re,zipfile
import fitz
HERE=Path(__file__).resolve().parent
REPO=HERE.parent
OUT=REPO/'data/scored/proquest/review_revision_20261107'
BANNED=re.compile(r'(?i)bodebosell|bode[ _]econ|bode\s+bosell|diego\s+mardian|jeremy(?:sstuff|\s+liu|26@)|vincent\s+wang|774b68f|election_arm|bodeb@|vzwang33@|diegomardian10@|/Users/|/home/[^/\s]+/')


def inspect_bytes(name,payload):
    findings=[]
    if name.endswith('.zip'):
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            for item in z.namelist():findings+=inspect_bytes(item,z.read(item))
    elif name.endswith('.pdf'):
        d=fitz.open(stream=payload,filetype='pdf')
        text='\n'.join(p.get_text() for p in d)+'\n'+json.dumps(d.metadata)
        if BANNED.search(text):findings.append(name)
    elif name.endswith(('.tex','.py','.md','.txt','.csv','.json','.cls')):
        if BANNED.search(payload.decode('utf-8',errors='replace')):findings.append(name)
    if BANNED.search(name):findings.append(name+' (filename)')
    return findings


def write_zip(path,entries):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for name,payload in sorted(entries.items()):
            item=zipfile.ZipInfo(name,date_time=(2026,11,7,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16
            z.writestr(item,payload)
    findings=inspect_bytes(path.name,path.read_bytes())
    if findings:raise ValueError('Anonymous archive identity findings: '+str(findings))


def package_resources():
    supp=HERE/'supplementary'
    # The full log and sensitivity belong in resource 3; other source-free files in 2.
    names3={'recall_decision_log.json','recall_decision_summary.json','recall_source_matching_sensitivity.json','second_reference_capture.csv','second_reference_reassessment.csv'}
    files2={p.name:p.read_bytes() for p in supp.iterdir() if p.is_file() and p.name not in names3 and p.suffix in ['.csv','.json','.py','.md','.tex','.pdf']}
    files2['OnlineResource1.tex']=(HERE/'OnlineResource1.tex').read_bytes()
    # Resource 1 source expects its two compiled input exhibits in supplementary/.
    for name in ['recall_direction_selection.pdf','provenance_note.pdf']:
        files2['supplementary/'+name]=(supp/name).read_bytes()
    files2['README.txt']=('Online Resource 2: Anonymous source-free replication archive.\n'
        'Extract all files into one directory. FILE_INDEX.csv maps every file to its purpose.\n'
        'Use Python 3 with NumPy, pandas, SciPy and Matplotlib. No network/model calls.\n'
        'Run: python reproduce_estimators.py\n'
        'Run: python reproduce_review_checks.py\n'
        'Run: python reproduce_figures.py\n'
        'Compile OnlineResource1.tex with pdflatex twice to rebuild Online Resource 1.\n'
        'Candidate data include no licensed text or source quotations. The economic cells\n'
        'and review scores reproduce numerical estimates; source-level interpretation\n'
        'requires authorized ProQuest TDM access. Recall matching is in Online Resource 3.\n'
        'An anonymous repository link is not yet available. This archive is ready for\n'
        'private reviewer distribution or upload by the author to an anonymous service.\n').encode()
    files2['requirements.txt']=b'numpy\npandas\nscipy\nmatplotlib\n'
    categories={
        'review_historical_estimators.csv':'Main human-rescore table; 18 estimator rows',
        'historical_review_numeric.csv':'Anonymous numerical input to all historical review estimators',
        'review_historical_frame_cells.csv':'Four known machine-frame cells for portable ratio reproduction',
        'review_field_agreement.csv':'Main meaning section; common support and label exposure for all fields',
        'review_era_precision.csv':'Main selection era split and supplementary era table',
        'review_historical_coverage.csv':'Online Resource 1, Sect. S7 historical decade coverage figure',
        'historical_coverage.pdf':'Online Resource 1, Sect. S7 historical coverage figure',
        'additional_comparisons.tex':'Online Resource 1, Sect. S7 coverage, fields, directional and modern topic exhibits',
        'review_interpretation_failures.csv':'Main meaning section and Online Resource 1 Table S3',
        'review_interpretation_waterfall.csv':'Ordered decomposition of original-reference supported interpretation',
        'review_block_t_sensitivity.csv':'Main uncertainty sensitivity; all 15 block-t intervals',
        'review_economic_block_totals.csv':'Sufficient block totals to reproduce 15 block-t intervals',
        'review_modern_interval_diagnostics.json':'Paired sparse-support checks for original and additional modern review',
        'review_three_category_skill.json':'Original-band three-category Peirce scores and exact weighted cells',
        'review_precision_planning.csv':'Illustrative labels needed for five-point half-width, conditional assumptions',
        'additional_modern_fresh_human_rescore.csv':'All four scoring variants, both estimators and human response sets',
        'reviewer_specific_rescore_primary.csv':'Both original reviewers and modern/historical primary estimators',
        'pipeline_documentation.md':'Model versions, retrieval query, archived prompts and deployment limitations',
        'README.md':'Detailed guide to original supporting data; numbered index is authoritative',
    }
    import csv
    stream=io.StringIO();w=csv.writer(stream);w.writerow(['file','purpose'])
    for name in sorted(files2):
        purpose=categories.get(name,'Source-free '+name.replace('_',' ').rsplit('.',1)[0]+'; retain its explicit frame and uncertainty fields')
        w.writerow([name,purpose])
    files2['FILE_INDEX.csv']=stream.getvalue().encode()
    write_zip(HERE/'OnlineResource2.zip',files2)
    files3={p.name:p.read_bytes() for p in supp.iterdir() if p.name in names3}
    assert 'recall_decision_log.json' in files3
    log=json.loads(files3['recall_decision_log.json']);assert len(log['events'])==1389 and all(e['annotator_type']=='assistant' for e in log['events'])
    # Preserve all original event bytes; no metadata reattribution to humans.
    files3['recall_decision_summary.json']=json.dumps(log['summary'],indent=2).encode()
    files3['README.txt']=('Online Resource 3: AI-performed recall matching against two human inventories.\n'
        'The full 1,389-event decision log preserves the original export byte for byte.\n'
        'All decisions are AI coding-agent (OpenAI Codex) judgments; the author\n'
        'reviewed and approved that original log. Its runtime model snapshot is unrecorded.\n'
        'The separate reassessment table covers 124 ambiguous events in 42 articles;\n'
        'those later AI judgments have not received separate human approval.\n'
        'Human inventory provenance is described in Online Resource 1, section S2.\n'
        'No licensed article text or source quotations are included.\n'
        'SHA256 recall_decision_log.json: '+hashlib.sha256(files3['recall_decision_log.json']).hexdigest()+'\n').encode()
    write_zip(HERE/'OnlineResource3.zip',files3)
    return {'resource2_files':len(files2),'resource3_files':len(files3),'recall_events':1389,'identity_findings':[]}
