from copy import deepcopy
import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_demo_audit import audit_demonstration,TRANSCRIPTION_NOTE
from proquest_followup_tdm import MODERN_FIELDS


class DemoAuditTests(unittest.TestCase):
    def fixture(self):
        pack={'tasks':{'modern':[{'audit_id':'verified:2020:1'}],
            'adjudication':[{'audit_id':'verified:2020:2'}],
            'exclusion':[{'audit_id':'verified:2020:2','category_code':'pending_source_review'}]}}
        base=dict(model='gpt-6.1-sol',reviewer='sol61_demo_a',annotator_type='assistant',
                  source_prose_included=False,provenance=TRANSCRIPTION_NOTE,events=[])
        modern={k:None for k in MODERN_FIELDS}
        modern.update(decision='exclude',reason_category='current_or_past_conditions')
        for task,audit_id,answer in [('modern','verified:2020:1',modern),
            ('adjudication','verified:2020:2',dict(decision='include',reason_category='genuine_forecast',process='assistant_source_check')),
            ('exclusion','verified:2020:2',dict(decision='include',reason_category='genuine_forecast'))]:
            base['events'].append(dict(task=task,audit_id=audit_id,reviewer='sol61_demo_a',
                                      annotator_type='assistant',answers=answer))
        return pack,base

    def test_complete_example_has_zero_human_records(self):
        pack,value=self.fixture();result=audit_demonstration(value,pack,'sol61_demo_a')
        self.assertEqual(result['human_records'],0)
        self.assertFalse(result['source_judgment_quality_certified_by_audit'])

    def test_missing_or_duplicate_cases_are_rejected(self):
        pack,value=self.fixture();value['events'].pop()
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')
        pack,value=self.fixture();value['events'].append(deepcopy(value['events'][0]))
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')

    def test_ai_records_cannot_be_relabelled_human_consensus(self):
        pack,value=self.fixture();value['events'][1]['answers']['process']='both_humans_agree'
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')
        pack,value=self.fixture();value['annotator_type']='human'
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')

    def test_source_prose_and_invented_excluded_attributes_are_rejected(self):
        pack,value=self.fixture();value['events'][0]['source_quote']='Synthetic private prose'
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')
        pack,value=self.fixture();value['events'][0]['answers']['confidence']='assertive'
        with self.assertRaises(ValueError):audit_demonstration(value,pack,'sol61_demo_a')


if __name__=='__main__':unittest.main()
