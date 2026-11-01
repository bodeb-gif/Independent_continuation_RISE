ProQuest 215-article saved results export, November 1, 2026

The newest source-only model pass covers all 215 frozen annual 1900-2010 articles:
463 definite forecast annotations and 135 uncertain candidates. 107 articles
have zero definite forecasts. Categorical claim labels, source offsets and quote
hashes are in categorical_claims.csv; all articles are in article_summary.csv.
uncertain_candidates.json preserves all uncertain candidate IDs, quote hashes
and available source offsets, without exporting their reasons or source prose.
article_provenance.json preserves the model identity and source text hashes.
Six repeated source spans are retained. No labels were deduplicated.

This newest pass is model extraction (gpt-4o-2024-08-06), not a human review or an
independent gold standard. Its extractor received source text, print date and
publisher, without earlier reference labels or pipeline predictions. The
controller had seen earlier aggregate summaries. Eleven articles required
schema-error repair using only this pass's own replies. Correlated omissions
remain possible. No new matching or recall estimate was calculated.

The nested proquest_recall215_both_validations_20261027.zip is the byte-identical
previously prepared package of the original reference, second source review,
and 4o-mini recall comparison. It preserves their distinct provenance and
uncertainty. The second source review saw the reference and is not blinded.
Original validation is credited to Bode on his confirmation. The absence of a
separate manual file is an artifact-location limitation, not evidence about
whether a human performed a review. No new human review is asserted here.

Source articles, quotations, free-text targets, conditions, attribution and
annotation reasons remain inside TDM. Original inputs and older packages are
unchanged. This package exports only categorical research results, IDs, hashes,
offsets, aggregate methods and counts. No paid/model service calls were made.

bundle_manifest.json records hashes for every packaged member. The TDM export
receipt separately records upload and round-trip checksum verification;
submission does not itself establish email delivery.
