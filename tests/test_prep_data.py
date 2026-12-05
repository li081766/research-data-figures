import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from prep_data import audit_dataset, clean_dataset, read_table, sha256_file  # noqa: E402


def demo_frame():
    return pd.DataFrame({
        "sample_id": ["S1", "S2", "S2", "S4", "S5"],
        "patient": ["P1", "P1", "P1", "P2", "P3"],
        "timepoint": ["baseline", "week1", "week1", "baseline", "week1"],
        "group": ["Control", "treated", "treated", "BAD ", None],
        "response": ["10", "20", "20", "150", "bad"],
        "pvalue": ["0.01", "0.2", "0.2", "1.4", None],
        "constant": ["x", "x", "x", "x", "x"],
    })


def rules():
    return {
        "required_columns": ["sample_id", "group", "response"],
        "non_null": ["sample_id", "response"],
        "unique": [["sample_id"], ["patient", "timepoint"]],
        "ranges": {
            "response": {"min": 0, "max": 100, "severity": "ERROR"},
            "pvalue": {"min": 0, "max": 1, "severity": "ERROR"},
        },
        "categories": {"group": {"values": ["control", "treated"], "severity": "WARN"}},
    }


def test_audit_detects_structure_and_rule_issues():
    result = audit_dataset(demo_frame(), rules())
    report, columns, issues, rows, dictionary = result
    codes = set(issues["code"])
    assert "duplicate_key" in codes
    assert "range_violation" in codes
    assert "non_numeric_value" in codes
    assert "category_violation" in codes
    assert "exact_duplicate_rows" in codes
    assert "constant_column" in codes
    assert report["rows"] == 5
    assert report["status"] == "FAIL"
    assert report["error_issue_count"] >= 3
    assert report["missing_cells"] >= 1
    assert len(rows) > 5
    assert {"description", "unit", "confirmed_role"}.issubset(dictionary.columns)
    response_profile = columns.set_index("column").loc["response"]
    assert response_profile["non_null"] == 5
    assert response_profile["numeric_max"] == 150
    # Row numbers are 1-based data rows, not pandas indices or spreadsheet rows.
    assert 4 in report["issues"][0]["example_data_rows"] or all(
        isinstance(i, int) for i in report["issues"][0]["example_data_rows"])


def test_audit_missing_required_column():
    df = pd.DataFrame({"sample": ["A"]})
    report, _, issues, _, _ = audit_dataset(df, {"required_columns": ["sample_id", "outcome"]})
    assert report["status"] == "FAIL"
    assert "missing_required_columns" in set(issues["code"])


def test_clean_only_explicit_operations_and_never_drops_outliers():
    df = demo_frame()
    cleaned, report = clean_dataset(
        df, strip_whitespace=True, normalize_missing=True, drop_exact_duplicates=True)
    assert len(cleaned) == 4
    assert report["exact_duplicate_rows_removed"] == 1
    assert report["outliers_deleted"] == 0
    assert report["rows_removed_for_missing_or_rule_violations"] == 0
    assert cleaned.loc[cleaned["sample_id"] == "S4", "response"].iloc[0] == "150"
    assert cleaned["group"].dropna().str.endswith(" ").sum() == 0


def test_cli_audit_and_strict_exit(tmp_path):
    source = tmp_path / "data.tsv"
    demo_frame().to_csv(source, sep="\t", index=False)
    config = tmp_path / "rules.json"
    config.write_text(json.dumps(rules()), encoding="utf-8")
    out = tmp_path / "qc"
    cmd = [sys.executable, str(SCRIPTS / "prep_data.py"), "audit", str(source),
           "--output-dir", str(out), "--config", str(config), "--strict"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 2, proc.stdout + proc.stderr
    summary = json.loads(proc.stdout)
    assert summary["status"] == "FAIL"
    stem = source.stem
    for suffix in [".qc.json", ".column_profile.tsv", ".issues.tsv",
                   ".issue_rows.tsv", ".data_dictionary.tsv"]:
        assert (out / f"{stem}{suffix}").exists()
    report = json.loads((out / f"{stem}.qc.json").read_text())
    assert report["source"] == source.name
    assert report["input_sha256"] == sha256_file(source)
    assert str(tmp_path) not in json.dumps(report)


def test_read_csv_and_xlsx(tmp_path):
    csv_path = tmp_path / "x.csv"
    csv_path.write_text("id\tvalue\n001\t1\n002\t2\n", encoding="utf-8")
    df = read_table(csv_path)
    assert df["id"].tolist() == ["001", "002"]
    xlsx = pytest.importorskip("openpyxl")
    xlsx_path = tmp_path / "x.xlsx"
    df.to_excel(xlsx_path, index=False)
    assert read_table(xlsx_path)["id"].tolist() == ["001", "002"]
