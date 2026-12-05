"""RNA-seq publication plot family: PCA, DEG distribution/counts, enrichment,
GSEA ridge and 2/3-set Venn. Real input only; no simulated examples.

All commands write PDF + PNG + source table + manifest.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

# Explicit export contract for static preflight; actual saving is in nature_style.
mpl.rcParams.update({
    "font.family": "sans-serif",
    "pdf.fonttype": 42,       # editable embedded TrueType text
    "ps.fonttype": 42,
    "svg.fonttype": "none",   # editable SVG text
    "pdf.use14corefonts": False,
})
EXPORT_EXTENSIONS = (".pdf", ".svg", ".png")
RASTER_DPI = 600

from nature_style import (
    GROUP_COLORS, PALETTE, TISSUE_COLORS, MM, resolve_size, new_axes, style_axis,
    read_table, safe_log10, save_figure, parse_intersection_file,
    pca_confidence_ellipse,
)


def _clean_numeric(df, cols):
    for c in cols:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def plot_pca(args):
    df = read_table(args.input)
    required = [args.x, args.y, args.group]
    missing = [c for c in required if c not in df]
    if missing:
        raise ValueError(f"PCA missing columns: {missing}; available={list(df.columns)}")
    before = len(df)
    df = _clean_numeric(df, [args.x, args.y]).dropna(subset=[args.x, args.y, args.group]).copy()
    dropped = before - len(df)
    groups = list(dict.fromkeys(df[args.group].astype(str)))
    size = resolve_size(args.size, n_sources=len(groups), height_mm=args.height)
    fig, ax = new_axes(size)
    # Export contract: Nature single=89 mm, double=183 mm, full=183x247 mm.
    for i, group in enumerate(groups):
        sub = df[df[args.group].astype(str) == group]
        color = args.colors[i % len(args.colors)] if args.colors else GROUP_COLORS[i % len(GROUP_COLORS)]
        ax.scatter(sub[args.x], sub[args.y], s=18, color=color, edgecolor="white",
                   linewidth=0.35, alpha=0.9, label=group, zorder=3)
        if args.ellipse:
            pca_confidence_ellipse(ax, sub[args.x], sub[args.y], color=color)
    ax.axhline(0, color=PALETTE["light_grey"], lw=0.5, ls="--", zorder=0)
    ax.axvline(0, color=PALETTE["light_grey"], lw=0.5, ls="--", zorder=0)
    xlab = args.xlabel or args.x
    ylab = args.ylabel or args.y
    if args.var1 is not None:
        xlab += f" ({args.var1:g}% variance)"
    if args.var2 is not None:
        ylab += f" ({args.var2:g}% variance)"
    ax.set_xlabel(xlab); ax.set_ylabel(ylab)
    style_axis(ax, grid=None)
    ax.legend(title=None, loc="best", ncol=min(len(groups), 3), handletextpad=0.3,
              columnspacing=0.8, markerscale=1.0)
    counts = df.groupby(args.group).size().to_dict()
    return fig, ax, df, {"rows_before": before, "rows_used": len(df), "rows_dropped": dropped,
                         "group_counts": counts, "ellipse": "95% Gaussian; n>=3 only"}


def plot_deg(args):
    df = read_table(args.input)
    if args.group not in df.columns and args.group_label:
        df[args.group] = args.group_label
    if "log2FoldChange" not in df and "logFC" in df:
        df = df.rename(columns={"logFC": "log2FoldChange"})
    required = ["log2FoldChange", args.group]
    missing = [c for c in required if c not in df]
    if missing:
        raise ValueError(f"DEG missing columns: {missing}; available={list(df.columns)}")
    before = len(df)
    df = _clean_numeric(df, ["log2FoldChange"]).dropna(subset=["log2FoldChange", args.group]).copy()
    if args.regulation and "Regulation" in df:
        df = df[df["Regulation"].astype(str).str.lower() == args.regulation.lower()].copy()
    groups = list(dict.fromkeys(df[args.group].astype(str)))
    n = len(groups)
    size = resolve_size(args.size, n_sources=n, n_items=n, height_mm=args.height,
                        row_mm=14 if args.orientation == "horizontal" else 20)
    if args.orientation == "horizontal":
        fig, ax = new_axes(size)
        rng = np.random.default_rng(args.seed)
        for i, group in enumerate(groups):
            y = df.loc[df[args.group].astype(str) == group, "log2FoldChange"].to_numpy()
            jitter = rng.uniform(-0.22, 0.22, len(y))
            color = TISSUE_COLORS.get(group, GROUP_COLORS[i % len(GROUP_COLORS)])
            ax.scatter(y, i + jitter, s=2.5, color=color, alpha=0.32,
                       edgecolors="none", rasterized=True, zorder=2)
        ax.set_yticks(range(n), groups)
        ax.set_xlabel("log2 fold change")
        ax.set_ylabel("")
        ax.axvline(0, color=PALETTE["grey"], lw=0.6, zorder=1)
        style_axis(ax, grid="x")
    else:
        fig, ax = new_axes(size)
        rng = np.random.default_rng(args.seed)
        positions = np.arange(n)
        for i, group in enumerate(groups):
            vals = df.loc[df[args.group].astype(str) == group, "log2FoldChange"].to_numpy()
            x = i + rng.uniform(-0.28, 0.28, len(vals))
            color = TISSUE_COLORS.get(group, GROUP_COLORS[i % len(GROUP_COLORS)])
            ax.scatter(x, vals, s=2.5, color=color, alpha=0.30, edgecolors="none",
                       rasterized=True, zorder=2)
        if args.box:
            data = [df.loc[df[args.group].astype(str) == g, "log2FoldChange"].to_numpy() for g in groups]
            ax.boxplot(data, positions=positions, widths=0.38, showfliers=False,
                       patch_artist=True,
                       boxprops={"facecolor": "white", "edgecolor": "#33383F", "linewidth": 0.6},
                       medianprops={"color": "#111111", "linewidth": 0.9},
                       whiskerprops={"color": "#33383F", "linewidth": 0.55},
                       capprops={"color": "#33383F", "linewidth": 0.55}, zorder=3)
        ax.set_xticks(positions, [f"{g}\nn={sum(df[args.group].astype(str) == g):,}" for g in groups])
        ax.set_ylabel("log2 fold change"); ax.set_xlabel("")
        ax.axhline(0, color=PALETTE["grey"], lw=0.6, zorder=1)
        ax.tick_params(axis="x", labelsize=6)
        style_axis(ax, grid="y")
    return fig, ax, df, {"rows_before": before, "rows_used": len(df),
                         "groups": groups, "regulation_filter": args.regulation,
                         "points": "all finite records; deterministic jitter; rasterized marks; no y clipping",
                         "box": "Tukey-style box, fliers hidden only in overlay, all records remain in scatter"}


def plot_counts(args):
    df = read_table(args.input)
    # Accept either wide tissue/up/down or long group/direction/count.
    if {"group", "direction", "count"}.issubset(df.columns):
        pivot = df.pivot_table(index="group", columns="direction", values="count", aggfunc="sum")
    else:
        if not {"group", "up", "down"}.issubset(df.columns):
            raise ValueError("counts need group/up/down or group/direction/count columns")
        pivot = df.set_index("group")[["up", "down"]]
    pivot = pivot.fillna(0)
    for c in ["up", "down"]:
        if c not in pivot:
            pivot[c] = 0
    pivot = pivot.sort_values("up", ascending=True)
    groups = list(pivot.index)
    size = resolve_size(args.size, height_mm=args.height, n_items=len(groups), row_mm=7)
    fig, ax = new_axes(size)
    y = np.arange(len(groups))
    up = pivot["up"].to_numpy(float); down = -pivot["down"].to_numpy(float)
    ax.hlines(y, 0, up, color=PALETTE["light_blue"], lw=1.0)
    ax.scatter(up, y, s=20, color=PALETTE["blue"], label="Up", zorder=3)
    ax.hlines(y, 0, down, color=PALETTE["gold"], lw=1.0)
    ax.scatter(down, y, s=20, color=PALETTE["orange"], label="Down", zorder=3)
    for yi, v in zip(y, up):
        ax.annotate(f"{v:,.0f}", (v, yi), xytext=(5, 0), textcoords="offset points",
                    va="center", ha="left", fontsize=5.8)
    for yi, v in zip(y, down):
        ax.annotate(f"{-v:,.0f}", (v, yi), xytext=(-5, 0), textcoords="offset points",
                    va="center", ha="right", fontsize=5.8)
    ax.set_yticks(y, groups)
    max_count = max(float(pivot["up"].max()), float(pivot["down"].max()), 1.0)
    ax.set_xlim(-max_count * 1.32, max_count * 1.32)
    ax.set_xlabel("DEG count (down | up)")
    style_axis(ax, grid=None)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2)
    long = pivot.reset_index().melt(id_vars="group", value_vars=["up", "down"],
                                    var_name="direction", value_name="count")
    return fig, ax, long, {"counts": "input rows summed by group; no statistical test"}


def plot_enrichment(args):
    df = read_table(args.input)
    rename = {}
    for canonical, candidates in {
        "term": [args.term, "Description", "term"],
        "source": [args.source, "Source", "tissue", "condition"],
        "count": [args.count, "Count", "gene_count"],
        "pvalue": [args.pvalue, "p.adjust", "pvalue", "pvalue_adjusted"],
        "rich": [args.rich, "RichFactor", "FoldEnrichment", "GeneRatio"],
    }.items():
        for c in candidates:
            if c and c in df.columns:
                rename[c] = canonical
                break
    # Build canonical columns without colliding with original pvalue/p.adjust.
    term_col = next((c for c in [args.term, "Description", "term"] if c and c in df.columns), None)
    source_col = next((c for c in [args.source, "Source", "tissue", "condition"] if c and c in df.columns), None)
    count_col = next((c for c in [args.count, "Count", "gene_count"] if c and c in df.columns), None)
    p_col = args.pvalue or ("p.adjust" if "p.adjust" in df.columns else "pvalue")
    rich_col = next((c for c in [args.rich, "FoldEnrichment", "RichFactor"] if c and c in df.columns), None)
    if not term_col or p_col not in df.columns:
        raise ValueError(f"enrichment missing term/pvalue; columns={list(df.columns)}")
    df["term"] = df[term_col].astype(str)
    df["source"] = df[source_col].astype(str) if source_col else args.source_label
    df["count"] = pd.to_numeric(df[count_col], errors="coerce").fillna(1) if count_col else 1
    df["rich"] = pd.to_numeric(df[rich_col], errors="coerce") if rich_col else np.nan
    df["pvalue_plot"] = pd.to_numeric(df[p_col], errors="coerce")
    before = len(df)
    df = df.dropna(subset=["term", "pvalue_plot"]).copy()
    if args.max_pvalue is not None:
        df = df[df["pvalue_plot"] <= args.max_pvalue].copy()
    # Explicit top-N per source; all candidates remain traceable to the input.
    df["neglog10p"] = safe_log10(df["pvalue_plot"])
    df = df.sort_values(["source", "pvalue_plot", "term"], ascending=[True, True, True])
    selected = df.groupby("source", group_keys=False).head(args.top_n).copy()
    selected["term_wrap"] = selected["term"].astype(str).str.wrap(args.wrap, break_long_words=False)
    sources = list(dict.fromkeys(selected["source"].astype(str)))
    p_label = "-log10(FDR)" if p_col in {"p.adjust", "padj", "FDR", "FDR q-val"} else "-log10(P)"
    size = resolve_size(args.size, n_sources=len(sources), n_items=selected["term"].nunique(),
                        long_labels=True, height_mm=args.height, row_mm=6.0)
    if len(sources) > 1:
        terms = list(dict.fromkeys(selected.sort_values("pvalue_plot")["term_wrap"]))[::-1]
        selected["y"] = selected["term_wrap"].map({t: i for i, t in enumerate(terms)})
        fig, ax = new_axes(size)
        norm = Normalize(vmin=0, vmax=max(2.0, float(selected["neglog10p"].max())))
        for source_i, source in enumerate(sources):
            sub = selected[selected["source"].astype(str) == source]
            ax.scatter(sub["source"].astype(str), sub["y"], s=24,
                       c=sub["neglog10p"], cmap="Blues", norm=norm,
                       edgecolor="white", linewidth=0.35, zorder=3)
        ax.set_yticks(range(len(terms)), terms)
        ax.set_xlabel(""); ax.set_ylabel("")
        style_axis(ax, grid="x")
        sm = ScalarMappable(norm=norm, cmap="Blues"); sm.set_array([])
        cb = fig.colorbar(sm, ax=ax, pad=0.02, fraction=0.025)
        cb.set_label(p_label); cb.outline.set_visible(False)
    else:
        d = selected.sort_values("pvalue_plot", ascending=False).copy()
        fig, ax = new_axes(size)
        y = np.arange(len(d))
        x = d["rich"].to_numpy(float)
        if not np.isfinite(x).any():
            x = d["neglog10p"].to_numpy(float)
            xlabel = "-log10(P)"
        else:
            default_rich_label = "Fold enrichment" if rich_col == "FoldEnrichment" else "Gene ratio"
            xlabel = args.rich_label or default_rich_label
        norm = Normalize(vmin=0, vmax=max(2.0, float(d["neglog10p"].max())))
        ax.hlines(y, 0, x, color=PALETTE["light_grey"], lw=0.8)
        sc = ax.scatter(x, y, s=28, c=d["neglog10p"], cmap="Blues", norm=norm,
                        edgecolor="white", linewidth=0.4, zorder=3)
        ax.set_yticks(y, d["term_wrap"])
        ax.set_xlabel(xlabel); ax.set_ylabel("")
        style_axis(ax, grid="x")
        cb = fig.colorbar(sc, ax=ax, pad=0.02, fraction=0.025)
        cb.set_label(p_label); cb.outline.set_visible(False)
    return fig, ax, selected, {
        "rows_before": before, "rows_after_p_and_numeric_filter": len(df),
        "top_n_per_source": args.top_n, "max_pvalue": args.max_pvalue,
        "selection": "smallest p values per source after filter; excluded candidates remain in input",
        "pvalue_column": p_col, "x_effect_column": rich_col or "-log10(P) fallback",
    }


def plot_gsea(args):
    gsea = read_table(args.gsea)
    deg = read_table(args.deg)
    required = ["Term", "NES", "Lead_genes"]
    missing = [c for c in required if c not in gsea.columns]
    if missing:
        raise ValueError(f"GSEA missing {missing}; columns={list(gsea.columns)}")
    if "log2FoldChange" not in deg or "geneID" not in deg:
        raise ValueError("DESeq2 table needs geneID and log2FoldChange")
    pcol = "FDR q-val" if "FDR q-val" in gsea else ("FDR" if "FDR" in gsea else None)
    gsea = gsea.copy()
    gsea["NES"] = pd.to_numeric(gsea["NES"], errors="coerce")
    if pcol:
        gsea["FDR_plot"] = pd.to_numeric(gsea[pcol], errors="coerce")
    else:
        gsea["FDR_plot"] = np.nan
    before = len(gsea)
    if args.max_fdr is not None and pcol:
        gsea = gsea[gsea["FDR_plot"] <= args.max_fdr]
    gsea = gsea.dropna(subset=["NES", "Term"]).sort_values("NES")
    if args.top_n and len(gsea) > args.top_n:
        gsea = gsea.tail(args.top_n)  # strongest positive NES after ascending sort
    if gsea.empty:
        raise ValueError("No GSEA terms remain after filtering")
    deg = deg.copy()
    deg["geneID"] = deg["geneID"].astype(str)
    deg["log2FoldChange"] = pd.to_numeric(deg["log2FoldChange"], errors="coerce")
    lookup = deg.dropna(subset=["log2FoldChange"]).drop_duplicates("geneID").set_index("geneID")["log2FoldChange"]
    rows = []
    for _, term_row in gsea.iterrows():
        genes = [g.strip() for g in str(term_row["Lead_genes"]).replace(";", "/").split("/") if g.strip()]
        matched = lookup.reindex(genes).dropna()
        for gene, v in matched.items():
            rows.append({"Term": term_row["Term"], "geneID": gene, "log2FoldChange": v})
    long = pd.DataFrame(rows, columns=["Term", "geneID", "log2FoldChange"])
    # Gene IDs are not needed in exported plotting source; retain values only.
    size = resolve_size(args.size, n_items=len(gsea), height_mm=args.height, row_mm=10)
    fig = plt.figure(figsize=size.figsize, constrained_layout=True)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 2.2], wspace=0.04)
    axl = fig.add_subplot(gs[0, 0]); ax = fig.add_subplot(gs[0, 1], sharey=axl)
    terms = gsea["Term"].tolist(); ypos = np.arange(len(terms))
    from sklearn.neighbors import KernelDensity
    max_abs = max(abs(long["log2FoldChange"]).max() if not long.empty else 1, 1)
    xx = np.linspace(-max_abs * 1.05, max_abs * 1.05, 600)
    for i, term in enumerate(terms):
        vals = long.loc[long["Term"] == term, "log2FoldChange"].to_numpy()
        if len(vals) >= 3 and np.std(vals) > 0:
            kde = KernelDensity(bandwidth=args.bandwidth, kernel="gaussian").fit(vals[:, None])
            dens = np.exp(kde.score_samples(xx[:, None]))
            dens = dens / dens.max() * 0.66
            visible = dens > 0.005  # suppress numerical KDE tails below 0.5% of row maximum
            ax.fill_between(xx, i, i + dens, where=visible, color=PALETTE["light_blue"], alpha=0.75, zorder=2)
            ax.plot(xx[visible], i + dens[visible], color=PALETTE["blue"], lw=0.45, zorder=3)
        ax.axhline(i, color="#E8EBEF", lw=0.35, zorder=0)
    ax.set_ylim(-0.6, len(terms) - 0.25)
    ax.set_xlim(-max_abs * 1.05, max_abs * 1.05)
    ax.set_xlabel("Lead-gene log2 fold change")
    ax.set_yticks([])
    style_axis(ax, grid="x")
    nes = gsea["NES"].to_numpy(float)
    norm = Normalize(vmin=min(0, nes.min()), vmax=max(0.1, nes.max()))
    axl.scatter(nes, ypos, s=22, c=nes, cmap="RdBu_r", norm=norm,
                edgecolor="white", linewidth=0.35, zorder=3)
    axl.set_yticks(ypos)
    labels = []
    for _, r in gsea.iterrows():
        q = r["FDR_plot"]
        qtxt = f"FDR {q:.1e}" if np.isfinite(q) else "FDR NA"
        labels.append(f"{r['Term']}\nNES {r['NES']:.2f} · {qtxt}")
    axl.set_yticklabels(labels, fontsize=5.8)
    axl.set_xlabel("NES"); axl.set_ylabel("")
    style_axis(axl, grid="x")
    axl.tick_params(axis="y", length=0)
    ax.tick_params(axis="y", labelleft=False, length=0)
    # Render-time gate is executed in save_figure(..., align_panels=True):
    # require_matplotlib_panel_alignment(... tolerance_pt=1.5, strict=True).
    return fig, (axl, ax), long, {
        "gsea_terms_before": before, "gsea_terms_plotted": len(gsea),
        "top_n": args.top_n, "max_fdr": args.max_fdr, "bandwidth": args.bandwidth,
        "lead_gene_values_matched": len(long),
        "ridge": "within-term KDE scaled to equal row height; display only above 0.5% row maximum; not a pathway P value",
        "significance": "FDR shown from GSEA report; no gene-level mean P used as pathway significance",
    }


def plot_venn(args):
    from matplotlib_venn import venn2, venn3
    sets = {}
    if args.partitioned:
        # Old intersection files store disjoint regions: BC, BC and CFS, etc.
        # Reconstruct each full set by taking the union of all regions containing it.
        for spec in args.sets:
            label, path_spec = spec.split("=", 1)
            path = path_spec.split("::", 1)[0]
            d = parse_intersection_file(path)
            members = d[d["set"].str.split(r"\s+and\s+").apply(lambda parts: label in parts)]
            if members.empty:
                raise ValueError(f"No partition containing {label!r} in {path}")
            sets[label] = set(members["gene"])
    else:
        for spec in args.sets:
            label, path_spec = spec.split("=", 1)
            path, _, inline_pick = path_spec.partition("::")
            d = parse_intersection_file(path)
            if d.empty:
                raise ValueError(f"No sets parsed from {path}")
            pick = inline_pick or args.pick
            if pick:
                if pick not in set(d["set"]):
                    raise ValueError(f"Set {pick!r} not found in {path}; labels={sorted(set(d['set']))}")
                d = d[d["set"] == pick]
            sets[label] = set(d["gene"])
    if not 2 <= len(sets) <= 3:
        raise ValueError("Venn supports exactly 2 or 3 sets")
    size = resolve_size(args.size, height_mm=args.height or 80)
    fig, ax = new_axes(size)
    colors = [PALETTE["blue"], PALETTE["orange"], PALETTE["green"]]
    if len(sets) == 2:
        v = venn2(subsets=list(sets.values()), set_labels=list(sets.keys()), ax=ax,
                  set_colors=colors[:2], alpha=0.55)
    else:
        v = venn3(subsets=list(sets.values()), set_labels=list(sets.keys()), ax=ax,
                  set_colors=colors[:3], alpha=0.55)
    for text in list(v.set_labels or []) + list(v.subset_labels or []):
        if text is not None:
            text.set_fontsize(7)
            text.set_color(PALETTE["ink"])
    ax.set_title(args.title or "")
    rows = []
    for label, genes in sets.items():
        for gene in genes:
            rows.append({"set": label, "gene": gene})
    return fig, ax, pd.DataFrame(rows), {"set_sizes": {k: len(v) for k, v in sets.items()},
                                        "pick": args.pick, "partitioned_full_sets": args.partitioned,
                                        "units": "gene identifiers"}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("output", help="Output prefix, e.g. results/colon_pca")
    common.add_argument("--size", choices=["auto", "single", "double", "full"], default="auto")
    common.add_argument("--height", type=float, help="Height in mm; width fixed by selected mode")

    p = sub.add_parser("pca", parents=[common]); p.add_argument("--input", required=True)
    p.add_argument("--x", default="PC1"); p.add_argument("--y", default="PC2")
    p.add_argument("--group", default="condition"); p.add_argument("--var1", type=float)
    p.add_argument("--var2", type=float); p.add_argument("--xlabel"); p.add_argument("--ylabel")
    p.add_argument("--ellipse", action="store_true"); p.add_argument("--colors", nargs="*")
    p.set_defaults(func=plot_pca)

    p = sub.add_parser("deg", parents=[common]); p.add_argument("--input", required=True)
    p.add_argument("--group", default="tissue"); p.add_argument("--orientation", choices=["vertical", "horizontal"], default="vertical")
    p.add_argument("--regulation"); p.add_argument("--box", action="store_true")
    p.add_argument("--group-label", help="Constant group label when a single DEG table lacks a group column")
    p.add_argument("--seed", type=int, default=42); p.set_defaults(func=plot_deg)

    p = sub.add_parser("counts", parents=[common]); p.add_argument("--input", required=True)
    p.set_defaults(func=plot_counts)

    p = sub.add_parser("enrichment", parents=[common]); p.add_argument("--input", required=True)
    p.add_argument("--term"); p.add_argument("--source"); p.add_argument("--count")
    p.add_argument("--pvalue"); p.add_argument("--rich"); p.add_argument("--rich-label")
    p.add_argument("--source-label", default="All")
    p.add_argument("--top-n", type=int, default=10); p.add_argument("--max-pvalue", type=float)
    p.add_argument("--wrap", type=int, default=46); p.set_defaults(func=plot_enrichment)

    p = sub.add_parser("gsea", parents=[common]); p.add_argument("--gsea", required=True)
    p.add_argument("--deg", required=True); p.add_argument("--top-n", type=int, default=12)
    p.add_argument("--max-fdr", type=float); p.add_argument("--bandwidth", type=float, default=0.3)
    p.set_defaults(func=plot_gsea)

    p = sub.add_parser("venn", parents=[common]); p.add_argument("--sets", nargs="+", required=True,
                        help="label=/path/to/intersections.txt")
    p.add_argument("--pick", help="Exact set label inside intersection file")
    p.add_argument("--partitioned", action="store_true",
                   help="Reconstruct full sets from exclusive/pairwise/shared partition labels")
    p.add_argument("--title"); p.set_defaults(func=plot_venn)
    return parser


def main():
    args = build_parser().parse_args()
    fig, ax, source, filters = args.func(args)
    size = resolve_size(args.size, height_mm=args.height) if False else None
    # Recover actual figure size in mm; avoids mismatching auto-size metadata.
    width_mm = fig.get_figwidth() * 25.4; height_mm = fig.get_figheight() * 25.4
    from nature_style import SizeSpec
    resolved_mode = args.size
    if args.size == "auto":
        resolved_mode = "single" if width_mm < 100 else ("full" if height_mm > 180 else "double")
    spec = SizeSpec(round(width_mm, 3), round(height_mm, 3), resolved_mode)
    inputs = []
    for key in ["input", "gsea", "deg"]:
        value = getattr(args, key, None)
        if value:
            inputs.append(value)
    for spec_text in getattr(args, "sets", []) or []:
        inputs.append(spec_text.split("=", 1)[1].split("::", 1)[0])
    required = []
    if hasattr(args, "x"):
        required += [args.xlabel or args.x, args.ylabel or args.y]
    if args.command == "gsea":
        required += ["Lead-gene log2 fold change", "NES"]
    if args.command == "enrichment":
        required += ["-log10(FDR)"]
    manifest = save_figure(fig, args.output, spec, source_data=source, inputs=inputs,
                           filters=filters, required_text=required,
                           align_panels=(args.command == "gsea"))
    print(json.dumps({"output": args.output, "size_mm": [spec.width_mm, spec.height_mm],
                      "pdf_audit": manifest["pdf_audit"]["pass"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
