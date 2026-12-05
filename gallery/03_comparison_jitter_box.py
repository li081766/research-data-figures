#!/usr/bin/env python3
"""Reproduce gallery chart 03_comparison_jitter_box.

The original gallery entry generates deterministic DEMO data. For your own
data, use scripts/plot_chart.py with --chart 003 and --mapping-json.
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
from generate_chart_gallery import chart_grouped_distribution

if __name__ == "__main__":
    chart_grouped_distribution()
