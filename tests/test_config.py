import pytest

from conftest import BASE_TOML, EXAMPLE
from discoverability_lab.config import (
    ConfigError,
    load_config,
    normalise_host,
    parse_config,
    url_matches_official,
)


def _load(tmp_path, text):
    path = tmp_path / "c.toml"
    path.write_text(text, encoding="utf-8")
    return load_config(path)


def test_example_configs_load():
    for name in ("baseline.toml", "followup.toml"):
        config = load_config(EXAMPLE / name)
        assert config.synthetic is True
        assert config.source_name == name
        assert len(config.source_sha256) == 64


def test_planned_trials_respect_surface(tmp_path):
    config = _load(tmp_path, BASE_TOML)
    keys = config.planned_trials("cp1")
    # L5 and OPEN on two AI cohorts, S1 on the organic cohort, 3 trials each.
    assert len(keys) == (2 * 2 + 1) * 3
    assert {k.cohort_id for k in keys if k.query_id == "S1"} == {"org"}


def test_query_cohort_restriction(tmp_path):
    text = BASE_TOML.replace(
        'text = "List 5 people."', 'text = "List 5 people."\ncohorts = ["ai-anon"]'
    )
    config = _load(tmp_path, text)
    assert {k.cohort_id for k in config.planned_trials("cp1") if k.query_id == "L5"} == {"ai-anon"}


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ('id = "ai-auth"', 'id = "ai-anon"', "duplicate cohort id"),
        ('authentication = "authenticated"', 'authentication = "maybe"', "authentication"),
        ('text = "List 5 people."', 'text = "List {n} people."', "placeholders"),
        (
            'text = "Test Target"',
            'text = "Test Target"\nrequested_list_length = 5',
            "organic queries cannot",
        ),
        ("schema_version = 1", "schema_version = 2", "schema_version"),
        ('type = "person"', 'type = "robot"', "target.type"),
        ("trials_per_query = 3", "trials_per_query = 0", "trials_per_query"),
        (
            'official_website = "https://www.target.example/home"',
            'official_website = ""',
            "official_website",
        ),
        (
            'text = "List 5 people."',
            'text = "List 5 people."\ncohorts = ["org"]',
            "on surface organic",
        ),
        ("date = 2027-01-01", 'date = "next week"', "ISO date"),
    ],
)
def test_invalid_configs_are_rejected(tmp_path, old, new, message):
    assert old in BASE_TOML
    with pytest.raises(ConfigError) as exc:
        _load(tmp_path, BASE_TOML.replace(old, new, 1))
    assert any(message in p for p in exc.value.problems), exc.value.problems


def test_invalid_toml_and_missing_file(tmp_path):
    with pytest.raises(ConfigError):
        _load(tmp_path, "not = [valid")
    with pytest.raises(ConfigError):
        load_config(tmp_path / "missing.toml")


def test_all_problems_reported_together():
    with pytest.raises(ConfigError) as exc:
        parse_config({"schema_version": 1})
    assert len(exc.value.problems) >= 4


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://www.target.example/about", True),
        ("http://TARGET.example:8080/x?y=1#z", True),
        ("target.example", True),
        ("https://shop.target.example/", True),
        ("https://blog.example/post", True),
        ("https://target.example.evil.test/", False),
        ("https://nottarget.example/", False),
        ("https://example/", False),
        ("", False),
        ("not a url at all", False),
    ],
)
def test_official_url_matching(tmp_path, url, expected):
    config = _load(tmp_path, BASE_TOML)
    assert config.target.domains() == ("blog.example", "target.example")
    assert url_matches_official(url, config.target.domains()) is expected


def test_normalise_host():
    assert normalise_host("https://WWW.Example.com:443/path") == "example.com"
    assert normalise_host("") == ""
