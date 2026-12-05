#!/usr/bin/env python3
"""Execute delivered gallery Python entries in fresh subprocesses.

This is intentionally opt-in because 216 matplotlib exports take time. Use
``--ids 058,091,212`` or ``--start 46 --end 90`` for batches. Each script runs
with a temporary output directory and never modifies the shipped gallery.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from chart_catalog import charts  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=216)
    parser.add_argument("--ids")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--report", type=Path,
                        default=ROOT / "gallery" / "qa" / "replay_report.json")
    args = parser.parse_args()
    requested = ({x.strip().zfill(3) for x in args.ids.split(",") if x.strip()}
                 if args.ids else None)
    results = []
    env = dict(os.environ, RESEARCH_DATA_FIGURES_SCRIPTS=str(ROOT / "scripts"),
               MPLBACKEND="Agg")
    for spec in charts():
        if not args.start <= spec.number <= args.end:
            continue
        if requested and spec.chart_id not in requested:
            continue
        script = ROOT / "gallery" / f"{spec.name}.py"
        if not script.exists():
            results.append({"id": spec.chart_id, "pass": False, "error": "missing script"})
            print("FAIL", spec.chart_id, "missing script", flush=True)
            continue
        with tempfile.TemporaryDirectory(prefix=f"rdf_replay_{spec.chart_id}_") as tmp:
            run_env = dict(env)
            command = [sys.executable, str(script)]
            if spec.number <= 45:
                run_env["GALLERY_OUT"] = tmp
            else:
                command += ["--out-dir", tmp]
            try:
                proc = subprocess.run(command, capture_output=True, text=True, env=run_env,
                                      timeout=args.timeout)
                outputs = list(Path(tmp).rglob("*.pdf"))
                ok = proc.returncode == 0 and len(outputs) >= 1
                error = "" if ok else (proc.stderr or proc.stdout)[-1600:]
            except subprocess.TimeoutExpired:
                ok, error = False, f"timeout after {args.timeout}s"
        results.append({"id": spec.chart_id, "name": spec.name,
                        "pass": ok, "error": error})
        print("OK" if ok else "FAIL", spec.chart_id, "" if ok else error[-300:], flush=True)
    passed = sum(x["pass"] for x in results)
    report = {"checked": len(results), "passed": passed,
              "failed": len(results) - passed, "results": results}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    if args.report.exists() and not args.ids:
        try:
            old = json.loads(args.report.read_text())
            merged = {x["id"]: x for x in old.get("results", [])}
            merged.update({x["id"]: x for x in results})
            report["results"] = sorted(merged.values(), key=lambda x: x["id"])
            report["checked"] = len(report["results"])
            report["passed"] = sum(x["pass"] for x in report["results"])
            report["failed"] = report["checked"] - report["passed"]
        except (json.JSONDecodeError, KeyError):
            pass
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("REPLAY", report["passed"], "/", report["checked"], "passed", flush=True)
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
