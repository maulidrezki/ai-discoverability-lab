"""Documentation must cover everything the schema defines."""

import re

from conftest import REPO
from discoverability_lab import schema
from discoverability_lab.metrics import BASIS_LABELS
from discoverability_lab.templates import load_prompt_pack

DICTIONARY = (REPO / "docs" / "data-dictionary.md").read_text(encoding="utf-8")
METHODOLOGY = (REPO / "docs" / "methodology.md").read_text(encoding="utf-8")


def test_every_csv_column_is_documented():
    for column in schema.CSV_COLUMNS:
        assert f"| `{column}` |" in DICTIONARY, column


def test_every_issue_code_is_documented_with_its_severity():
    for code, (severity, _) in schema.ISSUE_CODES.items():
        assert f"| `{code}` | {severity} |" in DICTIONARY, code


def test_every_enum_value_is_documented():
    for values in (
        schema.RESPONSE_STATUSES,
        schema.ENTITY_TYPES,
        schema.FULFILMENT,
        schema.ACCURACY,
        schema.AUTHENTICATION,
        schema.PERSONALISATION,
        schema.SURFACES,
        schema.CATEGORIES,
        schema.TARGET_TYPES,
    ):
        for value in values:
            assert f"`{value}`" in DICTIONARY, value


def test_every_denominator_basis_is_explained():
    for basis in BASIS_LABELS:
        if basis in (
            "planned_trials",
            "delivered_responses",
            "completed_responses",
            "fully_fulfilled_responses",
        ):
            continue  # shown by symbol (P, D, C, Ff) in the methodology tables
        assert f"`{basis}`" in METHODOLOGY, basis


def test_prompt_packs_declare_their_variables():
    for target_type in schema.TARGET_TYPES:
        pack = load_prompt_pack(target_type)
        declared = set(pack["variables"]) | {"name", "n"}
        categories = set()
        for prompt in pack["prompts"]:
            used = set(re.findall(r"\{([a-z_]+)\}", prompt["text"]))
            assert used <= declared, (target_type, prompt["id"], used - declared)
            assert prompt["surface"] in schema.SURFACES
            categories.add((prompt["surface"], prompt["category"]))
            if prompt.get("shortlist"):
                assert "{n}" in prompt["text"]
        assert categories == {
            ("ai", "branded"),
            ("ai", "unbranded"),
            ("organic", "branded"),
            ("organic", "unbranded"),
        }


def _readme_command_rows() -> dict[str, str]:
    lines = {}
    for line in (REPO / "README.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `discoverability-lab (\w+)", line)
        if m:
            lines[m.group(1)] = line
    return lines


def test_every_cli_command_and_option_is_in_the_readme():
    import argparse

    from discoverability_lab.cli import build_parser

    parser = build_parser()
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    rows = _readme_command_rows()
    assert set(rows) == set(sub.choices)
    for name, command in sub.choices.items():
        for action in command._actions:
            longs = [o for o in action.option_strings if o.startswith("--")]
            if not longs or longs[0] in ("--help", "--name", "--website", "--set", "--sizes"):
                continue  # init's template options are shown in the walkthrough
            assert any(o in rows[name] for o in action.option_strings), (name, longs[0])


def test_readme_walkthrough_options_exist():
    text = (REPO / "README.md").read_text(encoding="utf-8")
    for option in ("--name", "--website", "--set", "--sizes", "--checkpoint", "--strict"):
        assert option in text


def test_docs_make_no_forbidden_claims():
    docs = [REPO / "README.md", *(REPO / "docs").glob("*.md")]
    text = " ".join(p.read_text(encoding="utf-8").lower() for p in docs)
    for claim in ("guaranteed ranking", "will rank", "automatically queries", "proves that"):
        assert claim not in text
    for disclaimer in ("does not query", "does not guarantee", "does not prove"):
        assert disclaimer in text


def _readme_section_commands(start: str, end: str) -> list[list[str]]:
    import shlex

    text = (REPO / "README.md").read_text(encoding="utf-8")
    section = text.split(start, 1)[1].split(end, 1)[0]
    commands = []
    for block in re.findall(r"```bash\n(.*?)```", section, re.S):
        joined = block.replace("\\\n", " ")
        for line in joined.splitlines():
            line = line.strip()
            if line.startswith("discoverability-lab "):
                commands.append(shlex.split(line)[1:])
    return commands


def test_readme_walkthrough_runs_in_order(tmp_path, monkeypatch, capsys):
    """Every documented walkthrough command succeeds when run in sequence.

    No observations are coded, so every planned trial counts as missing; this checks the
    documented commands and paths, not the metrics.
    """
    from discoverability_lab.cli import main

    commands = _readme_section_commands("## Measuring your own discoverability", "## Reading")
    assert [c[0] for c in commands] == [
        "init",
        "sheet",
        "validate",
        "score",
        "sheet",
        "validate",
        "score",
        "compare",
    ]
    monkeypatch.chdir(tmp_path)
    # Run the quick start's report step first: the walkthrough must not collide with it.
    (tmp_path / "reports").mkdir()
    for name in ("baseline", "followup", "comparison"):
        (tmp_path / "reports" / f"{name}.json").write_text("{}")
    for args in commands:
        assert main(args) == 0, (args, capsys.readouterr().err)
    assert (tmp_path / "my-experiment" / "reports" / "comparison.md").exists()
