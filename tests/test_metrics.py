import random

import pytest

from discoverability_lab import schema
from discoverability_lab.metrics import Rate, ai_metrics, format_rate, organic_metrics

THRESHOLDS = (3, 5, 10, 20)


def trial(
    status="completed",
    requested=5,
    entity="correct",
    fulfil="full",
    returned=5,
    identified=False,
    position=None,
    cited=False,
    accuracy=None,
    evidence=True,
    query="Q1",
    depth=None,
    retries=0,
):
    completed = status == "completed"
    return {
        "query_id": query,
        "status": status,
        "requested_list_length": requested,
        "result_entity_type": entity if completed else None,
        "task_fulfilment": fulfil if completed else None,
        "returned_list_length": returned if completed else None,
        "search_depth": depth if completed else None,
        "target_identified": identified if completed else None,
        "target_position": position,
        "official_website_cited": cited if completed else None,
        "accuracy": accuracy,
        "has_evidence": evidence,
        "retries": retries,
    }


def value(metrics, path):
    node = metrics["rates"]
    for part in path.split("."):
        node = node[part]
    return node["numerator"], node["denominator"]


def test_rate_rejects_impossible_values():
    with pytest.raises(ValueError):
        Rate(3, 2, "planned_trials")
    with pytest.raises(ValueError):
        Rate(-1, 2, "planned_trials")
    with pytest.raises(ValueError):
        Rate(1, 2, "made_up_basis")


def test_zero_denominator_is_undefined_not_zero():
    rate = Rate(0, 0, "completed_responses").to_dict()
    assert rate["value"] is None and rate["undefined_reason"] == "zero_denominator"
    assert format_rate(rate) == "n/a (0/0)"
    assert format_rate(Rate(0, 4, "planned_trials").to_dict()) == "0.0% (0/4)"
    assert format_rate(Rate(1, 3, "planned_trials").to_dict()) == "33.3% (1/3)"


def test_discovery_denominators_keep_refusals_and_failures():
    trials = [
        trial(identified=True, position=1, accuracy="accurate"),
        trial(),
        trial(status="refusal"),
        trial(status="incomplete"),
        trial(status="technical_failure"),
        trial(status="missing"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "discovery.per_planned_trial") == (1, 6)
    assert value(m, "discovery.per_delivered_response") == (1, 3)
    assert value(m, "discovery.per_completed_response") == (1, 2)
    assert value(m, "discovery.per_fully_fulfilled_response") == (1, 2)
    c = m["counts"]
    assert (c["planned_trials"], c["observed_trials"], c["missing_trials"]) == (6, 5, 1)
    assert (c["delivered_responses"], c["completed_responses"], c["refusals"]) == (3, 2, 1)
    assert (c["incomplete_responses"], c["technical_failures"]) == (1, 1)
    assert value(m, "coverage.completed") == (2, 6)


def test_all_refusals_give_undefined_completed_rate_and_zero_planned_rate():
    m = ai_metrics([trial(status="refusal"), trial(status="refusal")], THRESHOLDS)
    assert m["rates"]["discovery"]["per_completed_response"]["value"] is None
    assert value(m, "discovery.per_planned_trial") == (0, 2)


def test_task_fulfilment_is_separate_from_completion_and_entity_type():
    trials = [
        trial(entity="correct", fulfil="partial", returned=3, requested=20),  # 3 people for 20
        trial(entity="wrong", fulfil="none", returned=20, requested=20),  # 20 vacancies
        trial(entity="mixed", fulfil="partial", returned=20, requested=20),
        trial(entity="correct", fulfil="full", returned=20, requested=20),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "entity_type.correct") == (2, 4)
    assert value(m, "entity_type.mixed") == (1, 4)
    assert value(m, "entity_type.correct_or_mixed") == (3, 4)
    assert value(m, "entity_type.wrong") == (1, 4)
    assert value(m, "task_fulfilment.full") == (1, 4)
    assert value(m, "task_fulfilment.partial") == (2, 4)
    assert value(m, "list_length.exact") == (3, 4)
    assert value(m, "list_length.shorter") == (1, 4)


def test_top_k_only_for_k_up_to_requested_length():
    m5 = ai_metrics([trial(requested=5)], THRESHOLDS)
    assert set(m5["rates"]["top_k"]) == {"3", "5"}
    m20 = ai_metrics([trial(requested=20, returned=20)], THRESHOLDS)
    assert set(m20["rates"]["top_k"]) == {"3", "5", "10", "20"}
    open_m = ai_metrics([trial(requested=None, returned=None)], THRESHOLDS)
    for key in ("top_k", "list_length", "rank_coverage", "within_requested_shortlist"):
        assert key not in open_m["rates"]


def test_fifth_of_twenty_is_not_within_a_requested_five():
    m = ai_metrics(
        [trial(requested=5, returned=20, identified=True, position=12, accuracy="accurate")],
        THRESHOLDS,
    )
    assert value(m, "within_requested_shortlist") == (0, 1)
    assert value(m, "top_k.5.per_completed_response") == (0, 1)
    assert value(m, "discovery.per_completed_response") == (1, 1)


def test_unranked_mentions_never_count_as_top_k():
    trials = [
        trial(identified=True, position=None, accuracy="accurate"),
        trial(identified=True, position=2, accuracy="accurate"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "top_k.3.per_completed_response") == (1, 2)
    assert value(m, "rank_coverage") == (1, 2)
    assert m["counts"]["unranked_identifications"] == 1


def test_top_k_over_full_fulfilment_counts_only_fully_fulfilled():
    trials = [
        trial(fulfil="partial", identified=True, position=1, accuracy="accurate"),
        trial(fulfil="full", identified=True, position=2, accuracy="accurate"),
        trial(fulfil="full"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "top_k.3.per_fully_fulfilled_response") == (1, 2)
    assert value(m, "top_k.3.per_completed_response") == (2, 3)


def test_conditional_citation_uses_the_intersection():
    trials = [
        trial(identified=False, cited=True),  # cites site but does not identify target
        trial(identified=True, cited=False, accuracy="accurate"),
        trial(identified=True, cited=True, accuracy="accurate"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "website_citation.per_completed_response") == (2, 3)
    assert value(m, "website_citation.per_identified_response") == (1, 2)


def test_accuracy_excludes_not_assessed():
    trials = [
        trial(identified=True, accuracy="accurate"),
        trial(identified=True, accuracy="inaccurate"),
        trial(identified=True, accuracy="not_assessed"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "accuracy.accurate") == (1, 2)
    assert m["counts"]["accuracy_not_assessed"] == 1


def test_query_level_discovery():
    trials = [
        trial(query="Q1", identified=True, position=1, accuracy="accurate"),
        trial(query="Q1"),
        trial(query="Q2", status="refusal"),
        trial(query="Q3", status="technical_failure"),
    ]
    m = ai_metrics(trials, THRESHOLDS)
    assert value(m, "query_discovery.per_planned_query") == (1, 3)
    assert value(m, "query_discovery.per_query_with_delivered_response") == (1, 2)


def test_organic_depth_eligibility():
    trials = [
        trial(requested=None, returned=None, depth=5),  # not found in top 5
        trial(requested=None, returned=None, depth=10, identified=True, position=8),
        trial(requested=None, returned=None, depth=5, identified=True, position=2),
        trial(status="technical_failure", requested=None),
        trial(status="missing", requested=None),
    ]
    m = organic_metrics(trials, THRESHOLDS)
    assert value(m, "found.per_completed_observation") == (2, 3)
    assert value(m, "found.per_planned_trial") == (2, 5)
    # Top 5: all three completed observations are deep enough.
    assert value(m, "top_k.5.per_eligible_observation") == (1, 3)
    # Top 10: absence within 5 results does not decide the top 10, but finding the
    # site at position 2 does.
    assert value(m, "top_k.10.per_eligible_observation") == (2, 2)
    assert value(m, "top_k.10.eligibility_coverage") == (2, 3)
    assert value(m, "top_k.20.per_eligible_observation") == (2, 2)
    assert m["counts"]["results_unavailable"] == 1
    assert m["positions"] == {"best": 2, "median": 5.0, "search_depths": [5, 10]}


def test_no_rate_can_exceed_its_denominator():
    rng = random.Random(20261215)
    for _ in range(300):
        trials = []
        for _ in range(rng.randint(0, 12)):
            status = rng.choice(schema.RESPONSE_STATUSES + ("missing",))
            requested = rng.choice([None, 3, 5, 20])
            returned = None if requested is None else rng.randint(0, 25)
            identified = rng.random() < 0.5
            position = (
                rng.randint(1, returned) if identified and returned and rng.random() < 0.7 else None
            )
            trials.append(
                trial(
                    status=status,
                    requested=requested,
                    returned=returned,
                    entity=rng.choice(schema.ENTITY_TYPES),
                    fulfil=rng.choice(schema.FULFILMENT),
                    identified=identified,
                    position=position,
                    cited=rng.random() < 0.5,
                    accuracy=rng.choice(schema.ACCURACY) if identified else None,
                    query=rng.choice("ABC"),
                    depth=rng.randint(1, 20),
                )
            )
        for metrics in (ai_metrics(trials, THRESHOLDS), organic_metrics(trials, THRESHOLDS)):
            stack = [metrics["rates"]]
            while stack:
                node = stack.pop()
                for v in node.values():
                    if isinstance(v, dict) and "denominator_basis" in v:
                        assert 0 <= v["numerator"] <= v["denominator"]
                        assert v["value"] is None or 0 <= v["value"] <= 1
                    elif isinstance(v, dict):
                        stack.append(v)
