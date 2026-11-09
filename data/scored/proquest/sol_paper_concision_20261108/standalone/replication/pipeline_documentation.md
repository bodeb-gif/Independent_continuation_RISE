# Pipeline documentation and reproducibility limits

The archived scripts describe an extraction and self-verification pipeline using
GPT-4o mini through ProQuest TDM Studio. The exact deployed model snapshots,
complete request logs and full production prompt versions are not certified for
every annual export. The archived prompt framing says 1905–2020, despite the
1900–2026 export coverage. These prompt copies are documentation, not a claim that
all production requests used these bytes.

The archived extractor uses 8,000-character chunks with 500-character overlap;
requests verbatim forecast spans and categorical labels; checks token grounding
against the source (threshold 0.65); and assembles claims before verification.
The archived verifier sees candidate quotes and approximately 400 characters of
context on each side, batches candidates per article, and issues keep/drop
judgments. Failed judgments retain candidates. These operations occur before the
stripped-label export; article text and quotes remain in TDM. Source-export rows
are never deduplicated on label equality in the economic analysis.

The modern dataset manifest records the following query:

```text
(recession OR downturn OR depression OR recovery OR slump) NEAR/10 (predict* OR expect* OR forecast* OR outlook OR likely OR coming OR ahead OR fear*)
```

Modern retrieval: January 1, 2011 through September 1, 2026; 46,248 stage articles.
The annual historical retrieval query and full processing manifest have not been
recovered in the checked local evidence. The modern query must not silently be
attributed to the historical sample. Retrieval selects business-cycle language,
which limits generalization beyond the retrieved newspaper population.

The October 22 additional verification run uses the live production
`verify_gpt.build_prompt` template, one candidate per call, temperature zero,
maximum 256 output tokens, no retries. All responses name
`gpt-4o-mini-2024-07-18`. The template hash is
`c2d542664323ccbf76d7b5ddfa89758cf2f7fbb1a83bd57d21d6038b495f9d9b`, also listed
among the modern manifest's prompt hashes. Live script hashes differ from the
archived scripts reproduced below. Original production batched prompts and
single-candidate repeat prompts are not interchangeable request histories.

The repeat-run live script hashes are:
- extractor: `d3f4a590e722e74ccc805e84a3c3b90e68db0f3fddd425c75d729c9ea966266c`
- verifier: `1ad5076f3dc8d8e5fb4c6390e338496a5751ca4b4a233de2a31ef4c6b948467b`

Complete source prompts and raw responses for that run remain in TDM; their
ordered prompt hash and individual response metadata are preserved in the
research repository. This source-free supplement reproduces the available
archived templates and marks the deployment gaps explicitly.

## Archived extract_gpt.py prompt

Archived extraction-script documentation snapshot (identifying repository path and commit omitted for anonymous review).
Script SHA256: `4af19b0494fd4fd3ce4f768e0399375102759d9488651d9a44544cdb8c3a72cc`.

```text
You extract economic PREDICTIONS from American newspaper text printed between 1905 and 2020.

The text is either clean digitised article text (headline and opening paragraphs) or OCR of a full newspaper page. OCR text is noisy: columns interleave, words break across lines, letters are wrong ("tho" for "the", "busi ness" for "business"). Read through the noise. A full page carries many unrelated stories at once -- news, advertisements, fiction, sports, social notes -- and most of it is not a prediction.

Find every sentence that makes a FALSIFIABLE CLAIM ABOUT FUTURE ECONOMIC CONDITIONS: business conditions, prices, employment, markets, prosperity, recession or panic.

INCLUDE:
- Forecasts quoted from a named person (banker, economist, official, executive). The paper is the vehicle; the forecaster is the source.
- A real forecast printed next to advertising or under an unrelated headline.
- A headline that itself states a forecast.
- A forecast recoverable through OCR damage, when the words can be reconstructed with confidence.
- Forecasts about a region, an industry, or a foreign country, not only the national economy. Label them with `scope`; do not discard them.

EXCLUDE, even when economic words appear:
- ADVERTISEMENTS and promotional copy. Ad copy constantly uses future tense and economic vocabulary -- price claims, New Year "prosperity" greetings, "you will not buy them for less next year". None of it counts.
- FICTION. Serialized novels and humour sketches run on these pages and their dialogue can be full of debt, bankruptcy, wages and hard times. Invented speech by a character is never a prediction.
- REPRINTED items from "Twenty Years Ago" / "From Our Files" columns. They are future-tense but were written decades earlier, so they do not belong to this page's date.
- DESCRIPTIONS OF THE PRESENT OR PAST: "business is good today", "steel production is climbing", "the panic ruined us". This is the most common error. A report of current conditions is not a claim about future ones.
- RETROSPECTIVES ON FORECASTS THAT ALREADY FAILED. If the passage's point is that earlier predictions were WRONG ("how the prophets were mistaken"), it is not making that prediction. A forecast that is still live and merely doubted by the writer DOES count.
- EXPLICIT REFUSALS to forecast: "it is too early to say", "no one can know", "anyone who makes a positive statement must be a fool".
- CONDITIONALS with no committed direction: "if volume slips, that business is in trouble", "the bill would create jobs" (of a bill that has not passed).
- ANNOUNCEMENTS of a speech, meeting or report ABOUT the outlook. The outlook is the event's topic, not a forecast the sentence makes.
- SCHEDULES: a store opening, a construction timetable, a contract letting date.
- POLICY ADVOCACY: "the Reserve Board should", "Congress must".
- NON-ECONOMIC futures: elections, legislation, weather, sport, a person's health.
- STOCK TIPS about a single company, and investment arithmetic.
- Text too mangled by OCR to reconstruct.

Return ONLY a JSON array. No markdown fences, no commentary. Each element:
{{
  "quote": "the prediction, copied VERBATIM from the text including any OCR errors, max 60 words",
  "topic": "general_business" | "prices" | "employment" | "markets" | "other",
  "direction": "improve" | "worsen" | "no_change" | "unclear",
  "price_direction": "up" | "down" | "stable" | "na",
  "unemployment_direction": "up" | "down" | "stable" | "na",
  "horizon_months": 6 | 12 | "vague",
  "confidence": "assertive" | "hedged",
  "voice": "journalist" | "expert" | "official" | "layperson" | "unclear",
  "speaker_name": "personal name of the forecaster if stated or clearly implied, else \"na\"",
  "scope": "national" | "regional" | "foreign" | "industry",
  "is_quoted_forecaster": true or false,
  "current_state": "how the claim characterizes conditions NOW: \"good\" | \"bad\" | \"mixed\" | \"na\""
}}

Rules:
- "quote" MUST be copied verbatim from the text given to you. Do not clean up the OCR, do not paraphrase, do not merge separated sentences. A quote that does not appear in the text is discarded.
- direction: reassurance that conditions are sound or that fears are unfounded ("nothing in the outlook to cause uneasiness") is "improve", NOT "no_change". Use "no_change" only when the sentence explicitly says conditions hold flat. Use "unclear" only when it is genuinely a forecast whose direction cannot be read -- never as a default.
- For price claims, ask what the sentence implies for conditions OVERALL, using its own framing.
- horizon_months: 6 or 12 ONLY when the claim itself points at that horizon ("by spring", "next year"). If the claim does not say when, answer "vague". Do NOT guess a number -- a vague forecast labelled 6 becomes a falsely precise one downstream.
- confidence: judge the words, not the speaker's authority. "will", "is certain", "undoubtedly" = assertive; "may", "likely", "is expected", "we do not think" = hedged.
- current_state: how the claim characterizes the CURRENT economy it is forecasting from -- "good" (booming, sound), "bad" (depressed, in panic), "mixed", or "na" if it says nothing about present conditions. "Business is bad now but will recover" -> current_state "bad", direction "improve". This is the base the forecast starts from, not the forecast itself.
- voice: judge WHO is speaking, not what it is about.
- scope: WHICH economy the claim is about. "national" = the US economy overall. "regional" = a US state, city or region. "foreign" = a non-US economy (a forecast about Mexican exports or the Brazilian currency printed in a US paper is "foreign"). "industry" = one US industry or sector (steel, autos, farming, railroads). If a claim is about a foreign industry, use "foreign". This matters because only national claims can fairly be compared against national economic statistics.
- is_quoted_forecaster: true when the forecast is attributed to someone other than the newspaper itself -- a banker, economist, official, company, trade body or government report. false when it is the paper's own editorial voice or its reporter's own assessment. When in doubt, false.
- Two predictions in one sentence get two entries ONLY if they point in different directions or concern different topics.
- If the text contains no predictions, return []. Many pages genuinely contain none; returning [] is a correct answer, not a failure.

Newspaper: {newspaper}
Date: {date}

Text:
{text}
```

## Archived verify_gpt.py prompt

Archived verifier-script documentation snapshot (identifying repository path and commit omitted for anonymous review).
Script SHA256: `74f481589eec2da1448443d1dae3b972acafafe91e86fc9dc6fcf31113fad236`.

```text
You are checking candidate economic PREDICTIONS pulled from an American newspaper printed between 1905 and 2020. Another system proposed them; many are wrong. Your job is to say which are genuine.

KEEP a candidate only if it makes a FALSIFIABLE CLAIM ABOUT FUTURE ECONOMIC CONDITIONS -- business conditions, prices, employment, markets, prosperity, recession or panic.

DROP it if it is any of the following, however economic its vocabulary:
- ADVERTISING or promotional copy, including New Year "prosperity" greetings and sale-price claims.
- FICTION: dialogue from a serialized novel or a humour sketch.
- A REPRINT from a "Twenty Years Ago" / "From Our Files" column (written decades before this page's date).
- A DESCRIPTION OF THE PRESENT OR PAST rather than the future: "steel production is climbing", "business is good today", "failures were larger than last year". This includes a body dating a downturn after the fact -- "the committee declared that a recession probably began in the summer" is a statement about the past, not a forecast.
- A POST-MORTEM ON A FORECAST THAT HAD ALREADY FAILED by the time this page was printed. If the passage's point is that earlier predictions were WRONG -- headlines like "Prophecies Gone Wrong", phrases like "how the prophets were mistaken" -- then the page is not making that forecast, it is burying it. DROP. But a forecast that is still LIVE and merely doubted or disputed by the writer is a real forecast: KEEP.
- A REFUSAL to forecast: "it is too early to say", "no one can know".
- A CONDITIONAL with no committed direction, or a claim about a bill that has not passed. Also DROP a statement of what WOULD BE REQUIRED rather than what will happen: "rates will need to fall a point to turn the economy around" is a condition, not a forecast.
- A GENERAL TRUTH about how markets or economies work, with no time attached: "the market must clear itself of surpluses before it can move again".
- An ANNOUNCEMENT of a speech, meeting or report ABOUT the outlook, or a schedule (store opening, construction timetable).
- POLICY ADVOCACY: "the Reserve Board should", "Congress must".
- NON-ECONOMIC: elections, legislation, weather, sport, health.
- A STOCK TIP about one company, or investment arithmetic.
- Text too mangled by OCR to interpret.
- A fragment too short or too contextless to carry a claim on its own: "I don't think that will be that far off".

The newspaper is {newspaper}, dated {date}.

Candidates, each with the text surrounding it:

{candidates}

Return ONLY a JSON array, one element per candidate, in the same order:
[{{"id": <the candidate's id>, "keep": true or false, "reason": "<8 words or fewer>"}}]

Judge each candidate on its own. Keeping and dropping are equally costly: dropping a real forecast loses evidence, keeping a false one injects fake signal into the results.
```
