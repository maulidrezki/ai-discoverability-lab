import pytest

from conftest import codes
from discoverability_lab import schema
from discoverability_lab.records import read_observations
from discoverability_lab.validation import validate


def test_valid_rows_pass(lab):
    result = lab.validate([lab.row("L5", "ai-anon"), lab.row("OPEN", "ai-anon")])
    assert result.errors == 0
    assert len(result.attempts) == 2


def test_missing_columns(lab, tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("experiment_id,checkpoint_id\nx,y\n", encoding="utf-8")
    result = validate(lab.config, read_observations(path))
    assert codes(result) == ["E001"]


def test_extra_columns_warn(lab, tmp_path):
    path = lab.write([lab.row("L5", "ai-anon")])
    text = path.read_text().splitlines()
    text = [text[0] + ",my_column"] + [line + ",x" for line in text[1:]]
    path.write_text("\n".join(text) + "\n")
    result = validate(lab.config, read_observations(path))
    assert "W104" in codes(result) and result.errors == 0


@pytest.mark.parametrize(
    ("change", "code"),
    [
        ({"experiment_id": "other"}, "E002"),
        ({"checkpoint_id": "cp9"}, "E003"),
        ({"query_id": "NOPE"}, "E004"),
        ({"cohort_id": "nope"}, "E005"),
        ({"query_text": "List five people."}, "E007"),
        ({"query_category": "branded"}, "E008"),
        ({"model": "model-z"}, "E009"),
        ({"authentication": "authenticated"}, "E009"),
        ({"requested_list_length": "10"}, "E010"),
        ({"trial_id": "x"}, "E011"),
        ({"returned_list_length": "-1"}, "E011"),
        ({"target_position": "0", "target_identified": "yes", "accuracy": "accurate"}, "E011"),
        ({"result_entity_type": "people"}, "E012"),
        ({"timestamp": "2027-01-01 10:00"}, "E013"),
        ({"timestamp": ""}, "E013"),
        ({"trial_id": "4"}, "E014"),
        ({"target_identified": ""}, "E018"),
        ({"returned_list_length": ""}, "E018"),
        ({"search_depth": "10"}, "E019"),
        ({"accuracy": "accurate"}, "E019"),
        ({"target_position": "6", "target_identified": "yes", "accuracy": "accurate"}, "E020"),
        ({"target_position": "2"}, "E021"),
        ({"result_entity_type": "wrong", "task_fulfilment": "partial"}, "E023"),
        ({"result_entity_type": "mixed", "task_fulfilment": "full"}, "E023"),
        (
            {
                "official_website_cited": "yes",
                "cited_official_url": "https://target.example.evil.test/",
            },
            "E025",
        ),
        ({"cited_official_url": "https://www.target.example/"}, "E026"),
    ],
)
def test_ai_row_errors(lab, change, code):
    row = lab.row("L5", "ai-anon")
    row.update(change)
    result = lab.validate([row])
    assert code in codes(result), [i.format() for i in result.issues]
    assert result.errors >= 1
    assert result.attempts == []


def test_query_planned_only_for_matching_surface(lab):
    row = lab.row("L5", "ai-anon")
    row.update(
        {
            "cohort_id": "org",
            "platform": "Engine Y",
            "model": "not applicable",
            "search_mode": "organic",
        }
    )
    assert "E006" in codes(lab.validate([row]))


def test_identified_with_valid_position_and_matching_url(lab):
    result = lab.validate(
        [
            lab.row(
                "L5",
                "ai-anon",
                target_identified="yes",
                target_position=5,
                accuracy="accurate",
                official_website_cited="yes",
                cited_official_url="https://target.example/work",
            )
        ]
    )
    assert result.errors == 0


def test_identified_without_position_is_an_unranked_mention(lab):
    result = lab.validate(
        [lab.row("L5", "ai-anon", target_identified="yes", accuracy="not_assessed")]
    )
    assert result.errors == 0
    assert result.attempts[0].target_position is None


def test_identified_requires_accuracy(lab):
    result = lab.validate([lab.row("OPEN", "ai-anon", target_identified="yes")])
    assert "E018" in codes(result)


def test_position_requires_returned_length_on_open_query(lab):
    result = lab.validate(
        [
            lab.row(
                "OPEN", "ai-anon", target_identified="yes", accuracy="accurate", target_position=1
            )
        ]
    )
    assert "E020" in codes(result)


@pytest.mark.parametrize("status", ["refusal", "incomplete", "technical_failure"])
def test_non_completed_rows_must_have_blank_outcomes(lab, status):
    assert lab.validate([lab.row("L5", "ai-anon", status=status)]).errors == 0
    result = lab.validate([lab.row("L5", "ai-anon", status=status, target_identified="no")])
    assert "E019" in codes(result)


def test_organic_rules(lab):
    ok = lab.validate([lab.row("S1", "org", target_identified="yes", target_position=3)])
    assert ok.errors == 0
    assert "E022" in codes(lab.validate([lab.row("S1", "org", target_identified="yes")]))
    beyond = lab.validate(
        [lab.row("S1", "org", search_depth=5, target_identified="yes", target_position=8)]
    )
    assert "E020" in codes(beyond)
    assert "E018" in codes(lab.validate([lab.row("S1", "org", search_depth="")]))
    assert "E024" in codes(lab.validate([lab.row("S1", "org", status="refusal")]))
    assert "E019" in codes(lab.validate([lab.row("S1", "org", official_website_cited="no")]))
    assert lab.validate([lab.row("S1", "org", status="technical_failure")]).errors == 0


def test_duplicate_attempts_are_rejected(lab):
    result = lab.validate([lab.row("L5", "ai-anon"), lab.row("L5", "ai-anon")])
    assert "E015" in codes(result)
    assert result.attempts == []


def test_attempt_gaps_are_rejected(lab):
    result = lab.validate(
        [
            lab.row("L5", "ai-anon", status="incomplete"),
            lab.row("L5", "ai-anon", attempt=3),
        ]
    )
    assert "E016" in codes(result)


def test_retry_after_incomplete_or_failure_is_allowed(lab):
    result = lab.validate(
        [
            lab.row("L5", "ai-anon", status="incomplete"),
            lab.row("L5", "ai-anon", attempt=2, status="technical_failure"),
            lab.row("L5", "ai-anon", attempt=3),
        ]
    )
    assert result.errors == 0


@pytest.mark.parametrize("first", ["completed", "refusal"])
def test_retry_after_terminal_outcome_is_rejected(lab, first):
    result = lab.validate(
        [
            lab.row("L5", "ai-anon", status=first),
            lab.row(
                "L5",
                "ai-anon",
                attempt=2,
                target_identified="yes",
                target_position=1,
                accuracy="accurate",
            ),
        ]
    )
    assert "E017" in codes(result)
    assert result.attempts == []


def test_out_of_order_timestamps_warn(lab):
    first = lab.row("L5", "ai-anon", status="incomplete", timestamp="2027-01-01T12:00:00+11:00")
    second = lab.row("L5", "ai-anon", attempt=2, timestamp="2027-01-01T11:00:00+11:00")
    assert "W103" in codes(lab.validate([first, second]))


def test_missing_evidence_warns_and_fails_strict(lab):
    result = lab.validate([lab.row("L5", "ai-anon", evidence_ref="")])
    assert "W101" in codes(result)
    assert result.ok() and not result.ok(strict=True)


def test_list_length_difference_is_information_not_a_warning(lab):
    rows = [lab.row("L5", "ai-anon", trial=t, returned_list_length=20) for t in (1, 2, 3)]
    result = lab.validate(rows)
    assert "I202" in codes(result)
    assert schema.ISSUE_CODES["I202"][0] == schema.INFO


def test_missing_planned_trials_are_reported(lab):
    result = lab.validate([lab.row("L5", "ai-anon")])
    w102 = [i for i in result.issues if i.code == "W102"]
    assert len(w102) == 1 and "14 trial(s)" in w102[0].message


def test_placeholders_count_as_missing_not_attempts(lab):
    placeholder = lab.row("L5", "ai-anon", status="", evidence_ref="")
    for col in schema.OUTCOME_COLUMNS:
        placeholder[col] = ""
    placeholder["timestamp"] = ""
    result = lab.validate([placeholder])
    assert result.errors == 0
    assert result.placeholder_rows == 1
    assert result.attempts == []
    assert "I201" in codes(result) and "W102" in codes(result)


def test_partly_filled_placeholder_is_an_error(lab):
    row = lab.row("L5", "ai-anon", status="")
    assert "E027" in codes(lab.validate([row]))


def test_issue_lines_point_at_the_csv_row(lab):
    result = lab.validate(
        [lab.row("L5", "ai-anon"), lab.row("L5", "ai-anon", trial=2, query_text="changed")]
    )
    e007 = next(i for i in result.issues if i.code == "E007")
    assert e007.line == 3
    assert e007.format().startswith("ERROR E007 line 3:")


def test_bom_and_blank_lines_are_tolerated(lab, tmp_path):
    path = lab.write([lab.row("L5", "ai-anon")])
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes() + b"\n\n")
    assert validate(lab.config, read_observations(path)).errors == 0
