"""Integrate author-approved November 7 validation without rewriting frozen inputs.

The author confirms the exported decisions are fresh human form responses by
Bode and Diego. Conflicting original export labels are preserved as metadata;
individual set mapping, independence and a consensus are not inferred.
"""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'data/scored/proquest'
OUT = BASE / 'validation_integration_20261107'
FOLLOW = BASE / 'validation_followup_20261107'
RES = BASE / 'validation_resolution_20261107'
COMP = BASE / 'validation_completion_20261107'


def read_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(name, rows):
    with (OUT/name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def assemble_validation():
    manifest = json.loads((OUT/'received/MANIFEST.json').read_text())
    with zipfile.ZipFile(OUT/'received/proquest_validation_export_20261107.zip') as archive:
        by_suffix = {name.split('/', 1)[-1]: name for name in archive.namelist()}
        for item in manifest['files']:
            name = item['path']
            member = name if name in archive.namelist() else by_suffix.get(name)
            assert member, name
            content = archive.read(member)
            assert len(content) == item['bytes']
            assert hashlib.sha256(content).hexdigest() == item['sha256'], name
            local = HERE.parent / name
            # The received archive pins original tool versions. Active source
            # and tests may subsequently receive reviewed fixes.
            if local.exists() and not name.startswith(('src/','tests/')):
                assert hashlib.sha256(local.read_bytes()).hexdigest() == item['sha256'], name
    confirmation = json.loads((OUT/'author_confirmation.json').read_text())
    assert confirmation['clarification'] == 'We reviewed and approved the exported decisions'
    fresh_confirmation=json.loads((COMP/'fresh_human_response_confirmation.json').read_text())
    assert fresh_confirmation['fresh_human_form_responses_author_confirmed'] is True
    paired = json.loads((BASE/'reverify300_20261022/paired_comparison.json').read_text())
    decisions = read_csv(RES/'disagreements25_assistant_recommendations_transcribed.csv')
    assert len(decisions) == 25
    by_id = {r['audit_id']: r for r in decisions}
    disagreement_ids = {r['audit_id'] for r in paired if r['reviewer1_decision'] != r['reviewer2_decision']}
    assert set(by_id) == disagreement_ids
    approved = []
    for row in decisions:
        approved.append(dict(audit_id=row['audit_id'], frame=row['frame'],
            reviewer1_original=row['reviewer1_decision'], reviewer2_original=row['reviewer2_decision'],
            approved_decision=row['assistant_decision'], reason_category=row['assistant_reason_category'],
            original_generation='original_export_assistant_label',
            response_provenance='author_confirmed_fresh_human_form_response', approval='joint_author_review_and_approval',
            approved_by='Bode Bosell; Diego Mardian', approval_date='2026-11-07'))
    write_csv('approved_adjudications.csv', approved)
    anonymous=[dict(case=f'D{i:02d}', **{k:v for k,v in r.items() if k not in ['audit_id','approved_by']}) for i,r in enumerate(approved,1)]
    write_csv('approved_adjudications_anonymous.csv', anonymous)
    result=[]
    for frame in ['historical_1900_2010','modern_2011_2026']:
        group=[r for r in paired if r['sampling_frame']==frame]
        for stage in ['before_extra_pass','after_extra_pass']:
            selected=[r for r in group if stage=='before_extra_pass' or r['new_keep'] is not False]
            counts=Counter(by_id[r['audit_id']]['assistant_decision'] if r['audit_id'] in by_id
                           else r['reviewer1_decision'] for r in selected)
            n=len(selected)
            result.append(dict(frame=frame,stage=stage,n_candidates=n,
                include=counts['include'],exclude=counts['exclude'],unclear=counts['unclear'],
                precision_lower=counts['include']/n,
                precision_upper=(counts['include']+counts['unclear'])/n,
                interpretation='Author-approved inclusion adjudication; bounds classify unclear as excluded/included; no new interval'))
    write_csv('adjudicated_inclusion.csv',result)
    summary=json.loads((RES/'recall_summary_transcribed.json').read_text())
    assert summary['first_inventory_size']==543 and summary['second_inventory_size']==463
    assert summary['certain_one_to_one_overlap']==307 and summary['possible_additional_one_to_one_overlap']==33
    captures=[]
    for stage, values in summary['stages'].items():
        n=values['records']; lo=values['certain_matches']; extra=values['possible_additional_observed_matches']
        assert n==463 and values['not_observed']==0
        assert [lo/n,(lo+extra)/n]==values['capture_identification_bounds']
        captures.append(dict(frame='historical_1900_2010',reference='reviewer2',stage=stage,
            denominator=n,certain_matches=lo,possible_additional_matches=extra,
            lower=lo/n,upper=(lo+extra)/n,source_articles_verified=215,
            interpretation='Author-approved semantic capture; identification bounds, not confidence intervals; interpretation fields not graded'))
    write_csv('second_reference_capture.csv',captures)
    completion=json.loads((COMP/'reassessment_audit.json').read_text())
    receipt=json.loads((COMP/'full_log_receipt.json').read_text())
    full_log=COMP/'received/recall_categorical_results_20261107.json'
    assert hashlib.sha256(full_log.read_bytes()).hexdigest()==receipt['original_json_sha256']
    assert completion['reassessed_events']==124 and completion['articles']==42
    sensitivities=[]
    for scenario, path in [('original_approved', COMP/'recall_summary_recomputed.json'),
                           ('assistant_reassessment', COMP/'recall_summary_reassessed.json'),
                           ('assistant_strict_partial_overlap', COMP/'recall_summary_strict_partial_overlap.json')]:
        value=json.loads(path.read_text())
        for stage, values in value['stages'].items():
            sensitivities.append(dict(scenario=scenario,stage=stage,denominator=463,
                certain_matches=values['certain_matches'],possible_additional_matches=values['possible_additional_observed_matches'],
                lower=values['capture_identification_bounds'][0],upper=values['capture_identification_bounds'][1],
                inventory_certain_overlap=value['certain_one_to_one_overlap'],
                inventory_possible_additional_overlap=value['possible_additional_one_to_one_overlap'],
                interpretation='Reference-specific identification bounds; new reassessment is assistant work; no interpretation grading'))
    write_csv('second_reference_reassessment.csv',sensitivities)
    a=json.loads((RES/'demonstrations/sol61_a/categorical_transcription.json').read_text())['events']
    b=json.loads((RES/'demonstrations/sol61_b/categorical_transcription_corrected_candidate.json').read_text())['events']
    a={ (r['task'],r['audit_id']):r for r in a }
    b={ (r['task'],r['audit_id']):r for r in b }
    assert set(a)==set(b) and len(a)==133
    modern=[]; pass_counts=[]
    for key in sorted(a):
        if key[0]!='modern': continue
        x=a[key]['answers']; y=b[key]['answers']
        modern.append(dict(case=f'M{len(modern)+1:03d}',year=int(key[1].split(':')[1]),
            pass_a_decision=x['decision'],pass_b_decision=y['decision'],
            same_decision=int(x['decision']==y['decision']),
            any_field_difference=int(x!=y),origin='author_confirmed_fresh_human_form_responses',
            original_export_annotator_type='assistant',
            approval='joint_author_review_and_approval',
            consensus_decision='not_inferred'))
    assert len(modern)==100 and sum(r['same_decision'] for r in modern)==92
    old_ids={r['audit_id'] for r in paired if r['sampling_frame']=='modern_2011_2026'}
    assert not old_ids & {key[1] for key in a if key[0]=='modern'}
    write_csv('additional_modern_approved_passes_anonymous.csv',modern)
    for label,events in [('a',a),('b',b)]:
        counts=Counter(v['answers']['decision'] for k,v in events.items() if k[0]=='modern')
        pass_counts.append(dict(frame='modern_2011_2026',pass_id=label,n_candidates=100,
            include=counts['include'],exclude=counts['exclude'],unclear=counts['unclear'],
            interpretation='Author-confirmed fresh human response set; original technical metadata preserved; sets separate'))
    write_csv('additional_modern_pass_counts.csv',pass_counts)
    fresh_audit=json.loads((COMP/'fresh_human_analysis/audit.json').read_text())
    assert fresh_audit['conditional_frame_n']==91068
    for source,dest in [('inclusion.csv','additional_modern_fresh_human_inclusion.csv'),
                        ('primary_estimates.csv','additional_modern_fresh_human_rescore.csv')]:
        shutil.copyfile(COMP/'fresh_human_analysis'/source,OUT/dest)
    rescoring=read_csv(FOLLOW/'rescore_both_reviewers_estimates.csv')
    primary=[r for r in rescoring if r['variant']=='primary' and r['estimator'] in ['human_sample_only','dsl']]
    write_csv('reviewer_specific_rescore_primary.csv',primary)
    for row in primary:
        expected=175843 if row['frame']=='historical' else 91118
        assert int(row['n_frame'])==expected
    report = '''# November 7 validation integration

Bode Bosell and Diego Mardian performed the validation and adjudication by
reviewing and approving the exported decisions, as explicitly confirmed by the
author on November 7, 2026. Bode subsequently clarified: “no those were the
Fresh Human form responses.” The exported responses are therefore recorded
as completed fresh human responses by Bode and Diego. Original assistant/demo
labels and earlier status snapshots remain preserved as technical metadata.
The blank repaired form copy used for QA is not evidence that those completed
responses were missing; repeat form entry is not required.

All 131 manifest entries and their original ZIP content were hash verified.
The source exports were not modified. The incoming Overleaf archive matches
the repository's editable sources; the previous manuscript and archive are saved
in `received/` and `before/`.

The 25 differing original inclusion decisions now have author-approved source
adjudications: 3 include, 20 exclude and 2 unclear. The original two-reviewer
agreement figures remain pre-adjudication measures. `adjudicated_inclusion.csv`
reports each period before and after the additional verifier separately, with
unclear-case bounds and no invented confidence intervals.

For the second historical recall inventory, raw frozen output captures 267/463
certain matches, with 25 possible additional matches (57.7–63.1%). Retained
output captures 207/463 with 18 possible additional matches (44.7–48.6%).
One-to-one inventory overlap is 307 certain plus at most 33 possible pairs:
56.5–62.6% relative to 543, or 66.3–73.4% relative to 463. These are
identification bounds, not confidence intervals or an absolute recall ceiling.
All 463 archived entries were retained without new eligibility cleaning.
Interpretation-field correctness was not graded in this matching exercise.
The full 1,389-event recall JSON has now been officially exported from TDM.
Its original checksum matches and all original summary counts reproduce.
A subsequent assistant source check covers all 124 flagged events across 42
articles. It identifies 4 additional certain pipeline matches (2 per stage),
2 additional inventory pairs, and 10 pipeline mismatches. Compound, joint,
duplicate-reference and partial coverage remain explicit rather than becoming
arbitrary one-to-one pairs. Reassessed bounds are raw 269–286/463 (58.1–61.8%)
and retained 209–223/463 (45.1–48.2%); inventory overlap is 309–337 pairs.
A strict sensitivity excluding partial overlaps gives 269–278 raw, 209–217
retained and 309–332 inventory pairs. The approved original results above
remain preserved. These later source checks are assistant work without a new
human approval or independent reliability claim.

The additional 100 modern candidates are separate from the original 50. Both
exported response sets are author-confirmed fresh human form responses. Their
inclusion decisions coincide for 92/100 and differ for eight. Sets A and B
remain separately reported because the clarification does not map each set
to an individual reviewer or choose a consensus for differing answers.
Deterministic rescoring and year-weighted inclusion are now rerun separately
for both completed sets on their actual conditional frame: 91,068 retained
modern candidates after excluding the previously reviewed 50. All four
pre-existing modern scoring variants are reported. No 150-case consensus or
new independent-review kappa is inferred. Year-weighted inclusion is 56.8%
and 61.3% (unclear counted excluded). Primary human-scorable shares are 26.4%
and 28.2%, and human-sample accuracy is 59.6% and 47.4%. DSL baseline gaps are
-20.5 points [-52.9, 11.8] and -27.3 [-55.4, 0.8]; both include zero.
The saved price-direction erratum and B transcription correction remain
explicit in the original export. Original missing exclusion reasons are not
recovered by the later source assessments. All eight are now closed as
"original reason not recorded" by author instruction, retaining the approved
later adjudications. The archive discrepancy is resolved by the author
attestation, bound to the frozen inventory hash; conflicting original metadata
is preserved. The 30 price-direction checks remain
a selected diagnostic rather than a corpus-wide deflation estimate.

Reviewer-specific deterministic human rescoring is included separately. On the
historical frame of 175,843 claims, reviewer 2 leaves 111/250 (44.4%) eligible;
its corrected baseline gap is +1.8 points [-12.8, 16.3], compared with reviewer
1's -1.8 [-16.6, 12.9]. Both intervals span zero. The modern rescore frame is
91,118 retained candidates, distinct from 91,099 dated primary inputs and
56,886 mature economic outcomes. Its unstable ratio corrections are not
promoted as substantive accuracy estimates. No new forecasting models were
fit; no LOC or crisis-window results enter this analysis.
'''
    (OUT/'analysis.md').write_text(report)
    source_names=[RES/'recall_summary_transcribed.json',RES/'disagreements25_assistant_recommendations_transcribed.csv',
        RES/'demonstrations/sol61_a/categorical_transcription.json',RES/'demonstrations/sol61_b/categorical_transcription_corrected_candidate.json',
        FOLLOW/'rescore_both_reviewers_estimates.csv',OUT/'author_confirmation.json',full_log,
        COMP/'reassessment_audit.json',COMP/'archive_provenance_resolution.json',
        COMP/'eight_exclusion_reasons_closed.json',COMP/'live_form_qa.json',
        COMP/'fresh_human_response_confirmation.json',COMP/'fresh_human_analysis/audit.json']
    audit=dict(manifest_entries_verified=len(manifest['files']),original_exports_modified=False,
        author_approval_confirmed=True,original_generation_preserved=True,full_recall_event_log_local=True,
        fresh_human_form_responses_author_confirmed=True,human_form_response_status='completed_exported_author_confirmed',
        flagged_recall_events_source_checked=124,new_assistant_reassessment_human_approved=False,
        new_human_independent_agreement_estimated=False,adjudications=25,additional_modern_candidates=100,
        original_modern_candidates=50,additional_modern_pass_decision_matches=92,
        input_sha256={str(p.relative_to(HERE.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_names})
    (OUT/'integration_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    for name in ['approved_adjudications_anonymous.csv','adjudicated_inclusion.csv','second_reference_capture.csv',
                 'additional_modern_approved_passes_anonymous.csv','additional_modern_pass_counts.csv',
                 'reviewer_specific_rescore_primary.csv','second_reference_reassessment.csv',
                 'additional_modern_fresh_human_inclusion.csv','additional_modern_fresh_human_rescore.csv']:
        # Names belong in the identified Overleaf receipt; keep the existing
        # anonymous submission's case tables free of author identities.
        shutil.copyfile(OUT/name,HERE/'supplementary'/name)
    print(json.dumps(dict(adjudicated_inclusion=result,additional_modern=pass_counts),indent=2))
    return audit


if __name__=='__main__':
    assemble_validation()
