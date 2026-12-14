"""Resolving attempts into canonical trials and building the score report."""

from __future__ import annotations

from collections import defaultdict

from discoverability_lab import __version__, schema
from discoverability_lab.config import Config
from discoverability_lab.metrics import ai_metrics, organic_metrics
from discoverability_lab.records import Attempt, RawTable
from discoverability_lab.validation import ValidationResult

TRIAL_FIELDS = (
    "result_entity_type",
    "task_fulfilment",
    "returned_list_length",
    "search_depth",
    "target_identified",
    "target_position",
    "official_website_cited",
    "accuracy",
)


def resolve_trials(config: Config, attempts: list[Attempt], checkpoint_id: str) -> list[dict]:
    """One coded record per planned trial.

    The canonical outcome is the highest-numbered attempt. Earlier attempts count as
    retries, never as extra trials. Planned trials with no attempt are ``missing``.
    """
    by_key: dict[tuple, list[Attempt]] = defaultdict(list)
    for a in attempts:
        if a.checkpoint_id == checkpoint_id:
            by_key[a.trial_key].append(a)

    trials = []
    for key in config.planned_trials(checkpoint_id):
        query = config.query(key.query_id)
        record = {
            "checkpoint_id": key.checkpoint_id,
            "query_id": key.query_id,
            "cohort_id": key.cohort_id,
            "trial_id": key.trial_id,
            "surface": query.surface,
            "category": query.category,
            "requested_list_length": query.requested_list_length,
        }
        found = sorted(
            by_key.get((key.checkpoint_id, key.query_id, key.cohort_id, key.trial_id), []),
            key=lambda a: a.attempt,
        )
        if not found:
            record.update({"status": "missing", "attempts": 0, "retries": 0})
            record.update({f: None for f in TRIAL_FIELDS})
            record["has_evidence"] = False
        else:
            final = found[-1]
            record.update(
                {"status": final.response_status, "attempts": len(found), "retries": len(found) - 1}
            )
            record.update({f: getattr(final, f) for f in TRIAL_FIELDS})
            record["has_evidence"] = final.has_evidence
        trials.append(record)
    return trials


def build_segments(
    trials: list[dict], cohort_order: list[str], thresholds: tuple[int, ...]
) -> tuple[list[dict], list[dict]]:
    """Group trials into AI and organic segments. Cohorts are never pooled."""
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for t in trials:
        requested = t["requested_list_length"] if t["surface"] == "ai" else None
        groups[(t["surface"], t["cohort_id"], t["category"], requested)].append(t)

    def order(key: tuple):
        surface, cohort_id, category, requested = key
        cohort_rank = cohort_order.index(cohort_id) if cohort_id in cohort_order else 999
        return (
            cohort_rank,
            cohort_id,
            schema.CATEGORIES.index(category),
            -1 if requested is None else requested,
        )

    ai, organic = [], []
    for key in sorted(groups, key=order):
        surface, cohort_id, category, requested = key
        items = groups[key]
        segment = {
            "cohort_id": cohort_id,
            "category": category,
            "requested_list_length": requested,
            "query_ids": sorted({t["query_id"] for t in items}),
        }
        if surface == "ai":
            segment.update(ai_metrics(items, thresholds))
            ai.append(segment)
        else:
            segment.update(organic_metrics(items, thresholds))
            organic.append(segment)
    return ai, organic


def score(
    config: Config,
    table: RawTable,
    validation: ValidationResult,
    checkpoint_id: str,
) -> dict:
    trials = resolve_trials(config, validation.attempts, checkpoint_id)
    ai, organic = build_segments(trials, [c.id for c in config.cohorts], config.rank_thresholds)
    checkpoint = config.checkpoint(checkpoint_id)
    return {
        "report_type": "score",
        "tool": {"name": "ai-discoverability-lab", "version": __version__},
        "schema_version": schema.SCHEMA_VERSION,
        "metrics_version": schema.METRICS_VERSION,
        "synthetic": config.synthetic,
        "experiment": {"id": config.experiment_id, "title": config.title},
        "target": config.target.fingerprint(),
        "checkpoint": {"id": checkpoint.id, "date": checkpoint.date, "label": checkpoint.label},
        "inputs": {
            "config": {"file": config.source_name, "sha256": config.source_sha256},
            "observations": {"file": table.name, "sha256": table.sha256},
        },
        "plan": {
            "trials_per_query": config.trials_per_query,
            "rank_thresholds": list(config.rank_thresholds),
        },
        "cohorts": [{"id": c.id, **c.attributes()} for c in config.cohorts],
        "queries": [
            {
                "id": q.id,
                "surface": q.surface,
                "category": q.category,
                "requested_list_length": q.requested_list_length,
                "trials": q.trials,
                "cohorts": [c.id for c in config.cohorts_for(q)],
                "text": q.text,
                "text_sha256": q.text_sha256,
            }
            for q in config.queries
        ],
        "validation": validation.summary(),
        "ai_segments": ai,
        "organic_segments": organic,
        "trials": trials,
        "disclaimer": schema.DISCLAIMER,
    }
