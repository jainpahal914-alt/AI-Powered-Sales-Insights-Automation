import csv
import json
import re
from datetime import date, datetime
from io import BytesIO, StringIO
from pathlib import Path

import numpy as np
import pandas as pd


MAX_FILE_MB = 25
MAX_ROWS = 100_000
MAX_COLUMNS = 200
FILE_TYPES = ("csv", "tsv", "xlsx", "json", "jsonl", "ndjson")
IDENTIFIER = re.compile(r"\b(id|identifier|code|zip|postcode|postal|pincode|pin|sku|phone)\b", re.I)
YEAR_FIRST_DATE = r"\d{4}[-/]\d{1,2}[-/]\d{1,2}(?:[T ].*)?"


def excel_sheets(data):
    with pd.ExcelFile(BytesIO(data), engine="openpyxl") as workbook:
        return workbook.sheet_names


def read_records(text, extension):
    if extension in (".jsonl", ".ndjson"):
        records = []
        for line in StringIO(text):
            if line.strip():
                records.append(json.loads(line))
                if len(records) > MAX_ROWS:
                    raise ValueError(f"Use a file with at most {MAX_ROWS:,} rows.")
    else:
        records = json.loads(text)
        if isinstance(records, dict):
            for key in ("records", "data"):
                if isinstance(records.get(key), list):
                    records = records[key]
                    break
    if isinstance(records, dict):
        records = [records]
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise ValueError("Use a JSON array of objects, a data/records array, or one JSON object per line.")
    if len(records) > MAX_ROWS:
        raise ValueError(f"Use a file with at most {MAX_ROWS:,} rows.")
    return pd.json_normalize(records)


def read_table(filename, data, sheet=None):
    extension = Path(filename).suffix.casefold()
    if not data:
        raise ValueError("The file is empty.")
    if len(data) > MAX_FILE_MB * 1024**2:
        raise ValueError(f"Use a file of {MAX_FILE_MB} MB or less.")

    if extension == ".xlsx":
        table = pd.read_excel(BytesIO(data), engine="openpyxl", sheet_name=sheet or 0,
                              nrows=MAX_ROWS + 1, keep_default_na=False)
    elif extension in (".json", ".jsonl", ".ndjson"):
        table = read_records(data.decode("utf-8-sig"), extension)
    elif extension in (".csv", ".tsv"):
        encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            if encoding == "utf-16":
                raise
            text = data.decode("cp1252")
        sep = "\t" if extension == ".tsv" else ","
        if extension == ".csv":
            try:
                sep = csv.Sniffer().sniff(text[:8192], delimiters=",;\t|").delimiter
            except csv.Error:
                pass
        table = pd.read_csv(StringIO(text), sep=sep, dtype="string", keep_default_na=False,
                            nrows=MAX_ROWS + 1)
        if not isinstance(table.index, pd.RangeIndex):
            raise ValueError("Some rows have more fields than the header. Check the delimiter and quotes.")
    else:
        raise ValueError("Choose a CSV, TSV, Excel .xlsx, JSON or JSON Lines file.")

    if table.empty:
        raise ValueError("The table has no data rows.")
    if len(table) > MAX_ROWS or len(table.columns) > MAX_COLUMNS:
        raise ValueError(f"Use a table with at most {MAX_ROWS:,} rows and {MAX_COLUMNS} columns.")
    columns = []
    for index, label in enumerate(table.columns, start=1):
        base = str(label).strip() or f"Column {index}"
        name = base
        duplicate = 2
        while name in columns:
            name = f"{base} ({duplicate})"
            duplicate += 1
        columns.append(name)
    table.columns = columns
    return table


def infer_column(label, series):
    if series.isna().all():
        return "Empty", series
    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date", pd.to_datetime(series, utc=True).dt.tz_convert(None)
    if pd.api.types.is_bool_dtype(series):
        return "Category", series.astype("string")

    names = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", label).replace("_", " ")
    if pd.api.types.is_numeric_dtype(series) and not IDENTIFIER.search(names):
        return "Number", series.replace([float("inf"), float("-inf")], np.nan)

    if series.dtype == object:
        series = series.map(lambda value: json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value)
    text = series.astype("string").str.strip().replace("", pd.NA)
    observed = text.dropna()
    if observed.empty:
        return "Empty", text
    if IDENTIFIER.search(names) or observed.str.fullmatch(r"0\d+").any():
        return "Identifier", text
    if observed.str.fullmatch(YEAR_FIRST_DATE).all() or series.dropna().map(lambda value: isinstance(value, (datetime, date))).all():
        dates = pd.to_datetime(text, format="mixed", errors="coerce", utc=True).dt.tz_convert(None)
        if dates.notna().any():
            return "Date", dates
    values = pd.to_numeric(text, errors="coerce")
    if values.notna().sum() == len(observed):
        return "Number", values.replace([float("inf"), float("-inf")], np.nan)
    return "Category", text


def profile_table(source):
    columns = {}
    profiles = []
    numeric = []
    for name, original in source.items():
        kind, series = infer_column(name, original)
        columns[name] = series
        clean = series.dropna()
        profiles.append({"Column": name, "Type": kind, "Present": int(clean.size),
                         "Missing": int(series.isna().sum()), "Distinct": int(clean.nunique())})
        if kind == "Number" and not clean.empty:
            numeric.append({"Column": name, "Mean": float(clean.mean()), "Median": float(clean.median()),
                            "Minimum": float(clean.min()), "Maximum": float(clean.max())})
    table = pd.DataFrame(columns, index=source.index)
    return table, profiles, numeric


def category_breakdown(table, category, measure, aggregation):
    subset = table.dropna(subset=[category])
    if measure is None:
        grouped = subset.groupby(category, sort=False).size()
    else:
        grouped = subset.dropna(subset=[measure]).groupby(category, sort=False)[measure].agg(aggregation)
    return grouped.sort_values(ascending=False, kind="stable").head(12).rename_axis("group").reset_index(name="value")


def monthly_breakdown(dates):
    return (dates.dropna().dt.to_period("M").value_counts().sort_index()
            .rename_axis("period").reset_index(name="count")
            .assign(period=lambda result: result["period"].dt.to_timestamp()))
