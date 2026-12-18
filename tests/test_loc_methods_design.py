"""Known-answer leakage and paired-design checks; no external model calls."""
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from loc_methods_design import case_data,experiment_matrix,input_hash,make_request


def case():
    return {'claim_id':'c1','page_id':'p1','date':'1900-01-01','publisher':'Paper',
            'candidate_quote':'Business will improve.','issue_url':'https://example.test/issue',
            'ocr_url':'https://example.test/ocr','ocr_text':'Says A. Business will improve.',
            'source_ocr_available':True,'allowed_input_modes':['quote_only','full_page_ocr'],
            'run_mode_must_be_declared':True}


def model(key='sol_6_1'):
    return {'key':key,'model_id':key,'provider':'test','role':'primary'}


def prior(c,mode='full_page_ocr'):
    return {'claim_id':'c1','model_key':'sol_6_1','run_id':'r1',
            'input_sha256':input_hash(case_data(c,mode)),
            'prediction':{'claim_id':'c1','input_mode':mode,'is_forecast':'yes',
                          'quote_support':'verbatim','evidence_quote':'Business will improve.',
                          'source_location':'sentence 2','topic':'general_business',
                          'direction':'improve','scope':'unclear','horizon_text':'not_stated',
                          'speaker_name':'A','ambiguity_note':'Persuasive draft explanation must not be passed to the verifier.'}}


class MethodsDesignTests(unittest.TestCase):
    def test_quote_only_really_removes_source_and_urls(self):
        data=case_data(case(),'quote_only')
        self.assertNotIn('ocr_text',data)
        self.assertNotIn('ocr_url',data)
        self.assertNotIn('issue_url',data)
        self.assertEqual(data['candidate_quote'],'Business will improve.')

    def test_missing_source_and_added_labels_fail_instead_of_fallback(self):
        c=case();c['source_ocr_available']=False;c['ocr_text']=None
        with self.assertRaises(ValueError):
            case_data(c,'full_page_ocr')
        c=case();c['human_is_forecast']='yes'
        with self.assertRaisesRegex(ValueError,'label-free'):
            case_data(c,'quote_only')

    def test_independent_reader_and_one_pass_reject_prior(self):
        for stage in ['one_pass','independent_reader']:
            with self.assertRaisesRegex(ValueError,'must not receive'):
                make_request(case(),model(),stage,'full_page_ocr','common','task',{},prior(case()))
        first=make_request(case(),model(),'one_pass','full_page_ocr','common','task',{})
        independent=make_request(case(),model(),'independent_reader','full_page_ocr','common','task',{})
        self.assertNotEqual(first['request_id'],independent['request_id'])
        self.assertIsNone(independent['shared_pass_one_key'])
        self.assertIsNone(independent['prior_run_id'])

    def test_verifier_links_identical_input_and_omits_draft_prose(self):
        c=case();p=prior(c)
        request=make_request(c,model(),'verify_prior','full_page_ocr','common','task',{},p)
        payload=json.loads(request['messages'][1]['content'].split('INPUT DATA:\n')[1])
        self.assertNotIn('ambiguity_note',payload['draft'])
        self.assertEqual(payload['draft']['direction'],'improve')
        self.assertEqual(request['shared_pass_one_key'],'p1:sol_6_1:'+p['input_sha256'])
        self.assertFalse(request['execution_ready'])
        changed=copy.deepcopy(c);changed['ocr_text']+=' Different source.'
        with self.assertRaisesRegex(ValueError,'hash does not match'):
            make_request(changed,model(),'verify_prior','full_page_ocr','common','task',{},p)

    def test_verifier_requires_model_provenance_and_matching_mode(self):
        p=prior(case());p['prediction']['input_mode']='quote_only'
        with self.assertRaisesRegex(ValueError,'input mode'):
            make_request(case(),model(),'verify_prior','full_page_ocr','common','task',{},p)
        p=prior(case());p.pop('run_id')
        with self.assertRaisesRegex(ValueError,'provenance'):
            make_request(case(),model(),'verify_prior','full_page_ocr','common','task',{},p)

    def test_paired_matrix_counts_and_shared_first_pass(self):
        keys=['sol_6_1','opus_5_5','deepseek_4_1_flash','qwen_3_5_4b','qwen_3_5_9b','qwen_3_5_27b']
        models=[model(key) for key in keys];models[-1]['role']='optional_capacity_control'
        matrix=experiment_matrix(models)
        self.assertEqual(sum(r['analysis_role']=='primary' for r in matrix),10)
        self.assertEqual(sum(r['analysis_role']=='secondary_control' for r in matrix),4)
        self.assertEqual(sum(r['analysis_role']=='optional_capacity_control' for r in matrix),2)
        for row in matrix:
            self.assertEqual(row['pass_one_source'],None if row['method']=='one_pass' else row['stage_model_keys'][0]+'__one_pass')
            self.assertEqual(row['total_calls_per_case'],len(row['stage_model_keys']))
        self.assertTrue(all('independent_reader' not in r['stages'] or 'verify_prior' not in r['stages'] for r in matrix))


if __name__=='__main__':
    unittest.main()
