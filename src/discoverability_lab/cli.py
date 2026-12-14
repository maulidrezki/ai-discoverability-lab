"""Command-line interface: init, sheet, validate, score and compare."""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path

from discoverability_lab import __version__, schema
from discoverability_lab.compare import IncompatibleReports, ReportFileError, compare, load_report
from discoverability_lab.config import Config, ConfigError, load_config
from discoverability_lab.records import DataFileError, read_observations, write_csv
from discoverability_lab.reporting import (
    render_comparison_markdown,
    render_score_markdown,
    write_json,
)
from discoverability_lab.scoring import score
from discoverability_lab.templates import load_prompt_pack, render_experiment, resource_text
from discoverability_lab.validation import validate

EXIT_OK = 0
EXIT_INVALID = 1
EXIT_USAGE = 2
EXIT_INCOMPATIBLE = 3


class UsageError(Exception):
    pass


def _err(message: str) -> None:
    print(message, file=sys.stderr)


def _load_config(path: str) -> Config:
    return load_config(path)


def _print_issues(issues, stream=sys.stdout) -> None:
    for issue in issues:
        print(issue.format(), file=stream)


def _outputs(prefix: str, inputs: tuple[str, ...], force: bool) -> tuple[Path, Path]:
    """Report paths for PREFIX. Never an input file; existing files need --force."""
    base = Path(prefix)
    if base.suffix in (".json", ".md"):
        base = base.with_suffix("")
    paths = (base.with_name(base.name + ".json"), base.with_name(base.name + ".md"))
    sources = {Path(p).resolve() for p in inputs}
    for path in paths:
        if path.resolve() in sources:
            raise UsageError(f"{path} is an input file; choose another output prefix")
    existing = [str(p) for p in paths if p.exists()]
    if existing and not force:
        verb = "exists" if len(existing) == 1 else "exist"
        raise UsageError(f"{' and '.join(existing)} already {verb}; pass --force to overwrite")
    base.parent.mkdir(parents=True, exist_ok=True)
    return paths


# --- commands -------------------------------------------------------------------------


def cmd_init(args) -> int:
    target = Path(args.directory)
    variables = {}
    for item in args.set or []:
        if "=" not in item:
            raise UsageError(f"--set expects key=value, got {item!r}")
        key, value = item.split("=", 1)
        variables[key.strip()] = value.strip()
    try:
        sizes = sorted({int(s) for s in args.sizes.split(",") if s.strip()})
    except ValueError as exc:
        raise UsageError("--sizes expects comma-separated positive integers") from exc
    if not sizes or any(not 1 <= s <= schema.MAX_COUNT for s in sizes):
        raise UsageError(f"--sizes expects comma-separated integers from 1 to {schema.MAX_COUNT}")

    declared = load_prompt_pack(args.type).get("variables", {})
    unknown = sorted(set(variables) - set(declared))
    if unknown:
        raise UsageError(
            f"unknown template variable(s) for --type {args.type}: {', '.join(unknown)}. "
            f"Available: {', '.join(sorted(declared))}"
        )

    files = {
        "experiment.toml": render_experiment(
            args.type, name=args.name, website=args.website, variables=variables, sizes=sizes
        ),
        "observations.csv": _csv_text([]),
        "COLLECTING.md": resource_text("collection-guide.md"),
    }
    existing = [name for name in files if (target / name).exists()]
    if existing:
        raise UsageError(
            f"refusing to overwrite existing file(s) in {target}: {', '.join(existing)}"
        )
    target.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (target / name).write_text(content, encoding="utf-8")
    print(f"Created {', '.join(files)} in {target}")
    unfilled = [key for key in sorted(declared) if key not in variables]
    if not args.name:
        unfilled.insert(0, "name")
    if unfilled:
        print(f"Still to fill in experiment.toml: {', '.join('{' + k + '}' for k in unfilled)}")
        for key in unfilled:
            if key in declared:
                print(f"  {{{key}}}: {declared[key]}")
    print("Next: edit experiment.toml (target, checkpoints, cohorts, queries), then run")
    print(
        f"  discoverability-lab sheet {target / 'experiment.toml'} --checkpoint baseline "
        f"-o {target / 'baseline.csv'}"
    )
    return EXIT_OK


def _csv_text(rows: list[dict]) -> str:
    buffer = io.StringIO()
    write_csv(rows, buffer)
    return buffer.getvalue()


def cmd_sheet(args) -> int:
    config = _load_config(args.config)
    checkpoint = config.checkpoint(args.checkpoint)
    if checkpoint is None:
        raise UsageError(f"unknown checkpoint {args.checkpoint!r}")
    rows = []
    for key in config.planned_trials(checkpoint.id):
        query = config.query(key.query_id)
        cohort = config.cohort(key.cohort_id)
        row = {
            "experiment_id": config.experiment_id,
            "checkpoint_id": key.checkpoint_id,
            "query_id": key.query_id,
            "cohort_id": key.cohort_id,
            "trial_id": str(key.trial_id),
            "attempt": "1",
            "query_text": query.text,
            "query_category": query.category,
            "requested_list_length": ""
            if query.requested_list_length is None
            else str(query.requested_list_length),
        }
        row.update({attr: getattr(cohort, attr) for attr in schema.COHORT_ATTRIBUTES})
        rows.append(row)
    text = _csv_text(rows)
    if not args.output:
        sys.stdout.write(text)
        return EXIT_OK
    out = Path(args.output)
    if out.exists() and not args.force:
        raise UsageError(f"{out} already exists; pass --force to overwrite it")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {len(rows)} planned trial rows to {out}")
    return EXIT_OK


def cmd_validate(args) -> int:
    config = _load_config(args.config)
    table = read_observations(args.data)
    result = validate(config, table)
    _print_issues(result.issues)
    s = result.summary()
    print(
        f"{s['errors']} error(s), {s['warnings']} warning(s), {s['info']} info; "
        f"{len(result.attempts)} valid attempt row(s), {s['placeholder_rows']} placeholder row(s)."
    )
    if result.ok(strict=args.strict):
        print("Validation passed." + (" (strict)" if args.strict else ""))
        return EXIT_OK
    print("Validation failed.")
    return EXIT_INVALID


def cmd_score(args) -> int:
    config = _load_config(args.config)
    table = read_observations(args.data)
    result = validate(config, table)
    if not result.ok(strict=args.strict):
        _print_issues(result.issues, sys.stderr)
        _err(
            "Scoring stopped: fix the validation errors above "
            "(run 'discoverability-lab validate' for details)."
        )
        return EXIT_INVALID
    checkpoint_id = args.checkpoint
    if checkpoint_id is None:
        seen = sorted(result.checkpoints_seen)
        if len(seen) != 1:
            raise UsageError(
                "the data contains "
                + ("no checkpoint" if not seen else f"checkpoints {', '.join(seen)}")
                + "; pass --checkpoint"
            )
        checkpoint_id = seen[0]
    elif config.checkpoint(checkpoint_id) is None:
        raise UsageError(f"unknown checkpoint {checkpoint_id!r}")
    if result.warnings:
        _err(f"Note: {result.warnings} validation warning(s); run validate for details.")
    report = score(config, table, result, checkpoint_id)
    markdown = render_score_markdown(report)
    if not args.output:
        sys.stdout.write(markdown)
        return EXIT_OK
    json_path, md_path = _outputs(args.output, (args.config, args.data), args.force)
    write_json(json_path, report)
    md_path.write_text(markdown, encoding="utf-8")
    print(f"Wrote {json_path} and {md_path}")
    return EXIT_OK


def cmd_compare(args) -> int:
    base, base_meta = load_report(args.baseline)
    follow, follow_meta = load_report(args.followup)
    try:
        report = compare(base, follow, base_meta, follow_meta)
    except IncompatibleReports as exc:
        _err("The reports cannot be compared:")
        for reason in exc.reasons:
            _err(f"  - {reason}")
        return EXIT_INCOMPATIBLE
    markdown = render_comparison_markdown(report)
    if not args.output:
        sys.stdout.write(markdown)
        return EXIT_OK
    json_path, md_path = _outputs(args.output, (args.baseline, args.followup), args.force)
    write_json(json_path, report)
    md_path.write_text(markdown, encoding="utf-8")
    excluded = sum(1 for f in report["compatibility"]["flags"] if f["excluded"])
    print(f"Wrote {json_path} and {md_path}")
    if excluded:
        print(f"{excluded} compatibility flag(s) excluded units from the deltas; see the report.")
    return EXIT_OK


# --- parser ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="discoverability-lab",
        description="Reproducible, offline measurement of search and AI discoverability.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a new experiment folder from a prompt pack")
    p.add_argument("directory")
    p.add_argument("--type", choices=schema.TARGET_TYPES, required=True)
    p.add_argument("--name", help="target name used in branded queries")
    p.add_argument("--website", help="official website URL")
    p.add_argument(
        "--set",
        action="append",
        metavar="KEY=VALUE",
        help="fill a prompt template variable, e.g. --set location=Melbourne. Variables: "
        + "; ".join(
            f"{t}: {', '.join(sorted(load_prompt_pack(t).get('variables', {})))}"
            for t in schema.TARGET_TYPES
        ),
    )
    p.add_argument(
        "--sizes", default="5,20", help="requested shortlist sizes to generate (default: 5,20)"
    )
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("sheet", help="write a collection sheet of planned trials")
    p.add_argument("config")
    p.add_argument("--checkpoint", required=True)
    p.add_argument("-o", "--output", help="CSV file to write (default: standard output)")
    p.add_argument("--force", action="store_true", help="overwrite an existing output file")
    p.set_defaults(func=cmd_sheet)

    p = sub.add_parser("validate", help="validate observations against a configuration")
    p.add_argument("config")
    p.add_argument("data")
    p.add_argument("--strict", action="store_true", help="treat warnings as errors")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser("score", help="score one checkpoint")
    p.add_argument("config")
    p.add_argument("data")
    p.add_argument("--checkpoint")
    p.add_argument(
        "-o",
        "--output",
        metavar="PREFIX",
        help="write PREFIX.json and PREFIX.md (default: Markdown to stdout)",
    )
    p.add_argument("--strict", action="store_true", help="treat warnings as errors")
    p.add_argument("--force", action="store_true", help="overwrite existing report files")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("compare", help="compare two checkpoint score reports")
    p.add_argument("baseline")
    p.add_argument("followup")
    p.add_argument(
        "-o",
        "--output",
        metavar="PREFIX",
        help="write PREFIX.json and PREFIX.md (default: Markdown to stdout)",
    )
    p.add_argument("--force", action="store_true", help="overwrite existing report files")
    p.set_defaults(func=cmd_compare)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ConfigError as exc:
        _err("Configuration error:")
        for problem in exc.problems:
            _err(f"  - {problem}")
        return EXIT_INVALID
    except (UsageError, DataFileError, ReportFileError) as exc:
        _err(f"Error: {exc}")
        return EXIT_USAGE
    except OSError as exc:  # e.g. an output folder that cannot be created or written
        _err(f"Error: {exc.strerror or exc}: {exc.filename or ''}".rstrip(": "))
        return EXIT_USAGE
