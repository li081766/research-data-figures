#!/usr/bin/env python3
"""Validate registry completeness and every gallery delivery artifact."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pymupdf

from chart_catalog import TOTAL_CHARTS, charts

ROOT = Path(__file__).resolve().parents[1]
SUFFIXES = [".pdf", ".svg", ".png", ".source.tsv", ".xlsx", ".py", ".manifest.json"]
INPUT_SUFFIX = ".input.tsv"


def validate(root: Path, ids=None, check_excel=True, check_pdf=True):
    errors, records = [], []
    catalog = charts()
    selected = [c for c in catalog if not ids or c.chart_id in ids]
    for spec in selected:
        prefix = root / "gallery" / spec.name
        for suffix in SUFFIXES:
            path = prefix.with_suffix(suffix)
            if not path.is_file() or path.stat().st_size == 0:
                errors.append(f"{spec.name}: missing/empty {suffix}")
        code_path = prefix.with_suffix(".py")
        if code_path.exists():
            try:
                compile(code_path.read_text(encoding="utf-8"), str(code_path), "exec")
            except SyntaxError as exc:
                errors.append(f"{spec.name}: Python syntax {exc}")
        manifest_path = prefix.with_suffix(".manifest.json")
        manifest = {}
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"{spec.name}: invalid manifest {exc}")
        if manifest:
            if manifest.get("chart_id") not in {None, spec.chart_id}:
                errors.append(f"{spec.name}: manifest chart_id mismatch")
            audit = manifest.get("pdf_audit", {})
            if audit and not audit.get("pass"):
                errors.append(f"{spec.name}: PDF audit failed: "
                              f"{audit.get('small_glyph_sizes_pt')} {audit.get('required_text_missing')}")
            expected = manifest.get("size", {})
            if expected and not (50 <= expected.get("width_mm", 0) <= 190 and
                                 45 <= expected.get("height_mm", 0) <= 260):
                errors.append(f"{spec.name}: unreasonable canvas {expected}")
        if check_excel and prefix.with_suffix(".xlsx").exists():
            try:
                book = pd.ExcelFile(prefix.with_suffix(".xlsx"), engine="openpyxl")
                required_sheets = ["plotted_data", "data_dictionary", "figure_metadata"]
                if spec.number >= 46 or prefix.with_suffix(".input.tsv").exists():
                    required_sheets.append("input_data")
                for sheet in required_sheets:
                    if sheet not in book.sheet_names:
                        errors.append(f"{spec.name}: Excel missing {sheet}")
                plotted = pd.read_excel(book, sheet_name="plotted_data")
                if manifest and len(plotted) != manifest.get("source_rows", len(plotted)):
                    errors.append(f"{spec.name}: Excel row count != manifest source_rows")
                tsv_path = prefix.with_suffix(".source.tsv")
                if tsv_path.exists():
                    tsv = pd.read_csv(tsv_path, sep="\t")
                    if tsv.shape != plotted.shape:
                        errors.append(f"{spec.name}: TSV/Excel shape {tsv.shape} != {plotted.shape}")
                    else:
                        # Compare actual values, not only shapes. CSV/Excel may
                        # infer numeric dtypes differently, so compare strings
                        # after normalising missing sentinels and float repr.
                        from pandas.testing import assert_frame_equal
                        try:
                            assert_frame_equal(
                                tsv.astype(str).reset_index(drop=True),
                                plotted.astype(str).reset_index(drop=True),
                                check_dtype=False, check_names=True, rtol=0, atol=0)
                        except AssertionError:
                            # Numeric round-tripping can render 1.0 as 1. Use a
                            # tolerant canonical form before reporting failure.
                            mismatch = False
                            for col in tsv.columns:
                                a, b = tsv[col], plotted[col]
                                if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
                                    if not np.allclose(pd.to_numeric(a, errors="coerce"),
                                                       pd.to_numeric(b, errors="coerce"),
                                                       equal_nan=True, rtol=1e-12, atol=1e-12):
                                        mismatch = True
                                elif not a.astype(str).equals(b.astype(str)):
                                    mismatch = True
                            if mismatch:
                                errors.append(f"{spec.name}: plotted values differ between TSV and Excel")
                    input_path = prefix.with_suffix(".input.tsv")
                    if input_path.exists():
                        input_tsv = pd.read_csv(input_path, sep="\t")
                        input_xlsx = pd.read_excel(book, sheet_name="input_data")
                        if input_tsv.shape != input_xlsx.shape:
                            errors.append(f"{spec.name}: input TSV/Excel shape differs")
                        else:
                            input_mismatch = False
                            for col in input_tsv.columns:
                                a, b = input_tsv[col], input_xlsx[col]
                                if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
                                    if not np.allclose(pd.to_numeric(a, errors="coerce"),
                                                       pd.to_numeric(b, errors="coerce"),
                                                       equal_nan=True, rtol=1e-12, atol=1e-12):
                                        input_mismatch = True
                                elif not a.astype(str).reset_index(drop=True).equals(
                                        b.astype(str).reset_index(drop=True)):
                                    input_mismatch = True
                            if input_mismatch:
                                errors.append(f"{spec.name}: input values differ between TSV and Excel")
            except Exception as exc:
                errors.append(f"{spec.name}: Excel validation {type(exc).__name__}: {exc}")
        if check_pdf and prefix.with_suffix(".pdf").exists():
            try:
                doc = pymupdf.open(prefix.with_suffix(".pdf"))
                if len(doc) != 1:
                    errors.append(f"{spec.name}: PDF has {len(doc)} pages")
                if manifest and manifest.get("size"):
                    rect = doc[0].rect
                    w_mm, h_mm = rect.width * 25.4 / 72, rect.height * 25.4 / 72
                    if abs(w_mm - manifest["size"]["width_mm"]) > .3 or \
                       abs(h_mm - manifest["size"]["height_mm"]) > .3:
                        errors.append(f"{spec.name}: PDF/manifest size mismatch "
                                      f"{w_mm:.2f}x{h_mm:.2f}")
                doc.close()
            except Exception as exc:
                errors.append(f"{spec.name}: PDF validation {exc}")
        records.append({"id": spec.chart_id, "name": spec.name,
                        "complete": all(prefix.with_suffix(s).exists() for s in SUFFIXES)})
    return {"pass": not errors, "expected_catalog_count": TOTAL_CHARTS,
            "checked": len(selected), "complete": sum(r["complete"] for r in records),
            "errors": errors, "records": records}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--ids", help="Comma-separated IDs for partial validation")
    parser.add_argument("--skip-excel", action="store_true")
    parser.add_argument("--skip-pdf", action="store_true")
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    ids = {x.strip().zfill(3) for x in args.ids.split(",") if x.strip()} if args.ids else None
    result = validate(args.root.resolve(), ids, not args.skip_excel, not args.skip_pdf)
    if args.json_out:
        args.json_out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ["pass", "checked", "complete"]}, ensure_ascii=False))
    for error in result["errors"][:100]:
        print("ERROR", error, file=sys.stderr)
    if len(result["errors"]) > 100:
        print(f"... {len(result['errors']) - 100} more", file=sys.stderr)
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
