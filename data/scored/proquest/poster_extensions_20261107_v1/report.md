# ProQuest extensions motivated by the earlier poster

Exploratory analysis, November 7, 2026. No new extraction, human review, prediction-model fitting or source edits.

## Selection and source recovery

All 543 original reference forecasts are linked to their original categorical inventory using documented enumeration and candidate quote hashes. The main comparison uses 203 articles and 532 forecasts. Missing-stage articles remain unknown.

The direction groups use the original reference labels. They can include disputed source interpretations; the saved supported-reference subset is supplied separately as a reference-exposed sensitivity. These groups do not turn the inventory into an adjudicated gold standard.

```text
             stage              metric  numerator_sum  denominator_claims  estimate  article_low  article_high
               raw           detection          340.0                 532  0.639098     0.590735      0.687374
               raw      interpretation           91.0                 532  0.171053     0.131385      0.214421
          verified           detection          273.0                 532  0.513158     0.468694      0.557652
          verified      interpretation           80.0                 532  0.150376     0.112338      0.192464
verified_given_raw detection_retention          271.0                 340  0.797059     0.750779      0.840971
```

### Detection by original reference direction

```text
    group    stage  numerator_sum  denominator_claims  estimate  article_low  article_high
  improve      raw          149.0                 230  0.647826     0.581022      0.713658
  improve verified          123.0                 230  0.534783     0.465015      0.603108
    mixed      raw            3.0                   3  1.000000     1.000000      1.000000
    mixed verified            3.0                   3  1.000000     1.000000      1.000000
no_change      raw           26.0                  42  0.619048     0.450000      0.787265
no_change verified           14.0                  42  0.333333     0.195652      0.483871
  unclear      raw            2.0                   5  0.400000     0.000000      1.000000
  unclear verified            0.0                   5  0.000000     0.000000      0.000000
   worsen      raw          160.0                 252  0.634921     0.569490      0.698041
   worsen verified          133.0                 252  0.527778     0.463035      0.591142
```

### National business signal on reference-aligned forecasts

Net direction ranges from -1 (all deterioration) to +1 (all improvement). These are reference-label signals on detected subsets, not the complete machine-output signal. They omit false-positive machine candidates and do not estimate newspaper-population expectations.

```text
            stage  denominator_claims  n_articles  estimate  article_low  article_high
        reference                 160          78 -0.006250    -0.178815      0.163402
     raw_detected                 106          65 -0.028302    -0.242424      0.186946
verified_detected                  88          58 -0.079545    -0.311861      0.153846
```

Paired signal differences, fixed-reference-article weights, an all-scope sensitivity and machine-minus-reference directions on identical readable matches are retained in the CSV tables. Fixed reference-article weights do not fill missing signals with neutral forecasts.

## Errors and economic conditions

Economic state is publication-month recession status in a frozen, retrospective USREC chronology. It is an audit grouping, never a historical predictor. Unknown months remain unknown. Historical and modern frames and both human references remain separate.

```text
     frame  reviewer     state  numerator_claims  denominator_claims  n_articles  n_blocks  estimate  article_low  article_high  sparse
historical reviewer1 expansion               128                 183         182        19  0.699454     0.634725      0.765060   False
historical reviewer1 recession                49                  67          67        11  0.731343     0.620690      0.831223   False
historical reviewer1   unknown                 0                   0           0         0       NaN          NaN           NaN    True
historical reviewer2 expansion               123                 183         182        19  0.672131     0.605405      0.740546   False
historical reviewer2 recession                48                  67          67        11  0.716418     0.606061      0.821429   False
historical reviewer2   unknown                 0                   0           0         0       NaN          NaN           NaN    True
    modern reviewer1 expansion                33                  48          48         4  0.732543     0.613316      0.842247   False
    modern reviewer1 recession                 0                   0           0         0       NaN          NaN           NaN    True
    modern reviewer1   unknown                 2                   2           2         1  1.000000     1.000000      1.000000    True
    modern reviewer2 expansion                31                  48          48         4  0.659079     0.529800      0.784514   False
    modern reviewer2 recession                 0                   0           0         0       NaN          NaN           NaN    True
    modern reviewer2   unknown                 2                   2           2         1  1.000000     1.000000      1.000000    True
```

Historical rates describe reviewed candidates. Modern rates use recorded inverse inclusion-probability weights; unweighted rates and counts are also exported. Field comparisons condition on inclusion by that reviewer. Horizon-category agreement uses the existing coarse review convention; it is not exact endpoint agreement or the original literal horizon-agreement table.

## What disagreement measures

```text
                  example  positive_share  flat_share  negative_share  poster_disagreement  three_category_gini  opposing_direction_balance
              all improve        1.000000    0.000000        0.000000                  0.0                 0.00                         0.0
                 all flat        0.000000    1.000000        0.000000                  1.0                 0.00                         NaN
half improve, half worsen        0.500000    0.000000        0.500000                  1.0                 0.75                         1.0
   equal three directions        0.333333    0.333333        0.333333                  1.0                 1.00                         1.0
```

The poster measure confounds a balance of opposing directions with unanimous no change. Three-category Gini describes category diversity; opposing-direction balance describes balance among directional forecasts and is undefined when all are flat. These measures address different constructs. The saved ProQuest panel already uses three-category Gini; this extension diagnoses the poster definition, not a new correction to the panel.

Panel comparisons slice historical and modern months separately. Counts concern observed exported cells, not the share of all newspaper coverage. Different speakers, targets or horizons can legitimately produce different directions; these diagnostics do not establish contradictory assertions.

## Uncertainty and manuscript use

All intervals are pointwise descriptive percentile intervals from 5,000 joint resamples. Primary intervals resample articles; modern candidate resampling preserves year strata. Five-year calendar-block sensitivities use a different uncertainty model. Sparse cells and cells with fewer than five blocks are flagged. No multiplicity-adjusted discovery or p-value is asserted. Intervals condition on the existing references, matches and coverage and omit reviewer and matching uncertainty.

The best manuscript use is a short, explicitly exploratory selection diagnostic if the signal comparison is sufficiently supported. State differences require cautious interpretation because economic state, era, target mix and extraction difficulty are not experimentally separated. A modern recession subgroup may represent very few articles or episodes. Do not infer a recession effect from claim counts.

The unchanged paper and its existing estimates remain primary. Read `assessment.md` for the numerical interpretation after review. Rebuild into a new directory with:

```sh
/tmp/proquest-research-20261023-venv/bin/python src/proquest_poster_extensions.py --out data/scored/proquest/poster_extensions_rerun
```

The original specification is copied to every new run; existing outputs are never overwritten. `manifest.json` records all inputs, code and output hashes.
