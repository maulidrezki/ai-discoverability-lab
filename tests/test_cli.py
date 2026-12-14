import csv
import json
import subprocess
import sys

from conftest import EXAMPLE
from discoverability_lab import __version__
from discoverability_lab.cli import main

PERSON_VARS = [
    "--set",
    "role_plural=landscape architects",
    "--set",
    "location=Melbourne",
    "--set",
    "specialism=native garden design",
]


def test_validate_exit_codes(lab, capsys):
    good = lab.write([lab.row("L5", "ai-anon")], "good.csv")
    assert main(["validate", str(lab.config_path), str(good)]) == 0
    assert "Validation passed." in capsys.readouterr().out
    bad = lab.write([lab.row("L5", "ai-anon", trial=9)], "bad.csv")
    assert main(["validate", str(lab.config_path), str(bad)]) == 1
    no_evidence = lab.write([lab.row("L5", "ai-anon", evidence_ref="")], "ne.csv")
    assert main(["validate", str(lab.config_path), str(no_evidence)]) == 0
    assert main(["validate", str(lab.config_path), str(no_evidence), "--strict"]) == 1


def test_missing_files_are_usage_errors(lab, tmp_path, capsys):
    assert main(["validate", str(lab.config_path), str(tmp_path / "none.csv")]) == 2
    assert main(["validate", str(tmp_path / "none.toml"), "x.csv"]) == 1
    assert "Configuration error" in capsys.readouterr().err


def test_score_writes_json_and_markdown(lab, tmp_path):
    data = lab.write([lab.row("L5", "ai-anon")])
    prefix = tmp_path / "out" / "cp1"
    assert main(["score", str(lab.config_path), str(data), "-o", str(prefix)]) == 0
    report = json.loads((tmp_path / "out" / "cp1.json").read_text())
    assert report["checkpoint"]["id"] == "cp1"
    assert (tmp_path / "out" / "cp1.md").read_text().startswith("# Discoverability score")


def test_score_refuses_invalid_data_and_ambiguous_checkpoints(lab, capsys):
    bad = lab.write([lab.row("L5", "ai-anon", query_text="changed")], "bad.csv")
    assert main(["score", str(lab.config_path), str(bad)]) == 1
    both = lab.write(
        [lab.row("L5", "ai-anon"), lab.row("L5", "ai-anon", checkpoint="cp2")], "both.csv"
    )
    assert main(["score", str(lab.config_path), str(both)]) == 2
    assert "pass --checkpoint" in capsys.readouterr().err
    assert main(["score", str(lab.config_path), str(both), "--checkpoint", "cp2"]) == 0


def test_sheet_creates_valid_placeholders_and_never_overwrites(lab, tmp_path, capsys):
    out = tmp_path / "sheet.csv"
    assert main(["sheet", str(lab.config_path), "--checkpoint", "cp1", "-o", str(out)]) == 0
    with out.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 15
    assert all(r["response_status"] == "" and r["attempt"] == "1" for r in rows)
    assert main(["validate", str(lab.config_path), str(out)]) == 0
    assert "15 placeholder row(s)" in capsys.readouterr().out

    out.write_text("my collected data\n")
    assert main(["sheet", str(lab.config_path), "--checkpoint", "cp1", "-o", str(out)]) == 2
    assert out.read_text() == "my collected data\n"
    assert (
        main(["sheet", str(lab.config_path), "--checkpoint", "cp1", "-o", str(out), "--force"]) == 0
    )
    assert main(["sheet", str(lab.config_path), "--checkpoint", "nope"]) == 2


def test_scoring_an_untouched_sheet_reports_everything_missing(lab, tmp_path):
    out = tmp_path / "sheet.csv"
    main(["sheet", str(lab.config_path), "--checkpoint", "cp1", "-o", str(out)])
    assert main(["score", str(lab.config_path), str(out), "-o", str(tmp_path / "r")]) == 0
    report = json.loads((tmp_path / "r.json").read_text())
    assert all(t["status"] == "missing" for t in report["trials"])
    seg = report["ai_segments"][0]
    assert seg["rates"]["discovery"]["per_completed_response"]["value"] is None


def test_init_creates_a_working_experiment(tmp_path, capsys):
    target = tmp_path / "exp"
    assert (
        main(
            [
                "init",
                str(target),
                "--type",
                "person",
                "--name",
                "Sam Sample",
                "--website",
                "https://sam.example",
                *PERSON_VARS,
                "--sizes",
                "3,10",
            ]
        )
        == 0
    )
    assert {p.name for p in target.iterdir()} == {
        "experiment.toml",
        "observations.csv",
        "COLLECTING.md",
    }
    text = (target / "experiment.toml").read_text()
    assert 'id = "U02-n3"' in text and 'id = "U03-n10"' in text
    assert "Recommend 10 landscape architects in Melbourne." in text
    sheet = tmp_path / "s.csv"
    assert (
        main(
            ["sheet", str(target / "experiment.toml"), "--checkpoint", "baseline", "-o", str(sheet)]
        )
        == 0
    )
    assert main(["validate", str(target / "experiment.toml"), str(sheet)]) == 0
    assert (
        main(["validate", str(target / "experiment.toml"), str(target / "observations.csv")]) == 0
    )


def test_init_refuses_to_overwrite(tmp_path, capsys):
    target = tmp_path / "exp"
    target.mkdir()
    (target / "experiment.toml").write_text("keep me")
    assert main(["init", str(target), "--type", "product"]) == 2
    assert (target / "experiment.toml").read_text() == "keep me"
    assert not (target / "observations.csv").exists()


def test_init_with_unfilled_variables_fails_validation(tmp_path, capsys):
    target = tmp_path / "exp"
    assert main(["init", str(target), "--type", "business", "--name", "Shop"]) == 0
    assert (
        main(["validate", str(target / "experiment.toml"), str(target / "observations.csv")]) == 1
    )
    assert "template placeholders" in capsys.readouterr().err


def test_init_rejects_bad_options(tmp_path):
    assert main(["init", str(tmp_path / "a"), "--type", "person", "--sizes", "x"]) == 2
    assert main(["init", str(tmp_path / "b"), "--type", "person", "--set", "novalue"]) == 2


def test_compare_exit_code_for_incompatible_reports(tmp_path, capsys):
    base = json.loads((EXAMPLE / "expected" / "baseline.json").read_text())
    other = dict(base, target=dict(base["target"], name="Different"))
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps(base))
    b.write_text(json.dumps(other))
    assert main(["compare", str(a), str(b)]) == 3
    assert "cannot be compared" in capsys.readouterr().err
    b.write_text("{}")
    assert main(["compare", str(a), str(b)]) == 2


def test_module_entry_point_runs():
    out = subprocess.run(
        [sys.executable, "-m", "discoverability_lab", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert out.stdout.strip() == f"discoverability-lab {__version__}"
