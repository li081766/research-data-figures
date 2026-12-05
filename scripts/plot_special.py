"""Additional reusable plots: FC distributions and single-pathway GSEA profile."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

# Contract also lives in nature_style; declared here for static source preflight.
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "pdf.use14corefonts": False,
})
EXPORT_EXTENSIONS = (".pdf", ".svg", ".png")
RASTER_DPI = 600

from nature_style import (PALETTE, GROUP_COLORS, resolve_size, new_axes, style_axis,
                          read_table, save_figure)


def plot_fc(args):
    """Long table: gene, set/category, group/tissue, log2FoldChange."""
    df = read_table(args.input)
    for c in [args.category, args.group, "log2FoldChange"]:
        if c not in df:
            raise ValueError(f"missing column {c}; available={list(df.columns)}")
    df["log2FoldChange"] = pd.to_numeric(df["log2FoldChange"], errors="coerce")
    df = df.dropna(subset=["log2FoldChange"]).copy()
    cats = list(dict.fromkeys(df[args.category].astype(str)))
    groups = list(dict.fromkeys(df[args.group].astype(str)))
    size = resolve_size(args.size, n_sources=len(groups), n_items=len(groups),
                        height_mm=args.height, row_mm=12)
    fig, ax = new_axes(size)
    positions = np.arange(len(groups), dtype=float)
    width = min(0.28, 0.72 / max(1, len(cats)))
    rng = np.random.default_rng(args.seed)
    for ci, cat in enumerate(cats):
        data, pos = [], []
        for gi, group in enumerate(groups):
            vals = df[(df[args.category].astype(str) == cat) &
                      (df[args.group].astype(str) == group)]["log2FoldChange"].to_numpy()
            data.append(vals)
            pos.append(gi + (ci - (len(cats) - 1) / 2) * width * 1.25)
        color = GROUP_COLORS[ci % len(GROUP_COLORS)]
        bp = ax.boxplot(data, positions=pos, widths=width, showfliers=False,
                        patch_artist=True,
                        boxprops={"facecolor": "white", "edgecolor": color, "linewidth": 0.55},
                        medianprops={"color": color, "linewidth": 0.9},
                        whiskerprops={"color": color, "linewidth": 0.5},
                        capprops={"color": color, "linewidth": 0.5})
        for gi, vals in enumerate(data):
            if len(vals):
                x = pos[gi] + rng.uniform(-width * 0.25, width * 0.25, len(vals))
                ax.scatter(x, vals, s=2, color=color, alpha=0.20, edgecolors="none", rasterized=True)
        ax.plot([], [], color=color, lw=1.2, label=cat)
    ax.axhline(0, color=PALETTE["grey"], lw=0.55)
    ax.set_xticks(positions, groups)
    ax.set_ylabel("log2 fold change")
    style_axis(ax, grid="y")
    ax.legend(ncol=min(len(cats), 3), loc="best")
    return fig, ax, df, {"rows_used": len(df), "statistics": "descriptive boxes only; no gene-level t test",
                         "box": "IQR, 1.5 IQR whiskers; fliers hidden in box but shown by jitter"}


def plot_gsea_profile(args):
    """Plot an existing GSEA running-sweep table, not a reconstructed ES curve.

    Required columns: rank, running_es (or enrichmentScore), ranked_metric.
    Optional: hit (boolean or 0/1), term, NES, FDR.
    """
    df = read_table(args.input)
    rename = {}
    for canonical, candidates in {"rank": ["rank", "Rank", "index"],
                                  "running_es": ["running_es", "enrichmentScore", "ES"],
                                  "ranked_metric": ["ranked_metric", "rankedMetric", "metric"]}.items():
        for c in candidates:
            if c in df:
                rename[c] = canonical
                break
    df = df.rename(columns=rename)
    if not {"rank", "running_es"}.issubset(df.columns):
        raise ValueError(f"need rank/running_es; columns={list(df.columns)}")
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce")
    df["running_es"] = pd.to_numeric(df["running_es"], errors="coerce")
    df = df.dropna(subset=["rank", "running_es"]).sort_values("rank")
    size = resolve_size(args.size, height_mm=args.height or 95)
    fig = plt.figure(figsize=size.figsize, constrained_layout=True)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.2, 1.0], hspace=0.08)
    ax = fig.add_subplot(gs[0, 0]); ax2 = fig.add_subplot(gs[1, 0], sharex=ax)
    ax.plot(df["rank"], df["running_es"], color=PALETTE["blue"], lw=1.0)
    ax.axhline(0, color=PALETTE["grey"], lw=0.5)
    ax.set_ylabel("Running enrichment score")
    style_axis(ax, grid="y")
    ax.tick_params(axis="x", labelbottom=False)
    if "hit" in df:
        hits = df[df["hit"].astype(str).str.lower().isin(["1", "true", "yes"])]
        ymin, ymax = ax.get_ylim()
        ax.vlines(hits["rank"], ymin, ymin + (ymax - ymin) * 0.08,
                  color=PALETTE["ink"], lw=0.35)
    if "ranked_metric" in df:
        colors = np.where(df["ranked_metric"].to_numpy(float) >= 0, PALETTE["red"], PALETTE["blue"])
        ax2.bar(df["rank"], df["ranked_metric"], width=1.0, color=colors, linewidth=0)
        ax2.set_ylabel("Ranked metric")
    else:
        ax2.axis("off")
    ax2.set_xlabel("Rank in ordered dataset")
    style_axis(ax2)
    title = args.title
    if not title and "term" in df:
        title = str(df["term"].iloc[0])
    if title:
        ax.set_title(title, fontsize=7.5)
    # save_figure(..., align_panels=True) invokes require_matplotlib_panel_alignment
    # with tolerance_pt=1.5 and strict=True after the final layout draw.
    return fig, (ax, ax2), df, {"source": "provided running ES; not reconstructed from NES"}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("fc")
    p.add_argument("--input", required=True); p.add_argument("output")
    p.add_argument("--category", default="category"); p.add_argument("--group", default="tissue")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--size", choices=["auto", "single", "double", "full"], default="auto")
    p.add_argument("--height", type=float)
    p.set_defaults(func=plot_fc)
    p = sub.add_parser("gsea-profile")
    p.add_argument("--input", required=True); p.add_argument("output")
    p.add_argument("--title"); p.add_argument("--size", choices=["auto", "single", "double", "full"], default="single")
    p.add_argument("--height", type=float)
    p.set_defaults(func=plot_gsea_profile)
    args = ap.parse_args()
    fig, ax, source, filters = args.func(args)
    w, h = fig.get_figwidth() * 25.4, fig.get_figheight() * 25.4
    from nature_style import SizeSpec
    save_figure(fig, args.output, SizeSpec(w, h, args.size), source_data=source,
                inputs=[args.input], filters=filters,
                required_text=["log2 fold change"] if args.command == "fc" else ["Running enrichment score"],
                align_panels=(args.command == "gsea-profile"))
    print("WROTE", args.output)


if __name__ == "__main__":
    main()
