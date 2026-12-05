#!/usr/bin/env python3
"""Check a source tree for accidental private paths, secrets and broken links.

This is a conservative release gate, not a substitute for reviewing the diff.
It exits nonzero on high-confidence privacy/secret findings or missing skill
and gallery files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {
    ".md", ".py", ".json", ".tsv", ".csv", ".txt", ".yml", ".yaml",
    ".toml", ".cfg", ".ini", ".html", ".js", ".css", ".svg",
}
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules"}
PRIVATE_PATTERNS = [
    (r"/Users/[^/\s\"']+", "macOS user path"),
    (r"/home/[^/\s\"']+", "Linux home path"),
    (r"[A-Za-z]:\\Users\\[^\\\s\"']+", "Windows user path"),
    (r"/mnt/data/", "private server mount"),
    (r"\b(?:GIBH|PolyAtlas|PolyScore|Kai_project|Wang_Microbio)\b", "private project reference"),
    (r"40594941\+?li081766", "GitHub numeric user ID"),
    (r"(?i)\bsciviz(?:-prep)?\b", "removed product name"),
    (r"(?i)jiali[-_ ]scientific[-_ ]visualization", "personal legacy skill name"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
    (r"\b(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}", "GitHub token"),
    (r"\bsk-[A-Za-z0-9_-]{24,}", "possible API secret"),
    (r"(?i)(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"]{12,}['\"]", "possible credential assignment"),
]
ALLOW_PATHS = {"scripts/audit_release.py"}
# Minified third-party browser bundles contain framework strings that look
# like credential assignments but are not project code or secrets.
SKIP_TEXT_PREFIXES = {"gallery/vendor/"}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def audit(root: Path, max_file_mb: float = 20):
    findings = []
    scanned = 0
    for path in iter_files(root):
        rel = path.relative_to(root).as_posix()
        size = path.stat().st_size
        if size > max_file_mb * 1024 * 1024:
            findings.append({"severity": "ERROR", "path": rel, "kind": "large_file",
                             "detail": f"{size / 1024 / 1024:.1f} MB"})
        if (path.suffix.lower() not in TEXT_SUFFIXES or rel in ALLOW_PATHS or
                any(rel.startswith(prefix) for prefix in SKIP_TEXT_PREFIXES)):
            continue
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern, label in PRIVATE_PATTERNS:
            for match in re.finditer(pattern, text):
                line = text.count("\n", 0, match.start()) + 1
                findings.append({"severity": "ERROR", "path": rel, "line": line,
                                 "kind": label, "match": match.group(0)[:120]})
    skill = root / "SKILL.md"
    if skill.exists():
        text = skill.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            findings.append({"severity": "ERROR", "path": "SKILL.md", "kind": "frontmatter"})
        else:
            name = re.search(r"^name:\s*(\S+)", text, re.M)
            strict_name = (root / ".github" / "workflows").exists() or (root / ".git").exists()
            if not name or (strict_name and name.group(1) != root.name):
                findings.append({"severity": "ERROR", "path": "SKILL.md", "kind": "skill_name",
                                 "detail": f"name must match directory {root.name}"})
    else:
        findings.append({"severity": "ERROR", "path": "SKILL.md", "kind": "missing"})

    index = root / "gallery" / "gallery_index.json"
    if index.exists():
        sys.path.insert(0, str(root / "scripts"))
        from chart_catalog import TOTAL_CHARTS, charts
        items = json.loads(index.read_text(encoding="utf-8"))
        expected = charts()
        if len(items) != TOTAL_CHARTS:
            findings.append({"severity": "ERROR", "path": "gallery/gallery_index.json",
                             "kind": "gallery_count", "detail": str(len(items))})
        indexed_ids = {str(item.get("num", "")).zfill(3) for item in items}
        expected_ids = {chart.chart_id for chart in expected}
        if indexed_ids != expected_ids:
            findings.append({"severity": "ERROR", "path": "gallery/gallery_index.json",
                             "kind": "gallery_ids", "detail": str(sorted(expected_ids - indexed_ids))})
        for item in items:
            stem = root / "gallery" / item["name"]
            for suffix in [".pdf", ".png", ".svg", ".source.tsv", ".xlsx", ".py", ".manifest.json"]:
                if not stem.with_suffix(suffix).exists():
                    findings.append({"severity": "ERROR", "path": item["name"] + suffix,
                                     "kind": "missing_gallery_artifact"})
            if int(item["num"]) >= 46:
                replay = root / "gallery" / "qa" / "replay_report.json"
                if replay.exists():
                    report = json.loads(replay.read_text(encoding="utf-8"))
                    failed = {x["id"] for x in report.get("results", []) if not x.get("pass")}
                    if str(item["num"]).zfill(3) in failed:
                        findings.append({"severity": "ERROR", "path": item["name"],
                                         "kind": "failed_code_replay"})
            html = root / "gallery" / "index.html"
            if html.exists() and item["png"] not in html.read_text(encoding="utf-8"):
                findings.append({"severity": "ERROR", "path": item["name"],
                                 "kind": "missing_index_link"})
    return {"root": root.name, "text_files_scanned": scanned, "findings": findings,
            "pass": not any(f["severity"] == "ERROR" for f in findings)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--max-file-mb", type=float, default=20)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    result = audit(args.root.resolve(), args.max_file_mb)
    if args.json_out:
        args.json_out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"pass": result["pass"], "text_files_scanned": result["text_files_scanned"],
                      "findings": len(result["findings"])}, ensure_ascii=False))
    for finding in result["findings"][:100]:
        print(finding, file=sys.stderr)
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
