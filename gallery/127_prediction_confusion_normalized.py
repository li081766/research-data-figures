#!/usr/bin/env python3
"""Reproduce 127_prediction_confusion_normalized from the delivered input/source TSV.

Requires the research-data-figures scripts directory. Set
RESEARCH_DATA_FIGURES_SCRIPTS if this file is outside the skill checkout.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
candidates = [
    os.environ.get("RESEARCH_DATA_FIGURES_SCRIPTS"),
    HERE.parent / "scripts",
    HERE / "scripts",
    Path.cwd() / "scripts",
]
for candidate in candidates:
    if candidate and Path(candidate).is_dir():
        sys.path.insert(0, str(Path(candidate).resolve()))
        break

from chart_runtime import render_chart  # noqa: E402

CHART_ID = '127'
MAPPING = dict({})
_INPUT_NAME = '127_prediction_confusion_normalized.input.tsv'
_HAS_INPUT = (HERE / _INPUT_NAME).exists()
DATA = HERE / (_INPUT_NAME if _HAS_INPUT
               else '127_prediction_confusion_normalized.source.tsv')
if not _HAS_INPUT:
    MAPPING["_replay_plotted"] = True

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=HERE / "reproduced")
    parser.add_argument("--name", default='127_prediction_confusion_normalized.py')
    args = parser.parse_args()
    result = render_chart(CHART_ID, DATA, mapping=MAPPING,
                          output_dir=args.out_dir, name=args.name)
    print(result["prefix"])
