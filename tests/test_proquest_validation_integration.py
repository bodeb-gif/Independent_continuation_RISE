"""Guard approval provenance, support boundaries and adjudication completeness."""
import csv
import json
from pathlib import Path
import unittest

BASE=Path(__file__).resolve().parents[1]/'data/scored/proquest'
OUT=BASE/'validation_integration_20261107'


def rows(name):
    with (OUT/name).open(newline='') as stream:
        return list(csv.DictReader(stream))


class ValidationIntegrationTests(unittest.TestCase):
    def test_approval_does_not_rewrite_original_generation(self):
        original=json.loads((BASE/'validation_resolution_20261107/demonstrations/sol61_a/categorical_transcription.json').read_text())
        confirmation=json.loads((OUT/'author_confirmation.json').read_text())
        self.assertEqual(original['annotator_type'],'assistant')
        self.assertEqual(confirmation['reviewers'],['Bode Bosell','Diego Mardian'])
        self.assertFalse(confirmation['independent_new_human_labels_inferred'])
        self.assertEqual({r['original_generation'] for r in rows('approved_adjudications.csv')},{'assistant_source_check'})

    def test_adjudication_covers_only_all_original_disagreements(self):
        paired=json.loads((BASE/'reverify300_20261022/paired_comparison.json').read_text())
        expected={r['audit_id'] for r in paired if r['reviewer1_decision']!=r['reviewer2_decision']}
        approved=rows('approved_adjudications.csv')
        self.assertEqual({r['audit_id'] for r in approved},expected)
        self.assertEqual(len(approved),25)
        for r in rows('adjudicated_inclusion.csv'):
            self.assertEqual(sum(int(r[k]) for k in ['include','exclude','unclear']),int(r['n_candidates']))
        self.assertEqual({(r['frame'],int(r['n_candidates'])) for r in rows('adjudicated_inclusion.csv')},
            {('historical_1900_2010',250),('historical_1900_2010',214),('modern_2011_2026',50),('modern_2011_2026',43)})

    def test_possible_recall_matches_are_bounds_not_pooled_counts(self):
        captures=rows('second_reference_capture.csv')
        self.assertEqual({int(r['denominator']) for r in captures},{463})
        for r in captures:
            self.assertAlmostEqual(float(r['lower']),int(r['certain_matches'])/463)
            self.assertAlmostEqual(float(r['upper']),(int(r['certain_matches'])+int(r['possible_additional_matches']))/463)
        audit=json.loads((OUT/'integration_audit.json').read_text())
        self.assertFalse(audit['full_recall_event_log_local'])

    def test_modern_pass_differences_have_no_invented_consensus(self):
        modern=rows('additional_modern_approved_passes_anonymous.csv')
        self.assertEqual(len(modern),100)
        self.assertEqual(sum(r['pass_a_decision']!=r['pass_b_decision'] for r in modern),8)
        self.assertEqual({r['consensus_decision'] for r in modern},{'not_inferred'})
        self.assertEqual({r['origin'] for r in modern},{'two_assistant_passes'})
        rescored=rows('reviewer_specific_rescore_primary.csv')
        self.assertEqual({(r['frame'],int(r['n_frame'])) for r in rescored},{('historical',175843),('modern',91118)})


if __name__=='__main__':
    unittest.main()
