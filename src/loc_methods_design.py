"""Prepare the LOC methods design and logical requests, with no provider calls.

This module has no network or credential interface. A prepared request still
needs a provider adapter, frozen settings and the documented evaluation gates.
"""

import argparse
import hashlib
import json
from pathlib import Path

from loc_review_comparison import read_jsonl, sha256, write_jsonl


ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / 'data/scored/loc/methods_design_20261124'
COMPARISON = ROOT / 'data/scored/loc/comparison_20261124'
PROMPTS = ROOT / 'docs/loc/prompts'
CASE_KEYS = {'claim_id','page_id','date','publisher','candidate_quote','issue_url',
             'ocr_url','ocr_text','source_ocr_available','allowed_input_modes','run_mode_must_be_declared'}
PREDICTION_KEYS = {'claim_id','input_mode','evidence_quote','source_location',
                   'horizon_text','speaker_name','ambiguity_note','is_forecast',
                   'quote_support','topic','direction','scope'}
PRIOR_KEYS = PREDICTION_KEYS - {'ambiguity_note'}
STAGE_FILES = {'one_pass':'one_pass_v1.txt','verify_prior':'verify_pass_v1.txt',
               'independent_reader':'independent_reader_v1.txt'}
DEVELOPMENT_ABLATIONS = [
    {'id':'article_layout_context','priority':1,'target':'speaker/scope accuracy',
     'variants':['full page','fixed local window','article/layout reconstruction'],
     'control':'Same page and model; retain offset mapping and localization failures'},
    {'id':'evidence_first','priority':1,'target':'source-supported field accuracy',
     'variants':['joint labeling','explicit per-field source spans then labeling'],
     'control':'Version extra evidence schema; measure unsupported spans and extra token cost'},
    {'id':'rubric_examples_decomposition','priority':1,'target':'topic/forecast-boundary accuracy',
     'variants':['instructions only','adjudicated development examples','decomposed task'],
     'control':'Equal-length instruction comparison; no evaluation examples'},
    {'id':'selective_cascade','priority':1,'target':'cost at similar forecast accuracy',
     'variants':['always small','always strong','fixed development routing rules'],
     'control':'Report routed fraction, abstentions, full-sample accuracy and human workload'},
    {'id':'classical_baselines','priority':2,'target':'forecast validity',
     'variants':['majority','fixed regex','word/character TF-IDF logistic classifier'],
     'control':'Training/tuning on development source pages only'},
    {'id':'independent_ensemble','priority':2,'target':'error reduction and selective coverage',
     'variants':['three same-family readings','three different-family readings'],
     'control':'Three calls, explicit correlation; free-text disagreements not silently voted away'},
    {'id':'scan_assisted_ocr','priority':2,'target':'OCR/layout failures',
     'variants':['raw OCR','same source plus image/crop'],
     'control':'Prespecified source-quality subset and independently audited image-based reference'},
    {'id':'selective_prediction','priority':2,'target':'accuracy at fixed coverage',
     'variants':['always answer','source/uncertainty-based abstention'],
     'control':'Operational abstention distinct from uncertain class; all cases remain in denominators'},
    {'id':'domain_adaptation','priority':3,'target':'small-model measurement quality',
     'variants':['additional development annotation','training-size learning curves'],
     'control':'Later study; extra training material excludes evaluation pages; include annotation/training cost'},
]


def case_data(case, input_mode):
    """Project a frozen case into the actually declared information condition."""
    if set(case) != CASE_KEYS:
        raise ValueError('Case fields differ from the frozen label-free input schema')
    if input_mode not in {'quote_only','full_page_ocr'}:
        raise ValueError('Declare quote_only or full_page_ocr explicitly')
    if input_mode not in case['allowed_input_modes']:
        raise ValueError(f"{case['claim_id']}: required source OCR is not available")
    data = {key:case[key] for key in ['claim_id','page_id','date','publisher','candidate_quote']}
    data['input_mode'] = input_mode
    if input_mode == 'full_page_ocr':
        if not case['source_ocr_available'] or not isinstance(case.get('ocr_text'),str) or not case['ocr_text'].strip():
            raise ValueError('Cannot substitute quote-only input for a full-source condition')
        data['ocr_text'] = case['ocr_text']
    return data


def input_hash(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def make_request(case, model, stage, input_mode, common, task, schema, prior=None):
    """A prior is a parsed *model* record linked to the identical input hash.
    Only labels and source evidence enter the verifier, never persuasive prose
    or hidden reasoning. The independent-reader primitive forbids a prior.
    """
    if stage not in STAGE_FILES:
        raise ValueError('Unknown logical stage')
    data = case_data(case,input_mode)
    fingerprint = input_hash(data)
    payload = {'case':data}
    if stage == 'verify_prior':
        if prior is None:
            raise ValueError('Verification requires a linked pass-one model result')
        if prior.get('input_sha256') != fingerprint or prior.get('claim_id') != case['claim_id']:
            raise ValueError('Pass-one source/candidate/mode hash does not match')
        prediction = prior.get('prediction',{})
        if set(prediction) != PREDICTION_KEYS:
            raise ValueError('Prior is not a parsed model output under the primary schema')
        if prediction['claim_id'] != case['claim_id'] or prediction['input_mode'] != input_mode:
            raise ValueError('Prior prediction identity or input mode does not match')
        if not prior.get('model_key') or not prior.get('run_id'):
            raise ValueError('Pass-one model and run provenance are required')
        payload['draft'] = {key:prediction[key] for key in sorted(PRIOR_KEYS)}
    elif prior is not None:
        raise ValueError('Independent source readings must not receive a prior answer')
    user_content=task+'\n\nINPUT DATA:\n'+json.dumps(payload,ensure_ascii=False)
    prompt_hash=hashlib.sha256((common+'\0'+user_content).encode()).hexdigest()
    return {
        'claim_id':case['claim_id'],'stage':stage,'model_key':model['key'],
        'documented_model_id':model['model_id'],'provider':model['provider'],
        'input_mode':input_mode,'input_sha256':fingerprint,
        'request_id':f"{model['key']}:{stage}:{prompt_hash}",
        'prompt_sha256':prompt_hash,
        'schema_sha256':hashlib.sha256(json.dumps(schema,sort_keys=True).encode()).hexdigest(),
        'shared_pass_one_key':None if stage=='independent_reader' else f"p1:{prior['model_key'] if prior else model['key']}:{fingerprint}",
        'prior_run_id':prior['run_id'] if prior else None,
        'messages':[{'role':'system','content':common},
                    {'role':'user','content':user_content}],
        'output_schema':schema,'execution_ready':False,
        'execution_note':'Logical request only; pin native settings and use an external provider adapter. No API call performed.',
    }


def experiment_matrix(models):
    rows = []
    for model in models:
        group = 'primary' if model['role']=='primary' else 'optional_capacity_control'
        for name, stages in [('one_pass',[model['key']]),('two_pass_same_model',[model['key'],model['key']])]:
            rows.append({'configuration_id':model['key']+'__'+name,'analysis_role':group,
                         'method':name,'stage_model_keys':stages,'total_calls_per_case':len(stages),
                         'primary_input_mode':'full_page_ocr',
                         'pass_one_source':None if len(stages)==1 else model['key']+'__one_pass',
                         'stages':['one_pass'] if len(stages)==1 else ['one_pass','verify_prior']})
    for key in ['sol_6_1','qwen_3_5_9b']:
        rows.append({'configuration_id':key+'__two_independent_readers','analysis_role':'secondary_control',
                     'method':'two_independent_readers','stage_model_keys':[key,key],'total_calls_per_case':2,
                     'primary_input_mode':'full_page_ocr','pass_one_source':key+'__one_pass',
                     'stages':['one_pass','independent_reader'],
                     'reconciliation':'deterministic agreement or separate abstention/review flag; no automatic winner or third call'})
    for first,second in [('qwen_3_5_9b','sol_6_1'),('sol_6_1','opus_5_5')]:
        rows.append({'configuration_id':first+'__verify_with__'+second,'analysis_role':'secondary_control',
                     'method':'two_pass_cross_model','stage_model_keys':[first,second],
                     'total_calls_per_case':2,'primary_input_mode':'full_page_ocr',
                     'pass_one_source':first+'__one_pass','stages':['one_pass','verify_prior']})
    keys={m['key'] for m in models}
    if len({row['configuration_id'] for row in rows}) != len(rows):
        raise ValueError('Duplicate configuration IDs')
    if any(key not in keys for row in rows for key in row['stage_model_keys']):
        raise ValueError('Unknown model in a configuration')
    return rows


def compile_design(out=DESIGN):
    registry_path=DESIGN/'model_registry.json'
    models=json.loads(registry_path.read_text())['models']
    report_path=COMPARISON/'comparison_report.json'
    report=json.loads(report_path.read_text())
    matrix=experiment_matrix(models)
    primary=[row for row in matrix if row['analysis_role']=='primary']
    out.mkdir(parents=True,exist_ok=True)
    (out/'experiment_matrix.json').write_text(json.dumps({
        'version':'development_v1','configurations':matrix,
        'development_ablations':DEVELOPMENT_ABLATIONS,
        'compute_control':{
            'model_keys':['sol_6_1','qwen_3_5_9b'],
            'method':'one pass with a higher effort/output profile calibrated on development cases toward two-pass total cost',
            'native_profile':'development calibration pending; freeze before evaluation',
            'required_reporting':'Realized input/output/reasoning tokens, cost ratio and latency; do not call unequal realized budgets exactly matched'},
        'secondary_promotion_policy':{
            'max_additional_evaluation_configurations':3,
            'source_or_evidence_slot':'Largest development gain on its declared target field, minimum +2 percentage points, with forecast accuracy loss no worse than 1 point',
            'cascade_slot':'Lowest measured cost with development forecast accuracy no worse than 1 percentage point below the always-strong comparator',
            'classification_slot':'Highest development forecast accuracy among conventional/few-shot/decomposed candidates, minimum +2 points over its declared baseline',
            'tie_break':'Lower total cost, then lower latency, then lexical configuration ID',
            'no_qualifying_method':'Leave the slot empty; do not substitute an evaluation-selected winner',
            'interpretation':'Practical development screening, not significance or a guaranteed effect; freeze exact configurations and targets before evaluation',
            'primary_panel':'All five one/two-pass primary comparisons retained regardless of development ranking'}},indent=2)+'\n')
    cases=list(read_jsonl(COMPARISON/'model_inputs.jsonl'))
    pages={}
    for case in cases:
        case_data(case,'quote_only')  # reject added human/model interpretation columns
        page=pages.setdefault(case['page_id'],{'page_id':case['page_id'],'issue_url':case['issue_url'],
                 'exact_ocr_url':case['ocr_url'],'sample_claim_ids':[],
                 'local_ocr_available':case['source_ocr_available'],
                 'ocr_text_sha256':hashlib.sha256(case['ocr_text'].encode()).hexdigest() if case['ocr_text'] is not None else None})
        if page['local_ocr_available'] != case['source_ocr_available']:
            raise ValueError('Conflicting page availability')
        page['sample_claim_ids'].append(case['claim_id'])
    write_jsonl(out/'required_sources.jsonl',[pages[key] for key in sorted(pages)])
    prompts={name:(PROMPTS/filename).read_text() for name,filename in STAGE_FILES.items()}
    common=(PROMPTS/'common_rubric_v1.txt').read_text()
    schema_path=COMPARISON/'model_output_schema.json'
    schema=json.loads(schema_path.read_text())
    dev=list(read_jsonl(COMPARISON/'model_inputs_development.jsonl'))
    # The smoke selection is explicit and label-independent. It is not a run or
    # a substitute for either the 200-case development or 800-case evaluation set.
    smoke_cases=dev[:3]
    smoke=[make_request(case,model,'one_pass','quote_only',common,prompts['one_pass'],schema)
           for model in models if model['role']=='primary' for case in smoke_cases]
    write_jsonl(out/'smoke_requests_quote_only.jsonl',smoke)
    evidence_paths=[registry_path,DESIGN/'sources.json',report_path,schema_path,
                    ROOT/'docs/loc/METHODS_PROTOCOL_20261124.md',
                    *[PROMPTS/name for name in ['common_rubric_v1.txt',*STAGE_FILES.values()]],
                    *[COMPARISON/name for name in ['model_inputs.jsonl','model_inputs_development.jsonl',
                                                 'model_inputs_evaluation.jsonl','split_manifest.csv']]]
    primary_count=len([m for m in models if m['role']=='primary'])
    summary={
        'created_date':'2026-11-24','status':'prepared; no provider calls',
        'primary_models':primary_count,
        'optional_models':len([m for m in models if m['role']!='primary']),
        'primary_conditions':len(primary),
        'optional_capacity_conditions':sum(row['analysis_role']=='optional_capacity_control' for row in matrix),
        'secondary_controls':sum(row['analysis_role']=='secondary_control' for row in matrix),
        'unique_core_calls_if_all_primary_models_run':{
            'development':2*primary_count*report['split']['development_claims'],
            'evaluation':2*primary_count*report['split']['evaluation_claims'],
            'all_1000':2*primary_count*report['paired_claims'],
            'note':'Shared pass-one outputs reused; retries, repeats, secondary arms and optional 27B are extra.'},
        'source_pages':len(pages),'available_source_pages':sum(p['local_ocr_available'] for p in pages.values()),
        'missing_source_pages':sum(not p['local_ocr_available'] for p in pages.values()),
        'smoke':{'mode':'quote_only','split':'development','cases':len(smoke_cases),
                 'logical_requests':len(smoke),'executed_calls':0,
                 'claim_ids':[case['claim_id'] for case in smoke_cases],
                 'selection':'first three rows of the frozen development model-input file'},
        'split':report['split'],
        'confirmatory_execution_gates':{
            'full_source_available':all(p['local_ocr_available'] for p in pages.values()),'reference_adjudicated':False,
            'model_access_and_versions_pinned':False,'native_settings_and_budget_frozen':False,
            'prompts_and_rubric_frozen_after_development':False},
        'code_sha256':sha256(__file__),
        'input_hashes':{str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path):sha256(path) for path in evidence_paths},
        'output_hashes':{name:sha256(out/name) for name in ['experiment_matrix.json','required_sources.jsonl','smoke_requests_quote_only.jsonl']},
        'reference_comparison_package_unchanged':True,
    }
    (out/'design_manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({key:summary[key] for key in ['primary_models','primary_conditions','optional_capacity_conditions',
                      'secondary_controls','missing_source_pages','smoke']},indent=2))
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=DESIGN)
    args=parser.parse_args()
    compile_design(args.out)
