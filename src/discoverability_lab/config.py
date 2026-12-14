"""Experiment configuration: loading, validation and the planned trial matrix."""

from __future__ import annotations

import datetime as _dt
import hashlib
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from discoverability_lab import schema

_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_PLACEHOLDER_RE = re.compile(r"\{[a-z_]+\}")


class ConfigError(Exception):
    """Raised when an experiment configuration is invalid. Carries every problem found."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("; ".join(problems))


@dataclass(frozen=True)
class Target:
    name: str
    type: str
    official_website: str
    official_domains: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()

    def domains(self) -> tuple[str, ...]:
        """Normalised official domains used for citation matching."""
        found = [normalise_host(self.official_website)]
        found += [normalise_host(d) for d in self.official_domains]
        return tuple(sorted({d for d in found if d}))

    def fingerprint(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "official_website": self.official_website,
            "official_domains": list(self.domains()),
            "aliases": sorted(self.aliases),
        }


@dataclass(frozen=True)
class Checkpoint:
    id: str
    date: str
    label: str = ""


@dataclass(frozen=True)
class Cohort:
    id: str
    surface: str
    platform: str
    model: str
    search_mode: str
    authentication: str
    personalisation: str
    geography: str

    def attributes(self) -> dict:
        return {
            "surface": self.surface,
            "platform": self.platform,
            "model": self.model,
            "search_mode": self.search_mode,
            "authentication": self.authentication,
            "personalisation": self.personalisation,
            "geography": self.geography,
        }


@dataclass(frozen=True)
class Query:
    id: str
    surface: str
    category: str
    text: str
    requested_list_length: int | None
    trials: int
    cohorts: tuple[str, ...] | None = None

    @property
    def text_sha256(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class TrialKey:
    checkpoint_id: str
    query_id: str
    cohort_id: str
    trial_id: int


@dataclass(frozen=True)
class Config:
    schema_version: int
    experiment_id: str
    title: str
    synthetic: bool
    target: Target
    checkpoints: tuple[Checkpoint, ...]
    trials_per_query: int
    rank_thresholds: tuple[int, ...]
    cohorts: tuple[Cohort, ...]
    queries: tuple[Query, ...]
    source_name: str = ""
    source_sha256: str = ""

    def checkpoint(self, checkpoint_id: str) -> Checkpoint | None:
        return next((c for c in self.checkpoints if c.id == checkpoint_id), None)

    def cohort(self, cohort_id: str) -> Cohort | None:
        return next((c for c in self.cohorts if c.id == cohort_id), None)

    def query(self, query_id: str) -> Query | None:
        return next((q for q in self.queries if q.id == query_id), None)

    def cohorts_for(self, query: Query) -> tuple[Cohort, ...]:
        """Cohorts a query is planned against: same surface, optionally restricted."""
        return tuple(
            c
            for c in self.cohorts
            if c.surface == query.surface and (query.cohorts is None or c.id in query.cohorts)
        )

    def planned_trials(self, checkpoint_id: str) -> list[TrialKey]:
        keys = []
        for query in self.queries:
            for cohort in self.cohorts_for(query):
                for trial in range(1, query.trials + 1):
                    keys.append(TrialKey(checkpoint_id, query.id, cohort.id, trial))
        return keys


# --- URL matching ------------------------------------------------------------


def normalise_host(value: str) -> str:
    """Return the lower-case host of a URL or bare domain, without a leading ``www.``."""
    value = (value or "").strip()
    if not value:
        return ""
    if "://" not in value:
        value = "//" + value
    try:
        host = urlsplit(value).hostname or ""
    except ValueError:
        return ""
    host = host.lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def is_web_address(value: str) -> bool:
    """An http(s) URL or a bare domain whose host contains a dot."""
    value = (value or "").strip()
    if "://" in value:
        if value.split("://", 1)[0].lower() not in ("http", "https"):
            return False
    elif ":" in value.split("/", 1)[0]:
        return False  # e.g. mailto: or javascript: pseudo-URLs
    host = normalise_host(value)
    return bool(host) and "." in host and " " not in host


def url_matches_official(url: str, domains: tuple[str, ...]) -> bool:
    """True if ``url`` is on an official domain or one of its subdomains.

    Look-alikes such as ``example.com.evil.test`` or ``notexample.com`` never match.
    """
    host = normalise_host(url)
    if not host:
        return False
    return any(host == d or host.endswith("." + d) for d in domains)


# --- Loading -----------------------------------------------------------------


def load_config(path: str | Path) -> Config:
    path = Path(path)
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise ConfigError([f"cannot read configuration: {exc.strerror}"]) from exc
    try:
        data = tomllib.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise ConfigError([f"configuration is not valid TOML: {exc}"]) from exc
    return parse_config(
        data, source_name=path.name, source_sha256=hashlib.sha256(raw_bytes).hexdigest()
    )


def parse_config(data: dict, source_name: str = "", source_sha256: str = "") -> Config:
    problems: list[str] = []

    def table(name: str) -> dict:
        value = data.get(name)
        if not isinstance(value, dict):
            problems.append(f"[{name}] table is required")
            return {}
        return value

    def array(name: str) -> list[dict]:
        value = data.get(name)
        if not isinstance(value, list) or not value:
            problems.append(f"at least one [[{name}]] entry is required")
            return []
        if not all(isinstance(v, dict) for v in value):
            problems.append(f"[[{name}]] entries must be tables")
            return []
        return value

    def text(obj: dict, key: str, where: str, required: bool = True) -> str:
        value = obj.get(key, "")
        if not isinstance(value, str):
            problems.append(f"{where}.{key} must be a string")
            return ""
        value = value.strip()
        if required and not value:
            problems.append(f"{where}.{key} is required")
        return value

    def choice(obj: dict, key: str, where: str, options: tuple[str, ...]) -> str:
        value = text(obj, key, where)
        if value and value not in options:
            problems.append(f"{where}.{key} must be one of {', '.join(options)} (got {value!r})")
        return value

    def ident(obj: dict, key: str, where: str) -> str:
        value = text(obj, key, where)
        if value and not _ID_RE.match(value):
            problems.append(
                f"{where}.{key} {value!r} must be 1-64 letters, digits, '.', '_' or '-'"
            )
        return value

    def positive_int(value, where: str) -> int | None:
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or not 1 <= value <= schema.MAX_COUNT
        ):
            problems.append(f"{where} must be an integer from 1 to {schema.MAX_COUNT}")
            return None
        return value

    version = data.get("schema_version")
    if version != schema.SCHEMA_VERSION:
        problems.append(f"schema_version must be {schema.SCHEMA_VERSION} (got {version!r})")

    exp = table("experiment")
    experiment_id = ident(exp, "id", "experiment")
    title = text(exp, "title", "experiment", required=False)
    synthetic = exp.get("synthetic", False)
    if not isinstance(synthetic, bool):
        problems.append("experiment.synthetic must be true or false")
        synthetic = False

    tgt = table("target")
    target_name = text(tgt, "name", "target")
    target_type = choice(tgt, "type", "target", schema.TARGET_TYPES)
    website = text(tgt, "official_website", "target")
    if website and not is_web_address(website):
        problems.append(
            "target.official_website must be an http(s) URL or a domain such as www.example.com"
        )
    domains = tgt.get("official_domains", [])
    aliases = tgt.get("aliases", [])
    for key, value in (("official_domains", domains), ("aliases", aliases)):
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            problems.append(f"target.{key} must be a list of strings")
    if isinstance(domains, list):
        for d in domains:
            if isinstance(d, str) and not is_web_address(d):
                problems.append(f"target.official_domains entry {d!r} is not a valid domain")
    target = Target(
        name=target_name,
        type=target_type,
        official_website=website,
        official_domains=tuple(d for d in domains if isinstance(d, str))
        if isinstance(domains, list)
        else (),
        aliases=tuple(a.strip() for a in aliases if isinstance(a, str))
        if isinstance(aliases, list)
        else (),
    )

    checkpoints = []
    for i, cp in enumerate(array("checkpoints")):
        where = f"checkpoints[{i}]"
        cid = ident(cp, "id", where)
        date = cp.get("date", "")
        if isinstance(date, _dt.date):
            date = date.isoformat()
        elif isinstance(date, str):
            try:
                _dt.date.fromisoformat(date)
            except ValueError:
                problems.append(f"{where}.date must be an ISO date such as 2027-01-31")
        else:
            problems.append(f"{where}.date must be an ISO date")
            date = ""
        checkpoints.append(Checkpoint(cid, date, text(cp, "label", where, required=False)))

    plan = data.get("plan", {})
    if not isinstance(plan, dict):
        problems.append("[plan] must be a table")
        plan = {}
    trials_per_query = positive_int(plan.get("trials_per_query", 1), "plan.trials_per_query") or 1
    thresholds = plan.get("rank_thresholds", list(schema.DEFAULT_RANK_THRESHOLDS))
    if (
        not isinstance(thresholds, list)
        or not thresholds
        or any(
            isinstance(t, bool) or not isinstance(t, int) or not 1 <= t <= schema.MAX_COUNT
            for t in thresholds
        )
    ):
        problems.append(
            f"plan.rank_thresholds must be a list of integers from 1 to {schema.MAX_COUNT}"
        )
        thresholds = list(schema.DEFAULT_RANK_THRESHOLDS)
    thresholds = tuple(sorted(set(thresholds)))

    cohorts = []
    for i, co in enumerate(array("cohorts")):
        where = f"cohorts[{i}]"
        cohorts.append(
            Cohort(
                id=ident(co, "id", where),
                surface=choice(co, "surface", where, schema.SURFACES),
                platform=text(co, "platform", where),
                model=text(co, "model", where),
                search_mode=text(co, "search_mode", where),
                authentication=choice(co, "authentication", where, schema.AUTHENTICATION),
                personalisation=choice(co, "personalisation", where, schema.PERSONALISATION),
                geography=text(co, "geography", where),
            )
        )

    queries = []
    for i, qu in enumerate(array("queries")):
        where = f"queries[{i}]"
        qid = ident(qu, "id", where)
        surface = choice(qu, "surface", where, schema.SURFACES)
        category = choice(qu, "category", where, schema.CATEGORIES)
        qtext = text(qu, "text", where)
        unfilled = _PLACEHOLDER_RE.findall(qtext)
        if unfilled:
            problems.append(
                f"{where}.text still contains template placeholders {', '.join(unfilled)}"
            )
        requested = qu.get("requested_list_length")
        if requested is not None:
            requested = positive_int(requested, f"{where}.requested_list_length")
            if surface == "organic":
                problems.append(f"{where}: organic queries cannot set requested_list_length")
        trials = positive_int(qu.get("trials", trials_per_query), f"{where}.trials") or 1
        restrict = qu.get("cohorts")
        if restrict is not None:
            if not isinstance(restrict, list) or not all(isinstance(c, str) for c in restrict):
                problems.append(f"{where}.cohorts must be a list of cohort ids")
                restrict = None
            else:
                restrict = tuple(restrict)
        queries.append(Query(qid, surface, category, qtext, requested, trials, restrict))

    for label, items in (("checkpoint", checkpoints), ("cohort", cohorts), ("query", queries)):
        seen: set[str] = set()
        for item in items:
            if item.id and item.id in seen:
                problems.append(f"duplicate {label} id {item.id!r}")
            seen.add(item.id)

    cohort_by_id = {c.id: c for c in cohorts}
    for q in queries:
        if q.cohorts is not None:
            for cid in q.cohorts:
                c = cohort_by_id.get(cid)
                if c is None:
                    problems.append(f"query {q.id!r} lists unknown cohort {cid!r}")
                elif c.surface != q.surface:
                    problems.append(
                        f"query {q.id!r} ({q.surface}) lists cohort {cid!r} on surface {c.surface}"
                    )
        candidates = [
            c
            for c in cohorts
            if c.surface == q.surface and (q.cohorts is None or c.id in q.cohorts)
        ]
        if q.surface and not candidates:
            problems.append(f"query {q.id!r} has no cohort on the {q.surface} surface")

    # Values copied into collection sheets must not be read as spreadsheet formulas.
    sheet_values = [(f"queries {q.id!r} text", q.text) for q in queries]
    for c in cohorts:
        sheet_values += [(f"cohorts {c.id!r} {a}", getattr(c, a)) for a in schema.COHORT_ATTRIBUTES]
    for where, value in sheet_values:
        if isinstance(value, str) and value.startswith(schema.FORMULA_PREFIXES):
            problems.append(
                f"{where} must not start with {value[0]!r}: spreadsheet applications could "
                "run it as a formula"
            )

    if problems:
        raise ConfigError(problems)

    return Config(
        schema_version=schema.SCHEMA_VERSION,
        experiment_id=experiment_id,
        title=title,
        synthetic=synthetic,
        target=target,
        checkpoints=tuple(checkpoints),
        trials_per_query=trials_per_query,
        rank_thresholds=thresholds,
        cohorts=tuple(cohorts),
        queries=tuple(queries),
        source_name=source_name,
        source_sha256=source_sha256,
    )
