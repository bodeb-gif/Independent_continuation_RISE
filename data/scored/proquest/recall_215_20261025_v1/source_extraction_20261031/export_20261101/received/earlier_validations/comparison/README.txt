ProQuest recall comparison - October 27, 2026

Original validation is credited to Bode, on his confirmation.
The same frozen 215 annual ProQuest articles (1900-2010) are compared with
the original 4o-mini raw extraction and retained pipeline outputs.

Open report.html for the readable comparison. recall_metrics.csv contains
all exact counts, rates, and paired article-bootstrap intervals. The JSON
contains categorical case records, matching uncertainty, missing-record
bounds, and reference-membership sensitivity. No source article text,
quotations, targets in free text, conditions in prose, or annotation reasons
are included. Those remain in the licensed ProQuest environment.

The main paired comparison uses 203 articles. Twelve have no retained records;
absence is unknown, not an automatically missed forecast. Record presence,
including an empty row, does not establish successful processing.

Original inventory: 532 forecasts within paired coverage.
Supported subset: 319 forecasts within paired coverage.
Expanded exploratory reference: 379 forecasts within paired coverage.
The latter adds distinct qualifying supplemental candidates after source
identity reconciliation; it is not a newly blinded gold reference.
All 272 unresolved prior candidate checks remain explicit. Changing reference
membership is not an improvement or deterioration in the unchanged model.

The 120 additional candidates were reconciled as 61 include/new,
21 include/duplicate, 2 include/unclear identity, 7 exclude/new,
1 exclude/duplicate, and 28 exclude/unclear identity. Sixty of the 61 distinct
new included forecasts have paired stage coverage. Supplemental reconciliation
sees the baseline candidates and does not supply an independent gold standard.

Raw is the extraction sensitivity set; retained is primary. Ambiguous matches
are not arbitrarily assigned, and upper counts use maximum-cardinality
one-to-one matching. Stage differences describe saved outputs, not a causal
verification effect. These are extraction measures, not economic-outcome
forecast accuracy or press-wide retrieval recall.

Run from the unzipped folder:
    python reproduce_export.py
This verifies the export checksum, all point estimates, all missing-record and
ambiguous-matching bounds, and all 2,000-resample intervals for all three
reference sets. No source text, credentials or model calls are required.
portable_reproduction_audit.json records the successful TDM check.

ProQuest export workflow documentation:
https://about.proquest.com/globalassets/proquest/files/toolkits/tdm-quick-guide-2022-nov.pdf
Derived results are submitted through the workspace results channel for email
delivery. Submission and delivery are distinct; email delivery is not assumed.
