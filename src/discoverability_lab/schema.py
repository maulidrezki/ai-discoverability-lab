"""Single source of truth for the data schema, enumerations and issue codes.

docs/data-dictionary.md documents everything defined here; a test keeps them in step.
"""

from __future__ import annotations

SCHEMA_VERSION = 1
METRICS_VERSION = 1

# --- Enumerations -----------------------------------------------------------

TARGET_TYPES = ("person", "product", "business")
SURFACES = ("ai", "organic")
CATEGORIES = ("branded", "unbranded")
AUTHENTICATION = ("unauthenticated", "authenticated")
PERSONALISATION = ("off", "on", "unknown")

RESPONSE_STATUSES = ("completed", "refusal", "incomplete", "technical_failure")
# Statuses after which a retry is permitted. A retry after any other status would let
# a collector re-roll until the target appears, so it is rejected.
RETRYABLE_STATUSES = ("incomplete", "technical_failure")
DELIVERED_STATUSES = ("completed", "refusal")

ENTITY_TYPES = ("correct", "mixed", "wrong")
FULFILMENT = ("full", "partial", "none")
YES_NO = ("yes", "no")
ACCURACY = ("accurate", "partially_accurate", "inaccurate", "not_assessed")
ASSESSED_ACCURACY = ("accurate", "partially_accurate", "inaccurate")

DEFAULT_RANK_THRESHOLDS = (3, 5, 10, 20)
# Upper bound for trials, list lengths and thresholds: guards against typos that would
# plan millions of trials.
MAX_COUNT = 1000
# Leading characters that make spreadsheet applications evaluate a cell as a formula.
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

# --- Observation CSV --------------------------------------------------------

IDENTITY_COLUMNS = (
    "experiment_id",
    "checkpoint_id",
    "query_id",
    "cohort_id",
    "trial_id",
    "attempt",
    "timestamp",
)
EXECUTION_COLUMNS = (
    "query_text",
    "query_category",
    "platform",
    "model",
    "search_mode",
    "authentication",
    "personalisation",
    "geography",
    "requested_list_length",
)
OUTCOME_COLUMNS = (
    "response_status",
    "result_entity_type",
    "task_fulfilment",
    "returned_list_length",
    "search_depth",
    "target_identified",
    "target_position",
    "official_website_cited",
    "cited_official_url",
    "accuracy",
    "evidence_ref",
)
NOTE_COLUMNS = ("notes",)

CSV_COLUMNS = IDENTITY_COLUMNS + EXECUTION_COLUMNS + OUTCOME_COLUMNS + NOTE_COLUMNS

# Cohort attributes that each observation row must repeat exactly as configured.
COHORT_ATTRIBUTES = (
    "platform",
    "model",
    "search_mode",
    "authentication",
    "personalisation",
    "geography",
)

# Columns that must never appear in generated reports.
PRIVATE_COLUMNS = ("evidence_ref", "notes", "cited_official_url", "timestamp")

# --- Validation issue codes -------------------------------------------------

ERROR = "error"
WARNING = "warning"
INFO = "info"

ISSUE_CODES: dict[str, tuple[str, str]] = {
    "E001": (ERROR, "CSV header is missing required columns or repeats a column"),
    "E002": (ERROR, "experiment_id does not match the configuration"),
    "E003": (ERROR, "Unknown checkpoint_id"),
    "E004": (ERROR, "Unknown query_id"),
    "E005": (ERROR, "Unknown cohort_id"),
    "E006": (ERROR, "Query is not planned for this cohort"),
    "E007": (ERROR, "query_text differs from the configured wording"),
    "E008": (ERROR, "query_category differs from the configuration"),
    "E009": (ERROR, "Cohort attribute differs from the configuration"),
    "E010": (ERROR, "requested_list_length differs from the configuration"),
    "E011": (ERROR, "Value is not a valid integer"),
    "E012": (ERROR, "Value is not an allowed option"),
    "E013": (ERROR, "Timestamp is missing or not ISO 8601 with a UTC offset"),
    "E014": (ERROR, "trial_id is outside the planned range"),
    "E015": (ERROR, "Duplicate attempt for the same trial"),
    "E016": (ERROR, "Attempt numbers must run 1, 2, 3 without gaps"),
    "E017": (
        ERROR,
        "Retry after a terminal outcome (only incomplete or technical_failure may be retried)",
    ),
    "E018": (ERROR, "Required outcome field is missing"),
    "E019": (ERROR, "Field must be blank for this status or surface"),
    "E020": (ERROR, "target_position is out of range"),
    "E021": (ERROR, "target_position given but the target was not identified"),
    "E022": (ERROR, "Organic result identified without a position"),
    "E023": (
        ERROR,
        "task_fulfilment is inconsistent with result_entity_type or returned_list_length",
    ),
    "E024": (ERROR, "refusal is not a valid status on the organic surface"),
    "E025": (ERROR, "cited_official_url does not match the official website"),
    "E026": (ERROR, "cited_official_url given but official_website_cited is not yes"),
    "E027": (ERROR, "Partly filled row has no response_status"),
    "E028": (ERROR, "Row has more cells than the header (check for unquoted commas)"),
    "W101": (WARNING, "Delivered response has no evidence reference"),
    "W102": (WARNING, "Planned trials have no observation (missing)"),
    "W103": (WARNING, "Attempt timestamps are out of order"),
    "W104": (WARNING, "Unrecognised extra column (ignored)"),
    "I201": (INFO, "Uncollected placeholder rows (counted as missing trials)"),
    "I202": (INFO, "Returned list length differs from requested length"),
}

DISCLAIMER = (
    "These figures describe what was observed in the recorded trials only. They do not "
    "measure professional competence or quality, do not guarantee future AI "
    "recommendations or search rankings, and do not show that any change caused an "
    "improvement. Small samples, model non-determinism, location, time and "
    "personalisation all limit how far results generalise."
)
