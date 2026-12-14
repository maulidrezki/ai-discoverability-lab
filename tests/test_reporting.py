import json

from conftest import BASE_TOML, Lab
from discoverability_lab.compare import compare
from discoverability_lab.reporting import (
    SYNTHETIC_BANNER,
    md,
    render_comparison_markdown,
    render_score_markdown,
)

SECRET_NOTE = "private note about a third party"
SECRET_PATH = "/home/collector/private/evidence/screenshot-001.png"
SECRET_URL_PATH = "/secret-draft-page"


def _private_rows(lab, checkpoint="cp1"):
    return [
        lab.row(
            "L5",
            "ai-anon",
            checkpoint=checkpoint,
            notes=SECRET_NOTE,
            evidence_ref=SECRET_PATH,
            target_identified="yes",
            target_position=1,
            accuracy="accurate",
            official_website_cited="yes",
            cited_official_url="https://target.example" + SECRET_URL_PATH,
            timestamp="2027-01-01T09:13:57+11:00",
        ),
        lab.row("S1", "org", checkpoint=checkpoint, notes=SECRET_NOTE, evidence_ref=SECRET_PATH),
    ]


def test_reports_never_contain_private_fields(lab):
    base = lab.score(_private_rows(lab))
    follow = lab.score(_private_rows(lab, "cp2"), checkpoint="cp2")
    meta = {"file": "r.json", "sha256": "0" * 64}
    comparison = compare(base, follow, meta, meta)
    outputs = [
        json.dumps(base),
        render_score_markdown(base),
        json.dumps(comparison),
        render_comparison_markdown(comparison),
    ]
    for text in outputs:
        for secret in (
            SECRET_NOTE,
            SECRET_PATH,
            SECRET_URL_PATH,
            "09:13:57",
            "evidence_ref",
            "notes",
            str(lab.tmp),
        ):
            assert secret not in text
    assert all("has_evidence" in t for t in base["trials"])


def test_markdown_shows_numerators_denominators_and_undefined_rates(lab):
    text = render_score_markdown(lab.score([lab.row("L5", "ai-anon", status="refusal")]))
    assert "n/a (0/0)" in text
    assert "0.0% (0/3)" in text
    assert "planned trials" in text and "delivered responses" in text
    assert "Organic search (reported separately from AI recommendations)" in text
    assert "Ranking metrics are not applicable" in text
    assert "do not show that any change caused an improvement" in text


def test_synthetic_banner_only_for_synthetic_data(tmp_path):
    lab = Lab(tmp_path)
    assert SYNTHETIC_BANNER in render_score_markdown(lab.score([lab.row("L5", "ai-anon")]))
    real = Lab(tmp_path, BASE_TOML.replace("synthetic = true", "synthetic = false"))
    assert SYNTHETIC_BANNER not in render_score_markdown(real.score([real.row("L5", "ai-anon")]))


def test_markdown_cells_are_escaped():
    assert md("a|b\nc") == "a\\|b c"
    assert md(None) == ""


def test_json_report_is_serialisable_and_deterministic(lab):
    rows = [lab.row("L5", "ai-anon")]
    first = json.dumps(lab.score(rows), sort_keys=True)
    second = json.dumps(lab.score(rows), sort_keys=True)
    assert first == second
