"""Offline regressions for interrupted runs and paired LOC reporting."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import loc_blind_extract as extract
from loc_blind_audit import audit, paired_counts
from loc_validation import file_sha256, jsonl, write_jsonl


class ScriptedModel:
    def __init__(self, interrupt=False):
        self.interrupt = interrupt
        self.calls = []

    def start_page(self, page):
        self.page_id = page["page_id"]

    def infer(self, prompt, seed, record):
        self.calls.append((self.page_id, seed, prompt))
        stage = extract.STAGES[(seed - extract.SEED) % len(extract.STAGES)]
        if self.interrupt and stage == "independent":
            raise KeyboardInterrupt
        claim = {
            "quote": "The economy will improve next year.",
            "topic": "general_business", "direction": "improve", "scope": "unclear",
            "horizon_text": "next year", "speaker_name": "unattributed",
        }
        if stage == "one_pass":
            payload = {"claims": [claim]}
        elif stage == "verify":
            payload = {"decisions": [{"claim_id": "one_pass:1", "decision": "keep", "revision": None}]}
        elif stage == "recover":
            payload = {"claims": [claim | {"claim_id": "draft-1"}]}
        else:
            payload = {"claims": []}
        record.update(attempted=True, raw_response=json.dumps(payload))


class BlindExtractionTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "pages.jsonl"
        self.out = self.root / "run"
        self.raw = [
            {"page_id": "p1", "publisher": "Example Gazette", "ocr_text":
             "The economy will\u2028improve next year. Read the announcements."},
            {"page_id": "p2", "publisher": "Example Gazette", "ocr_text": "Mostly sunny."},
        ]
        write_jsonl(self.source, self.raw)
        self.args = SimpleNamespace(
            out=self.out, pages=self.source, limit=None, resume=False, model_dir=None,
        )

    def test_exact_resume_after_two_stages(self):
        self.args.model_dir = self.root / "stub-model"
        original, resumed = ScriptedModel(interrupt=True), ScriptedModel()
        with patch.object(extract, "model_metadata", return_value={"directory": str(self.args.model_dir)}):
            with patch.object(extract, "LocalModel", return_value=original):
                with self.assertRaises(KeyboardInterrupt):
                    extract.execute_run(self.args)
            ledger = self.out / "page_outputs.jsonl"
            prefix = ledger.read_bytes()
            self.assertEqual(len(list(jsonl(ledger))), 2)
            self.args.resume = True
            self.args.pages = self.args.model_dir = None
            with patch.object(extract, "LocalModel", return_value=resumed):
                extract.execute_run(self.args)

        self.assertTrue(ledger.read_bytes().startswith(prefix))
        results = [row for _, row in jsonl(ledger)]
        self.assertEqual(len(results), 10)
        self.assertEqual([r["status"] for r in results[:5]], [
            "ok", "ok", "ok", "invalid_output", "blocked_by_parent",
        ])
        self.assertEqual(results[0]["prompt_sha256"], results[2]["prompt_sha256"])
        self.assertEqual(resumed.calls[0][1], extract.SEED + 2)
        manifest = json.loads((self.out / "manifest.json").read_text())
        self.assertEqual(manifest["resume_receipt_counts"], [2])
        self.assertEqual(manifest["state"], "completed")
        self.assertEqual(manifest["output_sha256"], file_sha256(ledger))
        checked = audit([self.out], self.source)["runs"]["run"]
        self.assertEqual(checked["selected_pages"], 2)
        recovery = checked["pages"]["p1"]["recover"]
        self.assertIsNone(recovery["counts"])
        self.assertEqual(recovery["schema_recheck"], "claim 1: unexpected fields claim_id")
        results[2]["prompt_sha256"] = "tampered"
        write_jsonl(ledger, results)
        manifest["output_sha256"] = file_sha256(ledger)
        extract.save_json(self.out / "manifest.json", manifest)
        with self.assertRaisesRegex(ValueError, "prompt hash mismatch"):
            audit([self.out], self.source)

    def test_audit_rechecks_source_and_payload_even_if_ledger_is_rehashed(self):
        extract.execute_run(self.args)
        result = audit([self.out], self.source)
        self.assertEqual(result["runs"]["run"]["pages"]["p2"]["regex"]["counts"]["candidates"], 0)
        manifest_path = self.out / "manifest.json"
        ledger = self.out / "page_outputs.jsonl"
        rows = [row for _, row in jsonl(ledger)]
        row = next(r for r in rows if r["candidates"])
        row["candidates"][0]["source"]["spans"][0][0] += 1
        write_jsonl(ledger, rows)
        manifest = json.loads(manifest_path.read_text())
        manifest["output_sha256"] = file_sha256(ledger)
        extract.save_json(manifest_path, manifest)
        with self.assertRaisesRegex(ValueError, "differs from the deterministic regex output"):
            audit([self.out], self.source)
        write_jsonl(self.source, [self.raw[0] | {"ocr_text": "Changed."}, self.raw[1]])
        with self.assertRaisesRegex(ValueError, "raw OCR source does not match"):
            audit([self.out], self.source)

    def test_resume_protects_torn_tail_and_refuses_concurrent_writers(self):
        with patch.object(extract, "append_jsonl", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                extract.execute_run(self.args)
        ledger = self.out / "page_outputs.jsonl"
        ledger.write_text('{"partial":', encoding="utf-8")
        self.args.resume = True
        with self.assertRaisesRegex(ValueError, "incomplete final physical line"):
            extract.execute_run(self.args)
        self.assertEqual(ledger.read_text(), '{"partial":')
        with extract.lock_run(self.out):
            with self.assertRaisesRegex(ValueError, "another process"):
                with extract.lock_run(self.out):
                    self.fail("Entered a write lock held by another descriptor")

    def test_resume_checks_changed_ocr_before_appending(self):
        with patch.object(extract, "append_jsonl", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                extract.execute_run(self.args)
        manifest = self.out / "manifest.json"
        before = manifest.read_bytes()
        write_jsonl(self.source, [self.raw[0] | {"ocr_text": "Different page."}, self.raw[1]])
        self.args.resume = True
        with self.assertRaisesRegex(ValueError, "source_sha256"):
            extract.execute_run(self.args)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertFalse((self.out / "page_outputs.jsonl").exists())

    def test_invalid_selection_leaves_room_to_correct_the_command(self):
        self.args.limit = 3
        with self.assertRaisesRegex(ValueError, "source page count"):
            extract.execute_run(self.args)
        self.assertFalse(self.out.exists())

    def test_pairing_keeps_valid_empty_results_and_exposes_failed_stages(self):
        zero = {"candidates": 0, "quotes_with_unique_ocr_span": 0}
        positive = {"candidates": 2, "quotes_with_unique_ocr_span": 1}
        result = paired_counts(
            {"both": positive, "left": positive, "right": None, "neither": None, "outside": positive},
            {"both": zero, "left": None, "right": positive, "neither": None},
        )
        self.assertEqual(result["paired_page_ids"], ["both"])
        self.assertEqual(dict(result["availability"]), {"both": 1, "left_only": 1, "right_only": 1, "neither": 1})
        self.assertEqual(result["right_minus_left_on_paired_pages"], {
            "candidates": -2, "quotes_with_unique_ocr_span": -1,
        })


if __name__ == "__main__":
    unittest.main()
