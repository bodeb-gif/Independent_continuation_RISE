"""Source-free checks for the human review form's recording boundaries."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from proquest_human_review_ui import human_answers, completed_own_cases,validated_human_protocol
from proquest_followup_tdm import MODERN_FIELDS


class HumanReviewFormTests(unittest.TestCase):
    def test_exclusion_preserves_unknown_interpretation_instead_of_inventing_labels(self):
        values={k:None for k in MODERN_FIELDS}
        values.update(decision='exclude',reason_category='current_or_past_conditions')
        result=human_answers('modern',values,True)
        self.assertIsNone(result['confidence'])
        self.assertIsNone(result['is_quoted_forecaster'])

    def test_no_record_without_affirmative_human_review_action(self):
        values=dict(decision='include',reason_category='genuine_forecast',
                    process='original_reviewer_adjudication')
        for assent in [False,None,1]:
            with self.assertRaises(ValueError):human_answers('adjudication',values,assent)

    def test_assistant_process_cannot_enter_human_adjudication_form(self):
        values=dict(decision='include',reason_category='genuine_forecast',
                    process='assistant_source_check')
        with self.assertRaises(ValueError):human_answers('adjudication',values,True)

    def test_progress_excludes_other_people_and_assistant_demonstrations(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,reviewer,kind,audit_id in [
                ('modern_person_1.json','person','human','verified:2000:1'),
                ('modern_person_2.json','person','assistant','verified:2000:2'),
                ('modern_person_other_3.json','person_other','human','verified:2000:3'),
                ('modern_different_4.json','different','human','verified:2000:4')]:
                (root/name).write_text(json.dumps(dict(task='modern',reviewer=reviewer,
                    annotator_type=kind,audit_id=audit_id)))
            self.assertEqual(completed_own_cases(SimpleNamespace(events=root),'modern','person'),
                             {'verified:2000:1'})

    def test_exposure_protocol_is_categorical_and_cannot_contain_source_prose(self):
        value=dict(reviewer='person',task='modern',prior_ai_label_exposure='exposed_operator_reported',
            exposure_basis='Reported by the person operating the human review form',source_prose_included=False)
        self.assertEqual(validated_human_protocol(value,'person'),value)
        value['source_quote']='Synthetic private text'
        with self.assertRaises(ValueError):validated_human_protocol(value,'person')


if __name__=='__main__':unittest.main()
