"""Comparing two checkpoint score reports on matched planned trials."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from discoverability_lab import __version__, schema
from discoverability_lab.scoring import build_segments


class ReportFileError(Exception):
    """A score report could not be read or is not a score report."""


class IncompatibleReports(Exception):
    """The two reports cannot be compared at all (different target or versions)."""

    def __init__(self, reasons: list[str]):
        self.reasons = reasons
        super().__init__("; ".join(reasons))


def load_report(path: str | Path) -> tuple[dict, dict]:
    path = Path(path)
    try:
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
    except OSError as exc:
        raise ReportFileError(f"cannot read {path.name}: {exc.strerror}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ReportFileError(f"{path.name} is not valid JSON") from exc
    if not isinstance(data, dict) or data.get("report_type") != "score":
        raise ReportFileError(f"{path.name} is not a discoverability-lab score report")
    if data.get("schema_version") == schema.SCHEMA_VERSION:
        problem = check_score_report(data)
        if problem:
            raise ReportFileError(f"{path.name} is not a valid score report: {problem}")
    # Other versions are rejected with a clear reason by compare().
    return data, {"file": path.name, "sha256": hashlib.sha256(raw).hexdigest()}


def _is_int(value, minimum: int = 0) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= minimum


def check_score_report(data: dict) -> str | None:
    """Structural and consistency checks for a score report about to be compared.

    Comparison recomputes every metric from the coded trial records, so a hand-edited
    or truncated report must be rejected instead of producing misleading numbers.
    Returns a description of the first problem found, or None.
    """
    for key, kind in (
        ("experiment", dict),
        ("target", dict),
        ("checkpoint", dict),
        ("plan", dict),
        ("cohorts", list),
        ("queries", list),
        ("trials", list),
    ):
        if not isinstance(data.get(key), kind):
            return f"'{key}' is missing or has the wrong type"
    if not isinstance(data["experiment"].get("id"), str):
        return "experiment.id is missing"
    if not isinstance(data["checkpoint"].get("id"), str):
        return "checkpoint.id is missing"
    thresholds = data["plan"].get("rank_thresholds")
    if not isinstance(thresholds, list) or not all(_is_int(t, 1) for t in thresholds):
        return "plan.rank_thresholds must be a list of positive integers"

    cohorts = {}
    for c in data["cohorts"]:
        if not isinstance(c, dict) or not isinstance(c.get("id"), str):
            return "every cohort needs an id"
        if c.get("surface") not in schema.SURFACES:
            return f"cohort {c.get('id')!r} has an invalid surface"
        cohorts[c["id"]] = c
    queries = {}
    for q in data["queries"]:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str):
            return "every query needs an id"
        if q.get("surface") not in schema.SURFACES or q.get("category") not in schema.CATEGORIES:
            return f"query {q['id']!r} has an invalid surface or category"
        requested = q.get("requested_list_length")
        if requested is not None and not _is_int(requested, 1):
            return f"query {q['id']!r} has an invalid requested_list_length"
        if not _is_int(q.get("trials"), 1) or not isinstance(q.get("text_sha256"), str):
            return f"query {q['id']!r} is missing trials or text_sha256"
        if not isinstance(q.get("cohorts"), list):
            return f"query {q['id']!r} is missing its cohort list"
        queries[q["id"]] = q

    statuses = schema.RESPONSE_STATUSES + ("missing",)
    seen = set()
    for t in data["trials"]:
        if not isinstance(t, dict):
            return "every trial must be an object"
        q, c = queries.get(t.get("query_id")), cohorts.get(t.get("cohort_id"))
        where = f"trial {t.get('query_id')}/{t.get('cohort_id')}/{t.get('trial_id')}"
        if q is None or c is None or not _is_int(t.get("trial_id"), 1):
            return f"{where} refers to an unknown query, cohort or trial number"
        key = (q["id"], c["id"], t["trial_id"])
        if key in seen:
            return f"{where} appears twice"
        seen.add(key)
        if t["trial_id"] > q["trials"] or c["id"] not in q["cohorts"]:
            return f"{where} is not in the query's plan"
        if (t.get("surface"), t.get("category"), t.get("requested_list_length")) != (
            q["surface"],
            q["category"],
            q["requested_list_length"],
        ) or c["surface"] != q["surface"]:
            return f"{where} does not match its query definition"
        status = t.get("status")
        if status not in statuses:
            return f"{where} has an invalid status"
        if not _is_int(t.get("attempts")) or not _is_int(t.get("retries")):
            return f"{where} has invalid attempt counts"
        if not isinstance(t.get("has_evidence"), bool):
            return f"{where} has an invalid has_evidence flag"
        enums = (
            ("result_entity_type", schema.ENTITY_TYPES),
            ("task_fulfilment", schema.FULFILMENT),
            ("accuracy", schema.ACCURACY),
        )
        for field, options in enums:
            if t.get(field) is not None and t.get(field) not in options:
                return f"{where} has an invalid {field}"
        for field in ("target_identified", "official_website_cited"):
            if t.get(field) is not None and not isinstance(t.get(field), bool):
                return f"{where} has an invalid {field}"
        for field, minimum in (
            ("returned_list_length", 0),
            ("search_depth", 1),
            ("target_position", 1),
        ):
            if t.get(field) is not None and not _is_int(t.get(field), minimum):
                return f"{where} has an invalid {field}"
        outcome = [
            t.get(f)
            for f in (
                "result_entity_type",
                "task_fulfilment",
                "returned_list_length",
                "search_depth",
                "target_identified",
                "target_position",
                "official_website_cited",
                "accuracy",
            )
        ]
        if status != "completed":
            if any(v is not None for v in outcome):
                return f"{where} has outcome fields but status {status}"
            continue
        if t.get("target_identified") is None:
            return f"{where} is completed but has no target_identified value"
        position = t.get("target_position")
        if position is not None and t["target_identified"] is not True:
            return f"{where} has a position without an identification"
        if q["surface"] == "organic":
            depth = t.get("search_depth")
            if depth is None or (t["target_identified"] and position is None):
                return f"{where} is missing search_depth or position"
            if position is not None and position > depth:
                return f"{where} has a position beyond the search depth"
        else:
            returned = t.get("returned_list_length")
            if t.get("result_entity_type") is None or t.get("task_fulfilment") is None:
                return f"{where} is missing entity type or task fulfilment"
            if position is not None and (returned is None or position > returned):
                return f"{where} has a position beyond the returned list"
    return None


def _hard_checks(base: dict, follow: dict) -> list[str]:
    reasons = []
    for key in ("schema_version", "metrics_version"):
        if base.get(key) != follow.get(key):
            reasons.append(f"{key} differs ({base.get(key)} vs {follow.get(key)})")
        elif base.get(key) != getattr(schema, key.upper()):
            reasons.append(f"{key} {base.get(key)} is not supported by this version")
    bt, ft = base.get("target", {}), follow.get("target", {})
    for key in ("name", "type", "official_website", "official_domains", "aliases"):
        if bt.get(key) != ft.get(key):
            reasons.append(f"target {key} differs ({bt.get(key)!r} vs {ft.get(key)!r})")
    return reasons


def _join(values) -> str:
    return ", ".join(str(v) for v in sorted(values))


def _walk_rates(node: dict, prefix: str = ""):
    for key, value in node.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and "denominator_basis" in value:
            yield path, value
        elif isinstance(value, dict):
            yield from _walk_rates(value, path)


def compare(base: dict, follow: dict, base_meta: dict, follow_meta: dict) -> dict:
    reasons = _hard_checks(base, follow)
    if reasons:
        raise IncompatibleReports(reasons)

    flags: list[dict] = []
    if str(follow["checkpoint"].get("date", "")) < str(base["checkpoint"].get("date", "")):
        flags.append(
            {
                "type": "checkpoint_order",
                "excluded": False,
                "detail": "the follow-up checkpoint is dated before the baseline",
            }
        )
    if base["experiment"]["id"] != follow["experiment"]["id"]:
        flags.append(
            {
                "type": "experiment_id_changed",
                "excluded": False,
                "detail": f"{base['experiment']['id']} → {follow['experiment']['id']}",
            }
        )

    # --- queries -------------------------------------------------------------
    bq = {q["id"]: q for q in base["queries"]}
    fq = {q["id"]: q for q in follow["queries"]}
    excluded_queries: set[str] = set()
    for qid in sorted(bq.keys() | fq.keys()):
        if qid not in fq or qid not in bq:
            side = "baseline" if qid in bq else "follow-up"
            flags.append(
                {
                    "type": "query_only_in_one_checkpoint",
                    "query_id": qid,
                    "excluded": True,
                    "detail": f"present only in the {side}",
                }
            )
            excluded_queries.add(qid)
            continue
        b, f = bq[qid], fq[qid]
        checks = (
            ("query_text_changed", "text_sha256", "wording differs"),
            ("requested_length_changed", "requested_list_length", None),
            ("query_definition_changed", "category", None),
            ("query_definition_changed", "surface", None),
            ("trial_definition_changed", "trials", None),
        )
        for flag_type, field, detail in checks:
            if b[field] != f[field]:
                flags.append(
                    {
                        "type": flag_type,
                        "query_id": qid,
                        "excluded": True,
                        "detail": detail or f"{field}: {b[field]!r} → {f[field]!r}",
                    }
                )
                excluded_queries.add(qid)
        if sorted(b["cohorts"]) != sorted(f["cohorts"]):
            flags.append(
                {
                    "type": "query_cohorts_changed",
                    "query_id": qid,
                    "excluded": False,
                    "detail": "only cohorts planned in both checkpoints are compared",
                }
            )

    # --- cohorts -------------------------------------------------------------
    bc = {c["id"]: c for c in base["cohorts"]}
    fc = {c["id"]: c for c in follow["cohorts"]}
    excluded_cohorts: set[str] = set()
    for cid in sorted(bc.keys() | fc.keys()):
        if cid not in fc or cid not in bc:
            side = "baseline" if cid in bc else "follow-up"
            flags.append(
                {
                    "type": "cohort_only_in_one_checkpoint",
                    "cohort_id": cid,
                    "excluded": True,
                    "detail": f"present only in the {side}",
                }
            )
            excluded_cohorts.add(cid)
            continue
        changed = [k for k in bc[cid] if k != "id" and bc[cid][k] != fc[cid].get(k)]
        if changed:
            detail = ", ".join(f"{k}: {bc[cid][k]!r} → {fc[cid].get(k)!r}" for k in changed)
            flags.append(
                {"type": "cohort_changed", "cohort_id": cid, "excluded": True, "detail": detail}
            )
            excluded_cohorts.add(cid)

    thresholds = sorted(
        set(base["plan"]["rank_thresholds"]) & set(follow["plan"]["rank_thresholds"])
    )
    if base["plan"]["rank_thresholds"] != follow["plan"]["rank_thresholds"]:
        flags.append(
            {
                "type": "rank_thresholds_changed",
                "excluded": False,
                "detail": f"using the shared thresholds {_join(thresholds)}",
            }
        )

    def key(t: dict) -> tuple:
        return (t["query_id"], t["cohort_id"], t["trial_id"])

    def usable(t: dict) -> bool:
        return t["query_id"] not in excluded_queries and t["cohort_id"] not in excluded_cohorts

    # --- organic search depth -------------------------------------------------------
    excluded_pairs: set[tuple] = set()
    pairs = {
        (t["query_id"], t["cohort_id"])
        for t in base["trials"]
        if t["surface"] == "organic" and usable(t)
    }
    for pair in sorted(pairs):

        def depths(report: dict, pair=pair) -> set:
            return {
                t["search_depth"]
                for t in report["trials"]
                if (t["query_id"], t["cohort_id"]) == pair and t["search_depth"] is not None
            }

        bd, fd = depths(base), depths(follow)
        # Depths must be identical across both checkpoints for this query and cohort.
        if bd and fd and len(bd | fd) > 1:
            flags.append(
                {
                    "type": "search_depth_changed",
                    "query_id": pair[0],
                    "cohort_id": pair[1],
                    "excluded": True,
                    "detail": f"inspected depths {_join(bd)} → {_join(fd)}",
                }
            )
            excluded_pairs.add(pair)

    base_keys = {key(t) for t in base["trials"] if usable(t)}
    follow_keys = {key(t) for t in follow["trials"] if usable(t)}
    matched = {k for k in base_keys & follow_keys if (k[0], k[1]) not in excluded_pairs}

    b_trials = [t for t in base["trials"] if key(t) in matched]
    f_trials = [t for t in follow["trials"] if key(t) in matched]
    order = [c["id"] for c in base["cohorts"]]
    b_ai, b_org = build_segments(b_trials, order, tuple(thresholds))
    f_ai, f_org = build_segments(f_trials, order, tuple(thresholds))

    def pair_segments(bs: list[dict], fs: list[dict]) -> list[dict]:
        def seg_key(s: dict) -> tuple:
            return (s["cohort_id"], s["category"], s["requested_list_length"])

        f_by = {seg_key(s): s for s in fs}
        out = []
        for b in bs:
            f = f_by[seg_key(b)]
            f_rates = dict(_walk_rates(f["rates"]))
            deltas = {}
            for path, br in _walk_rates(b["rates"]):
                fr = f_rates[path]
                delta = None
                if br["value"] is not None and fr["value"] is not None:
                    delta = round((fr["value"] - br["value"]) * 100, 2)
                deltas[path] = {"baseline": br, "followup": fr, "delta_pp": delta}
            out.append(
                {
                    "cohort_id": b["cohort_id"],
                    "category": b["category"],
                    "requested_list_length": b["requested_list_length"],
                    "query_ids": b["query_ids"],
                    "counts": {"baseline": b["counts"], "followup": f["counts"]},
                    "metrics": deltas,
                }
            )
        return out

    return {
        "report_type": "comparison",
        "tool": {"name": "ai-discoverability-lab", "version": __version__},
        "schema_version": schema.SCHEMA_VERSION,
        "metrics_version": schema.METRICS_VERSION,
        "synthetic": bool(base.get("synthetic") or follow.get("synthetic")),
        "target": base["target"],
        "baseline": {
            "checkpoint": base["checkpoint"],
            "experiment_id": base["experiment"]["id"],
            "report": base_meta,
        },
        "followup": {
            "checkpoint": follow["checkpoint"],
            "experiment_id": follow["experiment"]["id"],
            "report": follow_meta,
        },
        "compatibility": {"comparable": True, "flags": flags},
        "matching": {
            "matched_planned_trials": len(matched),
            "baseline_planned_trials": len(base["trials"]),
            "followup_planned_trials": len(follow["trials"]),
            "baseline_trials_excluded": len(base["trials"]) - len(b_trials),
            "followup_trials_excluded": len(follow["trials"]) - len(f_trials),
            "baseline_missing_in_matched": sum(1 for t in b_trials if t["status"] == "missing"),
            "followup_missing_in_matched": sum(1 for t in f_trials if t["status"] == "missing"),
        },
        "ai_segments": pair_segments(b_ai, f_ai),
        "organic_segments": pair_segments(b_org, f_org),
        "disclaimer": schema.DISCLAIMER + " Percentage-point changes are associations between "
        "checkpoints, not evidence that any intervention caused them.",
    }
