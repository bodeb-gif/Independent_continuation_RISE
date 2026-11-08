"""TDM tool checks use synthetic text only; no source access or model calls."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_followup_tdm import Workspace,validate_response,MODERN_FIELDS,notebook_source_sha,verify_workpack


def digest(b):return hashlib.sha256(b).hexdigest()


class TDMFollowupTests(unittest.TestCase):
    def test_notebook_execution_state_can_change_but_code_and_instructions_cannot(self):
        original=dict(cells=[dict(cell_type='markdown',source=['Review your own source.']),
            dict(cell_type='code',source=['x = 1'],execution_count=None,outputs=[])],metadata={})
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);path=root/'review.ipynb';path.write_text(json.dumps(original))
            manifest=dict(files={path.name:digest(path.read_bytes())},
                notebook_sources_sha256={path.name:notebook_source_sha(path.read_bytes())})
            original['cells'][1].update(execution_count=1,outputs=[{'output_type':'stream','text':'fixture'}])
            original['metadata']['widgets']={'runtime':'fixture'}
            path.write_text(json.dumps(original));verify_workpack(root,manifest)
            for index in [0,1]:
                changed=json.loads(json.dumps(original));changed['cells'][index]['source']=['altered']
                path.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):verify_workpack(root,manifest)

    def test_old_manifests_and_non_notebook_files_still_require_exact_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'workpack.json';p.write_text('{}')
            manifest={'files':{p.name:digest(p.read_bytes())}}
            p.write_text('{"changed":true}')
            with self.assertRaises(ValueError):verify_workpack(root,manifest)

    def workspace(self,root):
        project=root/'project';pack=root/'pack';pack.mkdir()
        (project/'data/verified').mkdir(parents=True);(project/'data/raw').mkdir()
        row=dict(page_id='1',date='2000-01-10',quote='Synthetic prices may fall.',topic='prices')
        source=(json.dumps(row)+'\n').encode()
        (project/'data/verified/pred_proquest_economy_2000.jsonl').write_bytes(source)
        text='Only synthetic fixture text. Synthetic prices may fall.'
        raw=dict(page_id='1',date=row['date'],ocr_text=text)
        (project/'data/raw/proquest_economy_2000.jsonl').write_text(json.dumps(raw)+'\n')
        stripped=(json.dumps({k:v for k,v in row.items() if k!='quote'})+'\n').encode()
        address=dict(audit_id='verified:2000:1',page_id='1',date=row['date'],source_sha256=digest(stripped),source_line=1,frozen_record_count=1)
        value=dict(addresses=[address],tasks={'prices':[{'audit_id':address['audit_id']}]},recall_first=[],recall_second=[],recall_articles=[])
        file=pack/'workpack.json';file.write_text(json.dumps(value))
        (pack/'manifest.json').write_text(json.dumps({'files':{'workpack.json':digest(file.read_bytes())}}))
        return Workspace(project,pack)

    def response(self):
        return dict(decision='include',target_category='commodity_or_sector_price',down_meaning='level_decrease',scope='industry',horizon_support='absent')

    def test_uncontrolled_source_prose_is_rejected(self):
        answer=self.response();answer['source_quote']='private source sentence'
        with self.assertRaises(ValueError):validate_response('prices',answer)
        answer=self.response();answer['target_category']='private source sentence'
        with self.assertRaises(ValueError):validate_response('prices',answer)

    def test_type_sensitive_categories(self):
        answer=dict(decision='include',reason_category='genuine_forecast',topic='prices',direction='improve',price_direction='up',unemployment_direction='na',horizon_months=6,confidence='hedged',voice='expert',scope='national',is_quoted_forecaster=1,current_state='na')
        with self.assertRaises(ValueError):validate_response('modern',answer)

    def test_unresolved_interpretation_does_not_require_fabricated_labels(self):
        answer={k:None for k in MODERN_FIELDS}
        answer.update(decision='exclude',reason_category='current_or_past_conditions')
        self.assertEqual(validate_response('modern',answer),answer)
        answer['decision']=None
        with self.assertRaises(ValueError):validate_response('modern',answer)

    def test_original_reviewer_adjudication_is_distinct_from_consensus(self):
        answer=dict(decision='include',reason_category='genuine_forecast',
                    process='original_reviewer_adjudication')
        self.assertEqual(validate_response('adjudication',answer)['process'],
                         'original_reviewer_adjudication')
        with tempfile.TemporaryDirectory() as d:
            w=self.workspace(Path(d))
            w.tasks['adjudication']=[{'audit_id':'verified:2000:1'}]
            with self.assertRaises(ValueError):
                w.save('adjudication','verified:2000:1','test_assistant',answer,
                       annotator_type='assistant')

    def test_lineage_recovery_and_export_never_include_fixture_prose(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);w=self.workspace(root)
            r=w._recover_claim('verified:2000:1')
            self.assertIn('Synthetic',r['quote'])
            w.save('prices','verified:2000:1','test_reviewer',self.response(),annotator_type='assistant')
            destination=root/'export.json';result=w.export_categorical(destination)
            self.assertEqual(result['records'],1)
            text=destination.read_text();self.assertNotIn('Synthetic',text)
            self.assertEqual(json.loads(text)['assistant_records'],1)
            self.assertEqual(json.loads(text)['new_human_records'],0)

    def test_changed_source_prefix_fails_instead_of_matching_labels(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);w=self.workspace(root)
            file=w.project/'data/verified/pred_proquest_economy_2000.jsonl'
            row=json.loads(file.read_text());row['topic']='markets';file.write_text(json.dumps(row)+'\n')
            with self.assertRaises(ValueError):w._recover_claim('verified:2000:1')

    def test_frozen_prefix_allows_appended_source_records_without_changing_selection(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);w=self.workspace(root)
            file=w.project/'data/verified/pred_proquest_economy_2000.jsonl'
            with file.open('a') as f:f.write(json.dumps({'no_predictions':True,'page_id':'2'})+'\n')
            self.assertEqual(w._recover_claim('verified:2000:1')['page_id'],'1')

    def test_records_cannot_be_silently_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            w=self.workspace(Path(d))
            w.save('prices','verified:2000:1','test_reviewer',self.response(),annotator_type='assistant')
            with self.assertRaises(FileExistsError):
                w.save('prices','verified:2000:1','test_reviewer',self.response(),annotator_type='assistant')


if __name__=='__main__':unittest.main()
