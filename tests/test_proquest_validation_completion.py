"""Protect source-reassessment provenance and one-to-one address constraints."""
import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from proquest_validation_completion import reassess
from proquest_recall_source_review import summarize_links


class CompletionTests(unittest.TestCase):
    def fixture(self):
        first=[dict(review_id='A',candidate_id='claims:1')]
        second=[dict(claim_id='S1'),dict(claim_id='S2')]
        events=[]
        for sid in ['S1','S2']:
            events.append(dict(task='recall_relation',review_id='A',second_id=sid,
                reference_quote_sha256='a'*64,status='same_assertion' if sid=='S1' else 'unclear',
                first_id='claims:1' if sid=='S1' else None,possible_first_ids=[] if sid=='S1' else ['claims:1']))
            for stage in ['raw','verified']:
                events.append(dict(task='pipeline_recall',review_id='A',second_id=sid,stage=stage,
                    reference_quote_sha256='a'*64,status='no_match',candidate_id=None,possible_candidate_ids=[]))
        ledger={'0':dict(review_id='A',relation_resolution='confirmed_partial_overlap',reason_category='different_target')}
        return first,second,events,ledger

    def test_partial_policy_preserves_original_and_strict_excludes(self):
        first,second,events,ledger=self.fixture(); original=copy.deepcopy(events)
        overlay,updated,strict=reassess(first,second,events,ledger)
        self.assertEqual(events,original)
        self.assertEqual(updated[3]['status'],'unclear')
        self.assertEqual(strict[3]['status'],'distinct_assertion')
        self.assertFalse(overlay[0]['human_approval_of_this_new_reassessment'])
        self.assertEqual(summarize_links(first,second,strict)['certain_one_to_one_overlap'],1)

    def test_rejects_reusing_reserved_address_as_certain(self):
        first,second,events,ledger=self.fixture()
        ledger['0'].update(relation_resolution='confirmed_same_assertion',first_id='claims:1')
        with self.assertRaisesRegex(AssertionError,'already assigned'):
            reassess(first,second,events,ledger)

    def test_rejects_unoffered_certain_address(self):
        first,second,events,ledger=self.fixture()
        ledger['0'].update(relation_resolution='confirmed_same_assertion',first_id='claims:2')
        with self.assertRaises(AssertionError): reassess(first,second,events,ledger)


if __name__=='__main__': unittest.main()
