# Changelog

All notable changes are recorded here. The project follows [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-14

First release.

### Added

- `init`, `sheet`, `validate`, `score` and `compare` commands.
- TOML experiment configuration and a CSV observation format (schema version 1).
- Validation with coded errors, warnings and information messages, including retry rules that
  stop retries from inflating trial counts.
- Metrics version 1: AI discovery rates over planned, delivered, completed and fully fulfilled
  denominators; query-level discovery; entity type and task fulfilment; list-length compliance;
  rank coverage, top-k and within-requested-shortlist rates; official website citation;
  information accuracy; coverage; organic search rates with depth eligibility.
- Checkpoint comparison on matched planned trials, with compatibility flags and percentage-point
  changes.
- Deterministic Markdown and JSON reports that exclude notes, evidence references, timestamps
  and local paths.
- Prompt packs for people, products and businesses.
- A fully synthetic example with golden outputs.
- MIT licence.

### Security

- No external network access, no runtime dependencies and no automated querying.
- `init`, `sheet`, `score` and `compare` never overwrite an existing file without `--force`, and
  never write over their own inputs.
- Query wording and cohort attributes that could be read as spreadsheet formulas are rejected.
- User-supplied text in Markdown reports is escaped, including raw HTML, links and table pipes.
- `compare` rejects truncated or hand-edited score reports instead of comparing them.
