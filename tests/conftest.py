"""Shared fixtures. All test data is synthetic."""

from __future__ import annotations

from pathlib import Path

import pytest

from discoverability_lab import schema
from discoverability_lab.config import load_config
from discoverability_lab.records import read_observations, write_csv
from discoverability_lab.scoring import score
from discoverability_lab.validation import validate

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "synthetic-person"

BASE_TOML = """
schema_version = 1

[experiment]
id = "test-exp"
title = "Test experiment"
synthetic = true

[target]
name = "Test Target"
type = "person"
official_website = "https://www.target.example/home"
official_domains = ["blog.example"]
aliases = ["T. Target"]

[[checkpoints]]
id = "cp1"
date = 2027-01-01

[[checkpoints]]
id = "cp2"
date = 2027-02-01

[plan]
trials_per_query = 3
rank_thresholds = [3, 5, 10, 20]

[[cohorts]]
id = "ai-anon"
surface = "ai"
platform = "Assistant X"
model = "model-x"
search_mode = "web"
authentication = "unauthenticated"
personalisation = "off"
geography = "AU-VIC"

[[cohorts]]
id = "ai-auth"
surface = "ai"
platform = "Assistant X"
model = "model-x"
search_mode = "web"
authentication = "authenticated"
personalisation = "on"
geography = "AU-VIC"

[[cohorts]]
id = "org"
surface = "organic"
platform = "Engine Y"
model = "not applicable"
search_mode = "organic"
authentication = "unauthenticated"
personalisation = "off"
geography = "AU-VIC"

[[queries]]
id = "L5"
surface = "ai"
category = "unbranded"
text = "List 5 people."
requested_list_length = 5

[[queries]]
id = "OPEN"
surface = "ai"
category = "branded"
text = "Who is Test Target?"

[[queries]]
id = "S1"
surface = "organic"
category = "branded"
text = "Test Target"
"""


class Lab:
    """Builds configs and observation rows for tests."""

    def __init__(self, tmp: Path, toml: str = BASE_TOML):
        self.tmp = tmp
        self.config_path = tmp / "experiment.toml"
        self.config_path.write_text(toml, encoding="utf-8")
        self.config = load_config(self.config_path)
        self.counter = 0

    def row(
        self,
        query_id: str,
        cohort_id: str,
        trial: int = 1,
        attempt: int = 1,
        status: str = "completed",
        checkpoint: str = "cp1",
        **outcome,
    ) -> dict:
        q = self.config.query(query_id)
        c = self.config.cohort(cohort_id)
        self.counter += 1
        row = {
            "experiment_id": self.config.experiment_id,
            "checkpoint_id": checkpoint,
            "query_id": query_id,
            "cohort_id": cohort_id,
            "trial_id": str(trial),
            "attempt": str(attempt),
            "timestamp": f"2027-01-01T10:{self.counter % 60:02d}:00+11:00",
            "query_text": q.text,
            "query_category": q.category,
            "requested_list_length": ""
            if q.requested_list_length is None
            else str(q.requested_list_length),
            "response_status": status,
            "evidence_ref": f"ev-{self.counter}",
        }
        row.update({a: getattr(c, a) for a in schema.COHORT_ATTRIBUTES})
        if status == "completed":
            if q.surface == "ai":
                row.update(
                    {
                        "result_entity_type": "correct",
                        "task_fulfilment": "full",
                        "returned_list_length": ""
                        if q.requested_list_length is None
                        else str(q.requested_list_length),
                        "target_identified": "no",
                        "official_website_cited": "no",
                    }
                )
            else:
                row.update({"search_depth": "10", "target_identified": "no"})
        row.update({k: str(v) for k, v in outcome.items()})
        return row

    def write(self, rows: list[dict], name: str = "obs.csv") -> Path:
        path = self.tmp / name
        with path.open("w", encoding="utf-8", newline="") as fh:
            write_csv(rows, fh)
        return path

    def validate(self, rows: list[dict]):
        return validate(self.config, read_observations(self.write(rows)))

    def score(self, rows: list[dict], checkpoint: str = "cp1") -> dict:
        table = read_observations(self.write(rows))
        result = validate(self.config, table)
        assert result.errors == 0, [i.format() for i in result.issues]
        return score(self.config, table, result, checkpoint)


@pytest.fixture
def lab(tmp_path: Path) -> Lab:
    return Lab(tmp_path)


def codes(result) -> list[str]:
    return [i.code for i in result.issues]


def segment(report: dict, cohort: str, category: str, requested=None, organic=False) -> dict:
    key = "organic_segments" if organic else "ai_segments"
    for s in report[key]:
        if (s["cohort_id"], s["category"], s["requested_list_length"]) == (
            cohort,
            category,
            requested,
        ):
            return s
    raise AssertionError(f"segment {cohort}/{category}/{requested} not found")
