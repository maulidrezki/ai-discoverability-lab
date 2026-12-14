# Collecting observations

This folder was created by `discoverability-lab init`. It contains:

- `experiment.toml`: what you will measure (target, checkpoints, cohorts, queries, trials).
- `observations.csv`: an empty observation file with the required columns.
- `COLLECTING.md`: this guide.

## Workflow

1. Edit `experiment.toml`. Fill in the target, the checkpoints, one cohort per platform
   configuration, and the query wording. Leave no `{placeholder}` in any query.
2. Generate a collection sheet for a checkpoint. It has one row per planned trial:

   ```
   discoverability-lab sheet experiment.toml --checkpoint baseline -o baseline.csv
   ```

3. Run each query by hand, one trial at a time, each in a fresh session. Code the result
   in the matching row (see the coding rules below). Keep screenshots or saved text
   somewhere private and put only a short reference in `evidence_ref`.
4. Validate as you go, then score:

   ```
   discoverability-lab validate experiment.toml baseline.csv
   discoverability-lab score experiment.toml baseline.csv -o reports/baseline
   ```

5. After the follow-up checkpoint, compare the two score reports:

   ```
   discoverability-lab compare reports/baseline.json reports/followup.json -o reports/comparison
   ```

Rows you leave untouched are uncollected placeholders. They count as missing trials, not as
attempts.

## Coding rules (summary)

- `response_status`: `completed` (a substantive answer was delivered), `refusal` (the engine
  delivered a refusal), `incomplete` (cut off, or only partly captured) or `technical_failure`
  (an error, CAPTCHA or unavailable page).
- Retry only after `incomplete` or `technical_failure`. Add a new row with the same `trial_id`
  and the next `attempt` number. Never retry a completed response or a refusal.
- `result_entity_type`: `correct` if the response lists the kind of entity you asked for,
  `mixed` if it is partly the right kind, and `wrong` if it is not (for example job
  vacancies instead of named people).
- `task_fulfilment`: `full` (the correct entity type, the request satisfied and, for a list,
  at least the requested number of relevant items), `partial` (relevant but falls short) or
  `none` (wrong entity type, or the request not addressed). The full rubric is in
  `docs/methodology.md` in the AI Discoverability Lab repository.
- `returned_list_length`: how many items were actually listed, whatever the requested length.
- `target_position`: the target's position in the returned list. Leave it blank if the target is
  mentioned but not ranked (for example only in the prose).
- Organic search: count organic results only. Skip ads, sponsored results and AI overview
  blocks. Record `search_depth`, the number of organic results you inspected.
- Never paste response text, other people's names, account details or credentials into the
  CSV. The `notes` column is for your private use and never appears in reports.
