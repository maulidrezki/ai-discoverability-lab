# Contributing

Thanks for taking a look at this project. I want to keep it small, accessible and easy to
understand. If you would like to contribute, the guidelines below explain how the project is
maintained and how changes are reviewed.

## Ground rules

- **No real data.** Examples, fixtures and tests must be synthetic. Use reserved `.example`
  domains and invented names. Never commit real responses, screenshots, account details or other
  people's names.
- **No automated querying.** The toolkit measures what people collect by hand. Pull requests that
  add scraping or platform automation will not be accepted.
- **No runtime dependencies.** The package uses the Python standard library only. Development tools
  (pytest, Ruff) are fine.
- **Metric changes need care.** If you change how a metric is calculated, update
  `docs/methodology.md`, bump `METRICS_VERSION` in `schema.py` when results would change, and
  regenerate the golden outputs in `examples/synthetic-person/expected/`.

## Development setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

If you change report output on purpose, regenerate the golden files and review the diff:

```bash
discoverability-lab score examples/synthetic-person/baseline.toml examples/synthetic-person/baseline.csv -o examples/synthetic-person/expected/baseline --force
discoverability-lab score examples/synthetic-person/followup.toml examples/synthetic-person/followup.csv -o examples/synthetic-person/expected/followup --force
discoverability-lab compare examples/synthetic-person/expected/baseline.json examples/synthetic-person/expected/followup.json -o examples/synthetic-person/expected/comparison --force
```

## Pull requests

Keep changes focused, add tests for new behaviour, and describe any change to metrics or the data
schema in `CHANGELOG.md`. By contributing, you agree that your contributions are licensed under
the project's [MIT License](LICENSE).
