"""Checks for identity ambiguity, sampling design, and dependence-aware inference."""
from pathlib import Path
import sys
import unittest

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_validation_followup import (agreement,category,clustered_direction_test,
                                           new_modern_sample,span_correspondences)


class ValidationFollowupTests(unittest.TestCase):
    def test_missing_fields_receive_no_agreement_credit(self):
        result=agreement([('up','up'),('down','down')],denominator=3)
        self.assertEqual(result['matches'],2)
        self.assertEqual(result['missing_or_uncertain'],1)
        self.assertAlmostEqual(result['agreement'],2/3)
        self.assertAlmostEqual(result['kappa_resolved'],1.)

    def test_kappa_handles_degenerate_margins_without_claiming_perfect_reliability(self):
        self.assertIsNone(agreement([('include','include')]*4)['kappa_resolved'])
        self.assertIsNone(agreement([])['agreement'])

    def test_reason_codes_are_explicit_and_unmapped_codes_fail(self):
        self.assertEqual(category('present_conditions'),'current_or_past_conditions')
        with self.assertRaises(ValueError):category('something_new')

    def test_identical_span_is_not_auto_matched_when_multiple_assertions_share_it(self):
        a=dict(page_id='1',quote_sha256='hash',start='10',end='20')
        b=dict(page_id='1',quote_sha256='hash',source_start='10',source_end='20')
        self.assertEqual(len(span_correspondences([a],[b])),1)
        self.assertEqual(span_correspondences([a,a],[b]),[])
        self.assertEqual(span_correspondences([a],[b,b]),[])

    def test_source_offsets_and_article_identity_must_agree(self):
        a=dict(page_id='1',quote_sha256='hash',start='10',end='20')
        b=dict(page_id='1',quote_sha256='hash',source_start='11',source_end='21')
        self.assertEqual(span_correspondences([a],[b]),[])
        b.update(page_id='2',source_start='10',source_end='20')
        self.assertEqual(span_correspondences([a],[b]),[])

    def test_modern_sample_excludes_prior_cases_and_preserves_design_probabilities(self):
        frames={str(y):[f'verified:{y}:{i}' for i in range(30)] for y in range(2011,2027)}
        prior={f'verified:{y}:{i}' for y in range(2011,2027) for i in range(3)}
        a=new_modern_sample(prior,frames,seed=45)
        self.assertEqual(a,new_modern_sample(prior,frames,seed=45))
        self.assertEqual(len(a),100)
        self.assertEqual(len({r['audit_id'] for r in a}),100)
        self.assertFalse({r['audit_id'] for r in a}&prior)
        for r in a:
            self.assertAlmostEqual(r['conditional_new_inclusion_probability'],r['additional_review_n']/27)
            self.assertAlmostEqual(r['combined_inclusion_probability'],(3+r['additional_review_n'])/30)

    def test_cluster_test_reproduces_conditional_mean_contrast(self):
        rng=np.random.default_rng(7)
        clusters=np.repeat(np.arange(24),20)
        x=np.tile([0,1],240)
        y=(rng.random(480)<(.4+.2*x)).astype(float)
        result=clustered_direction_test(x,y,np.ones(len(x)),clusters)
        self.assertAlmostEqual(result['conditional_rise_difference'],y[x==1].mean()-y[x==0].mean())
        self.assertEqual(result['n_clusters'],24)
        self.assertEqual(result['df'],23)
        self.assertLess(result['low'],result['high'])

    def test_cluster_covariance_matches_independent_statsmodels_implementation(self):
        try:
            import statsmodels.api as sm
        except ImportError:
            self.skipTest('statsmodels optional independent check unavailable')
        rng=np.random.default_rng(12)
        cluster=np.repeat(np.arange(20),30)
        x=rng.integers(0,2,len(cluster));w=rng.uniform(.1,1,len(x))
        y=(rng.normal(size=len(x))+.3*x+np.repeat(rng.normal(size=20),30)>0).astype(float)
        ours=clustered_direction_test(x,y,w,cluster)
        reference=sm.WLS(y,sm.add_constant(x),weights=w).fit(cov_type='cluster',
                    cov_kwds={'groups':cluster,'use_correction':True},use_t=True)
        self.assertAlmostEqual(ours['conditional_rise_difference'],reference.params[1],places=12)
        self.assertAlmostEqual(ours['se_cluster'],reference.bse[1],places=12)
        self.assertAlmostEqual(ours['p_two_sided'],reference.pvalues[1],places=12)

    def test_inadequate_direction_support_fails(self):
        with self.assertRaises(ValueError):
            clustered_direction_test([1,1,1],[0,1,0],[1,1,1],[0,1,2])


if __name__=='__main__':unittest.main()
