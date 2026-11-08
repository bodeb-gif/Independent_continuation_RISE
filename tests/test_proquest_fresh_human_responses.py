"""Verify the conditional sampling frame excludes the prior 50 once."""
import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_fresh_human_responses import conditional_frame

class FreshHumanTests(unittest.TestCase):
    def fixture(self):
        rows=[];prior=set();tasks={}
        for year,N,p,n in [('2011',50000,20,40),('2012',20000,15,30),('2013',21118,15,30)]:
            rows.extend(dict(record_id=f'{year}:{i}',stratum=year) for i in range(N))
            prior.update(f'verified:{year}:{i}' for i in range(p))
            for i in range(p,p+n):
                tasks[f'verified:{year}:{i}']=dict(year=year,frame_n=N,prior_review_n=p,
                    additional_review_n=n,conditional_new_inclusion_probability=n/(N-p))
        return pd.DataFrame(rows),prior,tasks

    def test_excludes_prior_cases_and_validates_conditional_probabilities(self):
        frame,prior,tasks=self.fixture();out=conditional_frame(frame,prior,tasks)
        self.assertEqual(len(out),91068);self.assertEqual(len(frame),91118)
        self.assertFalse(set(out.record_id)&{x.removeprefix('verified:') for x in prior})

    def test_rejects_full_frame_inclusion_probability(self):
        frame,prior,tasks=self.fixture();t=next(iter(tasks.values()))
        t['conditional_new_inclusion_probability']=t['additional_review_n']/t['frame_n']
        with self.assertRaises(AssertionError): conditional_frame(frame,prior,tasks)

    def test_rejects_overlap_with_prior_sample(self):
        frame,prior,tasks=self.fixture();key=next(iter(tasks));tasks[next(iter(prior))]=tasks.pop(key)
        with self.assertRaises(AssertionError): conditional_frame(frame,prior,tasks)

if __name__=='__main__':unittest.main()
