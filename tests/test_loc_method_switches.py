"""Known-answer tests for context, leakage, routing and local LOC methods.

All sources, labels, images and readings below are synthetic test fixtures;
none are human validation records or model accuracy results.
"""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
import io
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from loc_method_switches import (FIELDS,GATE_KEYS,Switches,aggregate_readings,assess,
    candidate_spans,case_data,check_references,choose_examples,classical_predictions,
    final_reading,finish_condition,first_requests,input_hash,make_switched_request,
    next_request,overlay_sources,prediction_issues,prepare_inputs,regex_forecast,
    schema_for,select_context,validate_scan)


def case(key='c1',page='p1',quote='Business will improve.',text=None):
    return {'claim_id':key,'page_id':page,'date':'1900-01-01','publisher':'Paper',
        'candidate_quote':quote,'issue_url':'https://example.test/issue','ocr_url':'https://example.test/ocr',
        'ocr_text':text if text is not None else 'Earlier article.\n'+quote+'\nLater article.',
        'source_ocr_available':True,'allowed_input_modes':['quote_only','full_page_ocr'],'run_mode_must_be_declared':True}


def model(key='small'):
    return {'key':key,'model_id':key,'provider':'synthetic-test'}


def prediction(c,p,s,forecast='yes',phase='classify'):
    visible=p['view']['case'];quote=c['candidate_quote']
    x={'claim_id':c['claim_id'],'input_mode':visible['input_mode'],'is_forecast':forecast,
       'quote_support':'verbatim' if p['view']['coverage']!='none' else 'unable_to_check',
       'evidence_quote':quote if p['view']['coverage']!='none' else None,
       'source_location':'candidate sentence' if p['view']['coverage']!='none' else None,
       'topic':'general_business','direction':'improve','scope':'unclear',
       'horizon_text':'not_stated','speaker_name':'unattributed','ambiguity_note':'not forwarded as draft prose'}
    if forecast!='yes':
        for field in FIELDS[2:]: x[field]=None
    if s.evidence=='field_spans':
        start=c['ocr_text'].index(quote)
        x['field_evidence']=[]
        for field in FIELDS:
            supported=field in FIELDS[:2] or (forecast=='yes' and field in {'topic','direction'})
            x['field_evidence'].append({'field':field,'status':'supported' if supported else ('unclear' if forecast=='yes' else 'not_applicable'),
                'kind':'ocr' if supported else None,'start':start if supported else None,
                'end':start+len(quote) if supported else None,'quote':quote if supported else None,'image_id':None,'bbox':None})
    if phase=='gate':
        x={key:value for key,value in x.items() if key in GATE_KEYS or key=='field_evidence'}
        if 'field_evidence' in x: x['field_evidence']=x['field_evidence'][:2]
    return x


def result(c,p,s,forecast='yes',phase='classify',run='r1',key='small',reader=0):
    return {'claim_id':c['claim_id'],'contract_sha256':p['contract_sha256'],'run_id':run,
            'model_key':key,'phase':phase,'reader_index':reader,'prediction':prediction(c,p,s,forecast,phase)}


def reference(c,s):
    p=prepare_inputs(c,s)
    return {'claim_id':c['claim_id'],'page_id':c['page_id'],'reference_kind':'human_adjudicated',
            'reference_version':'SYNTHETIC TEST ONLY','adjudicator':'synthetic fixture',
            'context_sha256':input_hash({'case':p['view']['case'],'scan_sha256':None}),
            'prediction':prediction(c,p,s)}


class SwitchTests(unittest.TestCase):
    def test_switches_do_not_hide_extra_calls_or_missing_information(self):
        for bad in [Switches(ensemble='three_same'),Switches(passes=3),
                    Switches(labeling='decomposed'),Switches(passes=2,review='independent',routing='flagged'),
                    Switches(context='quote_only',scan_assisted=True),
                    Switches(context='quote_only',evidence='field_spans')]:
            with self.assertRaises(ValueError): bad.validate()
        Switches(passes=3,ensemble='three_same').validate()
        Switches(passes=2,labeling='decomposed').validate()

    def test_window_offsets_are_original_unicode_codepoints(self):
        c=case(quote='STRASSE will grow',text='\u2603\u2028 xx Straße will grow yy '+'z'*100)
        spans=candidate_spans(c['ocr_text'],c['candidate_quote'])
        self.assertEqual(c['ocr_text'][spans[0][0]:spans[0][1]],'Straße will grow')
        view=select_context(c,Switches(context='window',window_radius=3))
        self.assertEqual(view['case']['ocr_text'],c['ocr_text'][view['start']:view['end']])
        self.assertEqual(view['coverage'],'partial_page')

    def test_duplicate_quote_is_ambiguous_not_deduplicated_or_arbitrarily_chosen(self):
        c=case(text='Business will improve.\nAnother article. Business will improve.')
        self.assertEqual(len(candidate_spans(c['ocr_text'],c['candidate_quote'])),2)
        view=select_context(c,Switches(context='window'))
        self.assertEqual((view['used'],view['locator_status']),('full','ambiguous'))
        with self.assertRaisesRegex(ValueError,'localization failed'):
            select_context(c,Switches(context='window',locator_failure='error'))

    def test_article_manifest_requires_source_hash_and_valid_offsets(self):
        c=case();start=c['ocr_text'].index(c['candidate_quote'])
        article={'claim_id':'c1','page_id':'p1','ocr_sha256':hashlib.sha256(c['ocr_text'].encode()).hexdigest(),
                 'start':start,'end':start+len(c['candidate_quote']),'provenance':'synthetic segmentation','source_ref':'fixture'}
        self.assertEqual(select_context(c,Switches(context='article'),article)['case']['ocr_text'],c['candidate_quote'])
        with self.assertRaises(ValueError): select_context(c,Switches(context='article'))
        article['ocr_sha256']='wrong'
        with self.assertRaisesRegex(ValueError,'exact source'): select_context(c,Switches(context='article'),article)

    def test_source_missing_never_becomes_quote_only_fallback(self):
        c=case();c['ocr_text']=None;c['source_ocr_available']=False;c['allowed_input_modes']=['quote_only']
        with self.assertRaises(ValueError): select_context(c,Switches(context='window'))
        view=select_context(c,Switches(context='quote_only'))
        self.assertNotIn('ocr_text',view['case'])

    def test_schema_and_source_guards_leave_raw_labels_unchanged(self):
        c=case();s=Switches(evidence='field_spans',guard='flag',abstain='flagged');p=prepare_inputs(c,s)
        r=result(c,p,s);before=deepcopy(r)
        self.assertTrue(assess(r,c,p,s)['schema_valid'])
        r['prediction']['field_evidence'][0]['start']+=1
        a=assess(r,c,p,s)
        self.assertIn('evidence_span_not_verbatim:is_forecast',a['evidence_flags'])
        final=final_reading(r,c,p,s)
        self.assertEqual(final['status'],'needs_human_review')
        self.assertEqual(r['prediction']['is_forecast'],before['prediction']['is_forecast'])
        r['prediction']['field_evidence']=[]
        self.assertFalse(assess(r,c,p,s)['schema_valid'])

    def test_evidence_outside_visible_window_cannot_pass_with_full_page_oracle(self):
        c=case(text='Business will improve.'+'z'*100+' SECRET NAME')
        s=Switches(context='window',window_radius=2,evidence='field_spans');p=prepare_inputs(c,s)
        r=result(c,p,s);e=r['prediction']['field_evidence'][-1]
        e.update(status='supported',kind='ocr',start=c['ocr_text'].index('SECRET'),end=len(c['ocr_text']),quote='SECRET NAME')
        self.assertIn('evidence_offsets_outside_visible_source:speaker_name',assess(r,c,p,s)['evidence_flags'])

    def test_quote_only_claiming_source_support_is_a_failed_output(self):
        c=case();s=Switches(context='quote_only');p=prepare_inputs(c,s);r=result(c,p,s)
        r['prediction']['quote_support']='verbatim'
        self.assertIn('quote_only_source_claim',assess(r,c,p,s)['schema_issues'])

    def test_excerpt_absence_is_not_page_absence_and_primary_prefix_is_shared(self):
        c=case(text='x'*100+'Business will improve.'+'y'*100)
        s=Switches(context='window',window_radius=2,guard='flag');p=prepare_inputs(c,s)
        r=result(c,p,s,'no');r['prediction']['quote_support']='not_found'
        self.assertIn('page_absence_not_established_from_excerpt',assess(r,c,p,s)['evidence_flags'])
        one=make_switched_request(c,model(),s,p,'classify')
        two_switches=replace(s,passes=2)
        two=make_switched_request(c,model(),two_switches,prepare_inputs(c,two_switches),'classify')
        self.assertEqual(one['request_id'],two['request_id'])
        self.assertEqual(one['contract_sha256'],two['contract_sha256'])

    def test_malformed_evidence_is_schema_failure_not_a_crash_or_label_repair(self):
        c=case();s=Switches(evidence='field_spans');p=prepare_inputs(c,s);r=result(c,p,s)
        r['prediction']['field_evidence'][0]['status']=['not','a','label']
        self.assertFalse(assess(r,c,p,s)['schema_valid'])
        final=final_reading(r,c,p,s)
        self.assertEqual(final['status'],'failed_output')
        self.assertEqual(r['prediction']['is_forecast'],'yes')

    def test_parent_contract_blocks_different_context_or_examples(self):
        c=case(text='x'*100+'Business will improve.'+'y'*100)
        s=Switches(passes=2);p=prepare_inputs(c,s);r=result(c,p,s)
        narrowed=prepare_inputs(c,replace(s,context='window',window_radius=5))
        with self.assertRaisesRegex(ValueError,'different case/context'):
            next_request(c,model(),model(),s,narrowed,r)
        request,_=next_request(c,model(),model('strong'),s,p,r)
        payload=json.loads(request['messages'][1]['content'].split('INPUT DATA:\n')[1])
        self.assertNotIn('ambiguity_note',payload['draft'])
        self.assertEqual(request['model_key'],'strong')

    def test_cascade_skips_unflagged_and_routes_uncertainty_or_parse_failure(self):
        c=case();s=Switches(passes=2,routing='flagged');p=prepare_inputs(c,s);r=result(c,p,s)
        r['prediction']['scope']='national'
        request,flags=next_request(c,model(),model('strong'),s,p,r)
        self.assertIsNone(request);self.assertEqual(flags,[])
        r=result(c,p,s,'uncertain')
        request,flags=next_request(c,model(),model('strong'),s,p,r)
        self.assertEqual(request['phase'],'verify');self.assertIn('forecast_uncertain',flags)
        r['prediction']=None
        request,flags=next_request(c,model(),model('strong'),s,p,r)
        self.assertEqual(request['phase'],'repair_independent')
        self.assertNotIn('draft',json.loads(request['messages'][1]['content'].split('INPUT DATA:\n')[1]))

    def test_guard_toggle_controls_routing_without_changing_the_prediction(self):
        c=case();off=Switches(passes=2,routing='flagged');on=replace(off,guard='flag')
        p=prepare_inputs(c,off);r=result(c,p,off)
        r['prediction'].update(scope='national',evidence_quote='Invented source text')
        original=deepcopy(r)
        self.assertIsNone(next_request(c,model(),model('strong'),off,p,r)[0])
        self.assertEqual(next_request(c,model(),model('strong'),on,p,r)[0]['model_key'],'strong')
        self.assertEqual(r,original)

    def test_decomposition_counts_one_negative_gate_or_two_positive_calls(self):
        c=case();s=Switches(passes=2,labeling='decomposed');p=prepare_inputs(c,s)
        gate=result(c,p,s,'no',phase='gate')
        self.assertIsNone(next_request(c,model(),model(),s,p,gate)[0])
        final=finish_condition([gate],c,model(),model(),{},s,p)
        self.assertEqual(final['recorded_model_calls'],1)
        self.assertIsNone(final['prediction']['topic'])
        gate=result(c,p,s,phase='gate')
        request,_=next_request(c,model(),model(),s,p,gate)
        self.assertEqual(request['phase'],'interpret')
        answer=result(c,p,s,phase='interpret',run='r2')
        self.assertEqual(finish_condition([gate,answer],c,model(),model(),{},s,p)['recorded_model_calls'],2)
        request,_=next_request(c,model(),model('strong'),s,p,gate)
        self.assertEqual(request['model_key'],'strong')

    def test_independent_second_request_has_no_draft_and_two_disagreeing_readers_abstain(self):
        c=case();s=Switches(passes=2,review='independent');p=prepare_inputs(c,s);first=result(c,p,s)
        request,_=next_request(c,model(),model(),s,p,first)
        self.assertNotIn('draft',json.loads(request['messages'][1]['content'].split('INPUT DATA:\n')[1]))
        self.assertEqual(request['prior_run_ids'],[])
        second=result(c,p,s,'no',phase='read_independent',run='r2',reader=1)
        final=aggregate_readings([first,second],c,p,s,2)
        self.assertIn('is_forecast',final['abstained_fields'])
        self.assertEqual(first['prediction']['is_forecast'],'yes')

    def test_three_readers_vote_categories_but_not_speaker_aliases(self):
        c=case();s=Switches(passes=3,ensemble='three_same');p=prepare_inputs(c,s)
        readings=[result(c,p,s,run=f'r{i}',reader=i) for i in range(3)]
        readings[1]['prediction']['speaker_name']='Mr A'
        readings[2]['prediction']['speaker_name']='A'
        readings[2]['prediction']['direction']='worsen'
        final=aggregate_readings(readings,c,p,s,3)
        self.assertEqual(final['decisions']['direction'],'improve')
        self.assertIn('speaker_name',final['abstained_fields'])
        with self.assertRaises(ValueError): aggregate_readings([readings[0]]*3,c,p,s,3)
        requests=first_requests(c,model(),{'small':model()},s,p)
        self.assertEqual(len({r['request_id'] for r in requests}),3)

    def test_few_shot_only_uses_matched_adjudicated_development_and_no_same_page(self):
        s=Switches(few_shot=1);target=case('target','eval');example=case('ex','dev')
        cases={'target':target,'ex':example};splits={'eval':'evaluation','dev':'development'}
        ref=reference(example,replace(s,few_shot=0))
        prepared=prepare_inputs(target,s,references=[ref],cases=cases,splits=splits)
        self.assertEqual(prepared['example_ids'],['ex'])
        example_answer=prepared['payload']['development_examples'][0]['answer']
        self.assertIsNone(example_answer['ambiguity_note'])
        bad=deepcopy(ref);bad['reference_kind']='model'
        with self.assertRaisesRegex(ValueError,'human-adjudicated'): check_references([bad],cases,splits)
        with self.assertRaisesRegex(ValueError,'development frame'): check_references([ref],cases,{'dev':'evaluation'})
        with self.assertRaisesRegex(ValueError,'Insufficient'): prepare_inputs(example,s,references=[ref],cases=cases,splits=splits)
        bad=deepcopy(ref);bad['context_sha256']='wrong'
        with self.assertRaisesRegex(ValueError,'visible information'): prepare_inputs(target,s,references=[bad],cases=cases,splits=splits)

    def test_scan_hash_page_and_file_are_checked_and_path_not_in_model_text(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as folder:
            image=Path(folder)/'synthetic.png';Image.new('RGB',(20,30),'white').save(image)
            c=case();asset={'page_id':'p1','image_id':'img1','path':str(image),
                           'sha256':hashlib.sha256(image.read_bytes()).hexdigest(),'media_type':'image/png','provenance':'SYNTHETIC TEST IMAGE'}
            s=Switches(scan_assisted=True);p=prepare_inputs(c,s,scans={'p1':asset})
            self.assertEqual((p['scan']['width'],p['scan']['height']),(20,30))
            req=make_switched_request(c,model(),s,p,'classify')
            self.assertNotIn(str(image),req['messages'][1]['content'])
            bad=deepcopy(asset);bad['page_id']='another page'
            with self.assertRaises(ValueError): validate_scan(c,bad)
            image.write_bytes(b'not the same file')
            with self.assertRaisesRegex(ValueError,'hash changed'): validate_scan(c,asset)

    def test_regex_has_known_future_present_event_advertisement_and_unclear_cases(self):
        self.assertEqual(regex_forecast('Business will improve next year.'),'yes')
        self.assertEqual(regex_forecast('Business improved yesterday.'),'no')
        self.assertEqual(regex_forecast('He will speak about the economy.'),'no')
        self.assertEqual(regex_forecast('Special offer: prices will fall, buy now.'),'no')
        self.assertEqual(regex_forecast('If trade returns, business could improve.'),'uncertain')

    def test_classical_training_rejects_target_page_and_evaluation_labels(self):
        s=Switches();a=case('a','p1');b=case('b','p1');cases={'a':a,'b':b};refs=[reference(a,s)]
        with self.assertRaisesRegex(ValueError,'pages overlap'):
            classical_predictions([b],refs,cases,{'p1':'development'},'majority')
        with self.assertRaisesRegex(ValueError,'development frame'):
            classical_predictions([b],refs,cases,{'p1':'evaluation'},'majority')

    def test_tfidf_and_group_cv_use_only_quote_features_and_disjoint_pages(self):
        s=Switches();cases={};refs=[];splits={}
        for i in range(16):
            quote='Business will improve next year.' if i%2 else 'Business improved yesterday.'
            c=case(str(i),'p'+str(i),quote);cases[str(i)]=c;splits[c['page_id']]='development'
            ref=reference(c,s)
            if not i%2:
                ref['prediction']['is_forecast']='no'
                for field in FIELDS[2:]: ref['prediction'][field]=None
            refs.append(ref)
        targets=[case('new_yes','test1'),case('new_no','test2','Business improved yesterday.')]
        for c in targets: cases[c['claim_id']]=c;splits[c['page_id']]='evaluation'
        predictions,meta=classical_predictions(targets,refs,cases,splits,'tfidf')
        self.assertEqual([r['is_forecast'] for r in predictions],['yes','no'])
        self.assertIn('candidate_quote only',meta['feature_source'])
        values,meta=classical_predictions([cases[str(i)] for i in range(16)],refs,cases,splits,'majority',cv=True)
        self.assertEqual(len(values),16)
        for fold in meta['folds']:
            self.assertFalse(set(fold['held_pages'])&set(fold['training_pages']))

    def test_overlay_conflict_and_reference_files_as_results_are_rejected(self):
        c=case();s=Switches();p=prepare_inputs(c,s)
        from loc_method_switches import validate_result
        with self.assertRaisesRegex(ValueError,'reference/reviewer'):
            validate_result({'claim_id':'c1','human_is_forecast':'yes'},c,p)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'pages.jsonl'
            path.write_text(json.dumps({'page_id':'p1','ocr_text':'different OCR'})+'\n')
            with self.assertRaisesRegex(ValueError,'Conflicting OCR'): overlay_sources({'c1':c},path)

    def test_cli_prepare_next_finish_and_run_preservation_on_isolated_fixtures(self):
        import loc_method_switches as module
        with tempfile.TemporaryDirectory() as folder:
            base=Path(folder);comparison=base/'comparison';comparison.mkdir();design=base/'design';design.mkdir()
            (comparison/'model_output_schema.json').write_text((module.COMPARISON/'model_output_schema.json').read_text())
            c=case();s=Switches(context='quote_only',passes=2)
            for name in ['model_inputs.jsonl','model_inputs_development.jsonl']:
                (comparison/name).write_text(json.dumps(c)+'\n')
            (comparison/'split_manifest.csv').write_text('page_id,split,sample_claims\np1,development,1\n')
            fixture_model=model('qwen_3_5_9b')
            (design/'model_registry.json').write_text(json.dumps({'models':[fixture_model]}))
            with patch.object(module,'COMPARISON',comparison),patch.object(module,'DESIGN',design),redirect_stdout(io.StringIO()):
                first=base/'first';second=base/'second';finished=base/'finished'
                arguments=['--context','quote_only','--passes','2']
                module.main(['prepare',*arguments,'--out',str(first)])
                self.assertEqual(json.loads((first/'manifest.json').read_text())['prepared_requests'],1)
                with self.assertRaisesRegex(ValueError,'not empty'):
                    module.main(['prepare',*arguments,'--out',str(first)])
                prepared=prepare_inputs(c,s)
                r1=result(c,prepared,s,key='qwen_3_5_9b',run='SYNTHETIC-r1')
                receipts=base/'receipts.jsonl';receipts.write_text(json.dumps(r1)+'\n')
                module.main(['next',*arguments,'--results',str(receipts),'--out',str(second)])
                next_packet=json.loads((second/'requests.jsonl').read_text())
                self.assertEqual(next_packet['phase'],'verify')
                r2=result(c,prepared,s,phase='verify',key='qwen_3_5_9b',run='SYNTHETIC-r2')
                receipts.write_text(json.dumps(r1)+'\n'+json.dumps(r2)+'\n')
                module.main(['finish',*arguments,'--results',str(receipts),'--out',str(finished)])
                final=json.loads((finished/'outputs.jsonl').read_text())
                self.assertEqual(final['recorded_model_calls'],2)
                self.assertEqual(final['status'],'answered')
                manifest=json.loads((finished/'manifest.json').read_text())
                self.assertEqual(manifest['selected_claims'],1)
                self.assertEqual(manifest['blocked_claims'],0)
                self.assertEqual(manifest['provider_calls_executed_by_this_command'],0)
                self.assertEqual(manifest['code_sha256'],hashlib.sha256((finished/'code_snapshot.py').read_bytes()).hexdigest())


if __name__=='__main__':
    unittest.main()
