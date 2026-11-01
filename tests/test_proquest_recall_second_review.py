"""Source-evidence and completion guards; uses synthetic text only."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from proquest_recall_second_review import anchor, candidates, normalize_response, validate_response


class SecondReviewTests(unittest.TestCase):
    def setUp(self):
        self.text = "Output will rise next\n year."
        self.offered = candidates({"claims": [{"quote": self.text}]})
        self.result = {
            "article_complete": True,
            "checks": [{"candidate_id": "claims:1", "decision": "supported",
                        "evidence_quote": "Output will rise next year.",
                        "reason": "Future direction is explicit.",
                        "fields": {k: "supported" for k in
                                   ("target", "change_type", "direction", "scope", "horizon", "condition")},
                        "corrected_claim": None}],
            "missed_forecasts": [], "unclear_candidates": []}

    def check_result(self, result=None):
        return validate_response(result or self.result, self.offered, self.text)

    def test_whitespace_only_anchor(self):
        self.assertEqual(anchor(self.text, "Output will rise next year.")["mode"], "whitespace")
        self.assertIsNone(anchor(self.text, "Output will fall next year."))

    def test_anchored_decision(self):
        self.assertEqual(self.check_result()["checks"][0]["decision"], "supported")

    def test_incomplete_article(self):
        self.result["article_complete"] = False
        with self.assertRaises(ValueError):
            self.check_result()

    def test_missing_candidate(self):
        self.result["checks"] = []
        with self.assertRaises(ValueError):
            self.check_result()

    def test_duplicate_candidate(self):
        self.result["checks"].append(copy.deepcopy(self.result["checks"][0]))
        with self.assertRaises(ValueError):
            self.check_result()

    def test_unanchored_decision_stays_uncertain(self):
        self.result["checks"][0]["evidence_quote"] = "Invented words"
        checked = self.check_result()["checks"][0]
        self.assertEqual(checked["decision"], "unclear")
        self.assertEqual(checked["proposed_decision"], "supported")
        self.assertIsNone(checked["source_span"])

    def test_contradictory_fields_stay_uncertain(self):
        self.result["checks"][0]["fields"]["horizon"] = "unclear"
        self.assertEqual(self.check_result()["checks"][0]["decision"], "unclear")

    def test_only_conditions_can_be_inapplicable(self):
        self.result["checks"][0]["fields"]["scope"] = "not_applicable"
        with self.assertRaises(ValueError):
            self.check_result()

    def test_unsupported_addition_is_not_a_definite_miss(self):
        self.result["missed_forecasts"] = [{
            "quote": "Invented words", "target": "output", "change_type": "level",
            "direction": "rise", "scope": "national", "horizon_wording": None,
            "horizon_months": None, "conditional_on": None, "attribution": None}]
        result = self.check_result()
        self.assertEqual(result["missed_forecasts"], [])
        self.assertEqual(len(result["unclear_candidates"]), 1)

    def test_unknown_interpretation_not_silently_dropped(self):
        del self.result["checks"][0]["fields"]["horizon"]
        with self.assertRaises(ValueError):
            self.check_result()

    def test_ungraded_candidate_is_explicitly_unresolved(self):
        self.result["checks"] = []
        result = normalize_response(self.result, self.offered)
        checked = self.check_result(result)["checks"][0]
        self.assertEqual(checked["decision"], "unclear")
        self.assertIsNone(checked["source_span"])

    def test_explicit_claim_id_can_link_response(self):
        self.offered[0]["annotation"]["claim_id"] = "source-claim-123"
        self.result["checks"][0]["candidate_id"] = "source-claim-123"
        checked = normalize_response(self.result, self.offered)["checks"][0]
        self.assertEqual(checked["candidate_id"], "claims:1")

    def test_matching_labels_or_order_cannot_link_response(self):
        self.result["checks"][0]["candidate_id"] = "unrecognized-id"
        result = normalize_response(self.result, self.offered)
        self.assertEqual(result["checks"][0]["decision"], "unclear")
        self.assertEqual(len(result["unmapped_checks"]), 1)

    def test_invalid_field_values_remain_unclear(self):
        self.result["checks"][0]["fields"]["horizon"] = {"verdict": "supported"}
        result = normalize_response(self.result, self.offered)
        self.assertEqual(self.check_result(result)["checks"][0]["decision"], "unclear")


if __name__ == "__main__":
    unittest.main()
