"""Reproduce source-free completion evidence; source adjudication is manual in TDM.

The approved original log is immutable. This builds an explicitly assistant
reassessment overlay and a strict full-assertion sensitivity, not new human data.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from proquest_recall_source_review import summarize_links

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data/scored/proquest'
OUT = BASE / 'validation_completion_20261107'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reassess(first, second, original, ledger):
    by_article = {r['review_id']: r for r in ledger.values()}
    uncertain = [(i, e) for i, e in enumerate(original)
                 if e['status'] in {'unclear', 'split_or_merge'}]
    assert len(by_article) == len(ledger)
    assert set(by_article) == {e['review_id'] for _, e in uncertain}
    updated = deepcopy(original)
    strict = deepcopy(original)
    overlay = []
    for i, e in uncertain:
        review = by_article[e['review_id']]
        decision = {**review, **review.get('overrides', {}).get(e['second_id'], {})}
        relation = e['task'] == 'recall_relation'
        category = decision['relation_resolution' if relation else 'pipeline_resolution']
        record = dict(original_event_index=i, review_id=e['review_id'], second_id=e['second_id'],
                      task=e['task'], stage=e.get('stage'), original_status=e['status'],
                      reference_quote_sha256=e['reference_quote_sha256'],
                      resolution=category, reason_category=decision['reason_category'],
                      annotator_type='assistant', method='manual_source_comparison_in_TDM',
                      human_approval_of_this_new_reassessment=False)
        event = updated[i]
        if category in {'confirmed_same_assertion', 'confirmed_match'}:
            key = 'first_id' if relation else 'candidate_id'
            selected = decision['first_id'] if relation else decision['candidate_ids'][e['stage']]
            offered = e['possible_first_ids'] if relation else e['possible_candidate_ids']
            assert selected in offered, (i, selected)
            event.update(status='same_assertion' if relation else 'matched', **{key: selected})
            event['possible_first_ids' if relation else 'possible_candidate_ids'] = []
            record['selected_id'] = selected
        elif category in {'confirmed_distinct_assertion', 'confirmed_no_match'}:
            event.update(status='distinct_assertion' if relation else 'no_match')
            event['possible_first_ids' if relation else 'possible_candidate_ids'] = []
        else:
            assert category in {'confirmed_split_merge', 'confirmed_component_capture',
                                'confirmed_joint_capture', 'confirmed_partial_overlap',
                                'confirmed_duplicate_reference_capture'}, category
            # Unit and partial-overlap ambiguity stays in the original estimand.
            # No maximum matching is promoted to an observed semantic label.
        if 'saved_utc' in event:
            event['original_saved_utc'] = event.pop('saved_utc')
        event.update(original_event_index=i,
                     source_reassessment='subsequent_assistant_manual_source_check',
                     human_approval_of_this_new_reassessment=False)
        strict[i] = deepcopy(event)
        if category == 'confirmed_partial_overlap':
            strict[i].update(status='distinct_assertion' if relation else 'no_match')
            strict[i]['possible_first_ids' if relation else 'possible_candidate_ids'] = []
        overlay.append(record)
    for events in [original, updated, strict]:
        keys = [(e['task'], e['second_id'], e.get('stage')) for e in events]
        assert len(keys) == len(set(keys)) == 3 * len(second)
        selected = [(e['review_id'], e['first_id']) for e in events
                    if e['task'] == 'recall_relation' and e['status'] == 'same_assertion']
        assert len(selected) == len(set(selected)), 'First inventory address already assigned'
        for stage in ['raw', 'verified']:
            selected = [e['candidate_id'] for e in events
                        if e['task'] == 'pipeline_recall' and e['stage'] == stage and e['status'] == 'matched']
            assert len(selected) == len(set(selected)), 'Pipeline address already assigned'
    return overlay, updated, strict


def main():
    log = OUT / 'received/recall_categorical_results_20261107.json'
    receipt = json.loads((OUT / 'full_log_receipt.json').read_text())
    assert sha(log) == receipt['original_json_sha256']
    download = json.loads(log.read_text())
    original = download['events']
    pack = json.loads((BASE / 'validation_followup_20261107/tdm_workpack/workpack.json').read_text())
    first, second = pack['recall_first'], pack['recall_second']
    baseline = summarize_links(first, second, original)
    assert baseline == download['summary']
    transcription = json.loads((BASE / 'validation_resolution_20261107/recall_summary_transcribed.json').read_text())
    for key in ['first_inventory_size', 'second_inventory_size', 'certain_one_to_one_overlap',
                'possible_additional_one_to_one_overlap', 'annotation_overlap_bounds']:
        assert baseline[key] == transcription[key]
    for stage in ['raw', 'verified']:
        assert all(baseline['stages'][stage][k] == v for k, v in transcription['stages'][stage].items())
    ledger = json.loads((OUT / 'source_reassessment_by_article.json').read_text())
    overlay, events, strict = reassess(first, second, original, ledger)
    assert len(overlay) == 124 and len(ledger) == 42
    for name, data in [('source_reassessment_events.json', overlay),
                       ('recall_events_reassessed.json', events),
                       ('recall_summary_reassessed.json', summarize_links(first, second, events)),
                       ('recall_summary_strict_partial_overlap.json', summarize_links(first, second, strict))]:
        (OUT / name).write_text(json.dumps(data, indent=2) + '\n')
    result = dict(original_events=len(original), reassessed_events=len(overlay), articles=len(ledger),
                  all_flagged_events_source_checked=True, new_human_reviews_created=False,
                  approved_original_log_modified=False, full_original_summary_reproduced=True,
                  resolution_counts=dict(Counter(r['resolution'] for r in overlay)),
                  by_task={task: dict(Counter(r['resolution'] for r in overlay if r['task'] == task))
                           for task in ['recall_relation', 'pipeline_recall']},
                  partial_overlap_policy='Retain original bounds; strict sensitivity excludes partial overlaps.',
                  unit_policy='Retain split/merge and compound coverage bounds; never assign arbitrary maximizing pairs.',
                  generator_sha256=sha(Path(__file__)),
                  input_sha256={str(p.relative_to(ROOT)): sha(p) for p in
                                [log, OUT/'source_reassessment_by_article.json',
                                 BASE/'validation_followup_20261107/tdm_workpack/workpack.json']})
    (OUT / 'reassessment_audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
