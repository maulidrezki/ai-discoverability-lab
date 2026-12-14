"""Repository hygiene: synthetic examples only, and no private data in tracked files."""

import re
import tomllib

from conftest import REPO

SKIP_DIRS = {
    ".venv",
    ".git",
    ".pytest_cache",
    ".ruff_cache",
    "__pycache__",
    "build",
    "dist",
    "reports",
}
TEXT_SUFFIXES = {".py", ".md", ".toml", ".csv", ".json", ".yml", ".yaml", ".txt", ".cfg"}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
ALLOWED_EMAIL_DOMAINS = ("example", "example.com", "example.org", "example.net")
FORBIDDEN = [
    re.compile(r"notion\.(so|site|com)", re.I),
    re.compile("/" + "Users/"),
    re.compile(r"\b(sk|pk)[-_](live|test)[-_][A-Za-z0-9]{8,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]


def _files():
    for path in REPO.rglob("*"):
        if any(
            part in SKIP_DIRS or part.endswith(".egg-info") for part in path.relative_to(REPO).parts
        ):
            continue
        if path.is_file() and path.suffix in TEXT_SUFFIXES and path.name != "test_privacy.py":
            yield path


def test_no_private_identifiers_or_secrets():
    problems = []
    for path in _files():
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in EMAIL.finditer(text):
            domain = match.group(0).split("@", 1)[1].lower()
            if not domain.endswith(ALLOWED_EMAIL_DOMAINS):
                problems.append(f"{path.relative_to(REPO)}: email {match.group(0)}")
        for pattern in FORBIDDEN:
            if pattern.search(text):
                problems.append(f"{path.relative_to(REPO)}: matches {pattern.pattern}")
    assert problems == []


def test_every_example_is_marked_synthetic():
    examples = REPO / "examples"
    configs = list(examples.rglob("*.toml"))
    assert configs
    for path in configs:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        assert data["experiment"]["synthetic"] is True, path
        assert "SYNTHETIC" in path.read_text(encoding="utf-8").splitlines()[0], path
        assert data["target"]["official_website"].split("/")[2].endswith(".example"), path
    for readme in examples.rglob("README.md"):
        assert "SYNTHETIC" in readme.read_text(encoding="utf-8")
    for report in examples.rglob("expected/*.md"):
        assert "SYNTHETIC DATA" in report.read_text(encoding="utf-8")


def test_gitignore_protects_private_material():
    ignored = (REPO / ".gitignore").read_text(encoding="utf-8").split()
    for entry in (".venv/", "evidence/", "private/", "*.local.*", "reports/"):
        assert entry in ignored


AUTHOR_SITE = re.compile(r"https?://(www\.)?maulidrezki\.com[^\s)\"'>]*", re.I)


def test_author_attribution_is_limited_to_approved_links():
    """Only the author's site root is linked. Unpublished pages must never be linked."""
    for path in [*_files(), REPO / "LICENSE"]:
        text = path.read_text(encoding="utf-8")
        for match in AUTHOR_SITE.finditer(text):
            assert match.group(0).rstrip("/") == "https://maulidrezki.com", (path, match.group(0))
    license_text = (REPO / "LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License\n\nCopyright (c) 2026 Maulid Rezki\n")
    project = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["license"] == "MIT"
    assert project["authors"] == [{"name": "Maulid Rezki"}]
    assert "email" not in str(project["authors"])
