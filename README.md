# AI Discoverability Lab

I started this project with a question about my own website. If someone searched for a Product
Manager with my experience, without knowing my name, would AI be able to find me?

The early results were encouraging, but they weren't always consistent. I wanted to understand
how often I appeared, what information was presented about me and whether AI referenced my
website.

I realised that the same questions apply to products, businesses and organisations.

That experiment became AI Discoverability Lab.

**Status:** v0.1.0. Observations are collected manually, while the toolkit validates, scores and
compares the results offline.

## Why I built this

During my initial experiments, I noticed several things:

- The same question can produce different answers across platforms, accounts and days.
- An AI assistant can return job vacancies when asked to recommend people.
- Finding someone by name is different from discovering them through their expertise.
- Ranking on Google and appearing in AI recommendations are two different outcomes.

Another important measurement consideration is that appearing fifth in a list of 20 is different
from being selected in a shortlist of five.

I needed a way to measure these differences consistently rather than relying on individual search
results.

The methodology is simple. Define your questions, run the searches, record the observations and
compare the results over time.

I built the toolkit so that others could repeat the same process for their own experiments,
whether they are researching a person, a product or a business.

## Measurement, not optimisation

The first version focuses on measurement, not automation.

It helps you understand how frequently a person, product or business appears, where it is
positioned, whether the information is accurate and which sources are referenced.

It runs locally and requires no paid APIs. It does not attempt to influence search rankings or
guarantee better visibility.

- It does not query any platform, scrape anything or call any API. You run the queries yourself.
- It does not measure anyone's competence or quality.
- It does not guarantee or predict future recommendations or rankings.
- It does not prove that a change you made caused an improvement. A comparison shows what changed
  between two checkpoints, not why.

## Who it is for

I built it around my own case, a professional checking whether AI discovers them through
their experience. The same questions apply well beyond that.

| You are | You might ask |
|---|---|
| A professional or consultant | When someone asks an assistant for specialists in my field and city, am I named? Is what it says about me accurate? |
| A small business | Do assistants recommend my business for local, unbranded questions, and do they link to my website? |
| A startup or product team | Is our product listed when people ask for tools in our category? Does it appear in a top 3, or only in longer lists? |
| An organisation or agency | How consistent are results across platforms, signed-in and logged-out sessions, and before and after a website or content change? |

## How it works

```
1. init       create an experiment from a prompt pack (person, product or business)
2. edit       review the target, checkpoints, cohorts and the exact query wording
3. sheet      generate a collection sheet: one row per planned trial
4. collect    run each query by hand and code the answer in its row
5. validate   check every row against the plan and the coding rules
6. score      produce a JSON and Markdown report for the checkpoint
7. compare    after a later checkpoint, compare the two on matched trials
```

There are three principles behind the methodology:

- **Cohorts are never pooled.** A cohort is one way of using a platform: platform, model, search
  mode, signed in or not, personalisation and location. A signed-in session may be personalised,
  so it is a different cohort from a logged-out session on the same platform.
- **Trials are planned in advance.** Each query is run a fixed number of times in each cohort.
  Retrying a failed capture is allowed, but a retry never counts as an extra trial, and you cannot
  re-run a completed answer until the target appears.
- **Nothing is silently dropped.** Missing trials, refusals and failures stay in the planned-trial
  denominators, so a gap in your collection can never make results look better.

## Quick start

Requires Python 3.11 or later. There are no runtime dependencies. Check with
`python3 --version`. If it is older, install a newer Python and use it by name in the third
line, for example `python3.12 -m venv .venv`.

```bash
git clone https://github.com/maulidrezki/ai-discoverability-lab.git
cd ai-discoverability-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run the synthetic example. It uses a fictional person and fictional platforms:

```bash
discoverability-lab validate examples/synthetic-person/baseline.toml examples/synthetic-person/baseline.csv
discoverability-lab score examples/synthetic-person/baseline.toml examples/synthetic-person/baseline.csv -o reports/baseline
discoverability-lab score examples/synthetic-person/followup.toml examples/synthetic-person/followup.csv -o reports/followup
discoverability-lab compare reports/baseline.json reports/followup.json -o reports/comparison
```

Open `reports/baseline.md` and `reports/comparison.md`. The outputs are identical to the
committed files in [`examples/synthetic-person/expected/`](examples/synthetic-person/expected/).
The commands never overwrite existing files: to run them again, delete `reports/` or add
`--force`.

## Measuring your own discoverability

### 1. Design the experiment

```bash
discoverability-lab init my-experiment --type person --name "Your Name" \
  --website https://your-site.example \
  --set role_plural="landscape architects" --set location=Melbourne \
  --set specialism="native garden design" --sizes 5,20
```

This writes `my-experiment/experiment.toml`, an empty `observations.csv` and a short
`COLLECTING.md` guide. Open `experiment.toml` and check:

- The **target**: name, official website, any other official domains and aliases.
- The **checkpoints**: for example a baseline now and a follow-up in four weeks.
- The **cohorts**: which platforms you will use, and whether signed in or logged out. Use
  descriptive labels such as `assistant-a-logged-out`, never account names or email addresses.
- The **queries**: unbranded queries (describing a need) come first, then branded queries (naming
  the target), then organic search queries. Shortlist prompts are expanded into one query per
  size, for example a top 5 and a top 20.
- The **number of trials** per query. Three or more gives a fairer picture than one.

Decide all of this before collecting. Changing a query's wording later makes it a different
query, and `compare` will leave it out.

### 2. Collect observations by hand

```bash
discoverability-lab sheet my-experiment/experiment.toml --checkpoint baseline -o my-experiment/baseline.csv
```

The sheet has one row per planned trial, with the identity and cohort columns already filled
in. For each row:

1. Open a fresh conversation (or a fresh search) in the cohort's platform and settings.
2. Paste the query text exactly as written.
3. Save evidence privately (a screenshot or saved text) and put a short reference in
   `evidence_ref`.
4. Fill in `timestamp` and `response_status`, then code the outcome: entity type, task
   fulfilment, list length, whether the target was identified and at what position, website
   citation and accuracy. For organic search, record how many results you inspected.

Leave rows you have not collected blank: they count as missing, not as failures. If a capture
fails or is cut off, add a new row for the same trial with `attempt` increased by one. The full
coding rules, with examples, are in [docs/methodology.md](docs/methodology.md#4-coding-guide).
Every column is described in [docs/data-dictionary.md](docs/data-dictionary.md).

### 3. Validate and score

```bash
discoverability-lab validate my-experiment/experiment.toml my-experiment/baseline.csv
discoverability-lab score my-experiment/experiment.toml my-experiment/baseline.csv -o my-experiment/reports/baseline
```

`validate` lists every problem with a code and a line number, for example a position larger than
the list, or a retry after a completed answer. `score` refuses to run until the errors are fixed.

### 4. Compare checkpoints

Collect the follow-up checkpoint the same way, with the same plan, then score it and compare:

```bash
discoverability-lab sheet my-experiment/experiment.toml --checkpoint followup -o my-experiment/followup.csv
# ... collect and code the follow-up observations, then:
discoverability-lab validate my-experiment/experiment.toml my-experiment/followup.csv
discoverability-lab score my-experiment/experiment.toml my-experiment/followup.csv -o my-experiment/reports/followup
discoverability-lab compare my-experiment/reports/baseline.json my-experiment/reports/followup.json -o my-experiment/reports/comparison
```

Only trials planned identically in both checkpoints are compared. Anything that changed between
them (wording, model, sign-in state, search depth) is flagged and left out, and the report says
so.

Keep your real observations, evidence and reports out of any public repository. The safest
place for an experiment folder is outside your clone. Inside it, `.gitignore` already excludes
`my-experiment/`, `evidence/`, `private/`, `reports/` and `*.local.*`.

## Reading the results

Reports are grouped by cohort, by branded or unbranded, and by requested list length. Each rate
is shown as `percent (numerator/denominator)` with its denominator named, for example
`66.7% (2/3)` of completed responses.

| Metric | What it answers |
|---|---|
| AI discovery rate | How often the target was named. Per planned trial, per delivered response, per completed response and per fully fulfilled response |
| Query-level discovery rate | Share of queries where the target appeared at least once |
| Entity type and task fulfilment | Whether the answer listed the right kind of thing, and whether it fully did what was asked |
| Top-k and within requested shortlist | How often the target was ranked within 3, 5, 10 or 20, and within the length actually requested. Mentions without a position never count |
| Rank coverage | How many identifications had a position at all |
| Official website citation | How often the official website was cited, overall and when the target was identified |
| Information accuracy | Whether what was said about the target was accurate |
| Coverage | How many planned trials were observed, delivered and completed |
| Organic found and top-k | Where the official website ranked in organic results, counting only searches that looked deep enough |

Tips for reading them:

- **Start with the per-planned-trial rate.** It is the most conservative: missing and failed
  trials count against it. If it is much lower than the per-completed rate, many trials were
  missing, refused or failed.
- **Look at the denominator before the percentage.** `100.0% (1/1)` is one observation, not a
  trend. `n/a (0/0)` means nothing was eligible. It is not 0%.
- **Compare like with like.** Unbranded discovery is the hard and interesting number. Branded
  discovery mostly tells you whether the systems know who the target is.
- **Treat changes as signals, not proof.** A comparison shows percentage-point changes between
  matched trials. Models, indexes and the rest of the web change too.

## Limitations

- **Small samples.** A few trials per query describe what happened in those trials. They are not
  a population estimate.
- **Variability.** Generative answers vary between runs, and platforms change without notice.
- **Personalisation and context.** Signed-in accounts, history, location, language and time all
  affect results. Record them as cohort attributes, prefer logged-out sessions for a neutral
  view, and do not generalise beyond the cohorts you measured.
- **Coder judgement.** Entity type, fulfilment and accuracy need judgement. Follow the coding
  guide, keep evidence, and ideally have a second person check a sample.
- **No causal claims.** A before-and-after comparison cannot separate your change from everything
  else that changed.

See [docs/methodology.md](docs/methodology.md#8-limitations) for the full list.

## Command reference

| Command | Purpose |
|---|---|
| `discoverability-lab init DIR --type person\|product\|business` | Create `experiment.toml`, an empty `observations.csv` and a collection guide. Never overwrites files |
| `discoverability-lab sheet CONFIG --checkpoint ID [-o FILE] [--force]` | Write one placeholder row per planned trial |
| `discoverability-lab validate CONFIG DATA [--strict]` | Check every row against the configuration and the coding rules. `--strict` also fails on warnings |
| `discoverability-lab score CONFIG DATA [--checkpoint ID] [-o PREFIX] [--strict] [--force]` | Write `PREFIX.json` and `PREFIX.md` for one checkpoint. Stops on validation errors, and on warnings with `--strict` |
| `discoverability-lab compare BASE.json FOLLOWUP.json [-o PREFIX] [--force]` | Compare two checkpoints on matched planned trials |

Without `-o`, `sheet`, `score` and `compare` print to the terminal. With `-o`, they refuse to
replace an existing file unless you pass `--force`, and never write over their own input files.

Exit codes: `0` success, `1` validation or configuration errors, `2` usage or file errors, `3`
reports that cannot be compared (different target or incompatible versions).

## Project layout

```
src/discoverability_lab/   the package (config, validation, metrics, scoring, compare, reporting, CLI)
src/discoverability_lab/resources/prompts/   prompt packs for people, products and businesses
examples/synthetic-person/  a fully synthetic baseline and follow-up with golden outputs
docs/                       methodology and data dictionary
tests/                      unit, CLI, golden-output, offline and privacy tests
```

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Example data must be synthetic.

## Author

I'm [Maulid Rezki](https://maulidrezki.com), a Senior Product Manager and AI Product Builder.

I developed AI Discoverability Lab with ChatGPT assisting in research and methodology, and Claude
Code assisting in software development and testing.

I wanted to make the methodology available to anyone interested in understanding how
discoverability is changing.

Questions, feedback and contributions are welcome through GitHub.

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Maulid Rezki.
