from conftest import segment


def test_retries_do_not_inflate_trials(lab):
    report = lab.score(
        [
            lab.row("L5", "ai-anon", status="incomplete"),
            lab.row(
                "L5",
                "ai-anon",
                attempt=2,
                target_identified="yes",
                target_position=2,
                accuracy="accurate",
            ),
        ]
    )
    s = segment(report, "ai-anon", "unbranded", 5)
    assert s["counts"]["planned_trials"] == 3
    assert s["counts"]["observed_trials"] == 1
    assert s["counts"]["retries"] == 1
    assert s["counts"]["completed_responses"] == 1
    assert s["rates"]["discovery"]["per_planned_trial"]["numerator"] == 1
    trial = next(
        t
        for t in report["trials"]
        if t["query_id"] == "L5" and t["cohort_id"] == "ai-anon" and t["trial_id"] == 1
    )
    assert (trial["attempts"], trial["retries"], trial["status"]) == (2, 1, "completed")


def test_final_attempt_is_canonical(lab):
    report = lab.score(
        [
            lab.row("L5", "ai-anon", status="technical_failure"),
            lab.row("L5", "ai-anon", attempt=2, status="incomplete"),
        ]
    )
    s = segment(report, "ai-anon", "unbranded", 5)
    assert s["counts"]["incomplete_responses"] == 1
    assert s["counts"]["technical_failures"] == 0


def test_missing_trials_stay_in_planned_denominator(lab):
    report = lab.score(
        [lab.row("L5", "ai-anon", target_identified="yes", target_position=1, accuracy="accurate")]
    )
    s = segment(report, "ai-anon", "unbranded", 5)
    assert s["counts"]["missing_trials"] == 2
    assert s["rates"]["discovery"]["per_planned_trial"]["denominator"] == 3
    assert s["rates"]["discovery"]["per_completed_response"]["denominator"] == 1


def test_cohorts_and_categories_are_never_pooled(lab):
    report = lab.score(
        [
            lab.row(
                "L5", "ai-anon", target_identified="yes", target_position=1, accuracy="accurate"
            ),
            lab.row("L5", "ai-auth"),
            lab.row("OPEN", "ai-anon", target_identified="yes", accuracy="accurate"),
            lab.row("S1", "org", target_identified="yes", target_position=1),
        ]
    )
    keys = [
        (s["cohort_id"], s["category"], s["requested_list_length"]) for s in report["ai_segments"]
    ]
    assert keys == [
        ("ai-anon", "branded", None),
        ("ai-anon", "unbranded", 5),
        ("ai-auth", "branded", None),
        ("ai-auth", "unbranded", 5),
    ]
    assert [s["cohort_id"] for s in report["organic_segments"]] == ["org"]
    anon = segment(report, "ai-anon", "unbranded", 5)
    auth = segment(report, "ai-auth", "unbranded", 5)
    assert anon["rates"]["discovery"]["per_completed_response"]["numerator"] == 1
    assert auth["rates"]["discovery"]["per_completed_response"]["numerator"] == 0


def test_score_only_uses_the_selected_checkpoint(lab):
    report = lab.score(
        [
            lab.row("L5", "ai-anon"),
            lab.row(
                "L5",
                "ai-anon",
                checkpoint="cp2",
                target_identified="yes",
                target_position=1,
                accuracy="accurate",
            ),
        ],
        checkpoint="cp1",
    )
    assert report["checkpoint"]["id"] == "cp1"
    s = segment(report, "ai-anon", "unbranded", 5)
    assert s["rates"]["discovery"]["per_planned_trial"]["numerator"] == 0


def test_report_metadata(lab):
    report = lab.score([lab.row("L5", "ai-anon")])
    assert report["report_type"] == "score"
    assert report["schema_version"] == 1 and report["metrics_version"] == 1
    assert report["inputs"]["config"]["file"] == "experiment.toml"
    assert report["inputs"]["observations"]["file"] == "obs.csv"
    assert report["target"]["official_domains"] == ["blog.example", "target.example"]
    assert len(report["trials"]) == 15
