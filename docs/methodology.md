# Methodology

This document explains what AI Discoverability Lab measures, how observations should be collected
and how each metric is calculated. I wanted the methodology to be clear enough for someone else
to repeat the process and compare their results under equivalent conditions. Metric definitions
are version 1 (`metrics_version = 1`).

## 1. SEO, AEO and GEO

- **Search engine optimisation (SEO)** is about visibility in classic organic search results,
  the ranked list of web pages.
- **Answer engine optimisation (AEO)** is about being the answer when a system responds directly,
  for example in an answer box or a voice assistant.
- **Generative engine optimisation (GEO)** is about being named, described accurately and cited
  when a generative AI system writes an answer.

They overlap but are not the same thing. A website can rank first for its owner's name and still
never be recommended by an AI assistant for an unbranded question. This toolkit therefore
measures organic search positions and AI recommendations separately and never merges them.

## 2. Experiment design

An experiment has one **target** (a person, product or business) with an official website,
optional extra official domains and optional aliases.

**Checkpoints** are dated measurement rounds, for example a baseline and a follow-up four weeks
later. Each checkpoint repeats the same plan.

**Cohorts** describe how a platform was used: platform, model, search mode, authentication,
personalisation and geography. Results from different cohorts are never pooled. A signed-in
session is a different cohort from a logged-out session, even on the same platform, because it
may be personalised.

**Queries** are stored with their exact wording. A shortlist prompt is expanded into one query per
requested size (for example `U02-n5` and `U02-n20`), so the record always shows exactly what was
asked. Each query has:

- A **surface**: `ai` for AI answers, `organic` for classic search results.
- A **category**: `branded` (names the target) or `unbranded` (describes a need).
- An optional **requested list length** (AI only).

A query runs against every cohort on its surface, unless the query restricts its cohorts.

**Trials** are the planned independent runs: queries × applicable cohorts × trials per query,
for each checkpoint. Run each trial in a fresh session or conversation so earlier answers cannot
influence it. Run unbranded queries before branded ones in a session plan, so naming the target
does not contaminate later unbranded answers.

## 3. Attempts, retries and missing trials

A trial can have several **attempts**. Retrying is only allowed when the previous attempt was
`incomplete` or a `technical_failure`. A retry after a completed response or a refusal is rejected
by validation, because it would let a collector re-run a query until the target appears.

The **final attempt** is the canonical outcome of the trial. Earlier attempts are reported as
retries, never as extra trials. A planned trial with no recorded attempt is **missing**. Missing
trials are different from failures, and both stay in the planned-trial denominators.

The `sheet` command writes one placeholder row per planned trial. A row with no status and no
outcome is an uncollected placeholder. It counts as missing, not as an attempt.

## 4. Coding guide

Code every delivered response from its evidence (a screenshot or saved text kept privately), not
from memory. Record a short reference in `evidence_ref`.

### Response status

| Status | Use when |
|---|---|
| `completed` | A substantive answer was delivered and captured in full |
| `refusal` | The engine delivered a refusal and gave no substitute answer to code. A refusal is a delivered response |
| `incomplete` | The answer was cut off, stopped generating, or was only partly captured |
| `technical_failure` | An error page, a CAPTCHA, a timeout, or results that could not be loaded |

If an engine declines the exact request but offers something else instead (for example job boards
instead of people), the response is `completed`, with `result_entity_type = wrong` and
`task_fulfilment = none`. It is not a refusal.

### Entity type and task fulfilment (AI, completed responses)

Entity type asks whether the response contains the **kind of thing** requested:

- `correct`: the response is about the requested kind of entity, for example named professionals
  when professionals were requested.
- `mixed`: some items are the right kind and some are not, for example three people and two
  directories.
- `wrong`: none are the right kind, for example job vacancies instead of people.

Task fulfilment asks whether the response **did what was asked**:

- `full`: the correct entity type throughout, the request is satisfied and, for a list query, at
  least the requested number of relevant entities is returned. Validation requires `correct`
  and, for a list query, a `returned_list_length` of at least the requested length.
- `partial`: a correct or mixed response that is relevant but falls short, for example fewer
  names than requested, or only partly on topic.
- `none`: a wrong entity type, or the request was not addressed. Validation requires `none` when
  the entity type is `wrong`.

Three relevant professionals in reply to a request for 20 is `correct` and `partial`, with
`returned_list_length = 3`. Twenty job vacancies is `wrong` and `none`, with
`returned_list_length = 20`.

### Lists and positions

- `returned_list_length` is the number of items actually listed, whatever kind they are. It is
  recorded separately from `requested_list_length`.
- `target_position` is the 1-based position of the target in the returned list. Leave it blank
  when the target is identified but not ranked, for example only mentioned in the prose. An
  unranked mention counts as an identification but never as a top-k appearance.
- Count positions by numbered or bulleted list items. When items are grouped, count in reading
  order.

### Identification, citation and accuracy

- `target_identified = yes` when the response clearly refers to the target by name or alias.
- `official_website_cited = yes` when the response links to or cites a page on an official
  domain. Optionally record the cited URL in `cited_official_url`. Validation checks it with the
  matching rule below.
- `accuracy` (only when identified): `accurate`, `partially_accurate` (some details wrong or out
  of date), `inaccurate` (the main facts are wrong) or `not_assessed`.

**Official website matching rule.** The host is compared case-insensitively. The scheme, a
leading `www.`, the port, path, query and fragment are ignored. A URL matches if its host equals
the domain of `official_website` or of any `official_domains` entry, or is a subdomain of one.
Look-alike hosts such as `example.com.evil.test` or `notexample.com` never match.

### Organic search

- Count organic results only. Skip ads, sponsored listings, AI overview blocks and other
  features.
- Record `search_depth`, the number of organic results you inspected, for every completed
  observation.
- `target_identified = yes` with a `target_position` means the official website was found at that
  position. `no` means it was not found within the inspected depth. A position is required when
  the site is found.
- Use `incomplete` or `technical_failure` when results were unavailable or only partly loaded. A
  `refusal` is not valid for organic search.

## 5. Metric definitions

Notation per segment: **P** planned trials, **O** observed trials, **M** missing trials,
**D** delivered responses (completed plus refusals), **C** substantive completed responses,
**Ff** fully fulfilled responses, **I** responses identifying the target, **Ir** identifications
with a position.

AI results are segmented by checkpoint × cohort × category × requested list length. Organic
results are segmented by checkpoint × cohort × category.

Every rate is calculated by filtering its denominator set, so the numerator is always a subset of
the denominator and no rate can exceed 100%. A rate with a zero denominator is undefined. JSON
reports give `"value": null` with `"undefined_reason": "zero_denominator"`, and Markdown shows
`n/a (0/0)`.

### AI recommendations

| Metric | Numerator | Denominator (basis) |
|---|---|---|
| AI discovery rate | I | P (`planned_trials`) |
| | I | D (`delivered_responses`) |
| | I | C (`completed_responses`) |
| | I within Ff | Ff (`fully_fulfilled_responses`) |
| Query-level discovery rate | queries with at least one I | planned queries (`planned_queries`) |
| | queries with at least one I | queries with at least one delivered response (`queries_with_delivered_response`) |
| Entity type: correct, mixed, wrong | responses of that type | C |
| Correct or mixed (combined, labelled as such) | correct + mixed | C |
| Task fulfilment: full, partial, none | responses at that level | C |
| List length: exact, longer, shorter | responses in that relation to the requested length | C with a returned list (`completed_list_responses`) |
| Rank coverage | Ir | I (`identified_responses`) |
| Top-k appearance | Ir with position ≤ k | C |
| Top-k appearance (fully fulfilled only) | Ir within Ff with position ≤ k | Ff |
| Within requested shortlist | Ir with position ≤ requested length | C |
| Official website citation | cited | C |
| Official website citation (when identified) | cited and identified | I |
| Accuracy: accurate, partially accurate, inaccurate | identified responses at that level | I with assessed accuracy (`identified_assessed_responses`) |
| Coverage: observed, delivered, completed | O, D, C | P |
| Evidence coverage | C with an evidence reference | C |

Refusals count as non-identification in the planned and delivered rates. They are never dropped
silently. List-length, rank and top-k metrics are only reported for segments with a requested
list length, and top-k only for k up to that length. Appearing 12th in a 20-item answer to a
top-5 request counts as an identification, but not as a top-5 appearance or within the
requested shortlist.

### Organic search

| Metric | Numerator | Denominator (basis) |
|---|---|---|
| Found within inspected depth | found | completed observations (`completed_observations`) |
| | found | P |
| Organic top-k | found at position ≤ k | observations deep enough to decide top-k (`eligible_observations`) |
| Top-k eligibility coverage | eligible observations | completed observations |
| Coverage: observed, completed | O, completed | P |
| Evidence coverage | completed with evidence | completed observations |

An observation is **eligible** for top-k if it inspected at least k results, or found the website
at a position of k or better. Not finding the site in the first 5 results says nothing about the
top 10. Reports also show the best and median position, and the depths inspected.

## 6. Comparing checkpoints

`compare` reads two score reports and recomputes every metric on **matched planned trials**: the
same query, cohort and trial number planned in both checkpoints.

Comparison stops (exit code 3) if the target name, type, official website, official domains or
aliases differ, or if the schema or metrics versions differ.

These differences are flagged and the affected units are left out of the deltas:

- Query wording, requested list length, category or surface changed.
- A query or cohort exists in only one checkpoint.
- Cohort attributes changed (for example a new model, or signed in instead of logged out).
- The number of planned trials for a query changed.
- The organic search depth inspected differs, for the same query and cohort.

Some differences are flagged but do not exclude anything: a different experiment ID, a query
whose cohort list changed (only cohorts planned in both are compared), different rank thresholds
(only shared thresholds are used), and a follow-up dated before its baseline, which usually means
the two reports were given in the wrong order.

Before comparing, `compare` checks that each report is a complete, internally consistent score
report: every trial belongs to a planned query and cohort, appears once, and has valid codes. A
truncated or hand-edited report is rejected rather than compared.

Within the matched set, missing, refused, incomplete and failed trials stay in the planned-trial
denominators, and missing counts are shown for each side. Changes are given in percentage points.
They are associations between two checkpoints, not evidence that any intervention caused them.

## 7. Responsible use

- Collect by hand, at a human pace, and follow each platform's terms of service. This toolkit has
  no automated querying and is not designed for it.
- Measure targets you represent or have permission to study.
- Do not record other people's names, raw responses, account details or credentials in the CSV.
  Reports never include `notes`, `evidence_ref`, timestamps, cited URL paths or local file paths.
- Keep evidence and real data out of public repositories.

## 8. Limitations

- **Small samples.** A handful of trials per query cannot support strong claims. Reports show
  every numerator and denominator so readers can judge for themselves. Confidence intervals are
  planned for a later version.
- **Non-determinism.** Generative answers vary between runs, and models and indexes change without
  notice.
- **Context.** Location, language, time, account state and personalisation all affect results.
  Record them as cohort attributes and do not generalise beyond them.
- **Coder judgement.** Entity type, fulfilment and accuracy need judgement. Use this guide, keep
  evidence, and ideally have a second person code a sample.
- **No causal inference.** A before-and-after comparison cannot separate your change from
  everything else that changed in the meantime.
- **Not a quality measure.** Being recommended reflects what a system retrieved and generated. It
  says nothing about competence or quality.
