#!/usr/bin/env python3
"""Generate registry charts 046-216 in deterministic batches.

Examples
--------
python scripts/generate_charts_extra.py --start 46 --end 90
ONLY=046,051 python scripts/generate_charts_extra.py
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

from chart_catalog import charts  # noqa: E402
from chart_runtime import render_chart  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=46)
    parser.add_argument("--end", type=int, default=216)
    parser.add_argument("--only", default=os.environ.get("ONLY", ""),
                        help="Comma-separated IDs or chart names")
    parser.add_argument("--out", type=Path, default=Path(os.environ.get("GALLERY_OUT", SKILL / "gallery")))
    parser.add_argument("--dpi", type=int, default=600)
    parser.add_argument("--keep-going", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    only = {x.strip().zfill(3) for x in args.only.split(",") if x.strip()}
    selected = []
    for spec in charts():
        if spec.number < 46 or not (args.start <= spec.number <= args.end):
            continue
        if only and spec.chart_id not in only and spec.name not in only:
            continue
        selected.append(spec)
    records, failures = [], []
    for spec in selected:
        try:
            result = render_chart(spec, None, output_dir=args.out, dpi=args.dpi)
            records.append({"id": spec.chart_id, "name": spec.name,
                            "size_mm": [result["manifest"]["size"]["width_mm"],
                                        result["manifest"]["size"]["height_mm"]],
                            "rows": len(result["source"]), "pass": True})
            print("OK", spec.chart_id, spec.slug, flush=True)
        except Exception as exc:
            failures.append({"id": spec.chart_id, "name": spec.name,
                              "error": f"{type(exc).__name__}: {exc}",
                              "traceback": traceback.format_exc(limit=4)})
            print("FAIL", spec.chart_id, spec.slug, type(exc).__name__, exc, flush=True)
            if not args.keep_going:
                raise
    report = {"selected": len(selected), "succeeded": len(records),
              "failed": len(failures), "records": records, "failures": failures}
    report_path = args.report or (args.out / "qa" / "extra_generation.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    if report_path.exists() and not args.only:
        try:
            old = json.loads(report_path.read_text())
            old_records = {r["id"]: r for r in old.get("records", [])}
            old_records.update({r["id"]: r for r in records})
            records = sorted(old_records.values(), key=lambda r: r["id"])
            report["cumulative_succeeded"] = len(records)
            report["batch_succeeded"] = report["succeeded"]
            report["succeeded"] = len(records)
        except (json.JSONDecodeError, KeyError):
            pass
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE", len(records), "cumulative ok;", len(failures),
          "failed in this batch", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
