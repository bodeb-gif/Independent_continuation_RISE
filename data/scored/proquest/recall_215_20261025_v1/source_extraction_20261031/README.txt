Current reviewer provenance (November 1, 2026)

The author confirms that this latest exported 215-article pass was completed by
another human reviewer. Credit the latest review accordingly. The original
215-article review was previously credited to Bode on his confirmation; this
documents two human reviewers for recall. See
../reviewer2_human_attestation_20261101.json for the exact statement and scope.
Exported files and their model-extraction metadata remain unchanged as historical
evidence. The account below describes the earlier artifact-generation record;
its attribution of the latest review solely to a model is superseded by the
author's confirmation. No new agreement or recall calculation was performed.

Earlier artifact-generation record: frozen 215 ProQuest articles
Requested October 31, 2026 (America/Chicago).

All 215 article IDs and full-text hashes match the validation archive.
The new pass contains 463 extracted forecast claims and 135 uncertain candidates.
107 articles have zero definite forecast claims in this pass. Numeric source
horizons are recorded for 135 claims. Six repeated source-span entries are
retained; they are not automatically deduplicated.

Open in the ProQuest TDM workbench:
  election_arm/ProQuest_Recall_215_Source_Extraction_20261031.ipynb

Full outputs remain inside TDM under:
  election_arm/data/scored/proquest/recall_215_20261025_v1/source_extraction_20261031/

Files in TDM:
  claims_vm_only.jsonl: consolidated full claim annotations, source passages,
    target, conditions, attribution, categorical labels and source positions.
  unclear_vm_only.jsonl: separate uncertain candidates.
  articles/: all 215 inventories, with source hashes and model provenance.
  attempts/: immutable service replies, including invalid earlier attempts.
  categorical_claims.csv and article_summary.csv: source-free labels and counts.
  summary.json, audit.json, final_output_hashes.json: canonical counts/checks/hashes.

The extractor received source article text, print date and publisher; it did not
receive prior reference labels, original pipeline predictions or later outcomes.
Eleven initially pending articles were completed using deterministic schema-error
feedback on this pass's own replies. Earlier replies remain saved. The model
returned gpt-4o-2024-08-06. The controller had seen prior aggregate study summaries;
this is a fresh source-only pass, not a blinded human inventory or an independent
gold standard. Same-family errors and omitted forecasts can remain correlated.
Bode's existing human validation and the original recall denominator are preserved.
No new claim matching or recall estimate was calculated.

The final offline audit reproduced all saved responses, source anchors and
counts, and verified 1,866 unchanged earlier study files, without service calls.
The consolidated VM-only JSONL files were round-trip checked against the saved
article inventories. Supporting quotations and source prose were not copied to
this local folder. summary_screen_receipt.json is a screen transcription, not a
byte-identical export of the canonical TDM summary.

Reproduce within TDM, from election_arm/:
  python data/scored/proquest/recall_215_20261025_v1/source_extraction_20261031/audit.py

Local validation: synthetic repair/preservation/215-unit audit integration passed;
required offline, scoring and forecast suites passed 97/33/33 using the working
/tmp/proquest-research-20261023-venv environment. Logs are in checks/.

Original annual ProQuest exports, LOC assets, earlier validation, historical
scores and model artifacts were not changed or pooled into this extraction.
