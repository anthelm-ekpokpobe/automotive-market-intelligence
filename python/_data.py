"""Shared inputs for the six-quarter release. Rebuilds never write to outputs/."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
OUTPUTS = BUILD / "outputs"
PLOTS = BUILD / "visualisations"
SQL_EXPORT = ROOT / "data" / "UK registration standardised.csv"
PYTHON_EXPORT = BUILD / "uk_python.csv"
FIELDS = [
    "source_row",
    "quarter_start",
    "body_type",
    "make",
    "generic_model",
    "model",
    "fuel",
    "registrations",
    "value_status",
    "raw_value",
    "make_standardised",
    "generic_model_standardised",
]


def load():
    source = SQL_EXPORT if SQL_EXPORT.is_file() else PYTHON_EXPORT
    if not source.is_file():
        raise FileNotFoundError("Provide the SQL export in data/ or run python/00_prepare_uk.py.")
    print("Input:", source)
    data = pd.read_csv(source, keep_default_na=False, dtype=str, encoding="utf-8-sig")
    data.columns = data.columns.str.strip().str.lower()
    if sorted(data.columns) != sorted(FIELDS) or len(data) != 203448:
        raise ValueError("Expected the complete 203,448-row export with 12 named columns.")
    data = data[FIELDS]
    if data.eq("").any().any() or not data["value_status"].eq("known").all():
        raise ValueError("Missing or unresolved cell. Check source statuses before aggregation.")
    if not data.body_type.eq("Cars").all():
        raise ValueError("Unexpected vehicle body type")
    for column in ("source_row", "registrations"):
        if not data[column].str.fullmatch("[0-9]+").all():
            raise ValueError(f"Expected a non-negative integer in {column}")
        data[column] = data[column].astype("int64")
    if not data.registrations.eq(pd.to_numeric(data.raw_value)).all():
        raise ValueError("Registration count differs from the original cell")
    data["quarter_start"] = pd.to_datetime(data.quarter_start, format="%Y-%m-%d")
    natural_key = ["quarter_start", "body_type", "make", "generic_model", "model", "fuel"]
    if data.duplicated(["source_row", "quarter_start"]).any() or data.duplicated(natural_key).any():
        raise ValueError("Duplicate source or natural key")
    expected = pd.date_range("2025-01-01", periods=6, freq="QS")
    counts = data.groupby("quarter_start").size()
    if not counts.index.equals(expected) or not counts.eq(33908).all():
        raise ValueError("Missing quarter or unexpected number of rows")
    if not data.groupby("source_row").size().eq(6).all():
        raise ValueError("Unbalanced source rows")
    controls = pd.read_csv(ROOT / "outputs" / "uk_control_sql.csv", parse_dates=["quarter_start"])
    actual = data.groupby("quarter_start").registrations.sum()
    if not actual.equals(controls.set_index("quarter_start").known_units.sort_index()):
        raise ValueError("Quarterly totals differ from the saved SQL controls")
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    PLOTS.mkdir(parents=True, exist_ok=True)
    return data
