"""Numerical and packaging invariants for the review-driven sensitivity analyses."""
import io
from pathlib import Path
import sys
import unittest
import zipfile

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'Sol_paper'))
from proquest_review_revision import tuned_ratio, paired_bootstrap, peirce_score
from anonymous_packaging import inspect_bytes


class ReviewSensitivityTests(unittest.TestCase):
    def setUp(self):
        self.frame=pd.DataFrame(dict(a=[1.]*8,G=[1.]*8,Y=[0.,1.]*4,B=[1.,0.]*4,stratum=['h']*8))
        self.reviewed=self.frame.iloc[:4].copy().assign(mG=1.,mY=[0.,1.]*2,mB=[1.,0.]*2)
        self.sizes={'h':(8,4)}

    def test_full_correction_exact_proxy_removes_sampling_variance(self):
        r=tuned_ratio(self.frame,self.reviewed,self.sizes,'D',1.)
        self.assertEqual(r['estimate'],0.)
        self.assertEqual(r['se'],0.)
        human=tuned_ratio(self.frame,self.reviewed,self.sizes,'D',0.)
        self.assertGreater(human['se'],0.)

    def test_uninformative_constant_proxy_disables_assistance(self):
        frame=self.frame.assign(Y=0.,B=0.)
        reviewed=self.reviewed.assign(mY=0.,mB=0.)
        tuned=tuned_ratio(frame,reviewed,self.sizes,'D')
        human=tuned_ratio(frame,reviewed,self.sizes,'D',0.)
        self.assertEqual(tuned['coefficient'],0.)
        self.assertEqual(tuned['estimate'],human['estimate'])
        self.assertEqual(tuned['se'],human['se'])

    def test_no_eligible_reviewed_cases_is_rejected(self):
        with self.assertRaises(ValueError):
            tuned_ratio(self.frame,self.reviewed.assign(G=0.),self.sizes,'D')

    def test_joint_bootstrap_preserves_paired_agreement(self):
        g=self.reviewed.assign(G=[1.,1.,0.,0.],Y=[1.,0.,0.,0.],B=[1.,0.,0.,0.])
        r=paired_bootstrap(g,self.sizes,reps=1000)
        self.assertEqual(r['estimate'],0.)
        self.assertEqual(r['bootstrap_low'],0.)
        self.assertEqual(r['bootstrap_high'],0.)
        self.assertGreater(r['nonpositive_denominator_draws'],0)

    def test_three_category_skill_distinguishes_constants_and_perfection(self):
        self.assertAlmostEqual(peirce_score(np.diag([2,3,5])),1.)
        self.assertAlmostEqual(peirce_score([[2,3,5],[0,0,0],[0,0,0]]),0.)
        self.assertIsNone(peirce_score([[1,0,0],[0,0,0],[0,0,0]]))
        with self.assertRaises(ValueError):peirce_score([[-1,0,0],[0,0,0],[0,0,0]])

    def test_anonymity_scan_reaches_nested_archives(self):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:z.writestr('documentation.txt','JeremysStuff/election_arm/example.py')
        self.assertTrue(inspect_bytes('resource.zip',stream.getvalue()))
        self.assertFalse(inspect_bytes('safe.txt',b'Reviewer 1 is the author.'))


if __name__=='__main__':unittest.main()
