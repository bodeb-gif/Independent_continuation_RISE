# Evidence check and manuscript revision — November 5, 2026

Most substantive criticisms are supported. The major correction is inclusion of
the saved human-rescore analysis and qualification of the economic conclusions.
This record distinguishes verified evidence from interpretations the data cannot
establish. The original manuscript and PDF are preserved in
`data/scored/proquest/sol_paper_revision_20261105/`.

1. **Human rescoring: supported and material.** `human_rescore_v1` gives 110/250
   eligible national forecasts, 44.0% [37.8, 50.2]; 72 nonforecasts and 63
   industry/foreign/regional claims. Human-only gap: −10.9 points [−20.8, −1.0];
   DSL gap: −1.8 [−16.6, 12.9]. Added a central section and Table 3; rewrote
   abstract, introduction, discussion and conclusion. The historical correction
   is claim-weighted over 175,843 records after twelve pilot exclusions, unlike
   the article-weighted topic table. Its intervals measure review-sampling
   uncertainty, not reviewer error or historical generalization. The 19.2%
   strict-horizon figure combines forecast validity, national scope, supported
   direction and a nonvague human horizon; it is not simply the percentage of
   all claims that mention timing. The 47.5% versus 34.3% exposed/concealed batch
   contrast is reproduced and described as suggestive, not causal anchoring.
   The modern human-only eligible share and accuracy are also included; the
   unstable modern DSL accuracy is explicitly unsuitable for interpretation.

2. **Baseline loss versus directional information: supported.** Saved sign-only
   labels reproduce market rises after up/down forecasts at 69.7%/70.3%. Price
   forecasts predict declines 40.2% of the time versus 8.7% realized declines;
   the true-skill statistic is +0.103. Added Table 6 and a distinct association
   analysis with claim and article weights, pointwise five-year block intervals,
   explicit flat exclusions and no independent-claim PT p-value. The price
   association is exploratory and may reflect era/horizon composition. Commodity
   or inflation-rate target mismatch remains a hypothesis, not an established
   explanation. Pesaran–Timmermann (1992) was checked against the primary paper;
   its printed page range is 461–465, despite inconsistent bibliographic search
   records. The original forecast-evaluation population remains unchanged.

3. **Mixed horizon/proxy populations: supported, with a qualification.** The
   original Section 3.4 excluded the early proxy from the matched employment
   exercise, not the whole paper; the critique overstated that literal conflict.
   The broader topic population does contain 90,162 inferred/default horizons
   (51.3%) and 1,047 early business proxy claims. Added these counts and clear
   table notes. Added all six existing narrower price/market band checks:
   11,805 market and 10,828 price claims, numeric machine horizons, no proxy,
   pointwise intervals. Machine-stated timing remains distinct from source-
   validated timing. No adverse sensitivity was discarded.

4. **Human agreement: supported.** Inclusion kappa is 0.840 historical and 0.633
   modern, with 0.847 for resolved historical pairs. Added to methods and
   source-free supporting data. Inclusion agreement does not by itself prove
   that every field disagreement is a machine error, so that stronger inference
   is not adopted.

5. **Reviewer provenance: supported; supplemented by the author.** The author
   confirms on November 5: “Diego Mardian, yes they were hidden. Me and Diego
   Mardian did it all by themselves”. The private dated record preserves the
   question, exact reply and interpretation. The manuscript identifies reviewer
   1 as the author, describes editing of initial exposed comparisons, confirms
   concealment for the additional 150-claim batch, and keeps personal names in
   the private worksheet. Reviewer 2's relevant training and relationship to the
   project have not been supplied. Both human recall reviews remain complete;
   the November 1 archive-metadata discrepancy is disclosed without overturning
   the author's human-review confirmation or inventing independent adjudication.

6. **Pipeline description: supported; some provenance remains unavailable.** Added
   a pipeline subsection, documented modern search query, label schema, prompt
   logic and source-free prompt supplement. Available archived templates from
   integration commit `774b68f` are marked as documentation, not certified exact
   production prompts. They use a 1905–2020 framing despite broader export
   coverage; live script hashes differ. The repeat verifier template hash also
   appears in the modern production manifest, and 43/300 earlier survivors are
   rejected on repeat. This is reported as conditional test–retest disagreement,
   with the important difference that production batches claims by article while
   the repeat pass uses one per call. Historical query and exact deployment
   histories remain unverified and are disclosed explicitly.

7. **Other concerns: mostly supported.** The existing 15–17% supported-meaning
   rates are now prominent in the abstract/introduction/conclusion. The original
   production loss is stated as 67/340 detected forecasts (19.7%), distinct from
   additional-pass accepted-candidate losses. Modern gains are contextualized as
   seven removals; independently recomputed unadjusted Fisher p-values are
   0.1765 and 0.0370. The design-weighted modern inclusion estimate (73.4%) is
   distinguished from national scoring eligibility. Added the 2,128 absent stage
   articles and repeated 2011 empty rows. Removed the design property of
   unchanged surviving attributes from abstract/conclusion; it remains in the
   methods as the intervention definition. Replaced unexplained recall labels
   with descriptions of how the alternative references were built. Clarified
   extreme bootstrap tails: fifteen-test intervals use about 0.167% per tail,
   0.333% combined; more resamples cannot increase the number of historical
   blocks. Added modern outcome composition: 44.0% flat outcomes versus 3.3%
   flat predictions overall, and 55.8% versus 2.6% for business. Added LLM framing
   in title/keywords and rewrote the conclusion around findings. Added clearly
   constructed interpretation examples; no inaccessible source passages are
   invented or presented as empirical paraphrases.

## Validation and preservation

- Rebuilt PDF: 7,208 words, 21 pages, seven tables, one figure, thirty cited
  references; no LaTeX warnings or undefined citations.
- Visually inspected all pages; reduced bibliography spacing to avoid a final
  page containing only one reference.
- The build verifies all 222 historical and sixteen modern export hashes and
  reproduces all 56,886 saved modern hit/miss labels.
- `revision_evidence.py` checks saved additions and exports source-free block
  contingency cells. The supplementary reproduction script verifies precision
  counts and regenerates all directional intervals from those cells.
- Main tests passed in `/tmp/proquest-research-20261023-venv`: offline 97,
  scoring 33, forecasts 33. The broken root environment was not used.
- Original exports, human categorical labels, recall archives, outcome files,
  and economic reference snapshots remain unchanged. No model calls or fits.
- Author identities, training/relationship completion fields and dated personal
  provenance remain outside the anonymous submission package. The package has
  not been submitted or published.
