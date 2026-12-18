"""Known-answer checks for paired LOC review statistics and evidence handling."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from loc_review_comparison import (adjudication_items, cluster_intervals, compile_pairs,
                                   compare_field, read_jsonl, statistics, unique_by_id)


def response(key, reviewer, forecast='yes', **changes):
    result = {'claim_id':key,'reviewer':reviewer,'page_id':'p1','claim_source_line':1,
              'human_is_forecast':forecast,'human_quote_support':'verbatim',
              'human_source_checked':'OCR','human_notes':'test evidence',
              'human_topic':'general_business','human_direction':'improve','human_scope':'national',
              'human_horizon_text':'next year','human_speaker_name':'A Person'}
    if forecast != 'yes':
        for field in ['human_topic','human_direction','human_scope','human_horizon_text','human_speaker_name']:
            result[field] = None
    result.update(changes)
    return result


class LOCReviewComparisonTests(unittest.TestCase):
    def test_known_kappa_and_undefined_single_category(self):
        result = statistics(Counter({('yes','yes'):2,('yes','no'):1,('no','no'):1}))
        self.assertEqual(result['n'],4)
        self.assertEqual(result['agreement'],.75)
        self.assertAlmostEqual(result['kappa'],.5)
        self.assertIsNone(statistics(Counter({('yes','yes'):3}))['kappa'])
        self.assertIsNone(statistics(Counter())['agreement'])

    def test_whole_page_resampling_keeps_all_claims_in_cluster(self):
        counts = {'p1':Counter({('yes','yes'):3}), 'p2':Counter({('no','yes'):1})}
        with patch('loc_review_comparison.random.Random.choices', return_value=['p1','p1']):
            interval = cluster_intervals(counts,['p1','p2'],3,7,True)
        self.assertEqual(interval['agreement'],{'low':1.0,'high':1.0,'valid_replicates':3})
        self.assertEqual(interval['kappa']['valid_replicates'],0)
        self.assertIsNone(cluster_intervals(counts,['p1'],3,7,True)['agreement']['low'])

    def test_conditional_denominators_and_no_semantic_text_adjudication(self):
        manifest = {str(i):{'claim_id':str(i),'page_id':'p1','source_line':1,'quote':'same quote'} for i in range(3)}
        a = {i:response(i,'Bode', forecast='no' if i=='1' else 'yes') for i in manifest}
        b = {i:response(i,'Diego',forecast='no' if i=='2' else 'yes') for i in manifest}
        b['0']['human_horizon_text'] = ' Next  YEAR '
        paired = compile_pairs(manifest,a,b)
        metric = compare_field(paired,'human_horizon_text',3,7)
        self.assertEqual(metric['n'],1)
        self.assertEqual(metric['excluded_not_both_yes'],2)
        self.assertEqual(metric['agreed'],0)
        self.assertEqual(metric['case_whitespace_agreed'],1)
        self.assertIn('human_horizon_text',paired[0]['different_fields'])
        self.assertIsNone(paired[0]['shared_labels']['human_horizon_text'])
        self.assertEqual(len(paired),3)  # identical quotes are not deduplicated
        self.assertEqual(compare_field(paired,'human_is_forecast',3,7)['n'],3)

    def test_equal_uncertainty_and_partial_support_still_need_review(self):
        m = {'a':{'claim_id':'a','page_id':'p1','source_line':1,'quote':'q'}}
        a = {'a':response('a','Bode','uncertain',human_quote_support='partial')}
        b = {'a':response('a','Diego','uncertain',human_quote_support='partial')}
        paired = compile_pairs(m,a,b)
        self.assertFalse(paired[0]['different_fields'])
        self.assertEqual(paired[0]['reference_status'],'requires_adjudication')
        queue = adjudication_items(paired)
        self.assertEqual({row['field'] for row in queue},{'human_is_forecast','source_support_review',
                         'human_topic','human_direction','human_scope','human_horizon_text','human_speaker_name'})
        support = next(row for row in queue if row['field']=='source_support_review')
        self.assertEqual((support['bode_label'],support['diego_label']),('partial','partial'))
        self.assertTrue(all(row['applies_when']=='final forecast is yes' for row in queue
                            if row['field'].startswith('human_') and row['field']!='human_is_forecast'))
        self.assertTrue(all(row['final_label'] is None and row['source_evidence'] is None for row in queue))

    def test_physical_jsonl_lines_preserve_unicode_separators(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'claims.jsonl'
            p.write_text(json.dumps({'quote':'a\u2028b\u2029c'},ensure_ascii=False)+'\n'+json.dumps({'quote':'d'})+'\n')
            rows = list(read_jsonl(p))
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['quote'],'a\u2028b\u2029c')

    def test_missing_duplicate_ids_and_source_changes_fail(self):
        with self.assertRaisesRegex(ValueError,'duplicated'):
            unique_by_id([{'claim_id':'a'},{'claim_id':'a'}],'test')
        m = {'a':{'claim_id':'a','page_id':'p1','source_line':1,'quote':'q'}}
        a,b = {'a':response('a','Bode')},{'a':response('a','Diego')}
        with self.assertRaisesRegex(ValueError,'missing 1'):
            compile_pairs(m,a,{})
        b['a']['page_id']='wrong'
        with self.assertRaisesRegex(ValueError,'source-page mismatch'):
            compile_pairs(m,a,b)


if __name__ == '__main__':
    unittest.main()
