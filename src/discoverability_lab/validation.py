"""Row-level and cross-row validation of observations against a configuration."""

from __future__ import annotations

import datetime as _dt
from collections import defaultdict
from dataclasses import dataclass, field

from discoverability_lab import schema
from discoverability_lab.config import Config, url_matches_official
from discoverability_lab.records import Attempt, RawTable, is_placeholder


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    line: int | None = None

    @property
    def severity(self) -> str:
        return schema.ISSUE_CODES[self.code][0]

    def format(self) -> str:
        where = f"line {self.line}: " if self.line else ""
        return f"{self.severity.upper()} {self.code} {where}{self.message}"


@dataclass
class ValidationResult:
    issues: list[Issue] = field(default_factory=list)
    attempts: list[Attempt] = field(default_factory=list)
    placeholder_rows: int = 0
    checkpoints_seen: set[str] = field(default_factory=set)

    def count(self, severity: str) -> int:
        return sum(1 for i in self.issues if i.severity == severity)

    @property
    def errors(self) -> int:
        return self.count(schema.ERROR)

    @property
    def warnings(self) -> int:
        return self.count(schema.WARNING)

    def ok(self, strict: bool = False) -> bool:
        return self.errors == 0 and (not strict or self.warnings == 0)

    def summary(self) -> dict:
        return {
            "errors": self.errors,
            "warnings": self.warnings,
            "info": self.count(schema.INFO),
            "placeholder_rows": self.placeholder_rows,
        }


class _Row:
    """Helper that parses one CSV row and records issues against its line."""

    def __init__(self, line: int, cells: dict[str, str], issues: list[Issue]):
        self.line = line
        self.cells = cells
        self.issues = issues
        self.failed = False

    def issue(self, code: str, message: str) -> None:
        self.issues.append(Issue(code, message, self.line))
        if schema.ISSUE_CODES[code][0] == schema.ERROR:
            self.failed = True

    def get(self, col: str) -> str:
        return self.cells.get(col, "")

    def integer(self, col: str, minimum: int = 0) -> int | None:
        value = self.get(col)
        if not value:
            return None
        try:
            number = int(value)
        except ValueError:
            self.issue("E011", f"{col}={value!r}")
            return None
        if number < minimum:
            self.issue("E011", f"{col}={value!r} must be at least {minimum}")
            return None
        return number

    def option(self, col: str, options: tuple[str, ...]) -> str | None:
        value = self.get(col)
        if not value:
            return None
        if value not in options:
            self.issue("E012", f"{col}={value!r}; expected one of {', '.join(options)}")
            return None
        return value

    def require(self, col: str, value) -> None:
        if value is None and not self.get(col):
            self.issue("E018", f"{col} is required")

    def forbid(self, cols: tuple[str, ...], reason: str) -> None:
        for col in cols:
            if self.get(col):
                self.issue("E019", f"{col} must be blank {reason}")


AI_ONLY = (
    "result_entity_type",
    "task_fulfilment",
    "returned_list_length",
    "official_website_cited",
    "cited_official_url",
    "accuracy",
)
OUTCOME_FIELDS = (
    "result_entity_type",
    "task_fulfilment",
    "returned_list_length",
    "search_depth",
    "target_identified",
    "target_position",
    "official_website_cited",
    "cited_official_url",
    "accuracy",
)


def validate(config: Config, table: RawTable) -> ValidationResult:
    result = ValidationResult()
    issues = result.issues

    duplicated = sorted({h for h in table.header if h and table.header.count(h) > 1})
    if duplicated:
        issues.append(Issue("E001", "duplicate column(s): " + ", ".join(duplicated)))
        return result
    missing_cols = [c for c in schema.CSV_COLUMNS if c not in table.header]
    if missing_cols:
        issues.append(Issue("E001", ", ".join(missing_cols)))
        return result
    extra = [c for c in table.header if c not in schema.CSV_COLUMNS]
    if extra:
        issues.append(Issue("W104", ", ".join(extra)))

    domains = config.target.domains()

    overflow = set(table.overflow_lines)
    for line, cells in table.rows:
        row = _Row(line, cells, issues)
        if line in overflow:
            row.issue("E028", "cells beyond the last header column")
        attempt = _parse_row(config, row, domains)
        cp = row.get("checkpoint_id")
        if cp and config.checkpoint(cp):
            result.checkpoints_seen.add(cp)
        if attempt == "placeholder":
            result.placeholder_rows += 1
        elif attempt is not None and not row.failed:
            result.attempts.append(attempt)

    if result.placeholder_rows:
        issues.append(Issue("I201", f"{result.placeholder_rows} row(s)"))

    _check_trials(config, result)
    return result


def _parse_row(config: Config, row: _Row, domains: tuple[str, ...]):
    # --- identity ---
    if row.get("experiment_id") != config.experiment_id:
        row.issue("E002", f"{row.get('experiment_id')!r} (expected {config.experiment_id!r})")
    checkpoint_id = row.get("checkpoint_id")
    if config.checkpoint(checkpoint_id) is None:
        row.issue("E003", repr(checkpoint_id))
    query = config.query(row.get("query_id"))
    if query is None:
        row.issue("E004", repr(row.get("query_id")))
    cohort = config.cohort(row.get("cohort_id"))
    if cohort is None:
        row.issue("E005", repr(row.get("cohort_id")))
    if query and cohort and cohort not in config.cohorts_for(query):
        row.issue("E006", f"{query.id} on {cohort.id}")
    trial_id = row.integer("trial_id", minimum=1)
    row.require("trial_id", trial_id)
    attempt_no = row.integer("attempt", minimum=1)
    row.require("attempt", attempt_no)
    if query and trial_id is not None and trial_id > query.trials:
        row.issue("E014", f"trial_id {trial_id} but {query.id} plans {query.trials} trial(s)")

    # --- execution context must match the configuration ---
    if query:
        if row.get("query_text") != query.text:
            row.issue("E007", f"{query.id}: {row.get('query_text')!r}")
        if row.get("query_category") != query.category:
            row.issue(
                "E008", f"{query.id}: {row.get('query_category')!r} (expected {query.category!r})"
            )
        expected_len = (
            "" if query.requested_list_length is None else str(query.requested_list_length)
        )
        if row.get("requested_list_length") != expected_len:
            row.issue(
                "E010",
                f"{query.id}: {row.get('requested_list_length')!r} (expected {expected_len!r})",
            )
    if cohort:
        for attr in schema.COHORT_ATTRIBUTES:
            if row.get(attr) != getattr(cohort, attr):
                row.issue(
                    "E009",
                    f"{attr}={row.get(attr)!r} (cohort {cohort.id} expects "
                    f"{getattr(cohort, attr)!r})",
                )

    # --- placeholder rows ---
    if not row.get("response_status"):
        if is_placeholder(row.cells):
            return "placeholder"
        row.issue("E027", "fill in response_status or clear the outcome fields")
        return None

    timestamp = row.get("timestamp")
    try:
        parsed = _dt.datetime.fromisoformat(timestamp) if timestamp else None
    except ValueError:
        parsed = None
    if parsed is None or parsed.tzinfo is None:
        row.issue("E013", repr(timestamp))

    status = row.option("response_status", schema.RESPONSE_STATUSES)
    if status is None or query is None or cohort is None:
        return None
    surface = query.surface

    entity = fulfilment = accuracy = None
    returned = depth = position = None
    identified = cited = None

    if status != "completed":
        if surface == "organic" and status == "refusal":
            row.issue("E024", "use technical_failure for blocked or unavailable results")
        row.forbid(OUTCOME_FIELDS, f"when response_status is {status}")
    elif surface == "ai":
        row.forbid(("search_depth",), "on the ai surface")
        entity = row.option("result_entity_type", schema.ENTITY_TYPES)
        row.require("result_entity_type", entity)
        fulfilment = row.option("task_fulfilment", schema.FULFILMENT)
        row.require("task_fulfilment", fulfilment)
        if entity == "wrong" and fulfilment not in (None, "none"):
            row.issue("E023", "a wrong entity type can only have task_fulfilment none")
        if fulfilment == "full" and entity not in (None, "correct"):
            row.issue("E023", "full fulfilment requires result_entity_type correct")
        returned = row.integer("returned_list_length", minimum=0)
        if query.requested_list_length is not None:
            row.require("returned_list_length", returned)
            if (
                fulfilment == "full"
                and returned is not None
                and returned < query.requested_list_length
            ):
                row.issue(
                    "E023",
                    f"full fulfilment needs at least {query.requested_list_length} items "
                    f"(returned {returned}); use partial",
                )
        identified = _yes_no(row, "target_identified")
        row.require("target_identified", identified)
        cited = _yes_no(row, "official_website_cited")
        row.require("official_website_cited", cited)
        url = row.get("cited_official_url")
        if url:
            if cited is not True:
                row.issue("E026", "set official_website_cited to yes or clear the URL")
            elif not url_matches_official(url, domains):
                row.issue("E025", f"{url!r} is not on {', '.join(domains)}")
        position = row.integer("target_position", minimum=1)
        if position is not None:
            if identified is not True:
                row.issue("E021", f"target_position={position}")
            elif returned is None:
                row.issue("E020", "returned_list_length is required when a position is given")
            elif position > returned:
                row.issue("E020", f"position {position} > returned_list_length {returned}")
        accuracy = row.option("accuracy", schema.ACCURACY)
        if identified is True:
            row.require("accuracy", accuracy)
        elif row.get("accuracy"):
            row.issue("E019", "accuracy must be blank when the target was not identified")
        if (
            query.requested_list_length is not None
            and returned is not None
            and returned != query.requested_list_length
        ):
            row.issues.append(
                Issue(
                    "I202",
                    f"{query.id}: requested {query.requested_list_length}, returned {returned}",
                    row.line,
                )
            )
    else:  # organic, completed
        row.forbid(AI_ONLY, "on the organic surface")
        depth = row.integer("search_depth", minimum=1)
        row.require("search_depth", depth)
        identified = _yes_no(row, "target_identified")
        row.require("target_identified", identified)
        position = row.integer("target_position", minimum=1)
        if identified is True and position is None:
            row.issue("E022", "record the organic position of the official website")
        if position is not None:
            if identified is not True:
                row.issue("E021", f"target_position={position}")
            elif depth is not None and position > depth:
                row.issue("E020", f"position {position} > search_depth {depth}")

    has_evidence = bool(row.get("evidence_ref"))
    if status in schema.DELIVERED_STATUSES and not has_evidence:
        row.issues.append(
            Issue("W101", f"{query.id} on {cohort.id} trial {row.get('trial_id')}", row.line)
        )

    if row.failed:
        return None
    return Attempt(
        line=row.line,
        checkpoint_id=row.get("checkpoint_id"),
        query_id=query.id,
        cohort_id=cohort.id,
        trial_id=trial_id,
        attempt=attempt_no,
        timestamp=timestamp,
        surface=surface,
        category=query.category,
        requested_list_length=query.requested_list_length,
        response_status=status,
        result_entity_type=entity,
        task_fulfilment=fulfilment,
        returned_list_length=returned,
        search_depth=depth,
        target_identified=identified,
        target_position=position,
        official_website_cited=cited,
        accuracy=accuracy,
        has_evidence=has_evidence,
    )


def _yes_no(row: _Row, col: str) -> bool | None:
    value = row.option(col, schema.YES_NO)
    return None if value is None else value == "yes"


def _check_trials(config: Config, result: ValidationResult) -> None:
    issues = result.issues
    by_trial: dict[tuple, list[Attempt]] = defaultdict(list)
    for a in result.attempts:
        by_trial[a.trial_key].append(a)

    bad_keys: set[tuple] = set()
    for key, attempts in by_trial.items():
        numbers = [a.attempt for a in attempts]
        seen: set[int] = set()
        for a in attempts:
            if a.attempt in seen:
                issues.append(Issue("E015", f"{_fmt_key(key)} attempt {a.attempt}", a.line))
                bad_keys.add(key)
            seen.add(a.attempt)
        if sorted(seen) != list(range(1, len(seen) + 1)):
            issues.append(
                Issue("E016", f"{_fmt_key(key)} has attempts {sorted(numbers)}", attempts[0].line)
            )
            bad_keys.add(key)
        ordered = sorted(attempts, key=lambda a: a.attempt)
        for earlier, later in zip(ordered, ordered[1:], strict=False):
            if earlier.attempt == later.attempt:
                continue
            if earlier.response_status not in schema.RETRYABLE_STATUSES:
                issues.append(
                    Issue(
                        "E017",
                        f"{_fmt_key(key)} attempt {later.attempt} follows "
                        f"a {earlier.response_status} attempt",
                        later.line,
                    )
                )
                bad_keys.add(key)
            try:
                if _dt.datetime.fromisoformat(later.timestamp) < _dt.datetime.fromisoformat(
                    earlier.timestamp
                ):
                    issues.append(
                        Issue("W103", f"{_fmt_key(key)} attempt {later.attempt}", later.line)
                    )
            except ValueError:
                pass

    if bad_keys:
        result.attempts = [a for a in result.attempts if a.trial_key not in bad_keys]

    observed = {a.trial_key for a in result.attempts} | bad_keys
    for checkpoint_id in sorted(result.checkpoints_seen):
        missing = [
            k
            for k in config.planned_trials(checkpoint_id)
            if (k.checkpoint_id, k.query_id, k.cohort_id, k.trial_id) not in observed
        ]
        if missing:
            sample = ", ".join(f"{k.query_id}/{k.cohort_id}/{k.trial_id}" for k in missing[:5])
            more = f" and {len(missing) - 5} more" if len(missing) > 5 else ""
            issues.append(
                Issue(
                    "W102", f"checkpoint {checkpoint_id}: {len(missing)} trial(s) ({sample}{more})"
                )
            )


def _fmt_key(key: tuple) -> str:
    return f"{key[0]}/{key[1]}/{key[2]}/trial {key[3]}"
