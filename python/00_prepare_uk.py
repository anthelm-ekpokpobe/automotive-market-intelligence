"""Rebuild the fixed six-quarter car sample from the original DfT release.

Run offline after saving the source under data/. No dependency on a database.
The SQL input is headerless. The Python comparison file has a header.
"""

import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "df_VEH0160_UK.csv"
BUILD = ROOT / "build"
DIGEST = "204fb505266ddc565b3585260ed7bc4f231958ae71fb9422015ea55a085a87a5"
COLUMNS = ["BodyType", "Make", "GenModel", "Model", "Fuel"]
PERIODS = {
    "2025 Q1": "2025-01-01",
    "2025 Q2": "2025-04-01",
    "2025 Q3": "2025-07-01",
    "2025 Q4": "2025-10-01",
    "2026 Q1": "2026-01-01",
    "2026 Q2": "2026-04-01",
}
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


def rebuild():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Save the unedited DfT CSV to {SOURCE} first.")
    with SOURCE.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != DIGEST:
        raise ValueError(
            f"Source snapshot differs from the checked release ({digest}). "
            "Check the release date and retain the original CSV encoding."
        )
    BUILD.mkdir(exist_ok=True)
    seen = set()
    totals = Counter()
    records = zeros = rows = 0
    stage = BUILD / "uk_long_mysql.tmp"
    comparison = BUILD / "uk_python.tmp"
    with (
        SOURCE.open(encoding="utf-8-sig", newline="") as source,
        stage.open("w", encoding="utf-8", newline="") as first,
        comparison.open("w", encoding="utf-8", newline="") as second,
    ):
        reader = csv.DictReader(source)
        headers = reader.fieldnames or []
        if len(set(headers)) != len(headers) or not set(COLUMNS + list(PERIODS)) <= set(headers):
            raise ValueError("Unexpected VEH0160 schema")
        sql_writer = csv.writer(first, quoting=csv.QUOTE_ALL, lineterminator="\n")
        py_writer = csv.writer(second, lineterminator="\n")
        py_writer.writerow(FIELDS)
        for number, row in enumerate(reader, 2):
            rows += 1
            if None in row or None in row.values():
                raise ValueError(f"Unexpected field count at row {number}")
            key = tuple(row[k].strip() for k in COLUMNS)
            if key[0] != "Cars":
                continue
            if "" in key or key in seen:
                raise ValueError(f"Missing or repeated source key at row {number}")
            seen.add(key)
            make, family = key[1:3]
            if make in ("MERCEDES", "MERCEDES-BENZ"):
                make = "MERCEDES-BENZ"
                if family.startswith("MERCEDES "):
                    family = make + " " + family.removeprefix("MERCEDES ")
            for period, start in PERIODS.items():
                raw = row[period].strip()
                # This frozen sample has only known counts. Never turn suppression into zero.
                if not re.fullmatch("[0-9]+", raw):
                    raise ValueError(f"Check status at row {number} in {period}: {raw!r}")
                count = int(raw)
                values = [number, start, *key, count, "known", raw]
                sql_writer.writerow(values)
                py_writer.writerow([*values, make, family])
                totals[start] += count
                records += 1
                zeros += int(count == 0)
    if (len(seen), records) != (33908, 203448):
        raise ValueError("Unexpected car or quarter count")
    stage.replace(BUILD / "uk_long_mysql.csv")
    comparison.replace(BUILD / "uk_python.csv")
    profile = {
        "sha256": digest,
        "bytes": SOURCE.stat().st_size,
        "source_rows": rows,
        "car_rows": len(seen),
        "long_rows": records,
        "known_zero_cells": zeros,
        "quarter_totals": dict(totals),
    }
    (BUILD / "uk_profile.json").write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    print(f"Prepared {records:,} quarter rows. Controls saved under {BUILD}")


if __name__ == "__main__":
    rebuild()
