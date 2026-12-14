"""Markdown and JSON rendering. Reports contain coded results only, never notes,
evidence references, timestamps or local file paths."""

from __future__ import annotations

import json
import re
from pathlib import Path

from discoverability_lab.metrics import BASIS_LABELS, format_rate

SYNTHETIC_BANNER = (
    "> **SYNTHETIC DATA.** This report was generated from fictional example data. "
    "It describes no real person, product, business or platform."
)

_LABELS = {
    "discovery.per_planned_trial": "AI discovery rate",
    "discovery.per_delivered_response": "AI discovery rate",
    "discovery.per_completed_response": "AI discovery rate",
    "discovery.per_fully_fulfilled_response": "AI discovery rate",
    "query_discovery.per_planned_query": "Query-level discovery rate",
    "query_discovery.per_query_with_delivered_response": "Query-level discovery rate",
    "entity_type.correct": "Correct entity type (strict)",
    "entity_type.mixed": "Mixed entity type",
    "entity_type.correct_or_mixed": "Correct or mixed entity type (combined)",
    "entity_type.wrong": "Wrong entity type",
    "task_fulfilment.full": "Full task fulfilment",
    "task_fulfilment.partial": "Partial task fulfilment",
    "task_fulfilment.none": "No task fulfilment",
    "list_length.exact": "Returned list length equals requested",
    "list_length.longer": "Returned list longer than requested",
    "list_length.shorter": "Returned list shorter than requested",
    "rank_coverage": "Rank coverage (identifications with a position)",
    "within_requested_shortlist": "Within requested shortlist",
    "website_citation.per_completed_response": "Official website citation",
    "website_citation.per_identified_response": "Official website citation (when identified)",
    "accuracy.accurate": "Accurate information",
    "accuracy.partially_accurate": "Partially accurate information",
    "accuracy.inaccurate": "Inaccurate information",
    "coverage.observed": "Coverage: observed",
    "coverage.delivered": "Coverage: delivered",
    "coverage.completed": "Coverage: completed",
    "coverage.evidence": "Evidence coverage",
    "found.per_completed_observation": "Official website found within inspected depth",
    "found.per_planned_trial": "Official website found within inspected depth",
}
_TOPK = re.compile(r"^top_k\.(\d+)\.(\w+)$")


def label(path: str) -> str:
    match = _TOPK.match(path)
    if match:
        k, kind = match.groups()
        return {
            "per_completed_response": f"Top-{k} appearance",
            "per_fully_fulfilled_response": f"Top-{k} appearance (fully fulfilled only)",
            "per_eligible_observation": f"Organic top-{k}",
            "eligibility_coverage": f"Organic top-{k} eligibility coverage",
        }.get(kind, path)
    return _LABELS.get(path, path)


def md(value) -> str:
    """Escape a user-supplied value for Markdown: table pipes, line breaks and raw HTML."""
    text = "" if value is None else str(value)
    text = text.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")
    for char in "[]`":  # no links, images or code spans from user-supplied text
        text = text.replace(char, "\\" + char)
    return text.replace("<", "&lt;").replace(">", "&gt;")


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _walk(node: dict, prefix: str = ""):
    for key, value in node.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict) and "denominator_basis" in value:
            yield path, value
        elif isinstance(value, dict):
            yield from _walk(value, path)


def _requested(value) -> str:
    return "open (no list requested)" if value is None else str(value)


def _header(report: dict, title: str) -> list[str]:
    lines = [f"# {title}", ""]
    if report.get("synthetic"):
        lines += [SYNTHETIC_BANNER, ""]
    return lines


_READING_GUIDE = [
    "## How to read this report",
    "",
    "- Every rate is shown as `percent (numerator/denominator)` with its denominator named. "
    "`n/a (0/0)` means the rate is undefined because nothing was eligible. It is not 0%.",
    "- Cohorts (platform, model, search mode, authentication, personalisation, geography) "
    "are never pooled. Branded and unbranded queries and each requested list length are "
    "reported separately.",
    "- Refusals are delivered responses. They count as non-identification in the planned and "
    "delivered denominators and are never silently dropped.",
    "- Top-k appearances count only identifications with a recorded position. Appearing 5th in "
    "a list of 20 is not the same as being selected for a requested list of 5.",
    "- Organic search positions are reported separately from AI recommendation positions.",
    "",
]


def render_score_markdown(report: dict) -> str:
    title = report["experiment"]["title"] or report["experiment"]["id"]
    tgt = report["target"]
    cp = report["checkpoint"]
    val = report["validation"]
    lines = _header(report, f"Discoverability score: {md(title)}")
    lines += [
        f"- **Target:** {md(tgt['name'])} ({md(tgt['type'])}), official website "
        f"{md(tgt['official_website'])}",
        f"- **Checkpoint:** {md(cp['id'])} ({md(cp['date'])})"
        + (f", {md(cp['label'])}" if cp.get("label") else ""),
        f"- **Inputs:** {md(report['inputs']['config']['file'])} "
        f"(sha256 {report['inputs']['config']['sha256'][:12]}), "
        f"{md(report['inputs']['observations']['file'])} "
        f"(sha256 {report['inputs']['observations']['sha256'][:12]})",
        f"- **Validation:** {val['errors']} errors, {val['warnings']} warnings, "
        f"{val['placeholder_rows']} uncollected placeholder rows",
        f"- **Tool:** ai-discoverability-lab {report['tool']['version']}, schema "
        f"v{report['schema_version']}, metrics v{report['metrics_version']}",
        "",
    ]
    lines += _READING_GUIDE

    cohorts = {c["id"]: c for c in report["cohorts"]}

    if report["ai_segments"]:
        lines += [
            "## AI recommendations: summary",
            "",
            "| Cohort | Category | Requested list | Planned | Completed | Refusals | Missing "
            "| Discovery (per planned trial) | Discovery (per completed) "
            "| Within requested shortlist | Website cited (per completed) |",
            "|---|---|---|---:|---:|---:|---:|---|---|---|---|",
        ]
        for s in report["ai_segments"]:
            c, r = s["counts"], s["rates"]
            within = r.get("within_requested_shortlist")
            lines.append(
                f"| {md(s['cohort_id'])} | {s['category']} | "
                f"{_requested(s['requested_list_length'])} | {c['planned_trials']} | "
                f"{c['completed_responses']} | {c['refusals']} | {c['missing_trials']} | "
                f"{format_rate(r['discovery']['per_planned_trial'])} | "
                f"{format_rate(r['discovery']['per_completed_response'])} | "
                f"{format_rate(within) if within else 'not applicable'} | "
                f"{format_rate(r['website_citation']['per_completed_response'])} |"
            )
        lines += ["", "## AI recommendations: segments", ""]
        for s in report["ai_segments"]:
            lines += _segment_block(s, cohorts, organic=False)

    if report["organic_segments"]:
        lines += [
            "## Organic search (reported separately from AI recommendations)",
            "",
            "Positions count organic results only. Sponsored listings and AI overview blocks "
            "are excluded. A top-k rate only uses observations that inspected at least k "
            "results, or found the website within the top k.",
            "",
        ]
        for s in report["organic_segments"]:
            lines += _segment_block(s, cohorts, organic=True)

    lines += ["## Limitations", "", report["disclaimer"], ""]
    return "\n".join(lines)


def _segment_block(s: dict, cohorts: dict, organic: bool) -> list[str]:
    c = s["counts"]
    co = cohorts.get(s["cohort_id"], {})
    heading = f"### {md(s['cohort_id'])} · {s['category']}"
    if not organic:
        heading += f" · requested list: {_requested(s['requested_list_length'])}"
    lines = [
        heading,
        "",
        f"Cohort: {md(co.get('platform'))}, model {md(co.get('model'))}, search mode "
        f"{md(co.get('search_mode'))}, {md(co.get('authentication'))}, personalisation "
        f"{md(co.get('personalisation'))}, {md(co.get('geography'))}. "
        f"Queries: {', '.join(md(q) for q in s['query_ids'])}.",
        "",
    ]
    if organic:
        pos = s["positions"]
        lines += [
            f"Counts: {c['planned_trials']} planned, {c['observed_trials']} observed, "
            f"{c['missing_trials']} missing, {c['completed_observations']} completed, "
            f"{c['results_unavailable']} unavailable or incomplete, {c['retries']} retries. "
            f"Found {c['found_within_depth']}, not found within depth "
            f"{c['not_found_within_depth']}. Best position {pos['best'] or 'n/a'}, median "
            f"{pos['median'] if pos['median'] is not None else 'n/a'}. Inspected depths: "
            f"{', '.join(str(d) for d in pos['search_depths']) or 'n/a'}.",
            "",
        ]
    else:
        lines += [
            f"Counts: {c['planned_trials']} planned, {c['observed_trials']} observed, "
            f"{c['missing_trials']} missing, {c['delivered_responses']} delivered, "
            f"{c['completed_responses']} completed, {c['refusals']} refusals, "
            f"{c['incomplete_responses']} incomplete, {c['technical_failures']} technical "
            f"failures, {c['retries']} retries. Identified {c['identified_responses']} "
            f"({c['ranked_identifications']} ranked, {c['unranked_identifications']} "
            f"unranked mentions).",
            "",
        ]
    lines += ["| Metric | Denominator | Result |", "|---|---|---|"]
    for path, rate in _walk(s["rates"]):
        lines.append(
            f"| {label(path)} | {BASIS_LABELS[rate['denominator_basis']]} | {format_rate(rate)} |"
        )
    if not organic and s["requested_list_length"] is None:
        lines += ["", "Ranking metrics are not applicable: no list length was requested."]
    lines.append("")
    return lines


def _delta(value) -> str:
    if value is None:
        return "n/a"
    return f"{value:+.1f} pp"


def render_comparison_markdown(report: dict) -> str:
    b, f = report["baseline"], report["followup"]
    m = report["matching"]
    lines = _header(
        report,
        f"Discoverability comparison: {md(b['checkpoint']['id'])} → {md(f['checkpoint']['id'])}",
    )
    lines += [
        f"- **Target:** {md(report['target']['name'])}",
        f"- **Baseline:** {md(b['checkpoint']['id'])} ({md(b['checkpoint']['date'])}), report "
        f"{md(b['report']['file'])} (sha256 {b['report']['sha256'][:12]})",
        f"- **Follow-up:** {md(f['checkpoint']['id'])} ({md(f['checkpoint']['date'])}), report "
        f"{md(f['report']['file'])} (sha256 {f['report']['sha256'][:12]})",
        f"- **Matched planned trials:** {m['matched_planned_trials']} "
        f"(excluded: {m['baseline_trials_excluded']} baseline, "
        f"{m['followup_trials_excluded']} follow-up). Missing observations within the matched "
        f"set: {m['baseline_missing_in_matched']} baseline, "
        f"{m['followup_missing_in_matched']} follow-up. They stay in the planned-trial "
        f"denominators.",
        "",
        "## Compatibility flags",
        "",
    ]
    flags = report["compatibility"]["flags"]
    if flags:
        lines += [
            "| Flag | Query | Cohort | Excluded from deltas | Detail |",
            "|---|---|---|---|---|",
        ]
        for fl in flags:
            lines.append(
                f"| {fl['type']} | {md(fl.get('query_id', ''))} | {md(fl.get('cohort_id', ''))} "
                f"| {'yes' if fl['excluded'] else 'no'} | {md(fl['detail'])} |"
            )
    else:
        lines.append("No compatibility issues were found.")
    lines.append("")

    if report["ai_segments"]:
        lines += [
            "## AI recommendations: summary of matched trials",
            "",
            "| Cohort | Category | Requested list | Discovery (per planned trial) "
            "| Within requested shortlist | Website cited (per completed) |",
            "|---|---|---|---|---|---|",
        ]
        for s in report["ai_segments"]:
            cells = []
            for path in (
                "discovery.per_planned_trial",
                "within_requested_shortlist",
                "website_citation.per_completed_response",
            ):
                d = s["metrics"].get(path)
                cells.append(
                    "not applicable"
                    if d is None
                    else f"{format_rate(d['baseline'])} → {format_rate(d['followup'])} "
                    f"({_delta(d['delta_pp'])})"
                )
            lines.append(
                f"| {md(s['cohort_id'])} | {s['category']} | "
                f"{_requested(s['requested_list_length'])} | " + " | ".join(cells) + " |"
            )
        lines.append("")

    for title, segments, organic in (
        ("AI recommendations", report["ai_segments"], False),
        ("Organic search (reported separately)", report["organic_segments"], True),
    ):
        if not segments:
            continue
        lines += [f"## {title}", ""]
        for s in segments:
            heading = f"### {md(s['cohort_id'])} · {s['category']}"
            if not organic:
                heading += f" · requested list: {_requested(s['requested_list_length'])}"
            bc, fc = s["counts"]["baseline"], s["counts"]["followup"]
            lines += [
                heading,
                "",
                f"Planned trials: {bc['planned_trials']} in each checkpoint. Missing: "
                f"{bc['missing_trials']} baseline, {fc['missing_trials']} follow-up.",
                "",
                "| Metric | Denominator | Baseline | Follow-up | Change |",
                "|---|---|---|---|---|",
            ]
            for path, d in s["metrics"].items():
                lines.append(
                    f"| {label(path)} | {BASIS_LABELS[d['baseline']['denominator_basis']]} | "
                    f"{format_rate(d['baseline'])} | {format_rate(d['followup'])} | "
                    f"{_delta(d['delta_pp'])} |"
                )
            lines.append("")
    lines += ["## Limitations", "", report["disclaimer"], ""]
    return "\n".join(lines)
