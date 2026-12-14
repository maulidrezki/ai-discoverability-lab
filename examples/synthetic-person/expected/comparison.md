# Discoverability comparison: baseline → followup

> **SYNTHETIC DATA.** This report was generated from fictional example data. It describes no real person, product, business or platform.

- **Target:** Jordan Example
- **Baseline:** baseline (2027-01-05), report baseline.json (sha256 bf3687a5759f)
- **Follow-up:** followup (2027-02-02), report followup.json (sha256 b889d5130a8b)
- **Matched planned trials:** 10 (excluded: 14 baseline, 14 follow-up). Missing observations within the matched set: 0 baseline, 1 follow-up. They stay in the planned-trial denominators.

## Compatibility flags

| Flag | Query | Cohort | Excluded from deltas | Detail |
|---|---|---|---|---|
| query_text_changed | U02-n5 |  | yes | wording differs |
| cohort_changed |  | assistant-b-signed-in | yes | model: 'model-b-2026-11' → 'model-b-2027-01' |
| search_depth_changed | S02 | search-engine-c | yes | inspected depths 5, 10 → 10 |

## AI recommendations: summary of matched trials

| Cohort | Category | Requested list | Discovery (per planned trial) | Within requested shortlist | Website cited (per completed) |
|---|---|---|---|---|---|
| assistant-a-logged-out | branded | open (no list requested) | 100.0% (4/4) → 75.0% (3/4) (-25.0 pp) | not applicable | 75.0% (3/4) → 100.0% (3/3) (+25.0 pp) |
| assistant-a-logged-out | unbranded | 5 | 50.0% (1/2) → 100.0% (2/2) (+50.0 pp) | 50.0% (1/2) → 100.0% (2/2) (+50.0 pp) | 0.0% (0/2) → 50.0% (1/2) (+50.0 pp) |
| assistant-a-logged-out | unbranded | 20 | 50.0% (1/2) → 50.0% (1/2) (+0.0 pp) | 50.0% (1/2) → 50.0% (1/2) (+0.0 pp) | 50.0% (1/2) → 50.0% (1/2) (+0.0 pp) |

## AI recommendations

### assistant-a-logged-out · branded · requested list: open (no list requested)

Planned trials: 4 in each checkpoint. Missing: 0 baseline, 1 follow-up.

| Metric | Denominator | Baseline | Follow-up | Change |
|---|---|---|---|---|
| AI discovery rate | planned trials | 100.0% (4/4) | 75.0% (3/4) | -25.0 pp |
| AI discovery rate | delivered responses (completed + refusals) | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| AI discovery rate | substantive completed responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| AI discovery rate | fully fulfilled responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| Query-level discovery rate | planned queries | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Correct entity type (strict) | substantive completed responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| Mixed entity type | substantive completed responses | 0.0% (0/4) | 0.0% (0/3) | +0.0 pp |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| Wrong entity type | substantive completed responses | 0.0% (0/4) | 0.0% (0/3) | +0.0 pp |
| Full task fulfilment | substantive completed responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |
| Partial task fulfilment | substantive completed responses | 0.0% (0/4) | 0.0% (0/3) | +0.0 pp |
| No task fulfilment | substantive completed responses | 0.0% (0/4) | 0.0% (0/3) | +0.0 pp |
| Official website citation | substantive completed responses | 75.0% (3/4) | 100.0% (3/3) | +25.0 pp |
| Official website citation (when identified) | responses identifying the target | 75.0% (3/4) | 100.0% (3/3) | +25.0 pp |
| Accurate information | identifying responses with assessed accuracy | 50.0% (2/4) | 100.0% (3/3) | +50.0 pp |
| Partially accurate information | identifying responses with assessed accuracy | 25.0% (1/4) | 0.0% (0/3) | -25.0 pp |
| Inaccurate information | identifying responses with assessed accuracy | 25.0% (1/4) | 0.0% (0/3) | -25.0 pp |
| Coverage: observed | planned trials | 100.0% (4/4) | 75.0% (3/4) | -25.0 pp |
| Coverage: delivered | planned trials | 100.0% (4/4) | 75.0% (3/4) | -25.0 pp |
| Coverage: completed | planned trials | 100.0% (4/4) | 75.0% (3/4) | -25.0 pp |
| Evidence coverage | substantive completed responses | 100.0% (4/4) | 100.0% (3/3) | +0.0 pp |

### assistant-a-logged-out · unbranded · requested list: 5

Planned trials: 2 in each checkpoint. Missing: 0 baseline, 0 follow-up.

| Metric | Denominator | Baseline | Follow-up | Change |
|---|---|---|---|---|
| AI discovery rate | planned trials | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| AI discovery rate | delivered responses (completed + refusals) | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| AI discovery rate | substantive completed responses | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| AI discovery rate | fully fulfilled responses | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| Query-level discovery rate | planned queries | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Correct entity type (strict) | substantive completed responses | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Mixed entity type | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Wrong entity type | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Full task fulfilment | substantive completed responses | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Partial task fulfilment | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| No task fulfilment | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Official website citation | substantive completed responses | 0.0% (0/2) | 50.0% (1/2) | +50.0 pp |
| Official website citation (when identified) | responses identifying the target | 0.0% (0/1) | 50.0% (1/2) | +50.0 pp |
| Accurate information | identifying responses with assessed accuracy | 100.0% (1/1) | 50.0% (1/2) | -50.0 pp |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/1) | 50.0% (1/2) | +50.0 pp |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/1) | 0.0% (0/2) | +0.0 pp |
| Coverage: observed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: delivered | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: completed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Evidence coverage | substantive completed responses | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Returned list length equals requested | completed responses with a returned list | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Returned list shorter than requested | completed responses with a returned list | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (1/1) | 100.0% (2/2) | +0.0 pp |
| Top-3 appearance | substantive completed responses | 0.0% (0/2) | 50.0% (1/2) | +50.0 pp |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | 0.0% (0/2) | 50.0% (1/2) | +50.0 pp |
| Top-5 appearance | substantive completed responses | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |
| Within requested shortlist | substantive completed responses | 50.0% (1/2) | 100.0% (2/2) | +50.0 pp |

### assistant-a-logged-out · unbranded · requested list: 20

Planned trials: 2 in each checkpoint. Missing: 0 baseline, 0 follow-up.

| Metric | Denominator | Baseline | Follow-up | Change |
|---|---|---|---|---|
| AI discovery rate | planned trials | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| AI discovery rate | delivered responses (completed + refusals) | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| AI discovery rate | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| AI discovery rate | fully fulfilled responses | n/a (0/0) | 100.0% (1/1) | n/a |
| Query-level discovery rate | planned queries | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Correct entity type (strict) | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Mixed entity type | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Correct or mixed entity type (combined) | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Wrong entity type | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Full task fulfilment | substantive completed responses | 0.0% (0/2) | 50.0% (1/2) | +50.0 pp |
| Partial task fulfilment | substantive completed responses | 50.0% (1/2) | 0.0% (0/2) | -50.0 pp |
| No task fulfilment | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Official website citation | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Official website citation (when identified) | responses identifying the target | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Accurate information | identifying responses with assessed accuracy | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/1) | 0.0% (0/1) | +0.0 pp |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/1) | 0.0% (0/1) | +0.0 pp |
| Coverage: observed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: delivered | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: completed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Evidence coverage | substantive completed responses | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Returned list length equals requested | completed responses with a returned list | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Returned list shorter than requested | completed responses with a returned list | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (1/1) | 100.0% (1/1) | +0.0 pp |
| Top-3 appearance | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | n/a (0/0) | 0.0% (0/1) | n/a |
| Top-5 appearance | substantive completed responses | 0.0% (0/2) | 0.0% (0/2) | +0.0 pp |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | n/a (0/0) | 0.0% (0/1) | n/a |
| Top-10 appearance | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Top-10 appearance (fully fulfilled only) | fully fulfilled responses | n/a (0/0) | 100.0% (1/1) | n/a |
| Top-20 appearance | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |
| Top-20 appearance (fully fulfilled only) | fully fulfilled responses | n/a (0/0) | 100.0% (1/1) | n/a |
| Within requested shortlist | substantive completed responses | 50.0% (1/2) | 50.0% (1/2) | +0.0 pp |

## Organic search (reported separately)

### search-engine-c · branded

Planned trials: 2 in each checkpoint. Missing: 0 baseline, 0 follow-up.

| Metric | Denominator | Baseline | Follow-up | Change |
|---|---|---|---|---|
| Official website found within inspected depth | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Official website found within inspected depth | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-3 | completed observations deep enough to decide top-k | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-3 eligibility coverage | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-5 | completed observations deep enough to decide top-k | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-5 eligibility coverage | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-10 | completed observations deep enough to decide top-k | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-10 eligibility coverage | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-20 | completed observations deep enough to decide top-k | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Organic top-20 eligibility coverage | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: observed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Coverage: completed | planned trials | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |
| Evidence coverage | completed search observations | 100.0% (2/2) | 100.0% (2/2) | +0.0 pp |

## Limitations

These figures describe what was observed in the recorded trials only. They do not measure professional competence or quality, do not guarantee future AI recommendations or search rankings, and do not show that any change caused an improvement. Small samples, model non-determinism, location, time and personalisation all limit how far results generalise. Percentage-point changes are associations between checkpoints, not evidence that any intervention caused them.
