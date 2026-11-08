"""Scientific guards for the exploratory selection/state audit, no service calls."""
import copy
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from proquest_poster_extensions import (Resampling, disagreement_measures, field_match,
                                       horizon_category, recall_rows, state_at)


class PosterExtensionTests(unittest.TestCase):
    def test_unanimous_flat_is_not_opposing_direction_disagreement(self):
        allflat = disagreement_measures(0., 1., 0.)
        split = disagreement_measures(.5, 0., .5)
        self.assertEqual(allflat['poster_disagreement'], split['poster_disagreement'])
        self.assertEqual(allflat['three_category_gini'], 0.)
        self.assertAlmostEqual(split['three_category_gini'], .75)
        self.assertTrue(np.isnan(allflat['opposing_direction_balance']))
        self.assertEqual(split['opposing_direction_balance'], 1.)

    def test_rejects_invalid_shares(self):
        for shares in [(1, 1, 0), (-.2, 1.2, 0), (np.nan, .5, .5)]:
            with self.assertRaises(ValueError):
                disagreement_measures(*shares)

    def test_missing_recession_month_is_unknown_not_forward_filled(self):
        series = pd.Series([0, 1], index=pd.period_range('2020-01', periods=2, freq='M'))
        self.assertEqual(state_at('2020-02-29', series), 'recession')
        self.assertEqual(state_at('2020-03-01', series), 'unknown')

    def test_coarse_horizon_does_not_manufacture_missing_agreement(self):
        self.assertEqual(horizon_category(8), '6')
        self.assertEqual(horizon_category(9), '12')
        self.assertEqual(horizon_category(36), 'vague')
        self.assertIsNone(horizon_category('na'))
        row = dict(machine={'horizon_months': 5}, reviewer1={'horizon_months': 6},
                   reviewer2={'horizon_months': 6}, reviewer2_field_status={'horizon_months': 'uncertain'})
        self.assertEqual(field_match(row, 'reviewer1', 'horizon_months'), 1)
        self.assertEqual(field_match(row, 'reviewer2', 'horizon_months'), 0)
        row['machine']['horizon_months'] = None
        self.assertEqual(field_match(row, 'reviewer1', 'horizon_months'), 0)

    def test_joint_article_draws_preserve_pairs_and_multiple_claims(self):
        units = pd.DataFrame(dict(unit=['a', 'b', 'empty'], date=['1900-01-01', '1905-01-01', '1910-01-01']))
        sampler = Resampling(units, draws=1000, seed=1)
        claims = pd.DataFrame(dict(unit=['a', 'a', 'b'], date=['1900-01-01']*2+['1905-01-01']))
        a = sampler.ratio(claims, [1, 0, 0], [1, 1, 1])
        b = sampler.ratio(claims, [1, 0, 0], [1, 1, 1])
        self.assertAlmostEqual(a[0], 1/3)
        np.testing.assert_equal(a[1], b[1])
        self.assertTrue(np.isnan(a[1]).any())  # draws containing only the empty article
        self.assertTrue(np.isin(a[1][np.isfinite(a[1])], [0, 1/6, 1/4, 1/3, .4, .5]).all())

    def test_modern_draws_preserve_year_strata(self):
        units = pd.DataFrame(dict(unit=['a', 'b', 'c'], date=['2011-01-01', '2011-02-01', '2012-01-01'],
                                  stratum=['2011', '2011', '2012']))
        sampler = Resampling(units, draws=100, seed=2, stratify=True)
        np.testing.assert_array_equal(sampler.article[:, :2].sum(axis=1), 2)
        np.testing.assert_array_equal(sampler.article[:, 2], 1)

    def test_missing_stage_signal_is_not_neutral(self):
        units = pd.DataFrame(dict(unit=['a', 'b'], date=['1900-01-01', '1905-01-01']))
        sampler = Resampling(units, draws=100, seed=3)
        point, _, _ = sampler.ratio(units, [1, 0], [1, 0])
        self.assertEqual(point, 1.)

    def reference_fixture(self):
        labels = dict(candidate_id='claims:1', reference_group='claims', quote_sha256='hash',
                      direction='improve', topic='general_business', scope='national', horizon_support='explicit')
        original = dict(articles=[dict(review_id='a', page_id='1', text_sha256='articlehash', candidates=[labels])])
        match = dict(candidate_id='raw:1900:1', uncertain_candidate_ids=[], field_validity=dict(
            target='correct', direction='correct', scope='correct', horizon='correct', condition='not_assessable'))
        comp = dict(articles=[dict(review_id='a', page_id='1', date='1900-01-01', article_sha256='articlehash',
                                  raw_present=True, verified_present=True,
                                  claims=[dict(reference_id='a-F001', review_decision='supported', unconditional=True,
                                               raw=match, verified=copy.deepcopy(match))])],
                    candidate_checks=[dict(review_id='a', candidate_id='claims:1', decision='supported',
                                           reference_quote_sha256='hash')])
        return comp, original

    def test_reference_join_requires_identity_hashes_not_label_equality(self):
        comp, original = self.reference_fixture()
        result = recall_rows(comp, original)
        self.assertEqual(result.raw_interpreted.iloc[0], 1)
        original['articles'][0]['candidates'][0]['quote_sha256'] = 'different'
        with self.assertRaises(ValueError):
            recall_rows(comp, original)

    def test_missing_reference_member_is_rejected(self):
        comp, original = self.reference_fixture()
        original['articles'][0]['candidates'].append(copy.deepcopy(original['articles'][0]['candidates'][0]))
        with self.assertRaises(ValueError):
            recall_rows(comp, original)


if __name__ == '__main__':
    unittest.main()
