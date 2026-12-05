"""Audit and conservatively tidy tabular scientific data before plotting.

The default audit is read-only and never drops outliers, failed samples or
rows that violate domain rules. Optional cleaning only trims whitespace,
normalizes explicitly supplied missing tokens, and removes exact duplicate
rows. Every operation is recorded in a JSON lineage report.

Examples
--------
python prep_data.py audit measurements.tsv --output-dir qc --config rules.json
python prep_data.py clean measurements.tsv --output-dir qc --strip-whitespace \
    --drop-exact-duplicates --normalize-missing
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

SCHEMA_VERSION = 1
DEFAULT_MISSING_TOKENS = {"", "na", "n/a", "null", "none", "nan", "."}


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_table(path: str | Path) -> pd.DataFrame:
    """Read TSV/CSV or XLSX without silently converting identifiers."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path, dtype=object)
    return pd.read_csv(path, sep=None, engine="python", dtype=object)


def load_rules(path: str | Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    rules = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(rules, dict):
        raise ValueError("Rules JSON must be an object")
    return rules


def _json_value(value: Any) -> Any:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
        return value if np.isfinite(value) else None
    if isinstance(value, (pd.Timestamp, datetime)):
        return str(value)
    if isinstance(value, (list, tuple, set)):
        return [_json_value(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_value(v) for k, v in value.items()}
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _row_numbers(mask: pd.Series, limit: int = 50) -> list[int]:
    """Return 1-based data-row numbers, excluding the header."""
    return [int(i) + 1 for i in np.flatnonzero(mask.to_numpy())[:limit]]


def _normalized_text(series: pd.Series, case_sensitive: bool) -> pd.Series:
    text = series.astype("string").str.strip()
    return text if case_sensitive else text.str.lower()


def audit_dataset(df: pd.DataFrame, rules: dict[str, Any] | None = None,
                  *, source: str | None = None, include_examples: bool = False,
                  max_row_examples: int = 50) -> tuple[dict, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return report, column profile, issue table and row-level issue table."""
    rules = rules or {}
    required = list(rules.get("required_columns", []))
    non_null = list(rules.get("non_null", []))
    unique_keys = rules.get("unique", rules.get("unique_keys", []))
    if isinstance(unique_keys, str):
        unique_keys = [[unique_keys]]
    ranges = rules.get("ranges", {})
    categories = rules.get("categories", {})
    issues: list[dict[str, Any]] = []
    row_issues: list[dict[str, Any]] = []

    def add_issue(code: str, severity: str, message: str, *, column: str = "",
                  rule: str = "", mask: pd.Series | None = None,
                  count: int | None = None) -> None:
        n = int(mask.sum()) if mask is not None else int(count or 0)
        item = {"code": code, "severity": severity, "column": column,
                "rule": rule, "count": n, "message": message,
                "example_data_rows": _row_numbers(mask, max_row_examples) if mask is not None else []}
        issues.append(item)
        if mask is not None and n:
            positions = np.flatnonzero(mask.fillna(False).to_numpy())
            # Keep the full row-level table, independently of report examples.
            row_issues.extend({"data_row": int(i) + 1, "code": code,
                                "column": column, "rule": rule} for i in positions)

    missing_columns = [c for c in required if c not in df.columns]
    if missing_columns:
        add_issue("missing_required_columns", "ERROR",
                  f"Missing required columns: {', '.join(missing_columns)}",
                  count=len(missing_columns))

    profile_rows = []
    for position, column in enumerate(df.columns):
        series = df[column]
        blank = series.astype("string").str.strip().eq("").fillna(False)
        missing = (series.isna() | blank).fillna(False)
        nonmissing = series.loc[~missing]
        nunique = int(nonmissing.nunique(dropna=True))
        numeric = pd.to_numeric(nonmissing, errors="coerce")
        numeric_valid = numeric.notna()
        numeric_summary = {}
        if numeric_valid.any():
            numeric_summary = {
                "min": numeric.min(), "max": numeric.max(),
                "mean": numeric.mean(), "median": numeric.median(),
            }
        lengths = nonmissing.astype("string").str.len()
        if nunique and nunique <= max(20, min(50, len(df) // 5 or 20)):
            suggestion = "group_or_category"
        elif any(token in str(column).lower() for token in ["id", "sample", "gene", "compound", "accession"]):
            suggestion = "identifier"
        elif numeric_summary:
            suggestion = "measure"
        elif pd.api.types.is_datetime64_any_dtype(series):
            suggestion = "time"
        else:
            suggestion = "unspecified"
        example_values = []
        if include_examples:
            example_values = [str(v) for v in nonmissing.head(3).tolist()]
        profile_rows.append({
            "column_position": position + 1,
            "column": column,
            "dtype": str(series.dtype),
            "non_null": int((~missing).sum()),
            "missing": int(missing.sum()),
            "missing_percent": round(100 * float(missing.mean()), 4) if len(df) else 0.0,
            "unique_non_null": nunique,
            "constant": bool(nunique == 1),
            "all_missing": bool(missing.all()) and len(df) > 0,
            "numeric_min": numeric_summary.get("min"),
            "numeric_max": numeric_summary.get("max"),
            "numeric_mean": numeric_summary.get("mean"),
            "numeric_median": numeric_summary.get("median"),
            "non_numeric_non_null": int((~numeric_valid).sum()) if len(nonmissing) else 0,
            "max_string_length": int(lengths.max()) if len(lengths) else None,
            "role_suggestion": suggestion,
            "example_values": ";".join(example_values),
        })
        if column in non_null and missing.any():
            add_issue("required_missing", "ERROR",
                      f"Required column {column} has {int(missing.sum())} missing/blank values",
                      column=str(column), rule="non_null", mask=missing)
        if len(df) and nunique == 1:
            add_issue("constant_column", "INFO", f"Column {column} is constant",
                      column=str(column), rule="constant")
        if len(df) and missing.all():
            add_issue("all_missing_column", "WARN", f"Column {column} is entirely missing",
                      column=str(column), rule="all_missing")

    for key in unique_keys:
        cols = [key] if isinstance(key, str) else list(key)
        absent = [c for c in cols if c not in df.columns]
        if absent:
            add_issue("unique_key_columns_absent", "ERROR",
                      f"Unique key columns absent: {', '.join(absent)}",
                      column=",".join(cols), rule="unique", count=len(absent))
            continue
        duplicated = df.duplicated(subset=cols, keep=False)
        if duplicated.any():
            add_issue("duplicate_key", "ERROR",
                      f"Unique key {cols} has {int(duplicated.sum())} rows involved in duplicates",
                      column=",".join(cols), rule="unique", mask=duplicated)

    for column, spec in ranges.items():
        if column not in df.columns:
            continue
        spec = spec or {}
        severity = str(spec.get("severity", "ERROR")).upper()
        values = pd.to_numeric(df[column], errors="coerce")
        blank = df[column].astype("string").str.strip().eq("").fillna(False)
        present = df[column].notna() & ~blank
        invalid_type = present & values.isna()
        if invalid_type.any():
            add_issue("non_numeric_value", severity,
                      f"{column} has non-numeric values", column=column,
                      rule="numeric", mask=invalid_type)
        outside = pd.Series(False, index=df.index)
        if "min" in spec:
            outside |= values < float(spec["min"])
        if "max" in spec:
            outside |= values > float(spec["max"])
        if outside.any():
            bounds = f"[{spec.get('min', '-inf')}, {spec.get('max', 'inf')}]"
            add_issue("range_violation", severity,
                      f"{column} has values outside {bounds}", column=column,
                      rule=f"range {bounds}", mask=outside)

    for column, spec in categories.items():
        if column not in df.columns:
            continue
        spec = spec or {}
        allowed = spec.get("values", spec.get("allowed", []))
        case_sensitive = bool(spec.get("case_sensitive", False))
        severity = str(spec.get("severity", "WARN")).upper()
        actual = _normalized_text(df[column], case_sensitive)
        allowed_norm = {str(v) if case_sensitive else str(v).strip().lower() for v in allowed}
        invalid = actual.notna() & ~actual.isin(allowed_norm)
        if invalid.any():
            add_issue("category_violation", severity,
                      f"{column} has values outside the permitted vocabulary",
                      column=column, rule="categories", mask=invalid)

    duplicate_rows = df.duplicated(keep=False)
    exact_duplicates = df.duplicated(keep="first")
    if duplicate_rows.any():
        add_issue("exact_duplicate_rows", "WARN",
                  f"{int(duplicate_rows.sum())} rows belong to duplicate groups; "
                  f"{int(exact_duplicates.sum())} extra copies can optionally be removed",
                  rule="exact_duplicates", mask=duplicate_rows)

    error_count = sum(1 for i in issues if i["severity"] == "ERROR")
    warning_count = sum(1 for i in issues if i["severity"] == "WARN")
    error_affected = sum(i["count"] for i in issues if i["severity"] == "ERROR")
    warning_affected = sum(i["count"] for i in issues if i["severity"] == "WARN")
    missing_cells = 0
    for c in df.columns:
        blank = df[c].astype("string").str.strip().eq("").fillna(False)
        missing_cells += int((df[c].isna() | blank).fillna(False).sum())
    report = {
        "schema_version": SCHEMA_VERSION,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_cells": missing_cells,
        "exact_duplicate_extra_rows": int(exact_duplicates.sum()),
        "exact_duplicate_group_rows": int(duplicate_rows.sum()),
        "error_issue_count": error_count,
        "warning_issue_count": warning_count,
        "error_affected_rows_or_values": error_affected,
        "warning_affected_rows_or_values": warning_affected,
        "status": "FAIL" if error_count else ("REVIEW" if warning_count else "PASS"),
        "rules": rules,
        "issues": issues,
        "notes": [
            "Audit does not delete outliers, samples or rule-violating rows.",
            "Issue row numbers are 1-based data rows, excluding the header.",
            "A range/category warning requires scientific adjudication, not automatic clipping.",
        ],
    }
    columns = pd.DataFrame(profile_rows)
    issue_df = pd.DataFrame(issues)
    if issue_df.empty:
        issue_df = pd.DataFrame(columns=["code", "severity", "column", "rule", "count", "message", "example_data_rows"])
    else:
        issue_df["example_data_rows"] = issue_df["example_data_rows"].map(lambda x: ";".join(map(str, x)))
    row_df = pd.DataFrame(row_issues)
    if row_df.empty:
        row_df = pd.DataFrame(columns=["data_row", "code", "column", "rule"])
    dictionary = columns[["column_position", "column", "dtype", "role_suggestion"]].copy()
    dictionary["confirmed_role"] = ""
    dictionary["description"] = ""
    dictionary["unit"] = ""
    dictionary["transformation"] = ""
    dictionary["allowed_values"] = dictionary["column"].map(
        lambda c: ";".join(map(str, categories.get(c, {}).get("values", []))) if c in categories else "")
    dictionary["required"] = dictionary["column"].map(lambda c: c in required)
    return report, columns, issue_df, row_df, dictionary


def write_audit_outputs(result, out_dir: Path, stem: str) -> dict[str, Path]:
    report, columns, issues, row_issues, dictionary = result
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "report": out_dir / f"{stem}.qc.json",
        "columns": out_dir / f"{stem}.column_profile.tsv",
        "issues": out_dir / f"{stem}.issues.tsv",
        "row_issues": out_dir / f"{stem}.issue_rows.tsv",
        "dictionary": out_dir / f"{stem}.data_dictionary.tsv",
    }
    paths["report"].write_text(json.dumps(_json_value(report), ensure_ascii=False, indent=2), encoding="utf-8")
    columns.to_csv(paths["columns"], sep="\t", index=False)
    issues.to_csv(paths["issues"], sep="\t", index=False)
    row_issues.to_csv(paths["row_issues"], sep="\t", index=False)
    dictionary.to_csv(paths["dictionary"], sep="\t", index=False)
    return paths


def clean_dataset(df: pd.DataFrame, *, strip_whitespace: bool = False,
                  normalize_missing: bool = False,
                  missing_tokens: Iterable[str] | None = None,
                  drop_exact_duplicates: bool = False) -> tuple[pd.DataFrame, dict]:
    cleaned = df.copy()
    operations = []
    if strip_whitespace:
        for column in cleaned.select_dtypes(include=["object", "string"]).columns:
            cleaned[column] = cleaned[column].map(
                lambda value: value.strip() if isinstance(value, str) else value)
        operations.append("trim_leading_trailing_whitespace")
    if normalize_missing:
        tokens = set(DEFAULT_MISSING_TOKENS)
        if missing_tokens:
            tokens.update(str(v).strip().lower() for v in missing_tokens)
        for column in cleaned.columns:
            cleaned[column] = cleaned[column].map(
                lambda value: np.nan if isinstance(value, str) and value.strip().lower() in tokens else value)
        operations.append("normalize_explicit_missing_tokens")
    before = len(cleaned)
    removed_duplicates = 0
    if drop_exact_duplicates:
        cleaned = cleaned.drop_duplicates(keep="first").reset_index(drop=True)
        removed_duplicates = before - len(cleaned)
        operations.append("drop_exact_duplicate_rows_keep_first")
    report = {
        "operations": operations,
        "rows_before": int(before),
        "rows_after": int(len(cleaned)),
        "exact_duplicate_rows_removed": int(removed_duplicates),
        "rows_removed_for_missing_or_rule_violations": 0,
        "outliers_deleted": 0,
        "important": "Review rule violations and sample exclusions separately; this cleaner does not adjudicate them.",
    }
    return cleaned, report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ["audit", "clean"]:
        p = sub.add_parser(command, help=f"{command} a TSV/CSV/XLSX table")
        p.add_argument("input", help="Input table")
        p.add_argument("--output-dir", default="qc", help="Output directory (default: ./qc)")
        p.add_argument("--config", help="JSON rules for required columns, keys, ranges and categories")
        p.add_argument("--include-examples", action="store_true",
                       help="Include three real example values in column profiles; disabled by default for privacy")
        p.add_argument("--strict", action="store_true",
                       help="Exit 2 when ERROR-level rule violations are found")
    clean = sub.choices["clean"]
    clean.add_argument("--strip-whitespace", action="store_true")
    clean.add_argument("--normalize-missing", action="store_true")
    clean.add_argument("--missing-token", action="append", default=[],
                       help="Additional missing token; repeat for multiple values")
    clean.add_argument("--drop-exact-duplicates", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    source = Path(args.input)
    rules = load_rules(args.config)
    df = read_table(source)
    source_hash = sha256_file(source)
    stem = source.stem
    out_dir = Path(args.output_dir)
    result = audit_dataset(df, rules, source=str(source), include_examples=args.include_examples)
    report = result[0]
    report["source"] = source.name
    report["input_sha256"] = source_hash
    paths = write_audit_outputs(result, out_dir, stem)
    if args.command == "clean":
        cleaned, cleaning = clean_dataset(
            df, strip_whitespace=args.strip_whitespace,
            normalize_missing=args.normalize_missing,
            missing_tokens=args.missing_token,
            drop_exact_duplicates=args.drop_exact_duplicates)
        cleaned_path = out_dir / f"{stem}.cleaned.tsv"
        cleaned.to_csv(cleaned_path, sep="\t", index=False)
        cleaning["input_sha256"] = source_hash
        cleaning["cleaned_sha256"] = sha256_file(cleaned_path)
        cleaning["cleaned_table"] = cleaned_path.name
        (out_dir / f"{stem}.cleaning_report.json").write_text(
            json.dumps(_json_value(cleaning), ensure_ascii=False, indent=2), encoding="utf-8")
        paths["cleaned"] = cleaned_path
    print(json.dumps({"status": report["status"], "rows": report["rows"],
                      "columns": report["columns"], "errors": report["error_issue_count"],
                      "warnings": report["warning_issue_count"],
                      "report": str(paths["report"])}, ensure_ascii=False))
    if args.strict and report["error_issue_count"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
