"""Regression tests for defects found in the Stage C security and integrity review."""

import copy
import json

import pytest

from conftest import BASE_TOML, Lab, codes
from discoverability_lab.cli import main
from discoverability_lab.compare import ReportFileError, check_score_report, compare, load_report
from discoverability_lab.config import ConfigError, is_web_address, parse_config
from discoverability_lab.records import DataFileError, read_observations
from discoverability_lab.reporting import md, render_score_markdown

META = {"file": "x.json", "sha256": "0" * 64}


def _toml(old: str, new: str) -> str:
    assert BASE_TOML.count(old) == 1
    return BASE_TOML.replace(old, new)


def _config_problems(toml: str) -> list[str]:
    import tomllib

    with pytest.raises(ConfigError) as exc:
        parse_config(tomllib.loads(toml))
    return exc.value.problems


# --- observation CSV parsing -------------------------------------------------------------


def test_extra_cells_beyond_the_header_are_an_error(lab):
    path = lab.write([lab.row("L5", "ai-anon")])
    text = path.read_text(encoding="utf-8").splitlines()
    text[1] += ",stray value"  # e.g. an unquoted comma in the notes
    path.write_text("\n".join(text) + "\n", encoding="utf-8")
    result = lab_validate(lab, path)
    assert "E028" in codes(result)
    assert result.attempts == []


def test_duplicate_header_column_is_an_error(lab):
    path = lab.write([lab.row("L5", "ai-anon")])
    text = path.read_text(encoding="utf-8").splitlines()
    text[0] += ",notes"
    text[1] += ","
    path.write_text("\n".join(text) + "\n", encoding="utf-8")
    result = lab_validate(lab, path)
    assert codes(result) == ["E001"]


def test_malformed_csv_is_a_file_error_not_a_crash(lab):
    path = lab.write([lab.row("L5", "ai-anon")])
    path.write_text(path.read_text(encoding="utf-8") + '"' + "x" * 200_000 + '"\n')
    with pytest.raises(DataFileError, match="not valid CSV"):
        read_observations(path)
    assert main(["validate", str(lab.config_path), str(path)]) == 2


def lab_validate(lab: Lab, path):
    from discoverability_lab.validation import validate

    return validate(lab.config, read_observations(path))


# --- coding rules ------------------------------------------------------------------------


def test_full_fulfilment_needs_the_requested_number_of_items(lab):
    short = lab.row("L5", "ai-anon", returned_list_length=3)
    assert "E023" in codes(lab.validate([short]))
    partial = lab.row("L5", "ai-anon", returned_list_length=3, task_fulfilment="partial")
    assert lab.validate([partial]).errors == 0
    longer = lab.row("L5", "ai-anon", returned_list_length=20)
    assert lab.validate([longer]).errors == 0


# --- configuration -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "value, ok",
    [
        ("https://www.example.com/a", True),
        ("http://example.com", True),
        ("example.com", True),
        ("javascript:alert(1)", False),
        ("mailto:someone@example.com", False),
        ("ftp://example.com", False),
        ("localhost", False),
        ("", False),
    ],
)
def test_official_website_must_be_a_web_address(value, ok):
    assert is_web_address(value) is ok


def test_config_rejects_non_web_official_website():
    toml = _toml(
        'official_website = "https://www.target.example/home"',
        'official_website = "javascript:alert(1)"',
    )
    assert any("official_website" in p for p in _config_problems(toml))


@pytest.mark.parametrize(
    "old, new",
    [
        ("trials_per_query = 3", "trials_per_query = 100000000"),
        ("requested_list_length = 5", "requested_list_length = 5000"),
        ("rank_thresholds = [3, 5, 10, 20]", "rank_thresholds = [3, 5000]"),
    ],
)
def test_counts_are_bounded(old, new):
    assert any("1 to 1000" in p for p in _config_problems(_toml(old, new)))


@pytest.mark.parametrize(
    "old, new",
    [
        ('text = "List 5 people."', 'text = "=HYPERLINK(\\"http://x.test\\")"'),
        ('platform = "Engine Y"', 'platform = "@SUM(A1)"'),
        ('geography = "AU-VIC"\n\n[[queries]]', 'geography = "+61"\n\n[[queries]]'),
    ],
)
def test_sheet_values_cannot_start_a_spreadsheet_formula(old, new):
    assert any("formula" in p for p in _config_problems(_toml(old, new)))


def test_init_rejects_absurd_sizes(tmp_path):
    args = ["init", str(tmp_path / "e"), "--type", "business", "--sizes", "5,100000"]
    assert main(args) == 2
    assert not (tmp_path / "e").exists()


# --- Markdown escaping -------------------------------------------------------------------


def test_markdown_escaping_neutralises_html_links_and_tables():
    out = md("<img src=x onerror=1> [click](http://x.test) `code` a|b\nc")
    assert "<" not in out and ">" not in out
    assert "\\[click\\]" in out and "\\`code\\`" in out
    assert "a\\|b c" in out


def test_report_escapes_user_supplied_names(tmp_path):
    toml = _toml('name = "Test Target"', 'name = "<script>x</script> [a](http://x.test)"')
    lab = Lab(tmp_path, toml)
    markdown = render_score_markdown(lab.score([lab.row("L5", "ai-anon")]))
    assert "<script>" not in markdown
    assert "[a](http" not in markdown


# --- output files ------------------------------------------------------------------------


def test_score_and_compare_never_overwrite_without_force(lab, tmp_path, capsys):
    data = lab.write([lab.row("L5", "ai-anon")])
    prefix = str(tmp_path / "out" / "cp1")
    assert main(["score", str(lab.config_path), str(data), "-o", prefix]) == 0
    before = (tmp_path / "out" / "cp1.md").read_text()
    assert main(["score", str(lab.config_path), str(data), "-o", prefix]) == 2
    assert "--force" in capsys.readouterr().err
    assert (tmp_path / "out" / "cp1.md").read_text() == before
    assert main(["score", str(lab.config_path), str(data), "-o", prefix, "--force"]) == 0

    report = prefix + ".json"
    cmp_prefix = str(tmp_path / "out" / "cmp")
    assert main(["compare", report, report, "-o", cmp_prefix]) == 0
    assert main(["compare", report, report, "-o", cmp_prefix]) == 2
    assert main(["compare", report, report, "-o", cmp_prefix, "--force"]) == 0


def test_outputs_never_replace_an_input_file(lab, tmp_path, capsys):
    data = lab.write([lab.row("L5", "ai-anon")])
    prefix = str(tmp_path / "cp1")
    assert main(["score", str(lab.config_path), str(data), "-o", prefix]) == 0
    report = tmp_path / "cp1.json"
    original = report.read_bytes()
    args = ["compare", str(report), str(report), "-o", str(report), "--force"]
    assert main(args) == 2
    assert "input file" in capsys.readouterr().err
    assert report.read_bytes() == original


def test_unwritable_output_is_a_clean_error(lab, tmp_path, capsys):
    data = lab.write([lab.row("L5", "ai-anon")])
    blocker = tmp_path / "file"
    blocker.write_text("not a folder")
    assert main(["score", str(lab.config_path), str(data), "-o", str(blocker / "x")]) == 2
    assert "Traceback" not in capsys.readouterr().err


# --- malformed score reports -------------------------------------------------------------


@pytest.fixture
def report(lab):
    rows = [
        lab.row("L5", "ai-anon", target_identified="yes", target_position=2, accuracy="accurate"),
        lab.row("S1", "org", target_identified="yes", target_position=1),
    ]
    return lab.score(rows)


def test_generated_reports_pass_the_structure_check(report):
    assert check_score_report(report) is None


def _break(report, fn):
    broken = copy.deepcopy(report)
    fn(broken)
    return check_score_report(broken)


def _trial(r, query, cohort="ai-anon"):
    return next(t for t in r["trials"] if (t["query_id"], t["cohort_id"]) == (query, cohort))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda r: r.pop("trials"),
        lambda r: r["trials"].append(copy.deepcopy(r["trials"][0])),
        lambda r: _trial(r, "L5").update(trial_id=99),
        lambda r: _trial(r, "L5").update(query_id="nope"),
        lambda r: _trial(r, "L5").update(status="won"),
        lambda r: _trial(r, "L5").update(target_position=9),
        lambda r: _trial(r, "L5").update(target_identified=False),
        lambda r: _trial(r, "L5").update(task_fulfilment="perfect"),
        lambda r: _trial(r, "L5").update(category="branded"),
        lambda r: _trial(r, "L5", "ai-auth").update(target_identified=True),
        lambda r: _trial(r, "S1", "org").update(target_position=50),
        lambda r: r["queries"][0].update(trials="3"),
        lambda r: r["plan"].update(rank_thresholds=[0]),
    ],
)
def test_malformed_reports_are_rejected(report, mutate):
    assert _break(report, mutate)


def test_load_report_rejects_tampered_file(tmp_path, report):
    _trial(report, "L5")["target_position"] = 9
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(report))
    with pytest.raises(ReportFileError, match="not a valid score report"):
        load_report(path)


def test_compare_cli_reports_malformed_report_cleanly(tmp_path, capsys):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"report_type": "score", "schema_version": 1}))
    assert main(["compare", str(path), str(path)]) == 2
    err = capsys.readouterr().err
    assert "not a valid score report" in err and "Traceback" not in err


# --- comparison ordering -----------------------------------------------------------------


def test_swapped_checkpoints_are_flagged(tmp_path, report):
    later = copy.deepcopy(report)
    later["checkpoint"] = {"id": "cp2", "date": "2027-02-01", "label": ""}
    result = compare(later, report, META, META)
    types = [f["type"] for f in result["compatibility"]["flags"]]
    assert "checkpoint_order" in types
    normal = compare(report, later, META, META)
    assert "checkpoint_order" not in [f["type"] for f in normal["compatibility"]["flags"]]


# --- init template variables -------------------------------------------------------------


def test_init_rejects_unknown_template_variables(tmp_path, capsys):
    args = ["init", str(tmp_path / "e"), "--type", "business", "--set", "category=bakeries"]
    assert main(args) == 2
    err = capsys.readouterr().err
    assert "category" in err and "business_category" in err
    assert not (tmp_path / "e").exists()


def test_init_lists_variables_still_to_fill(tmp_path, capsys):
    args = ["init", str(tmp_path / "e"), "--type", "business", "--set", "location=Melbourne"]
    assert main(args) == 0
    out = capsys.readouterr().out
    assert "{name}" in out and "{business_category}" in out and "{service}" in out
    assert "{location}" not in out


def test_init_help_lists_variables(capsys):
    with pytest.raises(SystemExit):
        main(["init", "--help"])
    assert "business_category" in capsys.readouterr().out
