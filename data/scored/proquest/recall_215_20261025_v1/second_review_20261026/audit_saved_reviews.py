"""Recheck the completed second review in TDM, without making service calls."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "src"))
from proquest_recall_second_review import candidates, load_study, read, sha, validate_response

study = Path("data/scored/proquest/recall_215_20261025_v1")
out = study / "second_review_20261026"
sample, sources = load_study(study)
spec = read(out / "specification.json")
for name, digest in spec["inputs"].items():
    assert sha(study / name) == digest, "Changed original input: " + name
expected = {row["review_id"] + ".json" for row in sample}
assert {p.name for p in (out / "articles").glob("*.json")} == expected
counts, groups, issues = Counter(), defaultdict(Counter), Counter()
additional, uncertain_additional, boilerplate = 0, 0, 0
hashes = {}
identity = re.compile(r"\b(?:as an? ai|i am an? ai|as a language model|as an? ai assistant)\b", re.I)


def check_notes(value):
    global boilerplate
    if isinstance(value, list):
        for item in value:
            check_notes(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key in {"reason", "review_issue", "note", "notes"} and isinstance(item, str):
                boilerplate += len(identity.findall(item))
            elif key not in {"quote", "evidence_quote", "provenance", "source_span"}:
                check_notes(item)


for row in sample:
    path = out / "articles" / (row["review_id"] + ".json")
    result = read(path)
    assert result["review_id"] == row["review_id"]
    assert result["page_id"] == row["page_id"]
    assert result["text_sha256"] == row["text_sha256"]
    reference = read(study / "reference" / path.name)
    offered = candidates(reference)
    before = json.dumps(result, sort_keys=True)
    validate_response(result, offered, sources[row["page_id"]]["ocr_text"])
    assert json.dumps(result, sort_keys=True) == before, "Saved review requires correction"
    for check in result["checks"]:
        counts[check["decision"]] += 1
        groups[check["candidate_id"].split(":")[0]][check["decision"]] += 1
        if check.get("review_issue"):
            issues[check["review_issue"]] += 1
    additional += len(result["missed_forecasts"])
    uncertain_additional += len(result["unclear_candidates"])
    check_notes(result)
    hashes[path.name] = sha(path)

assert boilerplate == 0, "Reviewer-identity boilerplate found in validation notes"
summary = read(out / "summary.json")
assert summary["completed_articles"] == 215 and summary["status"] == "complete"
for key, value in counts.items():
    assert summary["counts"][key] == value
assert summary["counts"].get("additional_forecasts", 0) == additional
assert summary["counts"].get("additional_unclear", 0) == uncertain_additional
audit = {
    "passed": True, "articles": 215, "unchanged_original_input_files": len(spec["inputs"]),
    "candidate_checks": sum(counts.values()), "candidate_decisions": dict(counts),
    "decisions_by_reference_group": {k: dict(v) for k, v in groups.items()},
    "additional_forecast_candidates": additional, "additional_unclear_candidates": uncertain_additional,
    "unresolved_issues": dict(issues), "identity_boilerplate_in_validation_notes": boilerplate,
    "source_and_reference_hashes_verified": True, "saved_source_anchors_verified": True,
    "original_validation": "Completed personally by Bode, confirmed October 26, 2026.",
    "comparison": "Reference-exposed second source review; no inter-rater agreement statistic claimed.",
    "service_calls": 0,
}
(out / "review_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
freeze = {"review_files": hashes, "specification_sha256": sha(out / "specification.json"),
          "runner_sha256": sha(out / "runner.py"), "summary_sha256": sha(out / "summary.json"),
          "article_summary_sha256": sha(out / "article_summary.csv"),
          "audit_sha256": sha(out / "review_audit.json")}
(out / "review_freeze.json").write_text(json.dumps(freeze, indent=2) + "\n")
print(json.dumps(audit, indent=2))
