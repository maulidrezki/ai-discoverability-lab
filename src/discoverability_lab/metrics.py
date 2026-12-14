"""Metric definitions.

Every rate is built with :meth:`Rate.of`, which counts the numerator by filtering the
denominator set. A numerator is therefore always a subset of its denominator and no
rate can exceed 100%. Zero denominators produce an undefined rate, never 0%.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from discoverability_lab import schema

Trial = dict  # a coded trial record, as stored in score JSON

BASIS_LABELS = {
    "planned_trials": "planned trials",
    "delivered_responses": "delivered responses (completed + refusals)",
    "completed_responses": "substantive completed responses",
    "fully_fulfilled_responses": "fully fulfilled responses",
    "identified_responses": "responses identifying the target",
    "identified_assessed_responses": "identifying responses with assessed accuracy",
    "completed_list_responses": "completed responses with a returned list",
    "planned_queries": "planned queries",
    "queries_with_delivered_response": "queries with at least one delivered response",
    "completed_observations": "completed search observations",
    "eligible_observations": "completed observations deep enough to decide top-k",
}


@dataclass(frozen=True)
class Rate:
    numerator: int
    denominator: int
    basis: str

    def __post_init__(self) -> None:
        if not 0 <= self.numerator <= self.denominator:
            raise ValueError(f"invalid rate {self.numerator}/{self.denominator} ({self.basis})")
        if self.basis not in BASIS_LABELS:
            raise ValueError(f"unknown denominator basis {self.basis!r}")

    @classmethod
    def of(cls, items: Iterable, predicate: Callable[[object], bool], basis: str) -> Rate:
        items = list(items)
        return cls(sum(1 for item in items if predicate(item)), len(items), basis)

    @property
    def value(self) -> float | None:
        return None if self.denominator == 0 else self.numerator / self.denominator

    def to_dict(self) -> dict:
        out = {
            "numerator": self.numerator,
            "denominator": self.denominator,
            "denominator_basis": self.basis,
            "value": None if self.value is None else round(self.value, 6),
        }
        if self.value is None:
            out["undefined_reason"] = "zero_denominator"
        return out


def format_rate(rate: dict) -> str:
    """Render a serialised rate as ``42.9% (3/7)`` or ``n/a (0/0)``."""
    if rate["value"] is None:
        return f"n/a ({rate['numerator']}/{rate['denominator']})"
    return f"{rate['value'] * 100:.1f}% ({rate['numerator']}/{rate['denominator']})"


# --- predicates ----------------------------------------------------------------


def _identified(t: Trial) -> bool:
    return t["status"] == "completed" and t["target_identified"] is True


def _ranked(t: Trial) -> bool:
    return _identified(t) and t["target_position"] is not None


def _ranked_within(k: int) -> Callable[[Trial], bool]:
    return lambda t: _ranked(t) and t["target_position"] <= k


def _status(*statuses: str) -> Callable[[Trial], bool]:
    return lambda t: t["status"] in statuses


def _rates(mapping: dict) -> dict:
    return {
        key: (value.to_dict() if isinstance(value, Rate) else _rates(value))
        for key, value in mapping.items()
    }


# --- AI recommendation metrics -------------------------------------------------------


def ai_metrics(trials: list[Trial], thresholds: Iterable[int]) -> dict:
    """Metrics for one AI segment (cohort × category × requested list length)."""
    planned = list(trials)
    delivered = [t for t in planned if t["status"] in schema.DELIVERED_STATUSES]
    completed = [t for t in planned if t["status"] == "completed"]
    full = [t for t in completed if t["task_fulfilment"] == "full"]
    identified = [t for t in completed if _identified(t)]
    assessed = [t for t in identified if t["accuracy"] in schema.ASSESSED_ACCURACY]
    requested_lengths = {t["requested_list_length"] for t in planned}
    requested = requested_lengths.pop() if len(requested_lengths) == 1 else None

    by_query: dict[str, list[Trial]] = {}
    for t in planned:
        by_query.setdefault(t["query_id"], []).append(t)
    query_groups = list(by_query.values())
    delivered_groups = [
        g for g in query_groups if any(t["status"] in schema.DELIVERED_STATUSES for t in g)
    ]

    def any_identified(group: list[Trial]) -> bool:
        return any(_identified(t) for t in group)

    counts = {
        "planned_trials": len(planned),
        "observed_trials": sum(1 for t in planned if t["status"] != "missing"),
        "missing_trials": sum(1 for t in planned if t["status"] == "missing"),
        "delivered_responses": len(delivered),
        "completed_responses": len(completed),
        "refusals": sum(1 for t in planned if t["status"] == "refusal"),
        "incomplete_responses": sum(1 for t in planned if t["status"] == "incomplete"),
        "technical_failures": sum(1 for t in planned if t["status"] == "technical_failure"),
        "retries": sum(t["retries"] for t in planned),
        "fully_fulfilled_responses": len(full),
        "partially_fulfilled_responses": sum(
            1 for t in completed if t["task_fulfilment"] == "partial"
        ),
        "identified_responses": len(identified),
        "ranked_identifications": sum(1 for t in identified if _ranked(t)),
        "unranked_identifications": sum(1 for t in identified if not _ranked(t)),
        "accuracy_not_assessed": sum(1 for t in identified if t["accuracy"] == "not_assessed"),
        "planned_queries": len(query_groups),
    }

    rates: dict = {
        "discovery": {
            "per_planned_trial": Rate.of(planned, _identified, "planned_trials"),
            "per_delivered_response": Rate.of(delivered, _identified, "delivered_responses"),
            "per_completed_response": Rate.of(completed, _identified, "completed_responses"),
            "per_fully_fulfilled_response": Rate.of(full, _identified, "fully_fulfilled_responses"),
        },
        "query_discovery": {
            "per_planned_query": Rate.of(query_groups, any_identified, "planned_queries"),
            "per_query_with_delivered_response": Rate.of(
                delivered_groups, any_identified, "queries_with_delivered_response"
            ),
        },
        "entity_type": {
            "correct": Rate.of(
                completed, lambda t: t["result_entity_type"] == "correct", "completed_responses"
            ),
            "mixed": Rate.of(
                completed, lambda t: t["result_entity_type"] == "mixed", "completed_responses"
            ),
            "correct_or_mixed": Rate.of(
                completed,
                lambda t: t["result_entity_type"] in ("correct", "mixed"),
                "completed_responses",
            ),
            "wrong": Rate.of(
                completed, lambda t: t["result_entity_type"] == "wrong", "completed_responses"
            ),
        },
        "task_fulfilment": {
            level: Rate.of(
                completed, lambda t, lv=level: t["task_fulfilment"] == lv, "completed_responses"
            )
            for level in schema.FULFILMENT
        },
        "website_citation": {
            "per_completed_response": Rate.of(
                completed, lambda t: t["official_website_cited"] is True, "completed_responses"
            ),
            "per_identified_response": Rate.of(
                identified, lambda t: t["official_website_cited"] is True, "identified_responses"
            ),
        },
        "accuracy": {
            level: Rate.of(
                assessed, lambda t, lv=level: t["accuracy"] == lv, "identified_assessed_responses"
            )
            for level in schema.ASSESSED_ACCURACY
        },
        "coverage": {
            "observed": Rate.of(planned, lambda t: t["status"] != "missing", "planned_trials"),
            "delivered": Rate.of(planned, _status(*schema.DELIVERED_STATUSES), "planned_trials"),
            "completed": Rate.of(planned, _status("completed"), "planned_trials"),
            "evidence": Rate.of(completed, lambda t: t["has_evidence"], "completed_responses"),
        },
    }

    if requested is not None:
        with_list = [t for t in completed if t["returned_list_length"] is not None]
        rates["list_length"] = {
            "exact": Rate.of(
                with_list,
                lambda t: t["returned_list_length"] == requested,
                "completed_list_responses",
            ),
            "longer": Rate.of(
                with_list,
                lambda t: t["returned_list_length"] > requested,
                "completed_list_responses",
            ),
            "shorter": Rate.of(
                with_list,
                lambda t: t["returned_list_length"] < requested,
                "completed_list_responses",
            ),
        }
        rates["rank_coverage"] = Rate.of(identified, _ranked, "identified_responses")
        rates["top_k"] = {
            str(k): {
                "per_completed_response": Rate.of(
                    completed, _ranked_within(k), "completed_responses"
                ),
                "per_fully_fulfilled_response": Rate.of(
                    full, _ranked_within(k), "fully_fulfilled_responses"
                ),
            }
            for k in sorted(thresholds)
            if k <= requested
        }
        rates["within_requested_shortlist"] = Rate.of(
            completed, _ranked_within(requested), "completed_responses"
        )

    return {"counts": counts, "rates": _rates(rates)}


# --- Organic search metrics ------------------------------------------------------------


def organic_metrics(trials: list[Trial], thresholds: Iterable[int]) -> dict:
    """Metrics for one organic segment. Positions count organic results only."""
    planned = list(trials)
    completed = [t for t in planned if t["status"] == "completed"]
    found = [t for t in completed if _identified(t)]
    positions = sorted(t["target_position"] for t in found if t["target_position"] is not None)

    def eligible_for(k: int) -> Callable[[Trial], bool]:
        # Absence within the first 5 results says nothing about the top 10.
        return lambda t: t["search_depth"] >= k or (_ranked(t) and t["target_position"] <= k)

    counts = {
        "planned_trials": len(planned),
        "observed_trials": sum(1 for t in planned if t["status"] != "missing"),
        "missing_trials": sum(1 for t in planned if t["status"] == "missing"),
        "completed_observations": len(completed),
        "results_unavailable": sum(
            1 for t in planned if t["status"] in ("incomplete", "technical_failure")
        ),
        "found_within_depth": len(found),
        "not_found_within_depth": len(completed) - len(found),
        "retries": sum(t["retries"] for t in planned),
    }
    top_k = {}
    for k in sorted(thresholds):
        eligible = [t for t in completed if eligible_for(k)(t)]
        top_k[str(k)] = {
            "per_eligible_observation": Rate.of(
                eligible, _ranked_within(k), "eligible_observations"
            ),
            "eligibility_coverage": Rate.of(completed, eligible_for(k), "completed_observations"),
        }
    rates = {
        "found": {
            "per_completed_observation": Rate.of(completed, _identified, "completed_observations"),
            "per_planned_trial": Rate.of(planned, _identified, "planned_trials"),
        },
        "top_k": top_k,
        "coverage": {
            "observed": Rate.of(planned, lambda t: t["status"] != "missing", "planned_trials"),
            "completed": Rate.of(planned, _status("completed"), "planned_trials"),
            "evidence": Rate.of(completed, lambda t: t["has_evidence"], "completed_observations"),
        },
    }
    return {
        "counts": counts,
        "rates": _rates(rates),
        "positions": {
            "best": positions[0] if positions else None,
            "median": statistics.median(positions) if positions else None,
            "search_depths": sorted({t["search_depth"] for t in completed}),
        },
    }
