"""Recall denominator, ambiguity, and export guards with synthetic cases."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from proquest_recall_compare import (FIELDS, bootstrap, clean_match, interpretation,
    maximum_matches, metric, normalize_supplement, validate_export)


def match(cid=None, options=()):
    return {'candidate_id': cid, 'uncertain_candidate_ids': list(options),
            'field_validity': {k: 'correct' if cid else 'not_assessable' for k in FIELDS}}


def article(present=True):
    return {'raw_present': present, 'verified_present': present,
            'claims': [{'reference_id': 'ref-1', 'review_decision': 'supported', 'unconditional': True,
                        'raw': match('candidate-1'), 'verified': match('candidate-1')}]}


class RecallComparisonTests(unittest.TestCase):
    def test_maximum_cardinality_never_double_counts_candidate(self):
        self.assertEqual(maximum_matches({'a':['x'], 'b':['x']}), 1)
        self.assertEqual(maximum_matches({'a':['x','y'], 'b':['x']}), 2)

    def test_missing_stage_is_unknown(self):
        rows = [article(), article(False)]
        result = metric(rows, 'verified', lambda c: True)
        self.assertEqual(result['reference_forecasts'], 1)
        self.assertEqual(result['reference_forecasts_in_missing_articles'], 1)
        self.assertEqual(result['processing_identification_bounds'], [.5, 1])

    def test_zero_prediction_article_stays_in_article_denominator(self):
        rows = [article(), {'raw_present':True, 'verified_present':True, 'claims':[]}]
        self.assertEqual(metric(rows, 'raw', lambda c: True)['articles_with_stage_records'], 2)

    def test_bad_label_does_not_erase_detection(self):
        row = article()
        row['claims'][0]['raw']['field_validity']['direction'] = 'incorrect'
        result = metric([row], 'raw', lambda c: True)
        self.assertEqual(result['detection_recall'], 1)
        self.assertEqual(result['interpretation_recall'], 0)

    def test_unknown_condition_is_not_silently_waived(self):
        value = match('x')
        value['field_validity']['condition'] = 'not_assessable'
        self.assertFalse(interpretation(value))
        self.assertTrue(interpretation(value, unconditional=True))

    def test_ambiguous_edges_are_bounds_not_definite_matches(self):
        row = article()
        row['claims'][0]['raw'] = match(None, ['x'])
        result = metric([row], 'raw', lambda c: True)
        self.assertEqual(result['detected'], 0)
        self.assertEqual(result['possible_detection_including_ambiguous'], 1)

    def test_paired_bootstrap_preserves_identical_stage_difference(self):
        result = bootstrap([article(), article()], lambda c: True, reps=30)
        self.assertEqual(result['verified_minus_raw_intervals']['detection'], [0,0])

    def test_supplement_conflicting_assignments_remain_ambiguous(self):
        baseline = {'raw_present':True, 'verified_present':False,
                    'raw':[{'candidate_id':'x'}], 'verified':[]}
        additional = [{'additional_id':'a'}, {'additional_id':'b'}]
        obj = {'results':[{'additional_id':cid, 'forecast_validity':'include',
            'reference_relation':'new', 'raw':match('x')} for cid in ['a','b']]}
        rows = normalize_supplement(obj, additional, set(), baseline)
        self.assertTrue(all(r['raw']['candidate_id'] is None for r in rows))
        self.assertTrue(all(r['raw']['uncertain_candidate_ids'] == ['x'] for r in rows))
        self.assertTrue(all(r['verified']['candidate_id'] is None for r in rows))

    def test_duplicate_requires_existing_identity(self):
        baseline = {'raw_present':False,'verified_present':False,'raw':[],'verified':[]}
        obj = {'results':[{'additional_id':'a','forecast_validity':'include',
                          'reference_relation':'duplicate','duplicate_reference_id':'invented'}]}
        row = normalize_supplement(obj, [{'additional_id':'a'}], {'prior'}, baseline)[0]
        self.assertEqual(row['reference_relation'], 'unclear')

    def test_missing_supplement_response_not_a_negative_forecast(self):
        b = {'raw_present':True,'verified_present':True,'raw':[],'verified':[]}
        row = normalize_supplement({}, [{'additional_id':'a'}], set(), b)[0]
        self.assertEqual(row['forecast_validity'], 'unclear')
        self.assertEqual(row['reference_relation'], 'unclear')

    def test_invalid_field_grade_is_explicitly_unclear(self):
        value = match('x'); value['field_validity']['target'] = {'bad':'shape'}
        self.assertEqual(clean_match(value, {'x'}, True)['field_validity']['target'], 'unclear')

    def test_export_rejects_nested_source_prose(self):
        export = {'articles':[{'review_id':str(i)} for i in range(215)],
                  'candidate_checks':[{} for _ in range(640)],
                  'additional_candidates':[{} for _ in range(120)],
                  'additional_unclear_candidates':[{} for _ in range(38)],
                  'source_article_text_exported':False, 'quotation_text_exported':False,
                  'annotation_reason_prose_exported':False}
        validate_export(export)
        for key in ['quote','reason','article_text','horizon_wording','conditional_on']:
            bad = copy.deepcopy(export); bad['candidate_checks'][0][key] = 'synthetic forbidden text'
            with self.assertRaises(AssertionError):
                validate_export(bad)


if __name__ == '__main__':
    unittest.main()
