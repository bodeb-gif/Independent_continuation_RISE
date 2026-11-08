"""Synthetic anchor, uncertainty and source-free export tests."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_recall_source_review import (digest,recover_quote,maximum_cardinality,
                                          summarize_links,RecallSourceReview)


class RecallSourceReviewTests(unittest.TestCase):
    def test_whitespace_normalization_is_not_a_source_identity_failure(self):
        text='Synthetic prices\n will fall.';quote='Synthetic prices will fall.'
        result=recover_quote(text,dict(start=0,end=len(text),quote_sha256=digest(quote)),quote)
        self.assertEqual(result['anchor'],'whitespace')
        self.assertEqual(result['quote'],quote)

    def test_changed_archived_quote_is_rejected(self):
        with self.assertRaises(ValueError):
            recover_quote('Synthetic text',dict(start=0,end=14,quote_sha256=digest('Other')),'Synthetic text')

    def test_repeated_or_unanchored_quote_does_not_get_arbitrary_identity(self):
        quote='Synthetic forecast.'
        result=recover_quote(quote+' '+quote,dict(start=None,end=None,quote_sha256=digest(quote)),quote)
        self.assertEqual(result['anchor'],'repeated_or_unresolved_inspect_article')

    def test_unique_exact_relocation_is_explicit(self):
        quote='Synthetic forecast.'
        result=recover_quote('Prefix '+quote,dict(start=0,end=3,quote_sha256=digest(quote)),quote)
        self.assertEqual(result['anchor'],'relocated_exact')
        self.assertEqual(result['start'],7)

    def test_ambiguous_matches_cannot_each_claim_the_same_candidate(self):
        self.assertEqual(maximum_cardinality({'a':['candidate'],'b':['candidate']}),1)
        self.assertEqual(maximum_cardinality({'a':['x','y'],'b':['x']}),2)

    def test_compact_display_preserves_all_ids_without_creating_matches(self):
        review=RecallSourceReview.__new__(RecallSourceReview)
        review.lineage_verified=True
        review.active=[dict(review_id='r',page_id='1',date='2000-01-01')]
        review.first={('r','claims:1'):dict(review_id='r',candidate_id='claims:1')}
        review.second={'second':dict(review_id='r',claim_id='second')}
        quote='Synthetic prices will fall.'
        review.quotation=lambda row,inventory:dict(quote=quote,anchor='exact',intent={})
        review.w=SimpleNamespace(baseline={'1':dict(raw_present=True,verified_present=True,
            raw=[dict(candidate_id='raw:2000:1',quote=quote)],
            verified=[dict(candidate_id='verified:2000:1',quote=quote)])})
        result=review.panel(0)
        self.assertEqual(result.count(quote),1)
        for identity in ['claims:1','second','raw:2000:1','verified:2000:1']:
            self.assertIn(identity,result)

    def test_complete_summary_preserves_missing_stage_as_unknown(self):
        first=[dict(review_id='r',candidate_id='claims:1'),dict(review_id='r',candidate_id='claims:2')]
        second=[dict(claim_id=x,review_id='r') for x in ['a','b','c']]
        events=[dict(task='recall_relation',review_id='r',second_id='a',status='same_assertion',first_id='claims:1',possible_first_ids=[])]
        events += [dict(task='recall_relation',review_id='r',second_id=x,status='unclear',first_id=None,possible_first_ids=['claims:2']) for x in ['b','c']]
        for stage in ['raw','verified']:
            events += [dict(task='pipeline_recall',stage=stage,second_id='a',status='matched',candidate_id='candidate1',possible_candidate_ids=[]),
                dict(task='pipeline_recall',stage=stage,second_id='b',status='unclear',candidate_id=None,possible_candidate_ids=['candidate2']),
                dict(task='pipeline_recall',stage=stage,second_id='c',status='not_observed',candidate_id=None,possible_candidate_ids=[])]
        result=summarize_links(first,second,events)
        self.assertTrue(result['full_review_complete'])
        self.assertIsNone(result['human_recall_ceiling'])
        self.assertEqual(result['annotation_overlap_bounds']['relative_to_second'],[1/3,2/3])
        self.assertEqual(result['stages']['raw']['capture_identification_bounds'],[1/3,1.])
        self.assertEqual(result['stages']['raw']['match_share_conditional_on_stage_record'],.5)

    def test_incomplete_review_does_not_get_a_full_recall_number(self):
        result=summarize_links([], [dict(claim_id='a')], [])
        self.assertFalse(result['full_review_complete'])
        self.assertNotIn('certain_frozen_export_capture',result['stages']['raw'])

    def test_export_rejects_added_prose_and_requires_complete_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);review=RecallSourceReview.__new__(RecallSourceReview)
            review.output=root;review.reviewer='synthetic_assistant'
            review.first={('r','claims:1'):dict(review_id='r',candidate_id='claims:1')}
            review.second={'a':dict(claim_id='a',review_id='r',page_id='1',quote_sha256='a'*64)}
            review.artifact_hashes={}
            review.w=SimpleNamespace(baseline={'1':dict(raw=[],verified=[],raw_present=False,verified_present=False)})
            with self.assertRaises(ValueError):review.export(root/'exports/incomplete.json')
            event=dict(task='recall_relation',reviewer=review.reviewer,annotator_type='assistant',
                saved_utc='2026-11-07T00:00:00+00:00',second_id='a',review_id='r',reference_quote_sha256='a'*64,
                first_id=None,status='distinct_assertion',possible_first_ids=[],source_quote='Unexportable synthetic prose')
            (root/'relation_a.json').write_text(json.dumps(event))
            with self.assertRaises(ValueError):review.export(root/'exports/unsafe.json',require_complete=False)

    def test_explicit_index_choices_preserve_unknown_coverage_and_cannot_rewrite(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);events=root/'events';events.mkdir()
            review=RecallSourceReview.__new__(RecallSourceReview)
            review.output=events;review.reviewer='synthetic_assistant';review.lineage_verified=True
            review.active=[dict(review_id='r',page_id='1')];review.artifact_hashes={}
            review.first={('r','claims:1'):dict(review_id='r',candidate_id='claims:1')}
            sid='PQ-R215-001-S001'
            review.second={sid:dict(claim_id=sid,review_id='r',page_id='1',quote_sha256='a'*64)}
            review.w=SimpleNamespace(baseline={'1':dict(raw_present=True,verified_present=False,
                raw=[dict(candidate_id='raw:2000:1'),dict(candidate_id='raw:2000:2')],verified=[])})
            self.assertEqual(review.save_article(0,[(1,1,0)])['new_records'],3)
            self.assertEqual(review.save_article(0,[(1,1,0)])['new_records'],0)
            with self.assertRaises(ValueError):review.save_article(0,[(1,2,0)])
            review.export(root/'safe.json')
            result=json.loads((root/'safe.json').read_text())
            self.assertTrue(result['summary']['full_review_complete'])
            self.assertEqual(result['summary']['stages']['verified']['not_observed'],1)
            self.assertNotIn('quote',result['events'][0])


if __name__=='__main__':unittest.main()
