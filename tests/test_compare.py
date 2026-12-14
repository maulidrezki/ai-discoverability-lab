import copy

import pytest

from conftest import BASE_TOML, Lab
from discoverability_lab.compare import IncompatibleReports, compare

META = {"file": "x.json", "sha256": "0" * 64}


def _hit(lab, query="L5", cohort="ai-anon", trial=1, checkpoint="cp1"):
    return lab.row(
        query,
        cohort,
        trial=trial,
        checkpoint=checkpoint,
        target_identified="yes",
        target_position=1,
        accuracy="accurate",
    )


@pytest.fixture
def pair(tmp_path):
    base_lab = Lab(tmp_path)
    base = base_lab.score([_hit(base_lab), base_lab.row("L5", "ai-anon", trial=2)])
    follow_lab = Lab(tmp_path)
    follow = follow_lab.score(
        [
            _hit(follow_lab, checkpoint="cp2"),
            _hit(follow_lab, trial=2, checkpoint="cp2"),
            follow_lab.row("L5", "ai-anon", trial=3, checkpoint="cp2", status="refusal"),
        ],
        checkpoint="cp2",
    )
    return base, follow


def _seg(report, cohort="ai-anon", category="unbranded", requested=5):
    return next(
        s
        for s in report["ai_segments"]
        if (s["cohort_id"], s["category"], s["requested_list_length"])
        == (cohort, category, requested)
    )


def test_matched_deltas_keep_missing_and_failed_trials(pair):
    base, follow = pair
    result = compare(base, follow, META, META)
    m = _seg(result)["metrics"]["discovery.per_planned_trial"]
    # Baseline: 1 of 3 planned (trial 3 missing). Follow-up: 2 of 3 (trial 3 refused).
    assert (m["baseline"]["numerator"], m["baseline"]["denominator"]) == (1, 3)
    assert (m["followup"]["numerator"], m["followup"]["denominator"]) == (2, 3)
    assert m["delta_pp"] == pytest.approx(33.33, abs=0.01)
    assert result["matching"]["matched_planned_trials"] == 15
    assert result["matching"]["baseline_missing_in_matched"] == 13
    assert result["compatibility"]["flags"] == []


def test_undefined_rates_give_null_delta(pair):
    base, follow = pair
    result = compare(base, follow, META, META)
    m = _seg(result, "ai-auth")["metrics"]["discovery.per_completed_response"]
    assert m["baseline"]["value"] is None and m["delta_pp"] is None


@pytest.mark.parametrize(
    ("mutate", "reason"),
    [
        (lambda r: r["target"].update(name="Someone Else"), "target name"),
        (lambda r: r["target"].update(official_domains=["other.example"]), "official_domains"),
        (lambda r: r["target"].update(aliases=[]), "target aliases"),
        (lambda r: r.update(metrics_version=2), "metrics_version"),
        (lambda r: r.update(schema_version=2), "schema_version"),
    ],
)
def test_hard_incompatibilities(pair, mutate, reason):
    base, follow = pair
    follow = copy.deepcopy(follow)
    mutate(follow)
    with pytest.raises(IncompatibleReports) as exc:
        compare(base, follow, META, META)
    assert any(reason in r for r in exc.value.reasons)


def _flag_types(result):
    return {
        (f["type"], f.get("query_id"), f.get("cohort_id"), f["excluded"])
        for f in result["compatibility"]["flags"]
    }


def test_changed_query_wording_is_excluded(tmp_path, pair):
    base, _ = pair
    lab = Lab(tmp_path, BASE_TOML.replace("List 5 people.", "List five people."))
    follow = lab.score([_hit(lab, checkpoint="cp2")], checkpoint="cp2")
    result = compare(base, follow, META, META)
    assert ("query_text_changed", "L5", None, True) in _flag_types(result)
    assert all(s["requested_list_length"] != 5 for s in result["ai_segments"])


def test_changed_cohort_is_excluded(tmp_path, pair):
    base, _ = pair
    lab = Lab(tmp_path, BASE_TOML.replace('personalisation = "on"', 'personalisation = "off"'))
    follow = lab.score([_hit(lab, checkpoint="cp2")], checkpoint="cp2")
    result = compare(base, follow, META, META)
    assert ("cohort_changed", None, "ai-auth", True) in _flag_types(result)
    assert all(s["cohort_id"] != "ai-auth" for s in result["ai_segments"])
    assert any(s["cohort_id"] == "ai-anon" for s in result["ai_segments"])


def test_changed_trial_definition_is_excluded(tmp_path, pair):
    base, _ = pair
    lab = Lab(
        tmp_path,
        BASE_TOML.replace(
            'text = "Who is Test Target?"', 'text = "Who is Test Target?"\ntrials = 2'
        ),
    )
    follow = lab.score([_hit(lab, checkpoint="cp2")], checkpoint="cp2")
    result = compare(base, follow, META, META)
    assert ("trial_definition_changed", "OPEN", None, True) in _flag_types(result)


def test_one_sided_query_is_flagged(tmp_path, pair):
    base, _ = pair
    extra = (
        BASE_TOML + '\n[[queries]]\nid = "NEW"\nsurface = "ai"\ncategory = "branded"\n'
        'text = "What does Test Target do?"\n'
    )
    lab = Lab(tmp_path, extra)
    follow = lab.score([_hit(lab, checkpoint="cp2")], checkpoint="cp2")
    result = compare(base, follow, META, META)
    assert ("query_only_in_one_checkpoint", "NEW", None, True) in _flag_types(result)


def test_changed_search_depth_is_flagged(tmp_path):
    lab = Lab(tmp_path)
    base = lab.score([lab.row("S1", "org", search_depth=5)])
    follow = lab.score([lab.row("S1", "org", checkpoint="cp2", search_depth=10)], checkpoint="cp2")
    result = compare(base, follow, META, META)
    assert ("search_depth_changed", "S1", "org", True) in _flag_types(result)
    assert result["organic_segments"] == []
    same = lab.score([lab.row("S1", "org", checkpoint="cp2", search_depth=5)], checkpoint="cp2")
    assert compare(base, same, META, META)["compatibility"]["flags"] == []


def test_comparison_disclaims_causation(pair):
    base, follow = pair
    assert "not evidence" in compare(base, follow, META, META)["disclaimer"]
