#!/usr/bin/env python3
"""Reproduce the deterministic DEMO gallery figure 055_repeated_measures_interaction.

The synthetic input is regenerated from the same fixed seed and chart ID.
This is not a template for analysing real observations.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for candidate in [os.environ.get("RESEARCH_DATA_FIGURES_SCRIPTS"),
                  HERE.parent / "scripts", HERE.parent.parent / "scripts",
                  Path.cwd() / "scripts"]:
    if candidate and Path(candidate).is_dir():
        sys.path.insert(0, str(Path(candidate).resolve()))
        break

from chart_runtime import render_chart  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=HERE / "reproduced")
    parser.add_argument("--name", default='055_repeated_measures_interaction.py')
    args = parser.parse_args()
    result = render_chart('055', None, output_dir=args.out_dir,
                          name=args.name)
    print(result["prefix"])
