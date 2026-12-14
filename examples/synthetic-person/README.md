# Synthetic example: a fictional landscape architect

> **SYNTHETIC DATA.** Everything in this folder is invented for demonstration and testing.
> "Jordan Example" is not a real person, "Assistant A", "Assistant B" and "Search Engine C" are
> not real platforms, and `jordanexample.example` uses a reserved domain that never resolves.
> No result here says anything about any real platform.

| File | Purpose |
|---|---|
| `baseline.toml`, `baseline.csv` | Baseline checkpoint configuration and coded observations |
| `followup.toml`, `followup.csv` | Follow-up checkpoint. Assistant B's model changed and query U02-n5 was reworded, on purpose |
| `expected/` | Golden outputs. `pytest` checks that the tool reproduces them byte for byte |

The data deliberately includes:

- successful identification, missed identification and unranked mentions
- inaccurate and partially accurate information
- official website citations, including a cited URL checked against the official domain
- a refusal, an incomplete response followed by a retry, and repeated technical failures
- a response listing job vacancies instead of people (`result_entity_type = wrong`)
- a 20-name answer to a top-5 request (identified at position 12, so not within the shortlist)
- only 8 names returned for a top-20 request (partial fulfilment)
- missing trials, and a delivered response with no evidence reference
- a signed-in cohort kept separate from a logged-out cohort
- organic search with different inspected depths (5 and 10 results)

Reproduce the outputs from the repository root:

```bash
discoverability-lab score examples/synthetic-person/baseline.toml examples/synthetic-person/baseline.csv -o reports/baseline
discoverability-lab score examples/synthetic-person/followup.toml examples/synthetic-person/followup.csv -o reports/followup
discoverability-lab compare reports/baseline.json reports/followup.json -o reports/comparison
diff -r reports examples/synthetic-person/expected
```
