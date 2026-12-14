"""Reading observation CSV files and the typed attempt record."""

from __future__ import annotations

import csv
import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

from discoverability_lab import schema


class DataFileError(Exception):
    """Raised when an observation file cannot be read at all."""


@dataclass(frozen=True)
class RawTable:
    name: str
    sha256: str
    header: tuple[str, ...]
    rows: tuple[tuple[int, dict[str, str]], ...]  # (line number, cells)
    overflow_lines: tuple[int, ...] = ()  # rows with more non-blank cells than the header


@dataclass(frozen=True)
class Attempt:
    """One validated observation row: a single attempt at a planned trial."""

    line: int
    checkpoint_id: str
    query_id: str
    cohort_id: str
    trial_id: int
    attempt: int
    timestamp: str
    surface: str
    category: str
    requested_list_length: int | None
    response_status: str
    result_entity_type: str | None
    task_fulfilment: str | None
    returned_list_length: int | None
    search_depth: int | None
    target_identified: bool | None
    target_position: int | None
    official_website_cited: bool | None
    accuracy: str | None
    has_evidence: bool

    @property
    def trial_key(self) -> tuple[str, str, str, int]:
        return (self.checkpoint_id, self.query_id, self.cohort_id, self.trial_id)


def read_observations(path: str | Path) -> RawTable:
    path = Path(path)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise DataFileError(f"cannot read observations: {exc.strerror}") from exc
    try:
        textdata = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DataFileError("observations file must be UTF-8 encoded") from exc
    reader = csv.reader(io.StringIO(textdata, newline=""))
    rows = []
    overflow = []
    try:
        try:
            header = next(reader)
        except StopIteration as exc:
            raise DataFileError("observations file is empty") from exc
        header = [h.strip() for h in header]
        for row in reader:
            if not any(cell.strip() for cell in row):
                continue
            line = reader.line_num
            if any(cell.strip() for cell in row[len(header) :]):
                overflow.append(line)
            cells = {h: (row[i].strip() if i < len(row) else "") for i, h in enumerate(header)}
            rows.append((line, cells))
    except csv.Error as exc:
        raise DataFileError(
            f"observations file is not valid CSV near line {reader.line_num}: {exc}"
        ) from exc
    return RawTable(
        path.name, hashlib.sha256(raw).hexdigest(), tuple(header), tuple(rows), tuple(overflow)
    )


def is_placeholder(cells: dict[str, str]) -> bool:
    """An uncollected sheet row: no status and no outcome recorded."""
    return all(not cells.get(col, "") for col in schema.OUTCOME_COLUMNS)


def write_csv(rows: list[dict[str, str]], stream) -> None:
    writer = csv.DictWriter(stream, fieldnames=list(schema.CSV_COLUMNS), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({c: row.get(c, "") for c in schema.CSV_COLUMNS})
