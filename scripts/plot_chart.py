#!/usr/bin/env python3
"""Command-line entry point for registry-driven scientific figures.

Run ``python scripts/plot_chart.py --list`` to see chart IDs and required
canonical columns.  Use --mapping-json for user column names.
"""
from chart_runtime import main

if __name__ == "__main__":
    raise SystemExit(main())
