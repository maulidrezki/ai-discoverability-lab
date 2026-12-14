# Data dictionary

Schema version 1. Every column, configuration key, allowed value and validation code is listed
here. `tests/test_docs.py` checks that this document covers everything defined in
`src/discoverability_lab/schema.py`.

## Experiment configuration (`experiment.toml`)

| Key | Type | Required | Description |
|---|---|---|---|
| `schema_version` | integer | yes | Must be `1` |
| `[experiment] id` | identifier | yes | Repeated in every observation row as `experiment_id` |
| `[experiment] title` | string | no | Shown in report headings |
| `[experiment] synthetic` | boolean | no | `true` for fictional data. Reports then carry a synthetic-data banner |
| `[target] name` | string | yes | The person, product or business measured |
| `[target] type` | `person`, `product`, `business` | yes | |
| `[target] official_website` | `http(s)` URL or domain | yes | Used for citation matching |
| `[target] official_domains` | list of domains | no | Other domains you own, also used for citation matching |
| `[target] aliases` | list of strings | no | Other names that count as identifying the target |
| `[[checkpoints]] id` | identifier | yes | For example `baseline`, `followup` |
| `[[checkpoints]] date` | ISO date | yes | |
| `[[checkpoints]] label` | string | no | |
| `[plan] trials_per_query` | integer, 1 to 1000 | no (default 1) | Independent trials per query and cohort |
| `[plan] rank_thresholds` | list of integers, 1 to 1000 | no (default 3, 5, 10, 20) | Top-k thresholds |
| `[[cohorts]] id` | identifier | yes | |
| `[[cohorts]] surface` | `ai`, `organic` | yes | |
| `[[cohorts]] platform` | string | yes | Platform name. Never an account name |
| `[[cohorts]] model` | string | yes | Model or version, or `unspecified` |
| `[[cohorts]] search_mode` | string | yes | For example `web search on` |
| `[[cohorts]] authentication` | `unauthenticated`, `authenticated` | yes | |
| `[[cohorts]] personalisation` | `off`, `on`, `unknown` | yes | |
| `[[cohorts]] geography` | string | yes | For example `AU-VIC` |
| `[[queries]] id` | identifier | yes | |
| `[[queries]] surface` | `ai`, `organic` | yes | |
| `[[queries]] category` | `branded`, `unbranded` | yes | |
| `[[queries]] text` | string | yes | Exact wording. No `{placeholder}` may remain |
| `[[queries]] requested_list_length` | integer, 1 to 1000 | no | AI only. Omit for open questions |
| `[[queries]] trials` | integer, 1 to 1000 | no | Overrides `trials_per_query` |
| `[[queries]] cohorts` | list of cohort ids | no | Restricts the query to these cohorts |

Identifiers use 1 to 64 letters, digits, `.`, `_` or `-`.

Query wording and cohort attributes are copied into collection sheets, so they must not start
with `=`, `+`, `-`, `@`, a tab or a carriage return. Spreadsheet applications could treat such a
cell as a formula.

## Observation CSV

One row per attempt. UTF-8, with a header row. Columns may be in any order. Unknown extra columns
produce a warning and are ignored.

| Column | Required | Allowed values and rules |
|---|---|---|
| `experiment_id` | always | Must equal `[experiment] id` |
| `checkpoint_id` | always | A configured checkpoint |
| `query_id` | always | A configured query, planned for this cohort |
| `cohort_id` | always | A configured cohort |
| `trial_id` | always | 1 up to the planned number of trials |
| `attempt` | always | 1, 2, 3 and so on, without gaps |
| `timestamp` | collected rows | ISO 8601 with a UTC offset, e.g. `2027-01-05T10:00:00+11:00` |
| `query_text` | always | Must equal the configured wording exactly |
| `query_category` | always | Must equal the configured category |
| `platform` | always | Must equal the cohort's value |
| `model` | always | Must equal the cohort's value |
| `search_mode` | always | Must equal the cohort's value |
| `authentication` | always | Must equal the cohort's value |
| `personalisation` | always | Must equal the cohort's value |
| `geography` | always | Must equal the cohort's value |
| `requested_list_length` | always | Must equal the query's value, blank for open questions |
| `response_status` | collected rows | `completed`, `refusal`, `incomplete`, `technical_failure`. Blank only on an uncollected placeholder |
| `result_entity_type` | AI, completed | `correct`, `mixed`, `wrong` |
| `task_fulfilment` | AI, completed | `full` (needs `correct`), `partial`, `none` (needed for `wrong`) |
| `returned_list_length` | AI, completed list queries | Integer ≥ 0: items actually listed |
| `search_depth` | organic, completed | Integer ≥ 1: organic results inspected |
| `target_identified` | completed | `yes`, `no` |
| `target_position` | optional (AI); required when found (organic) | 1 up to `returned_list_length` (AI) or `search_depth` (organic). Blank on AI rows means an unranked mention |
| `official_website_cited` | AI, completed | `yes`, `no` |
| `cited_official_url` | optional | Must be on an official domain, and only when `official_website_cited = yes` |
| `accuracy` | AI, when identified | `accurate`, `partially_accurate`, `inaccurate`, `not_assessed`. Blank when not identified |
| `evidence_ref` | recommended | A private reference to the evidence. Never the evidence itself. Never copied into reports |
| `notes` | optional | Private notes. Never copied into reports |

When `response_status` is not `completed`, every outcome field must be blank. Outcome fields that
belong to the other surface must also be blank.

A row with a blank `response_status` and blank outcome fields is an **uncollected placeholder**.
It is counted as a missing trial.

## Validation codes

Errors stop scoring. Warnings are reported, and fail validation only with `--strict`.
Information messages never fail validation.

| Code | Severity | Meaning |
|---|---|---|
| `E001` | error | CSV header is missing required columns, or names a column twice |
| `E002` | error | `experiment_id` does not match the configuration |
| `E003` | error | Unknown `checkpoint_id` |
| `E004` | error | Unknown `query_id` |
| `E005` | error | Unknown `cohort_id` |
| `E006` | error | Query is not planned for this cohort |
| `E007` | error | `query_text` differs from the configured wording |
| `E008` | error | `query_category` differs from the configuration |
| `E009` | error | A cohort attribute differs from the configuration |
| `E010` | error | `requested_list_length` differs from the configuration |
| `E011` | error | Not a valid integer, or below the minimum |
| `E012` | error | Not an allowed option |
| `E013` | error | Timestamp missing or not ISO 8601 with a UTC offset |
| `E014` | error | `trial_id` outside the planned range |
| `E015` | error | Duplicate attempt for the same trial |
| `E016` | error | Attempt numbers have gaps |
| `E017` | error | Retry after a completed response or refusal |
| `E018` | error | A required outcome field is missing |
| `E019` | error | A field must be blank for this status or surface |
| `E020` | error | `target_position` out of range, or no list length to check it against |
| `E021` | error | Position given but the target was not identified |
| `E022` | error | Organic result identified without a position |
| `E023` | error | Task fulfilment inconsistent with entity type, or `full` with fewer items than requested |
| `E024` | error | `refusal` used on the organic surface |
| `E025` | error | `cited_official_url` is not on an official domain |
| `E026` | error | `cited_official_url` given without `official_website_cited = yes` |
| `E027` | error | A partly filled row has no `response_status` |
| `E028` | error | Row has more cells than the header (often an unquoted comma) |
| `W101` | warning | Delivered response has no evidence reference |
| `W102` | warning | Planned trials have no observation (missing) |
| `W103` | warning | Attempt timestamps are out of order |
| `W104` | warning | Unrecognised extra column (ignored) |
| `I201` | info | Uncollected placeholder rows (counted as missing) |
| `I202` | info | Returned list length differs from the requested length |

## Score report (JSON)

| Key | Contents |
|---|---|
| `report_type` | `score` |
| `tool`, `schema_version`, `metrics_version` | Versions used to produce the report |
| `synthetic` | Copied from the configuration |
| `experiment`, `target`, `checkpoint` | Identity of what was measured |
| `inputs` | File names (no directories) and SHA-256 hashes of the configuration and observations |
| `plan`, `cohorts`, `queries` | The planned design, including each query's wording and its hash |
| `validation` | Counts of errors, warnings, information messages and placeholder rows |
| `ai_segments`, `organic_segments` | Counts and rates per segment. Each rate has `numerator`, `denominator`, `denominator_basis` and `value` |
| `trials` | One coded record per planned trial: IDs, status, attempts, retries, coded outcomes and `has_evidence`. This is what `compare` uses |
| `disclaimer` | The limitations statement |

Reports never contain `notes`, `evidence_ref`, timestamps, `cited_official_url` or local
directory paths.

## Comparison report (JSON)

| Key | Contents |
|---|---|
| `report_type` | `comparison` |
| `baseline`, `followup` | Checkpoint, experiment ID, and the score report's file name and hash |
| `compatibility.flags` | Each flag has `type`, optional `query_id` and `cohort_id`, `excluded` and `detail` |
| `matching` | Matched planned trials, excluded trials, and missing trials in the matched set |
| `ai_segments`, `organic_segments` | Counts per side, and each metric's baseline rate, follow-up rate and `delta_pp` (null if either side is undefined) |
| `disclaimer` | Limitations, including that changes are not causal evidence |
