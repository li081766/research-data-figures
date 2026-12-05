"""Picard CollectRnaSeqMetrics QC plots.

Usage:
  python plot_qc.py metrics output/qc --size double
Input is a tidy table with sample plus four fraction columns in 0-1 or 0-100.
The legacy directory parser is included for CollectRnaSeqMetrics.out files.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "pdf.use14corefonts": False,
})
EXPORT_EXTENSIONS = (".pdf", ".svg", ".png")
RASTER_DPI = 600

from nature_style import (PALETTE, read_table, resolve_size, new_axes, style_axis,
                          save_figure)

METRICS = ["p_coding", "p_utr", "p_intronic", "p_intergenic"]
LABELS = ["Coding", "UTR", "Intronic", "Intergenic"]


def parse_picard_directory(directory: Path) -> pd.DataFrame:
    files = list(directory.rglob("*CollectRnaSeqMetrics.out"))
    rows = []
    for f in files:
        with f.open(errors="replace") as fh:
            lines = fh.readlines()
        for i, line in enumerate(lines):
            if line.startswith("PF_BASES") and i + 1 < len(lines):
                header = line.rstrip("\n").split("\t")
                values = lines[i + 1].rstrip("\n").split("\t")
                record = dict(zip(header, values))
                row = {"sample": f.name.split(".sorted")[0]}
                for canonical, raw in zip(METRICS, ["PCT_CODING_BASES", "PCT_UTR_BASES",
                                                    "PCT_INTRONIC_BASES", "PCT_INTERGENIC_BASES"]):
                    row[canonical] = float(record[raw])
                rows.append(row)
                break
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="Tidy metrics table OR Picard output directory")
    ap.add_argument("output")
    ap.add_argument("--size", choices=["auto", "single", "double", "full"], default="double")
    ap.add_argument("--height", type=float, default=75)
    args = ap.parse_args()
    source = Path(args.input)
    df = parse_picard_directory(source) if source.is_dir() else read_table(source)
    if df.empty:
        raise ValueError("No QC metrics found")
    aliases = {"PCT_CODING_BASES": "p_coding", "PCT_UTR_BASES": "p_utr",
               "PCT_INTRONIC_BASES": "p_intronic", "PCT_INTERGENIC_BASES": "p_intergenic"}
    df = df.rename(columns=aliases)
    missing = [c for c in METRICS if c not in df]
    if missing:
        raise ValueError(f"Missing metrics {missing}; columns={list(df.columns)}")
    for c in METRICS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        if df[c].max(skipna=True) > 1.5:
            df[c] = df[c] / 100.0
    if "sample" not in df:
        df["sample"] = [f"S{i+1}" for i in range(len(df))]
    n = len(df)
    size = resolve_size(args.size, height_mm=args.height)
    fig, ax = new_axes(size)
    x = np.arange(n)
    bottom = np.zeros(n)
    colors = [PALETTE["blue"], PALETTE["light_blue"], PALETTE["gold"], PALETTE["grey"]]
    # Stacked composition is appropriate for mutually exclusive base categories;
    # use a dot plot instead when categories do not sum to a meaningful whole.
    for col, label, color in zip(METRICS, LABELS, colors):
        vals = df[col].fillna(0).to_numpy()
        ax.bar(x, vals, bottom=bottom, width=0.72, label=label, color=color,
               edgecolor="white", linewidth=0.3)
        bottom += vals
    ax.set_xticks(x, df["sample"].astype(str), rotation=45, ha="right")
    ax.set_ylabel("Fraction of aligned bases")
    ax.set_ylim(0, max(1.05, float(np.nanmax(bottom)) * 1.03))
    style_axis(ax, grid="y")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=6)
    spec = size
    save_figure(fig, args.output, spec, source_data=df, inputs=[source],
                filters={"units": "fractions; values >1.5 divided by 100", "samples": n},
                required_text=["Fraction of aligned bases", "Coding"])
    print(f"WROTE {args.output} ({n} samples)")


if __name__ == "__main__":
    main()
