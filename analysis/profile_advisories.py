"""Read-only exploratory profile of a Beach Watch advisories CSV.

Run from the repository root:
    python analysis/profile_advisories.py data/beach-advisories.csv

Only aggregate summaries are written; source records are not exported.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import pandas as pd


# These are required for the initial checks, not the complete source schema.
REQUIRED_COLUMNS = [
    "Advisory id", "DateofAdvisory", "DateOpened", "DURATION CALCULATED",
    "AdvisoryType", "Extent", "Beach Length", "AffectedLengthUnit",
    "USEPAID", "Station_id", "BeachName_id", "Beach_County",
]
CATEGORY_COLUMNS = [
    "AdvisoryType", "Beach_County", "County", "CountyName",
    "Regional Board", "AffectedLengthUnit", "SwimSeason", "OffSeason",
]
MISSING_TOKENS = {"\\n", "na", "n/a", "null", "nan", "none"}


def verify_csv(path):
    """Validate record widths, including quoted fields with embedded newlines."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        header = next(reader, None)
        if not header:
            raise ValueError("The input CSV has no header.")
        if len(header) != len(set(header)):
            raise ValueError("The input CSV contains duplicate column names.")
        records = 0
        for number, row in enumerate(reader, start=2):
            if len(row) != len(header):
                raise ValueError(f"CSV record {number}: expected {len(header)} fields; got {len(row)}.")
            records += 1
    return records


def missing_mask(series):
    """Flag blank or whitespace-only strings and common literal null tokens."""
    cleaned = series.str.strip()
    return cleaned.eq("") | cleaned.str.lower().isin(MISSING_TOKENS)


def number_series(series):
    """Parse a temporary numeric view; preserve the original strings."""
    return pd.to_numeric(series.mask(missing_mask(series)), errors="coerce")


def date_series(series):
    """Parse the observed month/day/year format; flag other formats for review."""
    return pd.to_datetime(
        series.mask(missing_mask(series)).str.strip(),
        format="%m/%d/%Y",
        errors="coerce",
    )


def profile(path):
    """Return aggregate summary, column profile, categories and annual counts."""
    record_count = verify_csv(path)
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if len(df) != record_count:
        raise ValueError("CSV parser record counts do not agree.")
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(df.columns))
    if missing_columns:
        raise ValueError("Required columns missing: " + ", ".join(missing_columns))

    # Profile every column without publishing row-level values.
    columns = []
    for name in df.columns:
        values = df[name]
        absent = missing_mask(values)
        blank = values.str.strip().eq("")
        columns.append({
            "field": name,
            "blank_or_whitespace": int(blank.sum()),
            "literal_null_tokens": int((absent & ~blank).sum()),
            "nonmissing_distinct": int(values.loc[~absent].nunique()),
        })

    # Retain every advisory row and check the identifier grain.
    ids = df["Advisory id"].str.strip()
    absent_ids = missing_mask(ids)
    valid_ids = ids.loc[~absent_ids]
    start = date_series(df["DateofAdvisory"])
    end = date_series(df["DateOpened"])
    duration = number_series(df["DURATION CALCULATED"])
    date_difference = (end - start).dt.days
    valid_pair = start.notna() & end.notna()
    positive_difference = valid_pair & date_difference.gt(0)
    comparable = positive_difference & duration.notna()

    extent = number_series(df["Extent"])
    length = number_series(df["Beach Length"])
    units = df["AffectedLengthUnit"].str.strip().str.lower()

    # The original source is fingerprinted for reproducible comparisons.
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)

    summary = {
        "source_filename": path.name,
        "source_sha256": digest.hexdigest(),
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "missing_advisory_ids": int(absent_ids.sum()),
        "distinct_nonmissing_advisory_ids": int(valid_ids.nunique()),
        "duplicate_advisory_ids_beyond_first": int(valid_ids.duplicated().sum()),
        "earliest_advisory_date": start.min().date().isoformat() if start.notna().any() else None,
        "latest_advisory_date": start.max().date().isoformat() if start.notna().any() else None,
        "advisory_date_missing": int(missing_mask(df["DateofAdvisory"]).sum()),
        "advisory_date_parse_failures": int((start.isna() & ~missing_mask(df["DateofAdvisory"])).sum()),
        "opened_date_missing": int(missing_mask(df["DateOpened"]).sum()),
        "opened_date_parse_failures": int((end.isna() & ~missing_mask(df["DateOpened"])).sum()),
        "same_day_advisories": int((valid_pair & date_difference.eq(0)).sum()),
        "opened_before_advisory": int((valid_pair & date_difference.lt(0)).sum()),
        "duration_missing": int(missing_mask(df["DURATION CALCULATED"]).sum()),
        "duration_numeric_parse_failures": int((duration.isna() & ~missing_mask(df["DURATION CALCULATED"])).sum()),
        "positive_date_difference_duration_comparable": int(comparable.sum()),
        "positive_date_difference_duration_matches": int((comparable & duration.eq(date_difference)).sum()),
        "positive_date_difference_duration_mismatches": int((comparable & duration.ne(date_difference)).sum()),
        "missing_usepaid": int(missing_mask(df["USEPAID"]).sum()),
        "extent_missing": int(missing_mask(df["Extent"]).sum()),
        "extent_numeric_parse_failures": int((extent.isna() & ~missing_mask(df["Extent"])).sum()),
        "extent_negative": int(extent.lt(0).sum()),
        "extent_minus_88": int(extent.eq(-88).sum()),
        "extent_zero": int(extent.eq(0).sum()),
        "extent_positive": int(extent.gt(0).sum()),
        "extent_positive_with_miles_unit": int((extent.gt(0) & units.eq("miles")).sum()),
        "beach_length_missing": int(missing_mask(df["Beach Length"]).sum()),
        "beach_length_numeric_parse_failures": int((length.isna() & ~missing_mask(df["Beach Length"])).sum()),
        "beach_length_zero": int(length.eq(0).sum()),
        "positive_extent_greater_than_positive_beach_length": int((extent.gt(length) & length.gt(0)).sum()),
    }
    # Category values are limited to the explicitly selected public-data fields.
    categories = []
    for column in CATEGORY_COLUMNS:
        if column not in df.columns:
            continue
        values = df[column].str.strip().mask(missing_mask(df[column]), "(missing)")
        for value, count in values.value_counts().items():
            categories.append({"field": column, "value": value, "count": int(count)})

    annual = start.dropna().dt.year.value_counts().sort_index().rename_axis("year").reset_index(name="advisory_records")
    return summary, pd.DataFrame(columns), pd.DataFrame(categories), annual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Path to the unmodified advisories CSV.")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"), help="Local folder for aggregate reports (default: outputs).")
    args = parser.parse_args()
    summary, columns, categories, annual = profile(args.csv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    filenames = ["profile_summary.json", "column_profile.csv", "category_counts.csv", "annual_counts.csv"]
    if any((args.output_dir / name).resolve() == args.csv.resolve() for name in filenames):
        raise ValueError("Output paths must not overwrite the source CSV.")
    (args.output_dir / filenames[0]).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    columns.to_csv(args.output_dir / filenames[1], index=False)
    categories.to_csv(args.output_dir / filenames[2], index=False)
    annual.to_csv(args.output_dir / filenames[3], index=False)
    print(json.dumps(summary, indent=2))
    print(f"Aggregate reports written to {args.output_dir}. Source CSV was not modified.")


if __name__ == "__main__":
    main()
