#!/usr/bin/env python3
"""Reproduce gallery chart 05_trend_dose_response.

The original gallery entry generates deterministic DEMO data. For your own
data, use scripts/plot_chart.py with --chart 005 and --mapping-json.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
if (REPO / "scripts").is_dir():
    sys.path.insert(0, str(REPO / "scripts"))
elif (REPO.parent / "scripts").is_dir():
    sys.path.insert(0, str(REPO.parent / "scripts"))
os.environ.setdefault("GALLERY_OUT", str(HERE / "reproduced"))
from generate_chart_gallery import chart_dose_response

if __name__ == "__main__":
    chart_dose_response()
