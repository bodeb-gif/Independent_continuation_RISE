"""Verify LOC extraction artifacts and compare output on the same source pages."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from loc_blind_extract import (
    ANCHORS, SHARD, STAGES, check_frame, parse_response, raw_pages, read_ledger,
    report, save_json, select_pages, stage_draft, unwrap_response,
)
from loc_validation import file_sha256


def validate_run(path, source_hash, pages):
    manifest_path = path / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["state"] != "completed":
        raise ValueError(f"{path}: audit requires a completed run manifest")
    if manifest.get("format_version", 1) != 1:
        raise ValueError(f"{path}: unsupported run format")
    if source_hash != manifest["source_sha256"] or len(pages) != manifest["frame_pages"]:
        raise ValueError(f"{path}: raw OCR source does not match the manifest")
    selected = select_pages(pages, manifest["selected_pages"], manifest["seed"])
    stages = list(STAGES) if manifest["model"] is not None else ["regex"]
    if selected != manifest["selected_page_ids_in_run_order"] or stages != manifest["stages"]:
        raise ValueError(f"{path}: unexpected page selection or stage order")

    hashes = {file: file_sha256(path / file) for file in (
        "manifest.json", "page_frame.jsonl", "page_outputs.jsonl", "run_code.py")}
    for file, expected in {
        "run_code.py": manifest["code_sha256"]["loc_blind_extract.py"],
        "page_outputs.jsonl": manifest["output_sha256"],
        "page_frame.jsonl": manifest.get("frame_sha256", hashes["page_frame.jsonl"]),
    }.items():
        if hashes[file] != expected:
            raise ValueError(f"{path / file}: hash differs from the manifest")
    for helper in ("loc_method_switches.py", "loc_validation.py"):
        if file_sha256(Path(__file__).with_name(helper)) != manifest["code_sha256"][helper]:
            raise ValueError(f"{path}: audit requires the recorded version of {helper}")
    check_frame(path / "page_frame.jsonl", pages, selected)
    output = path / "page_outputs.jsonl"
    ledgers = read_ledger(output, pages, selected, stages, manifest["seed"], complete=True)

    totals = report(output)
    # The original regex run predates this receipt field.
    if stages == ["regex"] and "output_envelopes" not in manifest["summary"]["regex"]:
        del totals["regex"]["output_envelopes"]
    if totals != manifest["summary"]:
        raise ValueError(f"{path}: summary differs from the stage receipts")
    return ledgers, totals, hashes


def page_counts(row):
    candidates = row["candidates"]
    if candidates is None:
        return None
    return {
        "candidates": len(candidates),
        "quotes_with_unique_ocr_span": sum(c["source"]["status"] in ANCHORS for c in candidates),
    }


def paired_counts(left, right):
    availability = Counter(both=0, left_only=0, right_only=0, neither=0)
    left_totals = Counter(candidates=0, quotes_with_unique_ocr_span=0)
    right_totals = left_totals.copy()
    used = []
    for page_id in sorted(left.keys() & right.keys()):
        a, b = left[page_id], right[page_id]
        if a is None:
            availability["neither" if b is None else "right_only"] += 1
            continue
        if b is None:
            availability["left_only"] += 1
            continue
        availability["both"] += 1
        used.append(page_id)
        left_totals.update(a)
        right_totals.update(b)
    return {
        "shared_scheduled_pages": sum(availability.values()),
        "availability": availability,
        "paired_page_ids": used,
        "left_totals_on_paired_pages": left_totals,
        "right_totals_on_paired_pages": right_totals,
        "right_minus_left_on_paired_pages": {k: right_totals[k] - value
                                             for k, value in left_totals.items()},
    }


def describe_run(path, ledgers, totals, hashes, pages):
    by_stage = {stage: {} for stage in totals}
    page_results = {}
    verification = {stage: Counter() for stage in ("verify", "verify_recovery") if stage in totals}
    no_overlap = {
        stage: Counter(paired_pages=0, quotes_without_first_pass_span_overlap=0)
        for stage in ("independent", "recover") if stage in totals
    }
    for page_id, ledger in ledgers.items():
        page_results[page_id] = page = {}
        for stage, row in ledger.items():
            counts = page_counts(row)
            by_stage[stage][page_id] = counts
            page[stage] = {"status": row["status"], "counts": counts}
            if "error" in row:
                page[stage]["error"] = row["error"]
            if row["status"] == "invalid_output":
                draft, _ = stage_draft(stage, ledger)
                raw, _ = unwrap_response(row["raw_response"])
                try:
                    parse_response(raw, pages[page_id]["ocr_text"], stage, draft)
                except ValueError as error:
                    page[stage]["schema_recheck"] = str(error)
            if stage in verification and row["status"] == "ok":
                draft, _ = stage_draft(stage, ledger)
                anchors = {c["claim_id"]: c["source"]["status"] for c in draft}
                verification[stage].update(
                    f'{d["decision"]}/{anchors[d["claim_id"]]}' for d in row["decisions"]
                )
            if stage in no_overlap and "one_pass_overlap_links" in row:
                overlap_ids = {link["other_pass"] for link in row["one_pass_overlap_links"]}
                no_overlap[stage]["paired_pages"] += 1
                no_overlap[stage]["quotes_without_first_pass_span_overlap"] += sum(
                    c["source"]["status"] in ANCHORS and c["claim_id"] not in overlap_ids
                    for c in row["candidates"]
                )

    paired = {}
    if "one_pass" in by_stage:
        first = by_stage["one_pass"]
        recovery_total = {}
        for page_id, initial in first.items():
            additions = by_stage["recover"][page_id]
            recovery_total[page_id] = (
                None if initial is None or additions is None
                else {key: initial[key] + additions[key] for key in initial}
            )
        for stage in ("verify", "independent", "verify_recovery"):
            paired[stage] = paired_counts(first, by_stage[stage])
        paired["first_plus_recovery"] = paired_counts(first, recovery_total)
    return {
        "directory": str(path),
        "files_sha256": hashes,
        "selected_pages": len(ledgers),
        "stage_totals": totals,
        "paired_to_first_extraction": paired,
        "verifier_decision_by_original_anchor": verification,
        "strict_span_diagnostics": no_overlap,
        "pages": page_results,
    }, by_stage


def audit(paths, source):
    names = [path.name for path in paths]
    if len(set(names)) != len(names):
        raise ValueError("Run directories must have distinct names")
    source_hash, pages = file_sha256(source), raw_pages(source)
    runs, counts = {}, {}
    for name, path in zip(names, paths):
        ledgers, totals, hashes = validate_run(path, source_hash, pages)
        runs[name], counts[name] = describe_run(path, ledgers, totals, hashes, pages)
    comparisons = []
    for a, b in combinations(names, 2):
        left, right = counts[a], counts[b]
        if "regex" in left or "regex" in right:
            left_stage = "regex" if "regex" in left else "one_pass"
            right_stage = "regex" if "regex" in right else "one_pass"
            stages = [(left_stage, right_stage)]
        else:
            stages = [(stage, stage) for stage in STAGES]
        for left_stage, right_stage in stages:
            comparisons.append({
                "left_run": a, "left_stage": left_stage, "right_run": b, "right_stage": right_stage,
                **paired_counts(left[left_stage], right[right_stage]),
            })
    return {
        "format_version": 1,
        "source_path": str(source), "source_sha256": source_hash, "source_pages": len(pages),
        "audit_code_sha256": {name: file_sha256(Path(__file__).with_name(name))
                              for name in ("loc_blind_audit.py", "loc_blind_extract.py")},
        "runs": runs, "between_run_comparisons": comparisons,
        "definitions": {
            "available": "A parsed stage output, including a valid empty result or a verifier with an empty draft.",
            "unique_ocr_span": "Verbatim or whitespace-only match to one source occurrence.",
            "first_plus_recovery": "First-pass candidates plus recovery emissions, with each row preserved.",
            "span_overlap": "Character overlap with locatable first-pass spans on the same page.",
            "interpretation": "Operational extraction diagnostics. Precision and recall require independent human references.",
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--pages", type=Path, default=SHARD)
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    args = parser.parse_args(argv)
    try:
        result = audit(args.run, args.pages)
        args.out.mkdir(parents=True, exist_ok=False)
        save_json(args.out / "audit.json", result)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(f"Verified {len(result['runs'])} runs against {result['source_pages']} source pages.")


if __name__ == "__main__":
    main()
