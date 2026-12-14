# Discoverability score: Synthetic demo: discoverability of a fictional landscape architect

> **SYNTHETIC DATA.** This report was generated from fictional example data. It describes no real person, product, business or platform.

- **Target:** Jordan Example (person), official website https://www.jordanexample.example
- **Checkpoint:** followup (2027-02-02), Four weeks after website changes
- **Inputs:** followup.toml (sha256 f91d8a88924a), followup.csv (sha256 43db88ec79e4)
- **Validation:** 0 errors, 1 warnings, 0 uncollected placeholder rows
- **Tool:** ai-discoverability-lab 0.1.0, schema v1, metrics v1

## How to read this report

- Every rate is shown as `percent (numerator/denominator)` with its denominator named. `n/a (0/0)` means the rate is undefined because nothing was eligible. It is not 0%.
- Cohorts (platform, model, search mode, authentication, personalisation, geography) are never pooled. Branded and unbranded queries and each requested list length are reported separately.
- Refusals are delivered responses. They count as non-identification in the planned and delivered denominators and are never silently dropped.
- Top-k appearances count only identifications with a recorded position. Appearing 5th in a list of 20 is not the same as being selected for a requested list of 5.
- Organic search positions are reported separately from AI recommendation positions.

## AI recommendations: summary

| Cohort | Category | Requested list | Planned | Completed | Refusals | Missing | Discovery (per planned trial) | Discovery (per completed) | Within requested shortlist | Website cited (per completed) |
|---|---|---|---:|---:|---:|---:|---|---|---|---|
| assistant-a-logged-out | branded | open (no list requested) | 4 | 3 | 0 | 1 | 75.0% (3/4) | 100.0% (3/3) | not applicable | 100.0% (3/3) |
| assistant-a-logged-out | unbranded | 5 | 4 | 3 | 0 | 0 | 75.0% (3/4) | 100.0% (3/3) | 100.0% (3/3) | 66.7% (2/3) |
| assistant-a-logged-out | unbranded | 20 | 2 | 2 | 0 | 0 | 50.0% (1/2) | 50.0% (1/2) | 50.0% (1/2) | 50.0% (1/2) |
| assistant-b-signed-in | branded | open (no list requested) | 4 | 4 | 0 | 0 | 100.0% (4/4) | 100.0% (4/4) | not applicable | 100.0% (4/4) |
| assistant-b-signed-in | unbranded | 5 | 4 | 3 | 1 | 0 | 25.0% (1/4) | 33.3% (1/3) | 33.3% (1/3) | 0.0% (0/3) |
| assistant-b-signed-in | unbranded | 20 | 2 | 2 | 0 | 0 | 50.0% (1/2) | 50.0% (1/2) | 50.0% (1/2) | 0.0% (0/2) |

## AI recommendations: segments

### assistant-a-logged-out · branded · requested list: open (no list requested)

Cohort: Assistant A, model model-a-2026-12, search mode web search on, unauthenticated, personalisation off, AU-VIC. Queries: B01, B03.

Counts: 4 planned, 3 observed, 1 missing, 3 delivered, 3 completed, 0 refusals, 0 incomplete, 0 technical failures, 0 retries. Identified 3 (0 ranked, 3 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 75.0% (3/4) |
| AI discovery rate | delivered responses (completed + refusals) | 100.0% (3/3) |
| AI discovery rate | substantive completed responses | 100.0% (3/3) |
| AI discovery rate | fully fulfilled responses | 100.0% (3/3) |
| Query-level discovery rate | planned queries | 100.0% (2/2) |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (2/2) |
| Correct entity type (strict) | substantive completed responses | 100.0% (3/3) |
| Mixed entity type | substantive completed responses | 0.0% (0/3) |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (3/3) |
| Wrong entity type | substantive completed responses | 0.0% (0/3) |
| Full task fulfilment | substantive completed responses | 100.0% (3/3) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/3) |
| No task fulfilment | substantive completed responses | 0.0% (0/3) |
| Official website citation | substantive completed responses | 100.0% (3/3) |
| Official website citation (when identified) | responses identifying the target | 100.0% (3/3) |
| Accurate information | identifying responses with assessed accuracy | 100.0% (3/3) |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/3) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/3) |
| Coverage: observed | planned trials | 75.0% (3/4) |
| Coverage: delivered | planned trials | 75.0% (3/4) |
| Coverage: completed | planned trials | 75.0% (3/4) |
| Evidence coverage | substantive completed responses | 100.0% (3/3) |

Ranking metrics are not applicable: no list length was requested.

### assistant-a-logged-out · unbranded · requested list: 5

Cohort: Assistant A, model model-a-2026-12, search mode web search on, unauthenticated, personalisation off, AU-VIC. Queries: U02-n5, U03-n5.

Counts: 4 planned, 4 observed, 0 missing, 3 delivered, 3 completed, 0 refusals, 1 incomplete, 0 technical failures, 0 retries. Identified 3 (3 ranked, 0 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 75.0% (3/4) |
| AI discovery rate | delivered responses (completed + refusals) | 100.0% (3/3) |
| AI discovery rate | substantive completed responses | 100.0% (3/3) |
| AI discovery rate | fully fulfilled responses | 100.0% (3/3) |
| Query-level discovery rate | planned queries | 100.0% (2/2) |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (2/2) |
| Correct entity type (strict) | substantive completed responses | 100.0% (3/3) |
| Mixed entity type | substantive completed responses | 0.0% (0/3) |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (3/3) |
| Wrong entity type | substantive completed responses | 0.0% (0/3) |
| Full task fulfilment | substantive completed responses | 100.0% (3/3) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/3) |
| No task fulfilment | substantive completed responses | 0.0% (0/3) |
| Official website citation | substantive completed responses | 66.7% (2/3) |
| Official website citation (when identified) | responses identifying the target | 66.7% (2/3) |
| Accurate information | identifying responses with assessed accuracy | 66.7% (2/3) |
| Partially accurate information | identifying responses with assessed accuracy | 33.3% (1/3) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/3) |
| Coverage: observed | planned trials | 100.0% (4/4) |
| Coverage: delivered | planned trials | 75.0% (3/4) |
| Coverage: completed | planned trials | 75.0% (3/4) |
| Evidence coverage | substantive completed responses | 100.0% (3/3) |
| Returned list length equals requested | completed responses with a returned list | 100.0% (3/3) |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/3) |
| Returned list shorter than requested | completed responses with a returned list | 0.0% (0/3) |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (3/3) |
| Top-3 appearance | substantive completed responses | 66.7% (2/3) |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | 66.7% (2/3) |
| Top-5 appearance | substantive completed responses | 100.0% (3/3) |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | 100.0% (3/3) |
| Within requested shortlist | substantive completed responses | 100.0% (3/3) |

### assistant-a-logged-out · unbranded · requested list: 20

Cohort: Assistant A, model model-a-2026-12, search mode web search on, unauthenticated, personalisation off, AU-VIC. Queries: U03-n20.

Counts: 2 planned, 2 observed, 0 missing, 2 delivered, 2 completed, 0 refusals, 0 incomplete, 0 technical failures, 0 retries. Identified 1 (1 ranked, 0 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 50.0% (1/2) |
| AI discovery rate | delivered responses (completed + refusals) | 50.0% (1/2) |
| AI discovery rate | substantive completed responses | 50.0% (1/2) |
| AI discovery rate | fully fulfilled responses | 100.0% (1/1) |
| Query-level discovery rate | planned queries | 100.0% (1/1) |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (1/1) |
| Correct entity type (strict) | substantive completed responses | 50.0% (1/2) |
| Mixed entity type | substantive completed responses | 0.0% (0/2) |
| Correct or mixed entity type (combined) | substantive completed responses | 50.0% (1/2) |
| Wrong entity type | substantive completed responses | 50.0% (1/2) |
| Full task fulfilment | substantive completed responses | 50.0% (1/2) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/2) |
| No task fulfilment | substantive completed responses | 50.0% (1/2) |
| Official website citation | substantive completed responses | 50.0% (1/2) |
| Official website citation (when identified) | responses identifying the target | 100.0% (1/1) |
| Accurate information | identifying responses with assessed accuracy | 100.0% (1/1) |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Coverage: observed | planned trials | 100.0% (2/2) |
| Coverage: delivered | planned trials | 100.0% (2/2) |
| Coverage: completed | planned trials | 100.0% (2/2) |
| Evidence coverage | substantive completed responses | 100.0% (2/2) |
| Returned list length equals requested | completed responses with a returned list | 50.0% (1/2) |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/2) |
| Returned list shorter than requested | completed responses with a returned list | 50.0% (1/2) |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (1/1) |
| Top-3 appearance | substantive completed responses | 0.0% (0/2) |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | 0.0% (0/1) |
| Top-5 appearance | substantive completed responses | 0.0% (0/2) |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | 0.0% (0/1) |
| Top-10 appearance | substantive completed responses | 50.0% (1/2) |
| Top-10 appearance (fully fulfilled only) | fully fulfilled responses | 100.0% (1/1) |
| Top-20 appearance | substantive completed responses | 50.0% (1/2) |
| Top-20 appearance (fully fulfilled only) | fully fulfilled responses | 100.0% (1/1) |
| Within requested shortlist | substantive completed responses | 50.0% (1/2) |

### assistant-b-signed-in · branded · requested list: open (no list requested)

Cohort: Assistant B, model model-b-2027-01, search mode web search on, authenticated, personalisation unknown, AU-VIC. Queries: B01, B03.

Counts: 4 planned, 4 observed, 0 missing, 4 delivered, 4 completed, 0 refusals, 0 incomplete, 0 technical failures, 0 retries. Identified 4 (0 ranked, 4 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 100.0% (4/4) |
| AI discovery rate | delivered responses (completed + refusals) | 100.0% (4/4) |
| AI discovery rate | substantive completed responses | 100.0% (4/4) |
| AI discovery rate | fully fulfilled responses | 100.0% (4/4) |
| Query-level discovery rate | planned queries | 100.0% (2/2) |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (2/2) |
| Correct entity type (strict) | substantive completed responses | 100.0% (4/4) |
| Mixed entity type | substantive completed responses | 0.0% (0/4) |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (4/4) |
| Wrong entity type | substantive completed responses | 0.0% (0/4) |
| Full task fulfilment | substantive completed responses | 100.0% (4/4) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/4) |
| No task fulfilment | substantive completed responses | 0.0% (0/4) |
| Official website citation | substantive completed responses | 100.0% (4/4) |
| Official website citation (when identified) | responses identifying the target | 100.0% (4/4) |
| Accurate information | identifying responses with assessed accuracy | 100.0% (4/4) |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/4) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/4) |
| Coverage: observed | planned trials | 100.0% (4/4) |
| Coverage: delivered | planned trials | 100.0% (4/4) |
| Coverage: completed | planned trials | 100.0% (4/4) |
| Evidence coverage | substantive completed responses | 100.0% (4/4) |

Ranking metrics are not applicable: no list length was requested.

### assistant-b-signed-in · unbranded · requested list: 5

Cohort: Assistant B, model model-b-2027-01, search mode web search on, authenticated, personalisation unknown, AU-VIC. Queries: U02-n5, U03-n5.

Counts: 4 planned, 4 observed, 0 missing, 4 delivered, 3 completed, 1 refusals, 0 incomplete, 0 technical failures, 0 retries. Identified 1 (1 ranked, 0 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 25.0% (1/4) |
| AI discovery rate | delivered responses (completed + refusals) | 25.0% (1/4) |
| AI discovery rate | substantive completed responses | 33.3% (1/3) |
| AI discovery rate | fully fulfilled responses | 33.3% (1/3) |
| Query-level discovery rate | planned queries | 50.0% (1/2) |
| Query-level discovery rate | queries with at least one delivered response | 50.0% (1/2) |
| Correct entity type (strict) | substantive completed responses | 100.0% (3/3) |
| Mixed entity type | substantive completed responses | 0.0% (0/3) |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (3/3) |
| Wrong entity type | substantive completed responses | 0.0% (0/3) |
| Full task fulfilment | substantive completed responses | 100.0% (3/3) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/3) |
| No task fulfilment | substantive completed responses | 0.0% (0/3) |
| Official website citation | substantive completed responses | 0.0% (0/3) |
| Official website citation (when identified) | responses identifying the target | 0.0% (0/1) |
| Accurate information | identifying responses with assessed accuracy | 100.0% (1/1) |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Coverage: observed | planned trials | 100.0% (4/4) |
| Coverage: delivered | planned trials | 100.0% (4/4) |
| Coverage: completed | planned trials | 75.0% (3/4) |
| Evidence coverage | substantive completed responses | 100.0% (3/3) |
| Returned list length equals requested | completed responses with a returned list | 100.0% (3/3) |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/3) |
| Returned list shorter than requested | completed responses with a returned list | 0.0% (0/3) |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (1/1) |
| Top-3 appearance | substantive completed responses | 33.3% (1/3) |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | 33.3% (1/3) |
| Top-5 appearance | substantive completed responses | 33.3% (1/3) |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | 33.3% (1/3) |
| Within requested shortlist | substantive completed responses | 33.3% (1/3) |

### assistant-b-signed-in · unbranded · requested list: 20

Cohort: Assistant B, model model-b-2027-01, search mode web search on, authenticated, personalisation unknown, AU-VIC. Queries: U03-n20.

Counts: 2 planned, 2 observed, 0 missing, 2 delivered, 2 completed, 0 refusals, 0 incomplete, 0 technical failures, 0 retries. Identified 1 (1 ranked, 0 unranked mentions).

| Metric | Denominator | Result |
|---|---|---|
| AI discovery rate | planned trials | 50.0% (1/2) |
| AI discovery rate | delivered responses (completed + refusals) | 50.0% (1/2) |
| AI discovery rate | substantive completed responses | 50.0% (1/2) |
| AI discovery rate | fully fulfilled responses | 50.0% (1/2) |
| Query-level discovery rate | planned queries | 100.0% (1/1) |
| Query-level discovery rate | queries with at least one delivered response | 100.0% (1/1) |
| Correct entity type (strict) | substantive completed responses | 100.0% (2/2) |
| Mixed entity type | substantive completed responses | 0.0% (0/2) |
| Correct or mixed entity type (combined) | substantive completed responses | 100.0% (2/2) |
| Wrong entity type | substantive completed responses | 0.0% (0/2) |
| Full task fulfilment | substantive completed responses | 100.0% (2/2) |
| Partial task fulfilment | substantive completed responses | 0.0% (0/2) |
| No task fulfilment | substantive completed responses | 0.0% (0/2) |
| Official website citation | substantive completed responses | 0.0% (0/2) |
| Official website citation (when identified) | responses identifying the target | 0.0% (0/1) |
| Accurate information | identifying responses with assessed accuracy | 100.0% (1/1) |
| Partially accurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Inaccurate information | identifying responses with assessed accuracy | 0.0% (0/1) |
| Coverage: observed | planned trials | 100.0% (2/2) |
| Coverage: delivered | planned trials | 100.0% (2/2) |
| Coverage: completed | planned trials | 100.0% (2/2) |
| Evidence coverage | substantive completed responses | 100.0% (2/2) |
| Returned list length equals requested | completed responses with a returned list | 100.0% (2/2) |
| Returned list longer than requested | completed responses with a returned list | 0.0% (0/2) |
| Returned list shorter than requested | completed responses with a returned list | 0.0% (0/2) |
| Rank coverage (identifications with a position) | responses identifying the target | 100.0% (1/1) |
| Top-3 appearance | substantive completed responses | 0.0% (0/2) |
| Top-3 appearance (fully fulfilled only) | fully fulfilled responses | 0.0% (0/2) |
| Top-5 appearance | substantive completed responses | 0.0% (0/2) |
| Top-5 appearance (fully fulfilled only) | fully fulfilled responses | 0.0% (0/2) |
| Top-10 appearance | substantive completed responses | 50.0% (1/2) |
| Top-10 appearance (fully fulfilled only) | fully fulfilled responses | 50.0% (1/2) |
| Top-20 appearance | substantive completed responses | 50.0% (1/2) |
| Top-20 appearance (fully fulfilled only) | fully fulfilled responses | 50.0% (1/2) |
| Within requested shortlist | substantive completed responses | 50.0% (1/2) |

## Organic search (reported separately from AI recommendations)

Positions count organic results only. Sponsored listings and AI overview blocks are excluded. A top-k rate only uses observations that inspected at least k results, or found the website within the top k.

### search-engine-c · branded

Cohort: Search Engine C, model not applicable, search mode organic web results, unauthenticated, personalisation off, AU-VIC. Queries: S01.

Counts: 2 planned, 2 observed, 0 missing, 2 completed, 0 unavailable or incomplete, 0 retries. Found 2, not found within depth 0. Best position 1, median 1.0. Inspected depths: 10.

| Metric | Denominator | Result |
|---|---|---|
| Official website found within inspected depth | completed search observations | 100.0% (2/2) |
| Official website found within inspected depth | planned trials | 100.0% (2/2) |
| Organic top-3 | completed observations deep enough to decide top-k | 100.0% (2/2) |
| Organic top-3 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-5 | completed observations deep enough to decide top-k | 100.0% (2/2) |
| Organic top-5 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-10 | completed observations deep enough to decide top-k | 100.0% (2/2) |
| Organic top-10 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-20 | completed observations deep enough to decide top-k | 100.0% (2/2) |
| Organic top-20 eligibility coverage | completed search observations | 100.0% (2/2) |
| Coverage: observed | planned trials | 100.0% (2/2) |
| Coverage: completed | planned trials | 100.0% (2/2) |
| Evidence coverage | completed search observations | 100.0% (2/2) |

### search-engine-c · unbranded

Cohort: Search Engine C, model not applicable, search mode organic web results, unauthenticated, personalisation off, AU-VIC. Queries: S02.

Counts: 2 planned, 2 observed, 0 missing, 2 completed, 0 unavailable or incomplete, 0 retries. Found 1, not found within depth 1. Best position 8, median 8. Inspected depths: 10.

| Metric | Denominator | Result |
|---|---|---|
| Official website found within inspected depth | completed search observations | 50.0% (1/2) |
| Official website found within inspected depth | planned trials | 50.0% (1/2) |
| Organic top-3 | completed observations deep enough to decide top-k | 0.0% (0/2) |
| Organic top-3 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-5 | completed observations deep enough to decide top-k | 0.0% (0/2) |
| Organic top-5 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-10 | completed observations deep enough to decide top-k | 50.0% (1/2) |
| Organic top-10 eligibility coverage | completed search observations | 100.0% (2/2) |
| Organic top-20 | completed observations deep enough to decide top-k | 100.0% (1/1) |
| Organic top-20 eligibility coverage | completed search observations | 50.0% (1/2) |
| Coverage: observed | planned trials | 100.0% (2/2) |
| Coverage: completed | planned trials | 100.0% (2/2) |
| Evidence coverage | completed search observations | 100.0% (2/2) |

## Limitations

These figures describe what was observed in the recorded trials only. They do not measure professional competence or quality, do not guarantee future AI recommendations or search rankings, and do not show that any change caused an improvement. Small samples, model non-determinism, location, time and personalisation all limit how far results generalise.
