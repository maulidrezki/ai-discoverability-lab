"""The synthetic example must validate and reproduce the committed golden outputs."""

import pytest

from conftest import EXAMPLE
from discoverability_lab.cli import main

OUTPUTS = (
    "baseline.json",
    "baseline.md",
    "followup.json",
    "followup.md",
    "comparison.json",
    "comparison.md",
)


@pytest.mark.parametrize("name", ["baseline", "followup"])
def test_example_validates(name, capsys):
    assert main(["validate", str(EXAMPLE / f"{name}.toml"), str(EXAMPLE / f"{name}.csv")]) == 0
    assert "0 error(s)" in capsys.readouterr().out


def test_example_reproduces_golden_outputs(tmp_path):
    for name in ("baseline", "followup"):
        assert (
            main(
                [
                    "score",
                    str(EXAMPLE / f"{name}.toml"),
                    str(EXAMPLE / f"{name}.csv"),
                    "-o",
                    str(tmp_path / name),
                ]
            )
            == 0
        )
    assert (
        main(
            [
                "compare",
                str(tmp_path / "baseline.json"),
                str(tmp_path / "followup.json"),
                "-o",
                str(tmp_path / "comparison"),
            ]
        )
        == 0
    )
    for output in OUTPUTS:
        expected = (EXAMPLE / "expected" / output).read_bytes()
        assert (tmp_path / output).read_bytes() == expected, f"{output} differs from expected/"


def test_example_covers_the_documented_scenarios():
    baseline = (EXAMPLE / "baseline.csv").read_text()
    followup = (EXAMPLE / "followup.csv").read_text()
    for status in ("completed", "refusal", "incomplete", "technical_failure"):
        assert f",{status}," in baseline
    for value in (",wrong,", ",mixed,", ",partial,", ",inaccurate,", ",partially_accurate,"):
        assert value in baseline
    comparison = (EXAMPLE / "expected" / "comparison.md").read_text()
    for flag in ("query_text_changed", "cohort_changed", "search_depth_changed"):
        assert flag in comparison
    assert followup
