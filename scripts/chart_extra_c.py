"""Registry charts 136-180: clinical, sets, flows and omics.

Every renderer is deliberately separated from export.  ``draw`` returns the
figure, plotted source table, required text and JSON-safe statistics; it never
saves or closes the figure.  DEMO inputs are deterministic visual templates,
not patient-level results or evidence of clinical validity.
"""
from __future__ import annotations

import textwrap

import matplotlib as mpl
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle, Wedge
from matplotlib.path import Path as MplPath
from scipy import stats as st
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import pdist

from chart_common import (cmap, colorbar, compact_title, groups, new_figure,
                          numeric, require_columns, style_all, zero_lines)
from nature_style import PALETTE, group_color

__all__ = ["draw"]

DEMO_NOTE = "DEMO · synthetic data · not clinical evidence"
GREY = PALETTE["grey"]
LIGHT = PALETTE["light_grey"]
INK = PALETTE["ink"]


# ---------------------------------------------------------------------------
# Shared validation, layout and annotation helpers
# ---------------------------------------------------------------------------

def _check(df: pd.DataFrame, columns=(), numeric_columns=(), allow_missing=()) -> pd.DataFrame:
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame for this chart")
    require_columns(df, *columns)
    out = df.copy()
    out.attrs = dict(df.attrs)
    if numeric_columns:
        numeric(out, *numeric_columns)
    if out.empty:
        raise ValueError("Input table has no rows")
    checked = [c for c in columns if c not in set(allow_missing)]
    if checked and out[checked].isna().any().any():
        raise ValueError("Required columns must not contain missing values")
    if numeric_columns and not np.isfinite(out[list(numeric_columns)].to_numpy(float)).all():
        raise ValueError("Numeric required columns must contain finite values")
    return out


def _plain(value):
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    if isinstance(value, float):
        return value if np.isfinite(value) else None
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    return value


def _wrap(value, width=28):
    return "\n".join(textwrap.wrap(str(value), width=width,
                                   break_long_words=False)) or str(value)


def _demo(fig_or_ax, text, *, x=None, y=None, ha=None, va=None):
    """Place the synthetic-data marker in stable axes or figure coordinates."""
    if isinstance(fig_or_ax, mpl.figure.Figure):
        fig_or_ax.text(.015 if x is None else x, .985 if y is None else y,
                       text, fontsize=6.5, color=GREY,
                       va=va or "top", ha=ha or "left")
    else:
        fig_or_ax.text(.01 if x is None else x, 1.015 if y is None else y,
                       text, transform=fig_or_ax.transAxes,
                       fontsize=6.5, color=GREY,
                       va=va or "bottom", ha=ha or "left")


def _top_band(fig, *, extra_mm=16, rect_top=.84):
    """Grow the canvas and reserve a separate DEMO/legend header band."""
    height_mm = fig.get_figheight() * 25.4 + extra_mm
    fig.set_size_inches(fig.get_figwidth(), height_mm / 25.4)
    size = getattr(fig, "_chart_size", None)
    if size is not None:
        from nature_style import SizeSpec
        fig._chart_size = SizeSpec(size.width_mm, round(height_mm, 2), size.mode)
    fig.get_layout_engine().set(rect=(0, 0, 1, rect_top))


def _note(ax, text, *, x=.01, y=.01, ha="left", va="bottom"):
    ax.text(x, y, text, transform=ax.transAxes, fontsize=6.5, color=GREY,
            ha=ha, va=va)


def _legend(ax, *, ncol=None, loc="upper center", bbox=(.5, 1.04), **kwargs):
    handles, labels = ax.get_legend_handles_labels()
    if not handles:
        return None
    if ncol is None:
        ncol = min(4, max(1, len(handles)))
    return ax.legend(ncol=ncol, loc=loc, bbox_to_anchor=bbox,
                     frameon=False, fontsize=8, **kwargs)


def _new(spec, df=None, **kwargs):
    # A scatter matrix with hundreds of observations must not become page-high
    # merely because n_items defaults to row count.  Row-driven charts opt out
    # by passing n_items explicitly.
    if "n_items" not in kwargs:
        kwargs["n_items"] = min(len(df), 12) if df is not None else 6
    fig, ax = new_figure(spec, df, **kwargs)
    if kwargs.get("nrows", 1) != 1 or kwargs.get("ncols", 1) != 1:
        return fig, fig._chart_axes
    return fig, ax


def _safe_log10(values):
    return -np.log10(np.maximum(np.asarray(values, float), 1e-300))


def _time_label(spec, demo):
    unit = spec.options.get("time_unit", "months" if demo else "")
    return f"Time ({unit})" if unit else "Time"


def _ordered_unique(values):
    return list(dict.fromkeys(map(str, values)))


def _natural_chromosomes(values):
    values = _ordered_unique(values)
    def key(v):
        digits = "".join(ch for ch in str(v) if ch.isdigit())
        return (0, int(digits), str(v)) if digits else (1, 0, str(v))
    return sorted(values, key=key)


def _cluster_order(matrix: pd.DataFrame, axis=0):
    """Return hierarchical order without changing the supplied values."""
    arr = np.asarray(matrix, float)
    if axis == 0 and arr.shape[0] >= 3 and np.isfinite(arr).all():
        z = linkage(pdist(arr), method="average")
        return list(dendrogram(z, no_plot=True)["leaves"])
    if axis == 1 and arr.shape[1] >= 3 and np.isfinite(arr).all():
        z = linkage(pdist(arr.T), method="average")
        return list(dendrogram(z, no_plot=True)["leaves"])
    return list(range(arr.shape[axis]))


def _heatmap(ax, matrix, *, ramp="viridis", vmin=None, vmax=None,
             annotate=False, fmt="{:.2f}", fontsize=7, aspect="auto"):
    values = np.asarray(matrix, float)
    masked = np.ma.masked_invalid(values)
    im = ax.imshow(masked, aspect=aspect, cmap=cmap(ramp), vmin=vmin, vmax=vmax)
    ax.set_xticks(np.arange(matrix.shape[1]),
                  [_wrap(c, 14) for c in matrix.columns])
    ax.set_yticks(np.arange(matrix.shape[0]),
                  [_wrap(i, 26) for i in matrix.index])
    if annotate and matrix.size <= 180:
        for i in range(matrix.shape[0]):
            for j in range(matrix.shape[1]):
                val = values[i, j]
                if np.isfinite(val):
                    color = "white" if im.norm(val) > .62 else INK
                    ax.text(j, i, fmt.format(val), ha="center", va="center",
                            fontsize=fontsize, color=color)
    return im


def _greedy_labels(ax, xs, ys, labels, *, max_labels=10, fontsize=7):
    """Small deterministic, renderer-aware collision avoidance for labels."""
    labels = list(labels)
    if len(labels) == 0:
        return 0
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    occupied = []
    for child in ax.get_children():
        if isinstance(child, mpl.text.Text) and child.get_text() and child.get_visible():
            try:
                occupied.append(child.get_window_extent(renderer))
            except (ValueError, RuntimeError):
                pass
    candidates = [(10, 10), (10, -14), (-10, 10), (-10, -14), (18, 18),
                  (18, -20), (-18, 18), (-18, -20), (0, 20), (0, -22),
                  (26, 4), (-26, 4), (26, -8), (-26, -8), (0, 30), (0, -30)]
    chosen = 0
    order = np.argsort(-np.asarray(ys, float))[:max_labels]
    for idx in order:
        label = str(labels[idx])
        if not label or label == "nan":
            continue
        annotation = None
        for dx, dy in candidates:
            candidate = ax.annotate(
                label, (xs[idx], ys[idx]), xytext=(dx, dy),
                textcoords="offset points", fontsize=max(5, fontsize), color=INK,
                arrowprops=dict(arrowstyle="-", color=GREY, lw=.45,
                                shrinkA=1, shrinkB=2),
                bbox=dict(boxstyle="round,pad=.18", fc="white", ec="none",
                          alpha=.9), zorder=8)
            try:
                box = candidate.get_window_extent(renderer)
            except (ValueError, RuntimeError):
                box = None
            collision = False
            if box is not None:
                if box.x0 < ax.get_window_extent().x0 - 2 or \
                   box.x1 > ax.get_window_extent().x1 + 2 or \
                   box.y0 < ax.get_window_extent().y0 - 2 or \
                   box.y1 > ax.get_window_extent().y1 + 2:
                    collision = True
                padded = box.expanded(1.03, 1.14)
                if any(padded.overlaps(old.expanded(1.01, 1.06))
                       for old in occupied):
                    collision = True
            if not collision:
                annotation = candidate
                if box is not None:
                    occupied.append(box)
                chosen += 1
                break
            candidate.remove()
        if annotation is None:
            # Omitting a secondary label is preferable to forcing an overlap.
            # The underlying observation and all supplied data remain plotted.
            continue
    return chosen


def _km_estimates(frame, time_col="time", event_col="event"):
    time = frame[time_col].to_numpy(float)
    event = frame[event_col].to_numpy(float)
    order = np.argsort(time, kind="stable")
    time, event = time[order], event[order]
    unique_times = np.unique(time)
    survival = 1.0
    rows = [(0.0, 1.0)]
    curve = []
    for t in unique_times:
        at_risk = int(np.sum(time >= t))
        d = int(np.sum((time == t) & (event > 0)))
        if at_risk and d:
            survival *= 1 - d / at_risk
        curve.append((t, survival, at_risk, d))
        rows.append((t, survival))
    return np.asarray(rows), curve, time, event


def _risk_at(frame, times):
    t = frame["time"].to_numpy(float)
    return [int(np.sum(t >= x)) for x in times]


def _survival_layout(spec, df, *, risk=False, facets=False):
    if risk:
        fig, axes = _new(spec, df, nrows=2, ncols=1,
                         gridspec_kw={"height_ratios": [3.4, 1.25]},
                         height=spec.height_mm or 135)
        return fig, axes
    if facets:
        strata = _ordered_unique(df["stratum"])
        ncols = min(2, max(1, len(strata)))
        nrows = int(np.ceil(len(strata) / ncols))
        fig, axes = _new(spec, df, nrows=nrows, ncols=ncols,
                         height=spec.height_mm or 130)
        return fig, np.atleast_1d(axes).ravel()
    fig, ax = _new(spec, df, min_height=65)
    return fig, ax


# ---------------------------------------------------------------------------
# Deterministic synthetic DEMO tables
# ---------------------------------------------------------------------------

def _survival_demo(rng, n=84, competing=False):
    group = np.tile(["Treatment A", "Treatment B"], int(np.ceil(n / 2)))[:n]
    stratum = np.tile(["Stratum I", "Stratum II"], int(np.ceil(n / 2)))[:n]
    hazard = np.where(group == "Treatment A", .055, .034)
    time = np.maximum(.4, rng.exponential(1 / hazard))
    event = rng.binomial(1, .72, n)
    if competing:
        event = np.where(event == 0, 0, rng.choice([1, 2], n, p=[.72, .28]))
    return pd.DataFrame({"time": np.round(time, 2), "event": event,
                          "group": group, "stratum": stratum})


def _demo_sets(rng, n_sets=2):
    sizes = [34, 29, 26][:n_sets]
    rows = []
    universes = []
    for k, size in enumerate(sizes):
        members = [f"Gene {i + 1:02d}" for i in range(size + 10)]
        chosen = rng.choice(members, size=size, replace=False)
        universes.append(set(chosen))
        rows.extend({"set": f"Set {chr(65 + k)}", "member": m} for m in chosen)
    return pd.DataFrame(rows), universes


def _flow_paths(rng):
    sources = ["Low", "High"]
    middle = ["CR", "PR", "SD", "PD"]
    targets = ["Ongoing", "Stopped"]
    rows = []
    for s in sources:
        for m in middle:
            for t in targets:
                value = int(rng.integers(2, 15))
                rows.append({"source": s, "target": m, "value": value})
                rows.append({"source": m, "target": t, "value": value})
    return pd.DataFrame(rows).groupby(["source", "target"], as_index=False)["value"].sum()


def _demo_data(n, rng):
    if n in {136, 137}:
        return _survival_demo(rng)
    if n == 138:
        return _survival_demo(rng, competing=True)
    if n == 139:
        labels = ["Age (per 10 y)", "Sex (male)", "Stage II", "Stage III",
                  "Biomarker high", "Treatment B"]
        est = np.array([1.12, .94, 1.35, 1.78, 1.46, .72])
        low = est * np.array([.82, .76, .84, .80, .82, .72])
        high = est * np.array([1.48, 1.24, 1.60, 2.25, 1.90, 1.30])
        return pd.DataFrame({"label": labels, "estimate": est,
                             "low": low, "high": high})
    if n == 140:
        rows = []
        for i in range(12):
            end = float(rng.integers(12, 26))
            response = ["CR", "PR", "SD", "PD"][i % 4]
            # PD is an end-of-follow-up assessment after progression; response
            # markers for responders occur before any later progression event.
            progression = round(float(rng.uniform(6, end - 1.0)), 1)
            response_time = (round(float(rng.uniform(2, max(2.5, progression - 1))), 1)
                             if response != "PD" else round(progression + .4, 1))
            rows.append({"id": f"P{i + 1:02d}", "start": 0.0, "end": end,
                         "event_time": response_time, "event_type": "Response",
                         "response": response})
            rows.append({"id": f"P{i + 1:02d}", "start": 0.0, "end": end,
                         "event_time": progression, "event_type": "Progression",
                         "response": response})
            if i % 3 == 0:
                rows.append({"id": f"P{i + 1:02d}", "start": 0.0, "end": end,
                             "event_time": round(float(rng.uniform(1.5, end - .5)), 1),
                             "event_type": "Adverse event", "response": response})
        return pd.DataFrame(rows)
    if n == 141:
        rows = []
        for i in range(10):
            baseline = rng.uniform(-5, 8)
            slope = rng.uniform(-2.2, 1.4)
            for j, t in enumerate([0, 3, 6, 9, 12, 15]):
                rows.append({"id": f"P{i + 1:02d}", "time": t,
                             "change": baseline + slope * j + rng.normal(0, 3)})
        return pd.DataFrame(rows)
    if n == 142:
        n_id = 18
        change = np.sort(rng.normal(-8, 35, n_id))
        response = np.where(change <= -30, "CR/PR",
                            np.where(change >= 20, "PD", "SD"))
        return pd.DataFrame({"id": [f"P{i + 1:02d}" for i in range(n_id)],
                             "change": change, "response": response})
    if n == 143:
        states = ["CR", "PR", "SD", "PD"]
        mat = np.array([[12, 4, 2, 1], [3, 18, 7, 3],
                        [1, 5, 16, 8], [0, 2, 6, 15]])
        rows = []
        for i, s in enumerate(states):
            for j, t in enumerate(states):
                if mat[i, j]:
                    rows.append({"source": f"Baseline {s}",
                                 "target": f"Follow-up {t}", "value": int(mat[i, j])})
        return pd.DataFrame(rows)
    if n == 144:
        return _flow_paths(rng)
    if n == 145:
        rows = []
        for a in ["Group A", "Group B"]:
            for b in ["Pathway 1", "Pathway 2", "Pathway 3"]:
                for c in ["Outcome X", "Outcome Y"]:
                    rows.append({"stage1": a, "stage2": b, "stage3": c,
                                 "count": int(rng.integers(8, 30))})
        return pd.DataFrame(rows)
    if n == 146:
        groups = ["T cell", "B cell", "Myeloid", "Stromal"]
        rows = []
        for i, s in enumerate(groups):
            for j, t in enumerate(groups):
                if i != j and rng.random() > .15:
                    rows.append({"source": s, "target": t,
                                 "value": int(rng.integers(4, 24))})
        return pd.DataFrame(rows)
    if n == 147:
        loci = ["chr1:12Mb", "chr1:48Mb", "chr2:21Mb", "chr3:9Mb",
                "chr5:33Mb", "chr7:15Mb", "chr9:41Mb", "chr12:8Mb"]
        rows = []
        for k in range(10):
            a, b = rng.choice(len(loci), 2, replace=False)
            rows.append({"source": loci[a], "target": loci[b],
                         "value": int(rng.integers(1, 12))})
        return pd.DataFrame(rows)
    if n == 148:
        items = [f"Item {i + 1:02d}" for i in range(14)]
        sets = ["Set A", "Set B", "Set C", "Set D"]
        rows = []
        for i, item in enumerate(items):
            for j, s in enumerate(sets):
                rows.append({"item": item, "set": s,
                             "present": int(rng.random() < .42 + .05 * (i == j * 2))})
        return pd.DataFrame(rows)
    if n in {149, 150, 151}:
        frame, _ = _demo_sets(rng, 2 if n == 149 else 3)
        return frame
    if n in {152, 153, 154, 155}:
        n_gene = 720 if n != 155 else 1000
        lfc = rng.normal(0, 1.0, n_gene)
        p = 10 ** (-rng.uniform(0, 4.5, n_gene))
        hit = rng.choice(n_gene, 70, replace=False)
        lfc[hit] += rng.choice([-1, 1], len(hit)) * rng.uniform(1, 2.5, len(hit))
        p[hit] = 10 ** (-rng.uniform(3, 9, len(hit)))
        data = {"log2FC": lfc, "pvalue": p,
                "feature": [f"Gene{i + 1:04d}" for i in range(n_gene)],
                "mean_expression": rng.uniform(1, 12, n_gene)}
        if n == 152:
            data["condition"] = np.tile(["Condition A", "Condition B",
                                         "Condition C", "Condition D"], n_gene // 4)
        frame = pd.DataFrame(data)
        if n == 155:
            pathways = [f"Pathway {i + 1}" for i in range(8)]
            enrichment = pd.DataFrame({
                "pathway": pathways,
                "FDR": 10 ** (-rng.uniform(1.5, 7, len(pathways))),
                "count": rng.integers(5, 28, len(pathways))})
            frame.attrs["enrichment"] = enrichment
        return frame
    if n == 156:
        rows = []
        for chrom in range(1, 7):
            for i in range(260):
                p = 10 ** (-rng.uniform(0, 4.2))
                feature = ""
                if i < 10:
                    p = 10 ** (-rng.uniform(5.5, 8.5))
                    feature = f"Lead {chrom}:{i + 1}"
                rows.append({"chrom": f"chr{chrom}", "position": i * 1000 + 100,
                             "pvalue": p, "feature": feature})
        return pd.DataFrame(rows)
    if n == 157:
        p = rng.uniform(0, 1, 1200)
        p[:20] = 10 ** (-rng.uniform(4, 9, 20))
        return pd.DataFrame({"pvalue": p})
    if n in {158, 159}:
        pathways = [f"Biological pathway {i + 1}" for i in range(10)]
        return pd.DataFrame({"pathway": pathways,
                             "FDR": 10 ** (-rng.uniform(1.2, 7.5, 10)),
                             "count": rng.integers(4, 32, 10)})
    if n == 160:
        rank = np.arange(1, 2001)
        hit = np.zeros(2000, dtype=int)
        hit[rng.choice(np.arange(1500), 45, replace=False)] = 1
        metric = rng.normal(0, 1, 2000) + np.linspace(1.0, -1.0, 2000)
        running = np.cumsum(np.where(hit == 1, .018, -.00035))
        return pd.DataFrame({"rank": rank, "running_score": running,
                             "metric": metric, "hit": hit})
    if n in {161, 163}:
        pathways = [f"Pathway {i + 1}" for i in range(8)]
        rows = []
        for i in range(len(pathways)):
            for j in range(i + 1, len(pathways)):
                if rng.random() < .43:
                    rows.append({"source": pathways[i], "target": pathways[j],
                                 "weight": int(rng.integers(3, 20)),
                                 "group": f"Module {i % 3 + 1}"})
        return pd.DataFrame(rows)
    if n == 162:
        genes = [f"Gene {i + 1}" for i in range(10)]
        pathways = [f"Pathway {i + 1}" for i in range(4)]
        rows = []
        for j, pathway in enumerate(pathways):
            for gene in genes[j * 2:j * 2 + 5]:
                rows.append({"gene": gene, "pathway": pathway,
                             "log2FC": rng.uniform(-2.5, 2.5)})
        return pd.DataFrame(rows)
    if n == 164:
        genes = [f"Gene{i + 1:02d}" for i in range(18)]
        module = np.repeat(["M1", "M2", "M3"], 6)
        return pd.DataFrame({"gene": genes, "distance": rng.uniform(.05, .8, 18),
                             "module": module,
                             "expr1": rng.normal(size=18),
                             "expr2": rng.normal(size=18),
                             "expr3": rng.normal(size=18),
                             "expr4": rng.normal(size=18)})
    if n == 165:
        rows = []
        for i in range(6):
            for j, trait in enumerate(["Tumor size", "Immune score", "Age",
                                       "Treatment response", "Survival", "BMI"]):
                corr = rng.uniform(-.8, .8)
                rows.append({"module": f"M{i + 1}", "trait": trait,
                             "correlation": corr,
                             "pvalue": 10 ** (-rng.uniform(.1, 4))})
        return pd.DataFrame(rows)
    if n == 166:
        return pd.DataFrame({"sample": [f"S{i + 1}" for i in range(10)],
                             "condition": ["Control"] * 5 + ["Treatment"] * 5,
                             "eigengene": np.round(rng.normal(0, 1, 10), 3)})
    if n == 167:
        genes = [f"Gene {i + 1}" for i in range(13)]
        samples = [f"S{i + 1:02d}" for i in range(24)]
        events = ["missense", "truncating", "amplification", "deletion"]
        rows = []
        for i, gene in enumerate(genes):
            for j, sample in enumerate(samples):
                event = "none" if rng.random() < .74 else events[(i + j) % 4]
                rows.append({"gene": gene, "sample": sample, "variant": event,
                             "response": ["CR/PR", "SD", "PD"][j % 3],
                             "stage": ["I", "II", "III"][(j // 3) % 3]})
        return pd.DataFrame(rows)
    if n == 168:
        variants = ["missense", "truncating", "amplification"]
        rows = []
        for i, pos in enumerate([42, 78, 116, 151, 190, 224, 267, 302,
                                 338, 371, 405, 442]):
            domain = "Domain A" if pos < 160 else "Domain B" if pos < 320 else "Domain C"
            rows.append({"position": pos, "count": int(rng.integers(1, 14)),
                         "variant": variants[i % 3], "domain": domain,
                         "domain_start": {"Domain A": 20, "Domain B": 175,
                                          "Domain C": 330}[domain],
                         "domain_end": {"Domain A": 145, "Domain B": 300,
                                        "Domain C": 420}[domain]})
        return pd.DataFrame(rows)
    if n == 169:
        rows = []
        for sample in [f"S{i + 1}" for i in range(4)]:
            for chrom in ["chr1", "chr2", "chr3"]:
                length = {"chr1": 240, "chr2": 180, "chr3": 120}[chrom]
                for k in range(4):
                    start = k * length / 4
                    end = (k + 1) * length / 4 - 2
                    rows.append({"chrom": chrom, "start": start, "end": end,
                                 "log2_ratio": rng.uniform(-1.4, 1.4),
                                 "sample": sample})
        return pd.DataFrame(rows)
    if n == 170:
        rows = []
        x = np.arange(0, 1001, 10)
        for k, sample in enumerate(["S1", "S2", "S3"]):
            cov = (18 + 8 * np.sin(x / 110 + k) + rng.normal(0, 2, len(x)))
            for pos, value in zip(x, np.maximum(0, cov)):
                rows.append({"position": pos, "coverage": value, "sample": sample,
                             "gene": "DemoGene1", "gene_start": 120, "gene_end": 780})
        return pd.DataFrame(rows)
    if n == 171:
        edges = [{"parent": "root", "child": f"M{m}", "length": 1.0}
                 for m in range(1, 4)]
        for m in range(1, 4):
            for k in range(4):
                leaf = f"G{m}_{k + 1}"
                edges.append({"parent": f"M{m}", "child": leaf, "length": 1.0,
                              "track1": rng.normal(), "track2": rng.uniform(0, 1)})
        return pd.DataFrame(edges)
    if n == 172:
        return pd.DataFrame({"category": [f"C{i + 1}" for i in range(12)],
                             "value": rng.uniform(2, 12, 12)})
    if n == 173:
        rows = []
        for c, length in enumerate([240, 180, 120, 80], start=1):
            chrom = f"chr{c}"
            cent = length * .38
            bands = [(0, cent * .72, "gneg"), (cent * .72, cent, "gpos75"),
                     (cent, cent + length * .08, "acen"),
                     (cent + length * .08, length * .78, "gneg"),
                     (length * .78, length, "gpos40")]
            for i, (start, end, band) in enumerate(bands):
                rows.append({"chrom": chrom, "start": start, "end": end,
                             "band": band,
                             "position": end if i == 3 else np.nan,
                             "feature": f" locus{c}" if i == 3 else ""})
        return pd.DataFrame(rows)
    if n == 174:
        rows = []
        for i in range(12):
            chrom = f"chr{i % 2 + 1}"
            rows.append({"source_chrom": chrom,
                         "source_start": 20 + i * 17,
                         "source_end": 35 + i * 17,
                         "target_chrom": f"chr{(i + 1) % 2 + 1}",
                         "target_start": 30 + (i % 6) * 22,
                         "target_end": 45 + (i % 6) * 22})
        return pd.DataFrame(rows)
    if n == 175:
        score = rng.normal(0, 1, 32)
        score[:6] = np.linspace(-2.8, -1.8, 6)
        return pd.DataFrame({"gene": [f"Gene{i + 1:02d}" for i in range(32)],
                             "score": score,
                             "pvalue": 10 ** (-rng.uniform(.2, 5, 32))})
    if n == 176:
        genes = [f"Gene{i + 1:02d}" for i in range(12)]
        samples = [f"S{i + 1}" for i in range(10)]
        rows = []
        for i, gene in enumerate(genes):
            for j, sample in enumerate(samples):
                rows.append({"gene": gene, "sample": sample,
                             "expression": rng.normal(0, 1) + (i % 3) * .4,
                             "condition": "Control" if j < 5 else "Treatment"})
        return pd.DataFrame(rows)
    if n == 177:
        expr = rng.normal(size=(30, 10))
        corr = np.corrcoef(expr, rowvar=False)
        samples = [f"S{i + 1}" for i in range(10)]
        return pd.DataFrame({"sample1": np.repeat(samples, 10),
                             "sample2": samples * 10,
                             "correlation": corr.ravel()})
    if n == 178:
        rows = []
        for p in range(6):
            ranks = np.clip(rng.normal(500 + p * 170, 260, 240), 1, 2000)
            rows.extend({"pathway": f"Pathway {p + 1}", "rank": r} for r in ranks)
        return pd.DataFrame(rows)
    if n == 179:
        samples = [f"S{i + 1}" for i in range(8)]
        fractions = rng.dirichlet([2, 1.4, 1.1, .8], 8)
        rows = []
        for i, sample in enumerate(samples):
            for j, cell in enumerate(["T cells", "B cells", "Myeloid", "Stromal"]):
                rows.append({"sample": sample, "cell_type": cell,
                             "fraction": fractions[i, j]})
        return pd.DataFrame(rows)
    if n == 180:
        senders = [f"Sender {i + 1}" for i in range(5)]
        receivers = [f"Receiver {j + 1}" for j in range(5)]
        return pd.DataFrame({"sender": np.repeat(senders, 5),
                             "receiver": receivers * 5,
                             "score": rng.uniform(0, 1, 25)})
    raise ValueError(f"No DEMO generator for chart {n}")


# ---------------------------------------------------------------------------
# Clinical time-to-event and patient-level graphics
# ---------------------------------------------------------------------------

def _km_curve(ax, frame, color, label, *, censor=True):
    steps, curve, times, events = _km_estimates(frame)
    ax.step(steps[:, 0], steps[:, 1], where="post", color=color, lw=1.35,
            label=label)
    if censor and np.any(events == 0):
        cens_t = times[events == 0]
        cens_y = []
        for t in cens_t:
            prior = [row for row in curve if row[0] <= t]
            cens_y.append(prior[-1][1] if prior else 1.0)
        ax.scatter(cens_t, cens_y, marker="+", s=24, color=color,
                   linewidths=.8, zorder=4)
    return curve


def draw_survival_risk(spec, df, rng, demo):
    d = _check(df, ["time", "event", "group"], ["time", "event"])
    fig, axes = _survival_layout(spec, d, risk=True)
    ax, risk_ax = axes
    group_names = groups(d)
    colors = {g: group_color(i) for i, g in enumerate(group_names)}
    max_t = max(float(d.time.max()), 1.0)
    risk_times = np.linspace(0, max_t, 5)
    for g in group_names:
        sub = d[d.group.astype(str) == g]
        _km_curve(ax, sub, colors[g], f"{g} (n={len(sub)})")
    time_label = _time_label(spec, demo)
    ax.set(xlabel=time_label, ylabel="Overall survival probability",
           xlim=(0, max_t * 1.02), ylim=(0, 1.03))
    ax.set_yticks(np.linspace(0, 1, 6))
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    _legend(ax, ncol=min(3, len(group_names)), bbox=(.5, 1.08))
    risk_ax.set_xlim(ax.get_xlim())
    risk_ax.set_ylim(-.6, len(group_names) - .2)
    risk_ax.set_yticks(np.arange(len(group_names)), group_names)
    risk_ax.set_xticks(risk_times)
    risk_ax.set_xlabel(time_label)
    risk_ax.set_title("Number at risk", fontsize=10, pad=5)
    for i, g in enumerate(group_names):
        counts = _risk_at(d[d.group.astype(str) == g], risk_times)
        for j, (x, count) in enumerate(zip(risk_times, counts)):
            ha = "left" if j == 0 else "right" if j == len(risk_times) - 1 else "center"
            dx = 3 if j == 0 else -3 if j == len(risk_times) - 1 else 0
            risk_ax.annotate(str(count), (x, i), xytext=(dx, 0),
                             textcoords="offset points", ha=ha, va="center",
                             fontsize=8, color=INK)
    for spine in risk_ax.spines.values():
        spine.set_visible(False)
    risk_ax.tick_params(axis="y", length=0)
    risk_ax.grid(axis="x", color="#EEF0F3", lw=.4)
    _demo(fig, DEMO_NOTE if demo else "Clinical summary · not validated")
    style_all(fig, kind="survival")
    risk_ax.set_title("Number at risk", fontsize=10, pad=5)
    stats = {"groups": len(group_names), "n": len(d),
             "events": int((d.event > 0).sum()), "censored": int((d.event == 0).sum()),
             "risk_times": risk_times.tolist(), "method": "Kaplan-Meier; + marks censoring"}
    return fig, d, ("Overall survival probability", "Number at risk", time_label), stats


def draw_survival_faceted(spec, df, rng, demo):
    d = _check(df, ["time", "event", "group", "stratum"], ["time", "event"])
    strata = _ordered_unique(d.stratum)
    ncols = min(2, max(1, len(strata)))
    nrows = int(np.ceil(len(strata) / ncols))
    height = max(spec.height_mm or 130, 52 * nrows + 20)
    fig, axes = _new(spec, d, nrows=nrows, ncols=ncols, height=height + 18)
    axes = np.atleast_1d(axes).ravel()
    group_names = groups(d)
    colors = {g: group_color(i) for i, g in enumerate(group_names)}
    max_t = max(float(d.time.max()), 1.0)
    for k, (ax, stratum) in enumerate(zip(axes, strata)):
        sd = d[d.stratum.astype(str) == stratum]
        for g in group_names:
            sub = sd[sd.group.astype(str) == g]
            if len(sub):
                _km_curve(ax, sub, colors[g], g)
        ax.set(xlim=(0, max_t * 1.02), ylim=(0, 1.03),
               xlabel=_time_label(spec, demo), ylabel="Survival probability")
        compact_title(ax, stratum)
        ax.grid(axis="y", color="#E6E9ED", lw=.45)
    for ax in axes[len(strata):]:
        ax.axis("off")
    handles, labels = axes[0].get_legend_handles_labels()
    _top_band(fig, extra_mm=0, rect_top=.82)
    if handles:
        fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .925),
                   ncol=min(4, len(handles)), frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Stratified clinical summary · not validated")
    style_all(fig, kind="survival")
    stats = {"strata": len(strata), "groups": len(group_names), "n": len(d)}
    return fig, d, ("Survival probability", "Time (months)"), stats


def draw_cumulative_incidence(spec, df, rng, demo):
    d = _check(df, ["time", "event", "group"], ["time", "event"])
    if (d.event < 0).any():
        raise ValueError("event codes must be non-negative; 0 denotes censoring")
    fig, ax = _new(spec, d, min_height=65)
    _top_band(fig, extra_mm=22, rect_top=.78)
    group_names = groups(d)
    max_t = max(float(d.time.max()), 1.0)
    for i, g in enumerate(group_names):
        sub = d[d.group.astype(str) == g]
        t = sub.time.to_numpy(float)
        e = sub.event.to_numpy(float)
        n = len(sub)
        survival = 1.0
        cif = {code: 0.0 for code in np.unique(e[e > 0])}
        for time in np.unique(t):
            at_risk = int(np.sum(t >= time))
            codes, counts = np.unique(e[t == time], return_counts=True)
            events = {int(c): int(k) for c, k in zip(codes, counts) if c > 0}
            d_all = sum(events.values())
            if at_risk and d_all:
                s_before = survival
                for code, count in events.items():
                    cif[code] += s_before * count / at_risk
                survival *= 1 - d_all / at_risk
        # Build step paths at every observed time for each event code.
        for j, code in enumerate(sorted(cif)):
            times = [0.0]
            values = [0.0]
            s = 1.0
            current = 0.0
            for time in np.unique(t):
                at_risk = int(np.sum(t >= time))
                codes, counts = np.unique(e[t == time], return_counts=True)
                ev = {int(c): int(k) for c, k in zip(codes, counts) if c > 0}
                d_all = sum(ev.values())
                if at_risk and d_all:
                    if code in ev:
                        current += s * ev[code] / at_risk
                    s *= 1 - d_all / at_risk
                times.extend([time, time])
                values.extend([current, current])
            ax.step(times, values, where="post", color=group_color(i),
                    ls="-" if code == 1 else "--", lw=1.25,
                    label=f"{g} · event {code}")
    ax.set(xlabel=_time_label(spec, demo), ylabel="Cumulative incidence",
           xlim=(0, max_t * 1.02), ylim=(0, 1.02))
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .925),
               ncol=2, frameon=False, fontsize=8)
    _note(ax, "Solid: event 1; dashed: competing event. event=0: censored.", y=-.22)
    _demo(fig, DEMO_NOTE if demo else "Competing-risk summary · not validated")
    style_all(fig, kind="survival")
    stats = {"method": "Aalen-Johansen-type cause-specific cumulative incidence",
             "competing_risk": bool((d.event > 1).any()), "n": len(d)}
    return fig, d, ("Cumulative incidence", "Time (months)"), stats


def draw_cox_forest(spec, df, rng, demo):
    d = _check(df, ["label", "estimate", "low", "high"],
               ["estimate", "low", "high"])
    if (d[["estimate", "low", "high"]] <= 0).any().any():
        raise ValueError("Hazard ratios and confidence limits must be positive")
    if (d.low > d.high).any():
        raise ValueError("Confidence interval is inverted: low > high")
    if ((d.estimate < d.low) | (d.estimate > d.high)).any():
        raise ValueError("estimate must lie between low and high")
    d = d.reset_index(drop=True)
    fig, axes = _new(spec, d, nrows=1, ncols=2, width="double",
                     row_mm=7, min_height=65,
                     gridspec_kw={"width_ratios": [3.0, 1.35]})
    ax, text_ax = axes
    text_ax.set_xlim(0, 1)
    text_ax.set_ylim(-.7, len(d) - .3)
    text_ax.set_xticks([])
    text_ax.set_yticks([])
    for spine in text_ax.spines.values():
        spine.set_visible(False)
    text_ax.set_title("HR (95% CI)", fontsize=10, pad=8)
    y = np.arange(len(d))[::-1]
    for yi, (_, row) in zip(y, d.iterrows()):
        color = PALETTE["blue"] if row.estimate < 1 else PALETTE["orange"]
        ax.plot([row.low, row.high], [yi, yi], color=color, lw=1.2)
        ax.plot([row.low, row.low], [yi - .12, yi + .12], color=color, lw=.7)
        ax.plot([row.high, row.high], [yi - .12, yi + .12], color=color, lw=.7)
        ax.scatter(row.estimate, yi, s=32, marker="s", color=color,
                   edgecolor="white", linewidth=.4, zorder=3)
    ax.axvline(1, color=GREY, ls="--", lw=.7)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(mpl.ticker.FormatStrFormatter("%.2g"))
    ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    lo = min(float(d.low.min()), 1.0) * .82
    hi = max(float(d.high.max()), 1.0) * 1.18
    ax.set_xlim(lo, hi)
    ax.set_yticks(y, [_wrap(x, 32) for x in d.label])
    ax.set(xlabel="Hazard ratio (log scale; 95% CI)", ylabel="")
    ax.grid(axis="x", color="#E6E9ED", lw=.45)
    for yi, (_, row) in zip(y, d.iterrows()):
        text_ax.text(0.02, yi, f"{row.estimate:.2f} ({row.low:.2f}–{row.high:.2f})",
                     fontsize=8, va="center", color=INK)
    _demo(ax, DEMO_NOTE if demo else "Cox summary · association, not causation")
    style_all(fig, kind="forest")
    stats = {"n_terms": len(d), "reference": 1.0, "scale": "log",
             "ci_order_validated": True}
    return fig, d, ("Hazard ratio", "95% CI"), stats


def draw_swimmer(spec, df, rng, demo):
    required = ["id", "start", "end", "event_time", "event_type"]
    d = _check(df, required, ["start", "end", "event_time"])
    if (d.end < d.start).any():
        raise ValueError("end must be greater than or equal to start")
    outside = (d.event_time < d.start) | (d.event_time > d.end)
    if outside.any():
        bad = d.loc[outside, ["id", "event_time", "start", "end"]].head(5).to_dict("records")
        raise ValueError(f"Event times outside patient follow-up interval: {bad}")
    # Clinical event order is data semantics, not a cosmetic collision. For PD,
    # response assessment must not precede the progression event it summarizes.
    if {"response", "event_type"}.issubset(d.columns):
        pd_rows = d[d.response.astype(str).str.upper() == "PD"]
        for patient, sub in pd_rows.groupby("id"):
            progression = sub.loc[sub.event_type.astype(str).str.lower() == "progression",
                                  "event_time"]
            response_events = sub.loc[sub.event_type.astype(str).str.lower() == "response",
                                       "event_time"]
            if len(progression) and len(response_events) and \
               float(response_events.min()) < float(progression.min()):
                raise ValueError(f"PD response precedes progression for patient {patient}; "
                                 "correct event dates or response labels before plotting")
    ids = _ordered_unique(d.id)
    order = (d.groupby("id")["end"].max().reindex(ids).sort_values().index.tolist())
    ypos = {pid: i for i, pid in enumerate(order)}
    fig, ax = _new(spec, d, n_items=len(ids), row_mm=6, min_height=75)
    _top_band(fig, extra_mm=24, rect_top=.78)
    response_col = "response" if "response" in d else None
    responses = _ordered_unique(d[response_col]) if response_col else ["Treatment"]
    response_colors = {r: group_color(i) for i, r in enumerate(responses)}
    bars = d.drop_duplicates("id")
    for _, row in bars.iterrows():
        pid = str(row.id)
        response = str(row[response_col]) if response_col else "Treatment"
        ax.barh(ypos[pid], row.end - row.start, left=row.start, height=.48,
                color=response_colors[response], alpha=.78, label=response,
                edgecolor="white", linewidth=.4)
    event_types = _ordered_unique(d.event_type)
    markers = ["o", "D", "^", "v", "s", "P", "X"]
    for j, event in enumerate(event_types):
        sub = d[d.event_type.astype(str) == event]
        ys = [ypos[str(pid)] for pid in sub.id]
        ax.scatter(sub.event_time, ys, marker=markers[j % len(markers)], s=28,
                   color=INK, edgecolor="white", linewidth=.45, label=event,
                   zorder=4)
    ax.set_yticks(np.arange(len(order)), order)
    unit = spec.options.get("time_unit", "months" if demo else "")
    xlabel = f"Time from treatment start ({unit})" if unit else "Time from treatment start"
    ax.set(xlabel=xlabel, ylabel="Patient",
           xlim=(0, max(float(d.end.max()), float(d.event_time.max())) * 1.04))
    ax.grid(axis="x", color="#E9ECEF", lw=.45)
    handles, labels = ax.get_legend_handles_labels()
    unique = dict(zip(labels, handles))
    fig.legend(unique.values(), unique.keys(), ncol=4,
               loc="upper center", bbox_to_anchor=(.5, .925), frameon=False,
               fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Event summary · not clinical validation")
    style_all(fig, kind="time_series")
    stats = {"patients": len(ids), "event_rows": len(d), "event_types": event_types}
    return fig, d, ("Time from treatment start", "Patient"), stats


def draw_spider(spec, df, rng, demo):
    d = _check(df, ["id", "time", "change"], ["time", "change"])
    fig, ax = _new(spec, d, min_height=65)
    ids = _ordered_unique(d.id)
    for i, pid in enumerate(ids):
        sub = d[d.id.astype(str) == pid].sort_values("time")
        ax.plot(sub.time, sub.change, lw=.85, alpha=.65,
                color=group_color(i % 10), marker="o", ms=2.4)
    zero_lines(ax, x=False, y=True)
    unit = spec.options.get("time_unit", "months" if demo else "")
    xlabel = f"Time from baseline ({unit})" if unit else "Time from baseline"
    ax.set(xlabel=xlabel, ylabel="Tumor-size change (%)")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    _demo(ax, DEMO_NOTE if demo else "Longitudinal observations · not efficacy evidence")
    style_all(fig, kind="line")
    stats = {"patients": len(ids), "observations": len(d)}
    return fig, d, ("Tumor-size change (%)", "Time from baseline"), stats


def draw_waterfall(spec, df, rng, demo):
    d = _check(df, ["id", "change", "response"], ["change"])
    d = d.sort_values("change", ascending=True).reset_index(drop=True)
    responses = _ordered_unique(d.response)
    colors = {r: group_color(i) for i, r in enumerate(responses)}
    fig, ax = _new(spec, d, n_items=len(d), row_mm=4.2, min_height=68)
    _top_band(fig, extra_mm=18, rect_top=.82)
    x = np.arange(len(d))
    ax.bar(x, d.change, width=.78,
           color=[colors[str(v)] for v in d.response], edgecolor="white", lw=.3)
    ax.axhline(0, color=INK, lw=.6)
    for threshold in (-30, 20):
        ax.axhline(threshold, color=GREY, lw=.65, ls="--")
        ax.text(len(d) - .5, threshold, f" {threshold:+d}% illustrative",
                va="bottom", ha="right", fontsize=6.5, color=GREY)
    ax.set_xticks(x, d.id)
    if len(d) <= 24:
        ax.tick_params(axis="x", labelrotation=90)
    else:
        ax.set_xticks(x[::max(1, len(d) // 12)])
    ax.set(xlabel="Patient (sorted by change)", ylabel="Best change from baseline (%)")
    handles = [Rectangle((0, 0), 1, 1, fc=colors[r], label=r) for r in responses]
    fig.legend(handles=handles, ncol=min(4, len(handles)), loc="upper center",
               bbox_to_anchor=(.5, .925), frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Waterfall summary · thresholds not validated here")
    style_all(fig, kind="bar")
    stats = {"patients": len(d), "responses": d.response.value_counts().to_dict(),
             "thresholds": [-30, 20], "threshold_status": "illustrative only"}
    return fig, d, ("Best change from baseline (%)", "Patient"), stats


# ---------------------------------------------------------------------------
# Quantity-conserving flows, chords and sets
# ---------------------------------------------------------------------------

def _flow_edges(frame, source="source", target="target", value="value"):
    d = _check(frame, [source, target, value], [value])
    d = d.rename(columns={source: "source", target: "target", value: "value"})
    if (d.value < 0).any():
        raise ValueError("flow values must be non-negative")
    d = (d.groupby(["source", "target"], as_index=False)["value"].sum())
    d = d[d.value > 0].copy()
    if d.empty:
        raise ValueError("flow table has no positive flows")
    if (d.source.astype(str) == d.target.astype(str)).any():
        raise ValueError("self-loops are not supported by layered Sankey")
    return d


def _layered_layout(edges, node_labels=None):
    graph = nx.DiGraph()
    graph.add_edges_from(zip(edges.source.astype(str), edges.target.astype(str)))
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Sankey requires an acyclic directed flow graph")
    rank = {}
    for node in nx.topological_sort(graph):
        predecessors = list(graph.predecessors(node))
        rank[node] = 0 if not predecessors else max(rank[p] + 1 for p in predecessors)
    layers = {}
    for node, r in rank.items():
        layers.setdefault(r, []).append(node)
    for r in layers:
        layers[r] = sorted(layers[r], key=lambda n: (str(n)))
    incoming = edges.groupby("target")["value"].sum().to_dict()
    outgoing = edges.groupby("source")["value"].sum().to_dict()
    totals = {node: max(float(incoming.get(node, 0)), float(outgoing.get(node, 0)))
              for node in graph.nodes}
    positions = {}
    max_rank = max(layers)
    layer_scale = {}
    for r, nodes in layers.items():
        gap = .026 if len(nodes) > 2 else .045
        usable = 1 - gap * (len(nodes) - 1)
        total = sum(totals[n] for n in nodes)
        layer_scale[r] = usable / total if total else 1
    # A common scale makes one flow unit the same thickness at every layer.
    scale = min(layer_scale.values())
    for r, nodes in layers.items():
        gap = .026 if len(nodes) > 2 else .045
        y = 1.0
        for node in nodes:
            height = totals[node] * scale
            y -= height
            positions[node] = {"x": r / max(1, max_rank), "y0": y,
                               "y1": y + height, "height": height,
                               "scale": scale}
            y -= gap
    return positions, rank


def _bezier_band(ax, x0, y0a, y0b, x1, y1a, y1b, color, alpha=.32):
    dx = (x1 - x0) * .52
    verts = [(x0, y0a), (x0 + dx, y0a), (x1 - dx, y1a), (x1, y1a),
             (x1, y1b), (x1 - dx, y1b), (x0 + dx, y0b), (x0, y0b),
             (x0, y0a)]
    codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.CLOSEPOLY]
    patch = PathPatch(MplPath(verts, codes), facecolor=color, edgecolor="none",
                      alpha=alpha, zorder=1)
    ax.add_patch(patch)


def _draw_sankey(ax, edges, *, label_map=None, title=None):
    edges = edges.copy()
    edges["source"] = edges.source.astype(str)
    edges["target"] = edges.target.astype(str)
    pos, rank = _layered_layout(edges)
    node_color = {node: group_color(i) for i, node in enumerate(pos)}
    source_cursor = {n: p["y1"] for n, p in pos.items()}
    target_cursor = {n: p["y1"] for n, p in pos.items()}
    incoming = edges.groupby("target")["value"].sum().to_dict()
    outgoing = edges.groupby("source")["value"].sum().to_dict()
    # Scale each node's incoming/outgoing flows to the displayed node height.
    for _, row in edges.iterrows():
        s, t, value = row.source, row.target, float(row.value)
        ps, pt = pos[s], pos[t]
        hs = value * ps["scale"]
        ht = value * pt["scale"]
        sy1 = source_cursor[s]
        sy0 = sy1 - hs
        source_cursor[s] = sy0
        ty1 = target_cursor[t]
        ty0 = ty1 - ht
        target_cursor[t] = ty0
        x0, x1 = ps["x"] + .012, pt["x"] - .012
        _bezier_band(ax, x0, sy0, sy1, x1, ty0, ty1, node_color[s])
    for node, p in pos.items():
        ax.add_patch(Rectangle((p["x"] - .006, p["y0"]), .012, p["height"],
                               facecolor=node_color[node], edgecolor="white",
                               lw=.35, zorder=3))
        label = (label_map or {}).get(node, node)
        if p["x"] > .95:
            ax.text(p["x"] + .02, (p["y0"] + p["y1"]) / 2, _wrap(label, 18),
                    ha="left", va="center", fontsize=8, color=INK)
        elif p["x"] < .05:
            ax.text(p["x"] - .02, (p["y0"] + p["y1"]) / 2, _wrap(label, 18),
                    ha="right", va="center", fontsize=8, color=INK)
        else:
            ax.text(p["x"], min(1.03, p["y1"] + .018), _wrap(label, 16),
                    ha="center", va="bottom", fontsize=8, color=INK)
    ax.set_xlim(-.22, 1.22)
    ax.set_ylim(-.06, 1.08)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=10, pad=8)
    return pos, rank


def draw_sankey(spec, df, rng, demo):
    d = _flow_edges(df)
    fig, ax = _new(spec, d, height=spec.height_mm or 90, min_height=70)
    pos, rank = _draw_sankey(ax, d)
    ax.set_title(spec.title, fontsize=12, pad=10)
    fig.get_layout_engine().set(rect=(0, 0, 1, .91))
    _demo(fig, DEMO_NOTE if demo else "Flow counts · verify cohort denominator")
    style_all(fig, kind="sankey")
    total = float(d.value.sum())
    stats = {"flows": len(d), "total_flow": total, "layers": len(set(rank.values())),
             "conservation": "common flow-unit scale; edge values unchanged; "
                             "in/out imbalance leaves unused node height"}
    return fig, d, (spec.title,), stats


def draw_parallel_sets(spec, df, rng, demo):
    d = _check(df, ["stage1", "stage2", "stage3", "count"], ["count"])
    if (d["count"] < 0).any():
        raise ValueError("count must be non-negative")
    long_edges = []
    label_map = {}
    for left, right in [("stage1", "stage2"), ("stage2", "stage3")]:
        grouped = (d.groupby([left, right], as_index=False)["count"].sum())
        for _, row in grouped.iterrows():
            s = f"{left}:{row[left]}"
            t = f"{right}:{row[right]}"
            label_map[s] = str(row[left])
            label_map[t] = str(row[right])
            long_edges.append({"source": s, "target": t, "value": row["count"]})
    edges = pd.DataFrame(long_edges)
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 110)
    _draw_sankey(ax, edges, label_map=label_map)
    for x, title in zip([0, .5, 1], ["Stage 1", "Stage 2", "Stage 3"]):
        ax.text(x, 1.13, title, ha="center", va="bottom",
                fontsize=10, color=INK)
    ax.set_ylim(-.06, 1.21)
    fig.get_layout_engine().set(rect=(0, 0, 1, .91))
    _demo(fig, DEMO_NOTE if demo else "Parallel sets · counts as supplied")
    style_all(fig, kind="sankey")
    stats = {"rows": len(d), "total_count": float(d["count"].sum()),
             "stages": 3, "values_aggregated": "sum by adjacent stage pair"}
    return fig, d, ("Stage 1", "Stage 2", "Stage 3"), stats


def _polar_xy(radius, angle):
    return radius * np.cos(angle), radius * np.sin(angle)


def draw_chord(spec, df, rng, demo, *, genomic=False):
    d = _flow_edges(df)
    names = _ordered_unique(pd.concat([d.source, d.target]))
    n = len(names)
    if n < 2:
        raise ValueError("chord requires at least two nodes")
    incoming = d.groupby("target")["value"].sum().to_dict()
    outgoing = d.groupby("source")["value"].sum().to_dict()
    totals = {name: float(incoming.get(name, 0) + outgoing.get(name, 0))
              for name in names}
    grand = sum(totals.values())
    gap = min(.055, 2 * np.pi * .012)
    usable = 2 * np.pi - n * gap
    angles = {}
    cursor = -np.pi / 2
    for name in names:
        width = usable * totals[name] / grand
        out_width = width * outgoing.get(name, 0) / max(totals[name], 1e-12)
        angles[name] = {"start": cursor, "end": cursor + width,
                        "out_start": cursor, "out_end": cursor + out_width,
                        "in_start": cursor + out_width, "in_end": cursor + width}
        cursor += width + gap
    fig, ax = _new(spec, d, width="double" if genomic else "auto",
                  height=spec.height_mm or (170 if genomic else 100),
                  min_height=85, polar=False)
    ax.set_aspect("equal")
    node_colors = {name: group_color(i) for i, name in enumerate(names)}
    out_cursor = {name: angles[name]["out_start"] for name in names}
    in_cursor = {name: angles[name]["in_start"] for name in names}
    for _, row in d.iterrows():
        s, t, value = row.source, row.target, float(row.value)
        a_s = angles[s]
        a_t = angles[t]
        sw = (a_s["out_end"] - a_s["out_start"]) * value / max(outgoing[s], 1e-12)
        tw = (a_t["in_end"] - a_t["in_start"]) * value / max(incoming[t], 1e-12)
        s0, s1 = out_cursor[s], out_cursor[s] + sw
        t0, t1 = in_cursor[t], in_cursor[t] + tw
        out_cursor[s], in_cursor[t] = s1, t1
        p1, p2 = _polar_xy(.91, s0), _polar_xy(.91, s1)
        q1, q2 = _polar_xy(.91, t0), _polar_xy(.91, t1)
        c1, c2 = _polar_xy(.28, (s0 + s1) / 2), _polar_xy(.28, (t0 + t1) / 2)
        verts = [p1, c1, c2, q1, q2, c2, c1, p2, p1]
        codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
                 MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
                 MplPath.CLOSEPOLY]
        ax.add_patch(PathPatch(MplPath(verts, codes),
                               facecolor=node_colors[s], edgecolor="none",
                               alpha=.27, zorder=1))
    for name, a in angles.items():
        ax.add_patch(Wedge((0, 0), 1.0, np.degrees(a["start"]), np.degrees(a["end"]),
                           width=.055, facecolor=node_colors[name],
                           edgecolor="white", lw=.5, zorder=3))
        mid = (a["start"] + a["end"]) / 2
        x, y = _polar_xy(1.12, mid)
        rotation = np.degrees(mid)
        if np.pi / 2 < mid % (2 * np.pi) < 3 * np.pi / 2:
            rotation += 180
            ha = "right"
        else:
            ha = "left"
        # Keep chr and coordinate on one line so the two fragments cannot
        # collide with each other or with an adjacent rotated locus label.
        label = _wrap(name, 18) if not genomic else str(name)
        ax.text(x, y, label, fontsize=7.5 if genomic else 8, ha=ha, va="center",
                rotation=rotation, rotation_mode="anchor", color=INK)
    if genomic and demo:
        # DEMO-only outer track; real loci should supply measured track values.
        for i, name in enumerate(names):
            a = (angles[name]["start"] + angles[name]["end"]) / 2
            r = .82 - .035 * ((i % 4) / 3)
            x, y = _polar_xy(r, a)
            ax.scatter([x], [y], s=10 + 4 * (i % 4), color=PALETTE["green"],
                       zorder=4)
        ax.text(0, -1.38, "Inner dots: schematic genomic track", ha="center",
                fontsize=6.5, color=GREY)
    ax.set_xlim(-1.48 if not genomic else -1.72, 1.48 if not genomic else 1.72)
    ax.set_ylim(-1.40, 1.40)
    ax.axis("off")
    ax.set_title(spec.title, fontsize=12, pad=8)
    fig.get_layout_engine().set(rect=(0, 0, 1, .91))
    _demo(fig, DEMO_NOTE if demo else "Aggregated relationships · not causality")
    style_all(fig, kind="network")
    stats = {"nodes": n, "edges": len(d), "total_flow": float(d.value.sum()),
             "encoding": "arc length proportional to summed incident flow"}
    return fig, d, (spec.title,), stats


def draw_membership(spec, df, rng, demo):
    d = _check(df, ["item", "set", "present"], ["present"])
    d["_present"] = (d.present.to_numpy() != 0).astype(int)
    matrix = d.pivot_table(index="item", columns="set", values="_present",
                           aggfunc="max", fill_value=0)
    matrix = matrix.loc[_ordered_unique(d.item), _ordered_unique(d.set)]
    fig, ax = _new(spec, d, n_items=len(matrix), row_mm=4.5, min_height=70)
    cmap_bin = mpl.colors.ListedColormap(["#F0F2F4", PALETTE["blue"]])
    ax.imshow(matrix.to_numpy(), aspect="auto", cmap=cmap_bin, vmin=0, vmax=1)
    ax.set_xticks(np.arange(matrix.shape[1]), [_wrap(c, 16) for c in matrix.columns])
    ax.set_yticks(np.arange(matrix.shape[0]), [_wrap(i, 26) for i in matrix.index])
    ax.set_xticks(np.arange(-.5, matrix.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-.5, matrix.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", bottom=False, left=False)
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            if matrix.iloc[i, j]:
                ax.text(j, i, "•", ha="center", va="center", fontsize=10,
                        color="white")
    ax.set_xlabel("Set")
    ax.set_ylabel("Item")
    _demo(ax, DEMO_NOTE if demo else "Presence/absence matrix")
    style_all(fig, kind="heatmap")
    stats = {"items": len(matrix), "sets": matrix.shape[1],
             "memberships": int(matrix.to_numpy().sum()),
             "duplicate_rule": "maximum after treating nonzero as present"}
    return fig, d.drop(columns="_present"), ("Set", "Item"), stats


def _set_members(df, *, max_sets=3):
    d = _check(df, ["set", "member"])
    result = {}
    for name, sub in d.groupby("set", sort=False):
        result[str(name)] = set(sub.member.astype(str))
    if not 2 <= len(result) <= max_sets:
        raise ValueError(f"set renderer requires between two and {max_sets} sets")
    return result


def _venn_labels(diagram, names, values):
    for subset, value in values.items():
        label = diagram.get_label_by_id(subset)
        if label is not None:
            label.set_text(str(value))
            label.set_fontsize(8)
    for text in diagram.set_labels:
        if text is not None:
            text.set_fontsize(10)
            text.set_text(_wrap(text.get_text(), 18))
    for text in diagram.subset_labels:
        if text is not None:
            text.set_fontsize(8)


def draw_venn(spec, df, rng, demo, *, three=False):
    sets = _set_members(df)
    if three and len(sets) != 3:
        raise ValueError("three-set Euler requires exactly three sets")
    if not three and len(sets) != 2:
        raise ValueError("two-set Venn requires exactly two sets")
    names = list(sets)
    if three:
        fig, axes = _new(spec, df, nrows=1, ncols=2, width="double",
                         height=90, gridspec_kw={"width_ratios": [1.55, 1]})
        ax, count_ax = axes
        a, b, c = (sets[n] for n in names)
        values = {
            "A only": len(a - b - c), "B only": len(b - a - c), "C only": len(c - a - b),
            "A∩B only": len((a & b) - c), "A∩C only": len((a & c) - b),
            "B∩C only": len((b & c) - a), "A∩B∩C": len(a & b & c)}
        max_size = max(len(s) for s in (a, b, c))
        centers = [(-.25, .18), (.25, .18), (0, -.28)]
        for i, (name, members, center) in enumerate(zip(names, (a, b, c), centers)):
            radius = .31 * np.sqrt(len(members) / max_size)
            ax.add_patch(Circle(center, radius, facecolor=group_color(i),
                                edgecolor="white", lw=1.0, alpha=.43))
            lx = center[0] + (-.30 if i == 0 else .30 if i == 1 else 0)
            ly = center[1] + (.30 if i < 2 else -.34)
            ax.text(lx, ly, _wrap(name, 18), fontsize=10, ha="center", va="center")
        ax.set_xlim(-.85, .85)
        ax.set_ylim(-.78, .72)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title("Euler approximation", fontsize=12, pad=8)
        count_ax.axis("off")
        count_ax.set_title("Exact disjoint counts", fontsize=10, pad=8)
        table = count_ax.table(
            cellText=[[key, str(value)] for key, value in values.items()],
            colLabels=["Region", "n"], cellLoc="left", colLoc="left",
            colWidths=[.72, .20], loc="center")
        table.auto_set_font_size(False)
        table.set_fontsize(8)
        table.scale(1, 1.35)
        geometry = ("Radius scales with sqrt(set size); overlaps are qualitative, "
                    "not exact area-proportional Euler geometry; counts are exact")
    else:
        fig, ax = _new(spec, df, min_height=65)
        from matplotlib_venn import venn2
        a, b = (sets[n] for n in names)
        values = {"10": len(a - b), "01": len(b - a), "11": len(a & b)}
        diagram = venn2(subsets=values, set_labels=names, ax=ax)
        _venn_labels(diagram, names, values)
        geometry = "Exact intersection counts; circle areas are schematic"
    ax.set_title("Set intersections · schematic circle areas" if not three
                 else "Set intersections · three-set Euler + exact partition",
                 fontsize=12, pad=8)
    if three:
        fig.get_layout_engine().set(rect=(0, 0, 1, .87))
    if three:
        _demo(fig, DEMO_NOTE if demo else "Set memberships as supplied",
              x=.015, y=.985)
    else:
        _demo(fig, DEMO_NOTE if demo else "Set memberships as supplied",
              x=.985, y=.012, ha="right", va="bottom")
    style_all(fig, kind="venn")
    stats = {"set_sizes": {k: len(v) for k, v in sets.items()},
             "intersections": values, "geometry": geometry}
    return fig, df, ("Set intersections",), stats


def draw_set_similarity(spec, df, rng, demo):
    sets = _set_members(df, max_sets=30)
    names = list(sets)
    metric = str(spec.options.get("metric", "jaccard")).lower()
    matrix = pd.DataFrame(index=names, columns=names, dtype=float)
    for a in names:
        for b in names:
            union = len(sets[a] | sets[b])
            if metric == "overlap":
                denom = min(len(sets[a]), len(sets[b]))
                value = len(sets[a] & sets[b]) / denom if denom else np.nan
            else:
                value = len(sets[a] & sets[b]) / union if union else np.nan
            matrix.loc[a, b] = value
    fig, ax = _new(spec, df, width="double" if len(names) > 5 else "auto",
                   min_height=65, colorbar=True)
    im = _heatmap(ax, matrix.astype(float), ramp="blues", vmin=0, vmax=1,
                  annotate=True, fmt="{:.2f}")
    cb = colorbar(fig, im, ax, f"{metric.title()} coefficient")
    _demo(fig, DEMO_NOTE if demo else "Set similarity from supplied memberships",
          x=.985, y=.985, ha="right", va="top")
    style_all(fig, kind="heatmap")
    stats = {"metric": metric if metric in {"jaccard", "overlap"} else "jaccard",
             "sets": len(names), "diagonal": 1.0}
    return fig, df, (f"{metric.title()} coefficient",), stats


# ---------------------------------------------------------------------------
# Differential associations and enrichment
# ---------------------------------------------------------------------------

def _volcano_axes(ax, d, *, lfc_col="log2FC", p_col="pvalue",
                  lfc_cut=1.0, p_cut=.05, labels=False, max_labels=10):
    lfc = d[lfc_col].to_numpy(float)
    p = np.clip(d[p_col].to_numpy(float), 1e-300, 1)
    y = _safe_log10(p)
    sig = (p < p_cut) & (np.abs(lfc) >= lfc_cut)
    direction = np.where(sig & (lfc > 0), "Up", np.where(sig & (lfc < 0), "Down", "NS"))
    colors = {"NS": "#C9D1DA", "Down": group_color(1), "Up": group_color(0)}
    for name in ["NS", "Down", "Up"]:
        mask = direction == name
        ax.scatter(lfc[mask], y[mask], s=7 if name == "NS" else 11,
                   c=colors[name], alpha=.42 if name == "NS" else .72,
                   edgecolors="none", label=f"{name} ({int(mask.sum())})",
                   rasterized=True)
    ax.axhline(-np.log10(max(p_cut, 1e-300)), color=GREY, ls="--", lw=.6)
    ax.axvline(-lfc_cut, color=GREY, ls="--", lw=.6)
    ax.axvline(lfc_cut, color=GREY, ls="--", lw=.6)
    zero_lines(ax, x=True, y=False)
    ax.set(xlabel="log2 fold change", ylabel="-log10(P value)")
    if labels:
        ax.set_ylim(0, max(2.0, float(np.max(y)) * 1.18))
    if labels and "feature" in d:
        priority = np.where(sig, y + .18 * np.abs(lfc), -1)
        top = np.argsort(-priority)[:max_labels]
        _greedy_labels(ax, lfc[top], y[top], d.feature.iloc[top].astype(str),
                       max_labels=max_labels)
    return direction, y


def draw_volcano_faceted(spec, df, rng, demo):
    d = _check(df, ["log2FC", "pvalue", "condition"], ["log2FC", "pvalue"])
    conditions = _ordered_unique(d.condition)
    if len(conditions) > 12:
        raise ValueError("faceted volcano supports at most 12 conditions; summarize first")
    ncols = min(2, max(1, len(conditions)))
    nrows = int(np.ceil(len(conditions) / ncols))
    height = max(spec.height_mm or 125, 54 * nrows + 18)
    fig, axes = _new(spec, d, nrows=nrows, ncols=ncols, height=height + 20)
    axes = np.atleast_1d(axes).ravel()
    all_lfc = d.log2FC.to_numpy(float)
    all_y = _safe_log10(np.clip(d.pvalue, 1e-300, 1))
    for ax, condition in zip(axes, conditions):
        sub = d[d.condition.astype(str) == condition]
        _volcano_axes(ax, sub)
        ax.set_xlim(np.nanmin(all_lfc) * 1.08 - .2, np.nanmax(all_lfc) * 1.08 + .2)
        ax.set_ylim(0, max(2, np.nanmax(all_y) * 1.10))
        compact_title(ax, condition)
    for ax in axes[len(conditions):]:
        ax.axis("off")
    handles, labels = axes[0].get_legend_handles_labels()
    _top_band(fig, extra_mm=0, rect_top=.82)
    if handles:
        fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .93),
                   ncol=3, frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Differential summary · check multiple testing")
    style_all(fig, kind="volcano")
    stats = {"conditions": len(conditions), "n": len(d),
             "thresholds": {"log2FC": 1, "raw_p": .05},
             "multiple_testing": "not adjusted by renderer; supply adjusted P if required"}
    return fig, d, ("log2 fold change", "-log10(P value)"), stats


def draw_ma(spec, df, rng, demo):
    d = _check(df, ["mean_expression", "log2FC", "pvalue"],
               ["mean_expression", "log2FC", "pvalue"])
    fig, ax = _new(spec, d, min_height=65)
    sig = d.pvalue < .05
    ax.scatter(d.loc[~sig, "mean_expression"], d.loc[~sig, "log2FC"],
               s=8, c="#C9D1DA", alpha=.5, edgecolors="none", label="P ≥ 0.05")
    ax.scatter(d.loc[sig, "mean_expression"], d.loc[sig, "log2FC"],
               s=11, c=PALETTE["blue"], alpha=.7, edgecolors="none", label="P < 0.05")
    zero_lines(ax, x=False, y=True)
    ax.axhline(1, color=GREY, ls="--", lw=.55)
    ax.axhline(-1, color=GREY, ls="--", lw=.55)
    ax.set(xlabel="Mean expression (log2 scale)", ylabel="log2 fold change")
    _legend(ax, ncol=2)
    _demo(ax, DEMO_NOTE if demo else "MA summary · check normalization and testing")
    style_all(fig, kind="scatter")
    stats = {"n": len(d), "nominal_p_lt_0_05": int(sig.sum()),
             "thresholds": {"log2FC": 1, "p": .05}}
    return fig, d, ("Mean expression", "log2 fold change"), stats


def draw_volcano_labeled(spec, df, rng, demo):
    d = _check(df, ["log2FC", "pvalue", "feature"], ["log2FC", "pvalue"])
    fig, ax = _new(spec, d, min_height=72)
    _top_band(fig, extra_mm=18, rect_top=.80)
    direction, y = _volcano_axes(ax, d, labels=True, max_labels=8)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(.5, .925),
               ncol=3, frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Priority labels are not independent validation")
    style_all(fig, kind="volcano")
    stats = {"n": len(d), "up": int((direction == "Up").sum()),
             "down": int((direction == "Down").sum()),
             "labels": "up to 8 by score; collision-filtered"}
    return fig, d, ("log2 fold change", "-log10(P value)"), stats


def draw_volcano_enrichment(spec, df, rng, demo):
    d = _check(df, ["log2FC", "pvalue", "feature"], ["log2FC", "pvalue"])
    enrichment = d.attrs.get("enrichment")
    if enrichment is None and spec.options.get("enrichment") is not None:
        enrichment = spec.options["enrichment"]
    if not isinstance(enrichment, pd.DataFrame):
        raise ValueError("155 requires enrichment table in df.attrs['enrichment'] "
                         "or spec.options['enrichment']")
    e = _check(enrichment, ["pathway", "FDR", "count"], ["FDR", "count"])
    e = e.sort_values("FDR").head(8).copy()
    fig, axes = _new(spec, d, nrows=1, ncols=2, width="double",
                     height=spec.height_mm or 135,
                     gridspec_kw={"width_ratios": [1.25, 1]})
    ax, eax = axes
    _volcano_axes(ax, d, labels=True, max_labels=4)
    ax.set_title("Differential effects", fontsize=12)
    fig.get_layout_engine().set(rect=(0, 0, 1, .88))
    ey = np.arange(len(e))[::-1]
    scores = _safe_log10(np.clip(e.FDR, 1e-300, 1))
    eax.scatter(scores, ey, s=22 + e["count"].to_numpy(float) * 2.2,
                c=scores, cmap=cmap("viridis"), edgecolor="white", linewidth=.4)
    eax.set_yticks(ey, [_wrap(v, 28) for v in e.pathway])
    eax.set(xlabel="-log10(FDR)", ylabel="", title="Selected pathways")
    eax.grid(axis="x", color="#E6E9ED", lw=.45)
    for yi, count in zip(ey, e["count"]):
        eax.text(1.01, yi, f"n={int(count)}", transform=eax.get_yaxis_transform(),
                 fontsize=7, va="center")
    _demo(fig, DEMO_NOTE if demo else "DE and enrichment · no causal claim")
    style_all(fig, kind="volcano")
    stats = {"de_rows": len(d), "pathways": len(e),
             "enrichment_source": "df.attrs['enrichment']",
             "multiple_testing": "FDR used for enrichment; DE threshold as displayed"}
    return fig, d, ("log2 fold change", "-log10(P value)", "-log10(FDR)"), stats


def draw_manhattan(spec, df, rng, demo):
    d = _check(df, ["chrom", "position", "pvalue", "feature"],
               ["position", "pvalue"], allow_missing=["feature"])
    d["feature"] = d.feature.fillna("").astype(str)
    chromosomes = _natural_chromosomes(d.chrom)
    offsets = {}
    offset = 0.0
    centers = []
    for chrom in chromosomes:
        sub = d[d.chrom.astype(str) == chrom]
        offsets[chrom] = offset
        span = max(float(sub.position.max() - sub.position.min()), 1.0)
        centers.append(offset + span / 2)
        offset += span * 1.08
    x = np.array([offsets[str(c)] + float(p) for c, p in zip(d.chrom, d.position)])
    y = _safe_log10(np.clip(d.pvalue, 1e-300, 1))
    d = d.copy()
    d["genomic_x"] = x
    d["neglog10_p"] = y
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 90,
                   min_height=70)
    _top_band(fig, extra_mm=16, rect_top=.82)
    for i, chrom in enumerate(chromosomes):
        mask = d.chrom.astype(str).to_numpy() == chrom
        ax.scatter(x[mask], y[mask], s=6, c=group_color(i % 2),
                   edgecolors="none", rasterized=True)
    ax.axhline(-np.log10(5e-8), color=PALETTE["red"], ls="--", lw=.7,
               label="Genome-wide 5e-8")
    ax.axhline(-np.log10(1e-5), color=GREY, ls=":", lw=.65,
               label="Suggestive 1e-5")
    labels = d.feature.astype(str).to_numpy()
    labeled = labels != ""
    if labeled.any():
        # One strongest supplied lead per chromosome keeps labels readable;
        # every point remains in the source table and unlabelled on the plot.
        lead_idx = []
        chrom_values = d.chrom.astype(str).to_numpy()
        for chrom in chromosomes:
            candidates = np.flatnonzero(labeled & (chrom_values == chrom))
            strongest = candidates[np.argsort(-y[candidates])[:1]]
            lead_idx.extend(strongest.tolist())
        lead_idx = np.asarray(lead_idx, dtype=int)
        lead_idx = lead_idx[np.argsort(-y[lead_idx])]
        _greedy_labels(ax, x[lead_idx], y[lead_idx], labels[lead_idx],
                       max_labels=min(12, len(lead_idx)))
    ax.set_xticks(centers, chromosomes)
    ax.set(xlabel="Chromosome", ylabel="-log10(P value)")
    ax.set_ylim(0, max(2, float(np.max(y)) * 1.20))
    handles, legend_labels = ax.get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="upper center",
               bbox_to_anchor=(.68, .925), ncol=2, frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Association summary · check ancestry and QC")
    style_all(fig, kind="scatter")
    stats = {"variants": len(d), "chromosomes": len(chromosomes),
             "lead_labels": int(labeled.sum()),
             "labels_shown_max": min(12, int(labeled.sum())),
             "label_rule": "up to two strongest supplied leads per chromosome; collision-filtered",
             "thresholds": {"genome_wide": 5e-8, "suggestive": 1e-5}}
    return fig, d, ("Chromosome", "-log10(P value)"), stats


def draw_qq(spec, df, rng, demo):
    d = _check(df, ["pvalue"], ["pvalue"])
    p = np.clip(np.sort(d.pvalue.to_numpy(float)), 1e-300, 1.0)
    n = len(p)
    expected = (np.arange(1, n + 1) - .5) / n
    obs = _safe_log10(p)
    exp = -np.log10(expected)
    fig, ax = _new(spec, d, min_height=65)
    ax.scatter(exp, obs, s=9, color=PALETTE["blue"], edgecolors="none", alpha=.7)
    limit = max(float(exp.max()), float(obs.max()), 1) * 1.05
    ax.plot([0, limit], [0, limit], color=GREY, ls="--", lw=.7, label="Null")
    # Pointwise 95% order-statistic band; not a simultaneous confidence band.
    ranks = np.arange(1, n + 1)
    lower = st.beta.ppf(.025, ranks, n - ranks + 1)
    upper = st.beta.ppf(.975, ranks, n - ranks + 1)
    ax.fill_between(exp, -np.log10(np.clip(upper, 1e-300, 1)),
                    -np.log10(np.clip(lower, 1e-300, 1)),
                    color=LIGHT, alpha=.45, label="Pointwise 95% band")
    chi2 = st.chi2.isf(p, 1)
    inflation = float(np.median(chi2) / st.chi2.ppf(.5, 1))
    ax.text(.97, .05, f"Genomic inflation λ = {inflation:.3f}",
            transform=ax.transAxes, ha="right", fontsize=8, color=INK)
    ax.set(xlabel="Expected -log10(P)", ylabel="Observed -log10(P)",
           xlim=(0, limit), ylim=(0, limit))
    _legend(ax, ncol=2, loc="upper left", bbox=(.02, 1.04))
    _demo(ax, DEMO_NOTE if demo else "Q-Q diagnostic · λ is not a full QC assessment")
    style_all(fig, kind="qq")
    stats = {"n": n, "lambda_median": inflation,
             "band": "pointwise beta order-statistic 95%, not simultaneous"}
    return fig, d, ("Expected -log10(P)", "Observed -log10(P)"), stats


def _enrichment_data(d):
    d = _check(d, ["pathway", "FDR", "count"], ["FDR", "count"])
    if (d.FDR < 0).any() or (d.FDR > 1).any():
        raise ValueError("FDR must be within [0, 1]")
    if (d["count"] < 0).any():
        raise ValueError("count must be non-negative")
    d = d.sort_values("FDR", ascending=False).reset_index(drop=True)
    d["neglog10_fdr"] = _safe_log10(np.clip(d.FDR, 1e-300, 1))
    return d


def draw_enrichment_dot(spec, df, rng, demo):
    d = _enrichment_data(df)
    fig, ax = _new(spec, d, n_items=len(d), row_mm=6.5, min_height=72,
                   colorbar=True)
    y = np.arange(len(d))
    sizes = 20 + 110 * d["count"] / max(float(d["count"].max()), 1)
    sc = ax.scatter(d.neglog10_fdr, y, s=sizes, c=d.neglog10_fdr,
                    cmap=cmap("viridis"), edgecolor="white", linewidth=.45)
    ax.set_yticks(y, [_wrap(p, 32) for p in d.pathway])
    ax.set(xlabel="-log10(FDR)", ylabel="Pathway")
    ax.grid(axis="x", color="#E6E9ED", lw=.45)
    cb = colorbar(fig, sc, ax, "-log10(FDR)")
    handles = [ax.scatter([], [], s=20 + 110 * v / max(float(d["count"].max()), 1),
                          color=GREY, edgecolor="white", linewidth=.4)
               for v in np.unique(np.linspace(d["count"].min(), d["count"].max(), 3).astype(int))]
    if handles:
        ax.legend(handles, [str(v) for v in np.unique(np.linspace(
            d["count"].min(), d["count"].max(), 3).astype(int))],
                  title="Gene count", ncol=3, loc="lower right",
                  bbox_to_anchor=(1, 1.01), fontsize=8, title_fontsize=10)
    _demo(ax, DEMO_NOTE if demo else "Enrichment · background and gene sets required")
    style_all(fig, kind="enrichment")
    stats = {"pathways": len(d), "fdr_range": [float(d.FDR.min()), float(d.FDR.max())],
             "size_encoding": "gene count"}
    return fig, d, ("-log10(FDR)", "Pathway"), stats


def draw_enrichment_bar(spec, df, rng, demo):
    d = _enrichment_data(df)
    fig, ax = _new(spec, d, n_items=len(d), row_mm=6.5, min_height=72)
    y = np.arange(len(d))
    bars = ax.barh(y, d.neglog10_fdr, color=PALETTE["blue"], height=.62)
    ax.set_yticks(y, [_wrap(p, 32) for p in d.pathway])
    ax.set(xlabel="-log10(FDR)", ylabel="Pathway")
    ax.grid(axis="x", color="#E6E9ED", lw=.45)
    xmax = max(float(d.neglog10_fdr.max()), 1)
    ax.set_xlim(0, xmax * 1.18)
    for yi, score, count in zip(y, d.neglog10_fdr, d["count"]):
        ax.text(score + xmax * .015, yi, f"n={int(count)}", va="center",
                fontsize=7, color=INK)
    _demo(ax, DEMO_NOTE if demo else "Enrichment · FDR and gene counts")
    style_all(fig, kind="bar")
    stats = {"pathways": len(d), "count_annotation": True}
    return fig, d, ("-log10(FDR)", "Pathway"), stats


def draw_gsea(spec, df, rng, demo):
    d = _check(df, ["rank", "running_score", "metric", "hit"],
               ["rank", "running_score", "metric", "hit"]).sort_values("rank")
    fig, axes = _new(spec, d, nrows=3, ncols=1, height=spec.height_mm or 105,
                     gridspec_kw={"height_ratios": [3.2, .55, 1.25]})
    ax, hit_ax, metric_ax = axes
    ax.plot(d["rank"], d.running_score, color=PALETTE["green"], lw=1.4)
    ax.axhline(0, color=GREY, lw=.6, ls="--")
    ax.set(ylabel="Running enrichment score", xlabel="")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    hits = d.hit.to_numpy(float) != 0
    if hits.any():
        hit_ax.eventplot(d.loc[hits, "rank"], orientation="horizontal",
                         colors=INK, linewidths=.7, linelengths=.8)
    else:
        hit_ax.text(.5, .5, "No hits", transform=hit_ax.transAxes,
                    ha="center", va="center", fontsize=7, color=GREY)
    hit_ax.set_xlim(ax.get_xlim())
    hit_ax.set_yticks([])
    hit_ax.set_xlabel("")
    for spine in hit_ax.spines.values():
        spine.set_visible(False)
    hit_ax.set_title("Gene-set hits", fontsize=8, pad=2)
    colors = np.where(d.metric >= 0, PALETTE["red"], PALETTE["blue"])
    metric_ax.bar(d["rank"], d.metric, width=max(1, float(d["rank"].max()) / len(d) * 1.2),
                  color=colors, linewidth=0)
    metric_ax.axhline(0, color=GREY, lw=.5)
    metric_ax.set(xlabel="Rank in ordered gene list", ylabel="Ranking metric")
    _demo(fig, DEMO_NOTE if demo else "GSEA summary · permutation NES/FDR not computed")
    style_all(fig, kind="line")
    stats = {"ranked_genes": len(d), "hits": int(hits.sum()),
             "max_running_score": float(d.running_score.max()),
             "min_running_score": float(d.running_score.min()),
             "nes_computed": False}
    return fig, d, ("Running enrichment score", "Rank in ordered gene list"), stats


def _network_layout(graph):
    if len(graph) <= 1:
        return {n: (0, 0) for n in graph}
    try:
        return nx.spring_layout(graph, seed=20261205, k=.75, iterations=250)
    except Exception:
        return nx.circular_layout(graph)


def draw_enrichment_network(spec, df, rng, demo, *, cnet=False):
    if cnet:
        d = _check(df, ["gene", "pathway", "log2FC"], ["log2FC"])
        graph = nx.Graph()
        for _, row in d.iterrows():
            graph.add_node(f"gene:{row.gene}", kind="gene", label=str(row.gene))
            graph.add_node(f"pathway:{row.pathway}", kind="pathway", label=str(row.pathway))
            graph.add_edge(f"gene:{row.gene}", f"pathway:{row.pathway}",
                           weight=abs(float(row.log2FC)))
        pathways = [n for n, a in graph.nodes(data=True) if a["kind"] == "pathway"]
        genes = [n for n, a in graph.nodes(data=True) if a["kind"] == "gene"]
        pos = {}
        for i, node in enumerate(pathways):
            pos[node] = (0, (len(pathways) - 1) / 2 - i)
        for i, node in enumerate(genes):
            pos[node] = (1.6, (len(genes) - 1) / 2 - i)
        fig, ax = _new(spec, d, width="double", height=spec.height_mm or 110,
                       min_height=80)
        lfc_min = float(d.log2FC.min())
        lfc_max = float(d.log2FC.max())
        limit = max(abs(lfc_min), abs(lfc_max), .1)
        for u, v in graph.edges:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color=LIGHT, lw=.65, zorder=1)
        for node in genes:
            value = float(d.loc[d.gene.astype(str) == graph.nodes[node]["label"], "log2FC"].iloc[0])
            color = cmap("div_RdBu_r")((value + limit) / (2 * limit))
            ax.scatter(*pos[node], s=42, color=color, edgecolor="white",
                       linewidth=.4, zorder=3)
            ax.text(pos[node][0] + .06, pos[node][1], graph.nodes[node]["label"],
                    fontsize=7, va="center", ha="left")
        for node in pathways:
            degree = graph.degree(node)
            ax.scatter(*pos[node], s=160 + degree * 25, color=PALETTE["green"],
                       edgecolor="white", linewidth=.5, zorder=3)
            ax.text(pos[node][0] - .06, pos[node][1],
                    _wrap(graph.nodes[node]["label"], 22), fontsize=8,
                    va="center", ha="right")
        ax.set_xlim(-1.35, 2.35)
        ax.set_ylim(min(pos[n][1] for n in pos) - .8,
                    max(pos[n][1] for n in pos) + .8)
        ax.axis("off")
        sm = plt.cm.ScalarMappable(norm=plt.Normalize(-limit, limit),
                                  cmap=cmap("div_RdBu_r"))
        cb = colorbar(fig, sm, ax, "Gene log2FC", fraction=.025, pad=.02)
        stats = {"genes": len(genes), "pathways": len(pathways), "edges": graph.number_of_edges()}
        required = ("Gene log2FC",)
    else:
        d = _check(df, ["source", "target", "weight"], ["weight"])
        if (d.weight < 0).any():
            raise ValueError("edge weights must be non-negative")
        d = (d.groupby(["source", "target", "group"] if "group" in d.columns
                       else ["source", "target"], as_index=False)["weight"].sum())
        graph = nx.Graph()
        for _, row in d.iterrows():
            graph.add_edge(str(row.source), str(row.target), weight=float(row.weight))
        pos = _network_layout(graph)
        fig, ax = _new(spec, d, width="double", height=spec.height_mm or 105,
                       min_height=75)
        degrees = dict(graph.degree())
        weights = [max(.5, float(row.weight) ** .5 * .35) for _, row in d.iterrows()]
        nx.draw_networkx_edges(graph, pos, ax=ax, width=weights, edge_color="#C8CED5",
                               alpha=.65)
        groups_by_node = {}
        if "group" in d:
            groups_by_node = (d.groupby("source")["group"].first().astype(str).to_dict())
        group_levels = _ordered_unique(groups_by_node.values())
        group_indices = {g: i for i, g in enumerate(group_levels)}
        for node in graph:
            color = (group_color(group_indices[groups_by_node[node]])
                     if node in groups_by_node else PALETTE["blue"])
            ax.scatter(*pos[node], s=80 + 35 * degrees[node], color=color,
                       edgecolor="white", linewidth=.6, zorder=3)
            x, y = pos[node]
            ax.text(x, y + .045, _wrap(node, 18), fontsize=7.5, ha="center",
                    va="bottom", color=INK)
        ax.margins(.18)
        ax.axis("off")
        stats = {"nodes": graph.number_of_nodes(), "edges": graph.number_of_edges(),
                 "layout": "deterministic spring", "weight": "shared genes or similarity as supplied"}
        required = ("Pathway",)
    _demo(fig, DEMO_NOTE if demo else "Network summary · edges require defined evidence")
    style_all(fig, kind="network")
    return fig, d, required, stats


# ---------------------------------------------------------------------------
# WGCNA, mutation matrices and genomic tracks
# ---------------------------------------------------------------------------

def draw_wgcna_dendrogram(spec, df, rng, demo):
    d = _check(df, ["gene", "distance", "module"], ["distance"])
    numeric_expr = [c for c in d.columns if c.lower().startswith("expr") and
                    pd.api.types.is_numeric_dtype(d[c])]
    if len(numeric_expr) >= 2:
        values = d[numeric_expr].apply(pd.to_numeric, errors="raise").to_numpy(float)
        basis = f"{len(numeric_expr)} expression columns"
    else:
        values = d[["distance"]].to_numpy(float)
        basis = "supplied distance as one clustering feature"
    if len(d) < 3:
        raise ValueError("dendrogram requires at least three genes")
    if not np.isfinite(values).all():
        raise ValueError("clustering values must be finite")
    z = linkage(pdist(values), method="average")
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 120)
    dend = dendrogram(z, ax=ax, labels=d.gene.astype(str).tolist(),
                      leaf_rotation=90, leaf_font_size=8, color_threshold=None,
                      above_threshold_color=GREY)
    order = dend["leaves"]
    modules = d.module.astype(str).tolist()
    unique_modules = _ordered_unique(d.module)
    module_colors = {m: group_color(i) for i, m in enumerate(unique_modules)}
    for x, idx in enumerate(order):
        ax.add_patch(Rectangle((x * 10 + 1, -0.075), 8, .045,
                               transform=ax.get_xaxis_transform(),
                               facecolor=module_colors[modules[idx]],
                               edgecolor="none", clip_on=False))
    ax.set(xlabel="Gene (module colour bar below labels)", ylabel="Distance")
    ax.tick_params(axis="x", pad=12)
    handles = [Rectangle((0, 0), 1, 1, fc=module_colors[m], label=m)
               for m in unique_modules]
    ax.legend(handles=handles, ncol=min(6, len(handles)), loc="upper center",
              bbox_to_anchor=(.5, 1.08), frameon=False, fontsize=8)
    _demo(ax, DEMO_NOTE if demo else f"Average-linkage clustering; basis: {basis}")
    style_all(fig, kind="tree")
    stats = {"genes": len(d), "modules": len(unique_modules), "linkage": "average",
             "basis": basis}
    return fig, d, ("Distance", "Gene"), stats


def draw_module_trait(spec, df, rng, demo):
    d = _check(df, ["module", "trait", "correlation", "pvalue"],
               ["correlation", "pvalue"])
    corr = d.pivot_table(index="module", columns="trait", values="correlation",
                         aggfunc="mean")
    pval = d.pivot_table(index="module", columns="trait", values="pvalue",
                         aggfunc="min")
    corr = corr.loc[_ordered_unique(d.module), _ordered_unique(d.trait)]
    pval = pval.reindex_like(corr)
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 100,
                   colorbar=True)
    im = _heatmap(ax, corr, ramp="div_RdBu_r", vmin=-1, vmax=1, annotate=False)
    for i in range(corr.shape[0]):
        for j in range(corr.shape[1]):
            r = corr.iloc[i, j]
            p = pval.iloc[i, j]
            if np.isfinite(r):
                color = "white" if abs(r) > .58 else INK
                ptxt = f"\np={p:.1e}" if np.isfinite(p) else ""
                ax.text(j, i, f"{r:.2f}{ptxt}", ha="center", va="center",
                        fontsize=6.5, color=color)
    cb = colorbar(fig, im, ax, "Module–trait correlation (r)")
    _demo(fig, DEMO_NOTE if demo else "Module–trait associations; P values unadjusted unless supplied")
    style_all(fig, kind="heatmap")
    stats = {"modules": corr.shape[0], "traits": corr.shape[1],
             "pvalue_rule": "minimum P for duplicate module/trait rows",
             "multiple_testing_adjusted": False}
    return fig, d, ("Module–trait correlation",), stats


def draw_eigengene(spec, df, rng, demo):
    d = _check(df, ["sample", "condition", "eigengene"], ["eigengene"])
    fig, ax = _new(spec, d, width="double", min_height=65)
    conditions = _ordered_unique(d.condition)
    colors = {c: group_color(i) for i, c in enumerate(conditions)}
    x = np.arange(len(d))
    for condition in conditions:
        mask = d.condition.astype(str).to_numpy() == condition
        idx = np.where(mask)[0]
        ax.plot(idx, d.eigengene.to_numpy(float)[idx], marker="o", ms=4,
                lw=1.1, color=colors[condition], label=condition)
    ax.axhline(0, color=GREY, lw=.55, ls="--")
    ax.set_xticks(x, d["sample"].astype(str))
    if len(d) > 12:
        for label in ax.get_xticklabels()[::2]:
            label.set_visible(False)
    ax.set(xlabel="Sample (input order)", ylabel="Module eigengene (first PC)")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    _legend(ax, ncol=min(4, len(conditions)))
    _demo(ax, DEMO_NOTE if demo else "Eigengene profile; no group effect test implied")
    style_all(fig, kind="line")
    stats = {"samples": len(d), "conditions": len(conditions),
             "unit": "first principal component as supplied"}
    return fig, d, ("Module eigengene", "Sample"), stats


_MUTATION_COLORS = {
    "missense": PALETTE["blue"], "truncating": INK, "nonsense": INK,
    "frameshift": INK, "amplification": PALETTE["red"],
    "deletion": PALETTE["light_blue"], "fusion": PALETTE["purple"],
    "none": "#F0F2F4", "silent": "#B8C0C8",
}


def draw_oncoprint(spec, df, rng, demo):
    # Registry uses the general event name; the renderer historically called
    # it variant. Accept both, with explicit variant taking precedence only
    # when event is absent.
    if "variant" not in df.columns and "event" in df.columns:
        df = df.rename(columns={"event": "variant"})
    required = ["gene", "sample", "variant"]
    d = _check(df, required)
    genes = _ordered_unique(d.gene)
    samples = _ordered_unique(d["sample"])
    variants = _ordered_unique(d.variant)
    matrix = d.pivot_table(index="gene", columns="sample", values="variant",
                           aggfunc="first")
    matrix = matrix.reindex(index=genes, columns=samples).fillna("none")
    clinical = []
    for col in ["response", "stage", "condition"]:
        if col in d.columns:
            mapping = d.drop_duplicates("sample").set_index("sample")[col].astype(str)
            if mapping.reindex(samples).notna().any():
                clinical.append((col, mapping.reindex(samples).fillna("NA")))
    height = max(spec.height_mm or 135, 24 + len(genes) * 6 + len(clinical) * 8)
    fig = plt.figure(figsize=((183 if spec.width == "double" else 120) / 25.4,
                             height / 25.4), constrained_layout=True)
    from nature_style import SizeSpec
    fig._chart_size = SizeSpec(183 if spec.width == "double" else 120,
                               height, "double" if spec.width == "double" else "single")
    gs = fig.add_gridspec(2, 2, width_ratios=[4.6, 1.05],
                          height_ratios=[max(.35, len(clinical) * .28), 5],
                          hspace=.05, wspace=.04)
    track_ax = fig.add_subplot(gs[0, 0])
    ax = fig.add_subplot(gs[1, 0])
    freq_ax = fig.add_subplot(gs[1, 1])
    empty = fig.add_subplot(gs[0, 1])
    empty.axis("off")
    for row, (name, values) in enumerate(clinical):
        cats = _ordered_unique(values)
        cmap_cat = {c: group_color(i) for i, c in enumerate(cats)}
        for j, sample in enumerate(samples):
            track_ax.add_patch(Rectangle((j, row), .92, .76,
                                         facecolor=cmap_cat[values.iloc[j]],
                                         edgecolor="white", lw=.25))
    track_ax.set_xlim(0, len(samples))
    track_ax.set_ylim(len(clinical), 0)
    track_ax.set_yticks(np.arange(len(clinical)) + .38,
                        [c[0] for c in clinical])
    track_ax.set_xticks([])
    for spine in track_ax.spines.values():
        spine.set_visible(False)
    track_ax.tick_params(axis="y", length=0, labelsize=7)
    for i, gene in enumerate(genes):
        for j, sample in enumerate(samples):
            event = str(matrix.loc[gene, sample])
            color = _MUTATION_COLORS.get(event, group_color(
                variants.index(event) % 10 if event in variants else i % 10))
            ax.add_patch(Rectangle((j, i), .90, .84, facecolor=color,
                                   edgecolor="white", lw=.25))
    ax.set_xlim(0, len(samples))
    ax.set_ylim(len(genes), 0)
    ax.set_yticks(np.arange(len(genes)) + .42, [_wrap(g, 24) for g in genes])
    ax.set_xticks([])
    ax.set_xlabel(f"Samples (n={len(samples)})")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    altered = (matrix.to_numpy() != "none") & (matrix.to_numpy() != "WT")
    frequencies = altered.mean(axis=1) * 100
    y = np.arange(len(genes)) + .42
    freq_ax.barh(y, frequencies, height=.58, color=PALETTE["blue"])
    freq_ax.set_ylim(len(genes), 0)
    freq_ax.set_xlim(0, 108)
    freq_ax.set_yticks([])
    freq_ax.set_xlabel("Altered (%)")
    freq_ax.grid(axis="x", color="#E6E9ED", lw=.4)
    for yi, value in zip(y, frequencies):
        freq_ax.text(min(value + 2, 100), yi, f"{value:.0f}%", va="center",
                     fontsize=6.5, color=INK)
    present_variants = [v for v in variants if v not in {"none", "WT"}]
    handles = [Rectangle((0, 0), 1, 1, fc=_MUTATION_COLORS.get(v, PALETTE["purple"]),
                         label=v) for v in present_variants]
    if handles:
        fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.52, .945),
                   ncol=min(5, len(handles)), frameon=False, fontsize=8)
    fig.text(.52, .982, "OncoPrint + clinical tracks", ha="center", va="top",
             fontsize=12, color=INK)
    _demo(fig, DEMO_NOTE if demo else "OncoPrint · alteration definitions must be supplied")
    fig.get_layout_engine().set(rect=(0, 0, 1, .855))
    style_all(fig, kind="none")
    freq_ax.set_xlabel("Altered (%)")
    stats = {"genes": len(genes), "samples": len(samples),
             "clinical_tracks": [c[0] for c in clinical],
             "missing_variant_cells": "filled as none only when absent from long table",
             "frequencies": {g: float(f) for g, f in zip(genes, frequencies)}}
    return fig, d, ("OncoPrint", "Altered (%)", "Samples"), stats


def draw_mutation_lollipop(spec, df, rng, demo):
    d = _check(df, ["position", "count", "variant", "domain"],
               ["position", "count"])
    if (d.position < 0).any() or (d["count"] < 0).any():
        raise ValueError("position and count must be non-negative")
    fig, ax = _new(spec, d, width="double", min_height=68)
    pmax = float(d.position.max())
    if {"domain_start", "domain_end"}.issubset(d.columns):
        domains = d.drop_duplicates("domain")
        for i, (_, row) in enumerate(domains.iterrows()):
            start = float(row.domain_start)
            end = float(row.domain_end)
            ax.add_patch(Rectangle((start, -.55), end - start, .32,
                                   facecolor=group_color(i), alpha=.22,
                                   edgecolor=group_color(i), lw=.5))
            ax.text((start + end) / 2, -.39, str(row.domain), ha="center",
                    va="center", fontsize=7, color=INK)
    else:
        ax.text(.01, .96, "Domain coordinates absent; variant colours and domain labels retained",
                transform=ax.transAxes, fontsize=6.5, color=GREY, va="top")
    variants = _ordered_unique(d.variant)
    colors = {v: _MUTATION_COLORS.get(v, group_color(i)) for i, v in enumerate(variants)}
    for _, row in d.iterrows():
        ax.plot([row.position, row.position], [0, row["count"]], color="#AAB4BF", lw=.8)
        ax.scatter(row.position, row["count"], s=24 + row["count"] * 3,
                   color=colors[str(row.variant)], edgecolor="white", linewidth=.4,
                   zorder=3)
    ax.axhline(0, color=INK, lw=.8)
    ax.set(xlabel="Protein position (amino acid)", ylabel="Mutation count",
           xlim=(-pmax * .03, pmax * 1.03))
    handles = [Rectangle((0, 0), 1, 1, fc=colors[v], label=v) for v in variants]
    ax.legend(handles=handles, ncol=min(4, len(handles)), loc="upper center",
              bbox_to_anchor=(.5, 1.09), frameon=False, fontsize=8)
    _demo(ax, DEMO_NOTE if demo else "Mutation positions and counts as supplied")
    style_all(fig, kind="lollipop")
    stats = {"variants": len(d), "domains": _ordered_unique(d.domain),
             "domain_coordinates": bool({"domain_start", "domain_end"}.issubset(d.columns))}
    return fig, d, ("Protein position", "Mutation count"), stats


def _genome_offsets(frame, chrom_col="chrom", end_col="end"):
    chromosomes = _natural_chromosomes(frame[chrom_col])
    offsets, centers = {}, []
    offset = 0.0
    for chrom in chromosomes:
        sub = frame[frame[chrom_col].astype(str) == chrom]
        length = max(float(sub[end_col].max()), 1.0)
        offsets[chrom] = offset
        centers.append((chrom, offset + length / 2))
        offset += length * 1.06
    return offsets, centers, offset


def draw_cnv(spec, df, rng, demo):
    d = _check(df, ["chrom", "start", "end", "log2_ratio", "sample"],
               ["start", "end", "log2_ratio"])
    if (d.end < d.start).any():
        raise ValueError("CNV segment end precedes start")
    offsets, centers, total = _genome_offsets(d)
    x0 = np.array([offsets[str(c)] + s for c, s in zip(d.chrom, d.start)])
    x1 = np.array([offsets[str(c)] + e for c, e in zip(d.chrom, d.end)])
    samples = _ordered_unique(d["sample"])
    ymap = {s: i for i, s in enumerate(samples)}
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 120,
                   colorbar=True)
    norm = mpl.colors.TwoSlopeNorm(vmin=-2, vcenter=0, vmax=2)
    cmap_div = cmap("div_RdBu_r")
    for xa, xb, (_, row) in zip(x0, x1, d.iterrows()):
        y = ymap[str(row["sample"])]
        ax.add_patch(Rectangle((xa, y - .30), max(xb - xa, total * .0008), .60,
                               facecolor=cmap_div(norm(np.clip(row.log2_ratio, -2, 2))),
                               edgecolor="none"))
    for chrom, center in centers:
        ax.axvline(offsets[chrom], color="#E6E9ED", lw=.45, zorder=0)
    ax.set_xlim(0, total)
    ax.set_ylim(len(samples) - .55, -.55)
    ax.set_yticks(np.arange(len(samples)), samples)
    ax.set_xticks([c for _, c in centers], [c for c, _ in centers])
    ax.set(xlabel="Genomic position (concatenated chromosomes)", ylabel="Sample")
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap_div)
    colorbar(fig, sm, ax, "log2 copy-number ratio")
    _demo(ax, DEMO_NOTE if demo else "CNV segments · threshold and purity not inferred")
    style_all(fig, kind="genomic_track")
    stats = {"segments": len(d), "samples": len(samples), "chromosomes": len(centers),
             "colour_scale": "centered at 0, clipped to [-2, 2]"}
    return fig, d, ("Genomic position", "log2 copy-number ratio"), stats


def draw_coverage(spec, df, rng, demo):
    d = _check(df, ["position", "coverage", "sample"], ["position", "coverage"])
    if (d.coverage < 0).any():
        raise ValueError("coverage must be non-negative")
    samples = _ordered_unique(d["sample"])
    has_gene = {"gene_start", "gene_end"}.issubset(d.columns) and d[["gene_start", "gene_end"]].notna().any().any()
    nrows = len(samples) + int(has_gene)
    height = max(spec.height_mm or 90, len(samples) * 27 + (20 if has_gene else 10))
    fig, axes = _new(spec, d, nrows=nrows, ncols=1, height=height,
                     gridspec_kw={"height_ratios": [2.2] * len(samples) +
                                                    ([.65] if has_gene else [])})
    axes = np.atleast_1d(axes).ravel()
    xmin, xmax = float(d.position.min()), float(d.position.max())
    for i, sample in enumerate(samples):
        ax = axes[i]
        sub = d[d["sample"].astype(str) == sample].sort_values("position")
        ax.fill_between(sub.position, sub.coverage, color=group_color(i),
                        alpha=.35, lw=0)
        ax.plot(sub.position, sub.coverage, color=group_color(i), lw=.75)
        ax.set_xlim(xmin, xmax)
        ax.set_ylabel(sample, fontsize=8)
        ax.set_xticks([])
        ax.grid(axis="y", color="#EDF0F2", lw=.4)
        if i == 0:
            ax.set_title("Coverage tracks", fontsize=12)
    if has_gene:
        ax = axes[-1]
        gene_rows = d.dropna(subset=["gene_start", "gene_end"])
        start = float(gene_rows.gene_start.iloc[0])
        end = float(gene_rows.gene_end.iloc[0])
        gene = str(gene_rows.get("gene", pd.Series(["Gene"])).iloc[0])
        ax.plot([start, end], [0, 0], color=INK, lw=1.0)
        for frac in np.linspace(.1, .9, 5):
            x = start + (end - start) * frac
            ax.scatter(x, 0, marker=">", s=14, color=INK)
        ax.add_patch(Rectangle((start, -.18), end - start, .36,
                               facecolor=PALETTE["blue"], alpha=.25,
                               edgecolor=PALETTE["blue"], lw=.5))
        ax.text((start + end) / 2, .35, gene, ha="center", va="bottom", fontsize=8)
        ax.set_ylim(-.8, .9)
        ax.set_yticks([])
        ax.set_xlim(xmin, xmax)
        ax.set_xlabel("Genomic position (bp)")
        for spine in ["left", "top", "right"]:
            ax.spines[spine].set_visible(False)
    else:
        axes[-1].set_xlabel("Genomic position (bp)")
    _demo(fig, DEMO_NOTE if demo else "Coverage and optional supplied gene model")
    fig.get_layout_engine().set(rect=(0, 0, 1, .91))
    style_all(fig, kind="genomic_track")
    stats = {"samples": len(samples), "positions": len(d), "gene_model": bool(has_gene)}
    return fig, d, ("Coverage", "Genomic position"), stats


# ---------------------------------------------------------------------------
# Circular phylogeny, ideograms and synteny
# ---------------------------------------------------------------------------

def _radial_tree(d):
    edges = d[["parent", "child", "length"]].copy()
    edges["parent"] = edges.parent.astype(str)
    edges["child"] = edges.child.astype(str)
    children = {}
    parent = {}
    length = {}
    for _, row in edges.iterrows():
        children.setdefault(row.parent, []).append(row.child)
        parent[row.child] = row.parent
        length[row.child] = float(row.length)
    roots = [p for p in children if p not in parent]
    if len(roots) != 1:
        # A forest is rendered under one virtual root without adding data.
        root = "__virtual_root__"
        for r in roots:
            children.setdefault(root, []).append(r)
            parent.setdefault(r, root)
            length.setdefault(r, 0.0)
    else:
        root = roots[0]
    leaf_order = []

    def walk_leaves(node):
        if node not in children:
            leaf_order.append(node)
        else:
            for child in children[node]:
                walk_leaves(child)
    walk_leaves(root)
    n = max(1, len(leaf_order))
    angle = {leaf: 2 * np.pi * (i + .5) / n - np.pi / 2
             for i, leaf in enumerate(leaf_order)}
    radius = {root: 0.0}

    def walk(node):
        if node not in children:
            return angle[node]
        child_angles = [walk(c) for c in children[node]]
        # Unwrap angles near the -pi/2 branch cut.
        arr = np.asarray(child_angles)
        if np.ptp(arr) > np.pi:
            arr = arr.copy()
            arr[arr < 0] += 2 * np.pi
        angle[node] = float(np.mean(arr))
        return angle[node]

    def set_radius(node):
        for child in children.get(node, []):
            radius[child] = radius[node] + max(0.0, length.get(child, 1.0))
            set_radius(child)
    walk(root)
    set_radius(root)
    return root, children, angle, radius, leaf_order


def draw_circular_tree(spec, df, rng, demo):
    d = _check(df, ["parent", "child", "length"], ["length"])
    root, children, angle, radius, leaves = _radial_tree(d)
    track_cols = [c for c in d.columns if str(c).startswith("track")]
    # Only leaf rows carry track measurements in the long-edge contract.
    leaf_rows = d[d.child.astype(str).isin(leaves)].drop_duplicates("child").set_index("child")
    ntracks = min(3, len(track_cols))
    max_r = max(radius.values()) if radius else 1
    ring_start = max_r + .16 * max_r
    ring_gap = .13 * max_r
    label_r = ring_start + ntracks * ring_gap + .10 * max_r
    extent = label_r + .35 * max_r
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 180,
                   colorbar=ntracks > 0)
    ax.set_aspect("equal")
    for node, parent_node in [(c, p) for p, cs in children.items() for c in cs]:
        r0, r1 = radius[parent_node], radius[node]
        a = angle[node]
        ax.plot([r0 * np.cos(a), r1 * np.cos(a)],
                [r0 * np.sin(a), r1 * np.sin(a)], color="#7E8994", lw=.65)
        siblings = children[parent_node]
        aa = [angle[s] for s in siblings]
        if len(aa) > 1:
            amin, amax = min(aa), max(aa)
            if amax - amin > np.pi:
                aa2 = [a + 2 * np.pi if a < 0 else a for a in aa]
                amin, amax = min(aa2), max(aa2)
            theta = np.linspace(amin, amax, 40)
            ax.plot(r0 * np.cos(theta), r0 * np.sin(theta),
                    color="#7E8994", lw=.65)
    leaf_width = 2 * np.pi / max(1, len(leaves))
    for k, col in enumerate(track_cols[:ntracks]):
        vals = pd.to_numeric(leaf_rows[col], errors="coerce")
        vmin, vmax = float(vals.min()), float(vals.max())
        if not np.isfinite(vmin):
            vmin, vmax = 0, 1
        if vmin == vmax:
            vmax = vmin + 1
        norm = mpl.colors.Normalize(vmin=vmin, vmax=vmax)
        ramp = "div_RdBu_r" if (vmin < 0 < vmax) else "viridis"
        for leaf in leaves:
            if leaf not in vals.index or not np.isfinite(vals.get(leaf, np.nan)):
                continue
            a = angle[leaf]
            r0 = ring_start + k * ring_gap
            wedge = Wedge((0, 0), r0 + ring_gap * .82,
                          np.degrees(a - leaf_width * .38),
                          np.degrees(a + leaf_width * .38),
                          width=ring_gap * .70,
                          facecolor=cmap(ramp)(norm(vals[leaf])),
                          edgecolor="white", lw=.2)
            ax.add_patch(wedge)
        # Colorbar labels identify each concentric track without top collisions.
        sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap(ramp))
        colorbar(fig, sm, ax, str(col), fraction=.025, pad=.015)
    for leaf in leaves:
        a = angle[leaf]
        x, y = label_r * np.cos(a), label_r * np.sin(a)
        rotation = np.degrees(a)
        if np.pi / 2 < a % (2 * np.pi) < 3 * np.pi / 2:
            rotation += 180
            ha = "right"
        else:
            ha = "left"
        ax.text(x, y, _wrap(leaf, 16), fontsize=7, ha=ha, va="center",
                rotation=rotation, rotation_mode="anchor", color=INK)
    ax.set_xlim(-extent, extent)
    ax.set_ylim(-extent, extent)
    ax.axis("off")
    ax.set_title("Circular tree + heatmap tracks", fontsize=12, pad=10)
    fig.get_layout_engine().set(rect=(0, 0, 1, .91))
    _demo(fig, DEMO_NOTE if demo else "Circular hierarchy and supplied leaf tracks")
    style_all(fig, kind="tree")
    stats = {"leaves": len(leaves), "nodes": len(angle), "tracks": track_cols[:ntracks],
             "layout": "radial average leaf-angle hierarchy; lengths set radial depth"}
    return fig, d, ("Circular tree + heatmap tracks",), stats


def draw_circular_bar(spec, df, rng, demo):
    d = _check(df, ["category", "value"], ["value"])
    if (d.value < 0).any():
        raise ValueError("circular bar values must be non-negative")
    labels = d.category.astype(str).tolist()
    values = d.value.to_numpy(float)
    n = len(d)
    fig, ax = _new(spec, d, polar=True, min_height=85)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    width = 2 * np.pi / n * .76
    norm = mpl.colors.Normalize(vmin=0, vmax=max(float(values.max()), 1))
    bars = ax.bar(angles, values, width=width, bottom=0,
                  color=[cmap("viridis")(norm(v)) for v in values],
                  edgecolor="white", linewidth=.4, alpha=.9)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles, [_wrap(v, 12) for v in labels])
    ax.tick_params(axis="x", pad=7, labelsize=7)
    ax.set_ylim(0, max(values.max() * 1.18, 1))
    ax.set_ylabel("Value", labelpad=22)
    ax.set_xlabel("Category", labelpad=16)
    ax.grid(color="#E2E6EA", lw=.45)
    ax.spines["polar"].set_color("#AAB4BF")
    _demo(fig, DEMO_NOTE if demo else "Circular bars; radial length encodes value")
    style_all(fig, kind="polar")
    stats = {"categories": n, "zero_baseline": True, "max": float(values.max())}
    return fig, d, ("Value", "Category"), stats


def draw_ideogram(spec, df, rng, demo):
    d = _check(df, ["chrom", "start", "end", "band"], ["start", "end"])
    if (d.end < d.start).any():
        raise ValueError("band end precedes start")
    chromosomes = _natural_chromosomes(d.chrom)
    lengths = d.groupby("chrom")["end"].max()
    max_len = max(float(lengths.max()), 1)
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 135)
    band_colors = {"gneg": "#F7F8F9", "gpos25": "#D5D9DD", "gpos50": "#AAB2BA",
                   "gpos75": "#77818B", "gpos100": "#424B54", "acen": "#C86B63",
                   "gvar": "#8FB6C9", "stalk": "#8FB6C9"}
    xpos = {chrom: i * 1.5 for i, chrom in enumerate(chromosomes)}
    width = .58
    for chrom in chromosomes:
        sub = d[d.chrom.astype(str) == chrom].sort_values("start")
        x = xpos[chrom]
        for _, row in sub.iterrows():
            color = band_colors.get(str(row.band), "#DDE2E6")
            if str(row.band) == "acen":
                mid = (row.start + row.end) / 2
                poly = Polygon([(x - width / 2, row.start),
                                (x + width / 2, row.start),
                                (x + width * .16, mid),
                                (x + width / 2, row.end),
                                (x - width / 2, row.end),
                                (x - width * .16, mid)],
                               closed=True, facecolor=color, edgecolor="white", lw=.35)
                ax.add_patch(poly)
            else:
                ax.add_patch(Rectangle((x - width / 2, row.start), width,
                                       max(row.end - row.start, 1),
                                       facecolor=color, edgecolor="#8A949E", lw=.35))
        ax.text(x, -max_len * .035, chrom, ha="center", va="top", fontsize=8)
    if {"position", "feature"}.issubset(d.columns):
        loci = d.dropna(subset=["position"])
        for _, row in loci.iterrows():
            if not str(row.feature).strip():
                continue
            x = xpos[str(row.chrom)]
            y = float(row.position)
            ax.plot([x + width / 2, x + .55], [y, y], color=PALETTE["blue"], lw=.65)
            ax.text(x + .60, y, str(row.feature).strip(), fontsize=7,
                    va="center", ha="left", color=PALETTE["blue"])
    ax.set_xlim(-.8, len(chromosomes) * 1.5 + 1.2)
    ax.set_ylim(max_len * 1.06, -max_len * .08)
    ax.set_ylabel("Genomic coordinate (supplied units)")
    ax.set_xticks([])
    for side in ["top", "right", "bottom"]:
        ax.spines[side].set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, fc=band_colors[b], ec="#8A949E", lw=.3, label=b)
               for b in ["gneg", "gpos50", "gpos75", "acen"]]
    ax.legend(handles=handles, ncol=4, loc="upper center", bbox_to_anchor=(.5, 1.07),
              frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "Ideogram; band definitions and loci as supplied")
    fig.get_layout_engine().set(rect=(0, 0, 1, .90))
    style_all(fig, kind="genomic_track")
    stats = {"chromosomes": len(chromosomes), "bands": len(d),
             "coordinate_units": "as supplied; no bp-to-Mb conversion assumed"}
    return fig, d, ("Genomic coordinate",), stats


def draw_synteny(spec, df, rng, demo):
    d = _check(df, ["source_chrom", "source_start", "target_chrom", "target_start"],
               ["source_start", "target_start"])
    for prefix, chrom_col, end_candidates in [
            ("source", "source_chrom", ["source_end"]),
            ("target", "target_chrom", ["target_end"])]:
        if end_candidates[0] not in d:
            d[f"{prefix}_end"] = d[f"{prefix}_start"] + 1
        else:
            numeric(d, f"{prefix}_end")
    source_offsets, source_centers, source_total = _genome_offsets(
        d, "source_chrom", "source_end")
    target_offsets, target_centers, target_total = _genome_offsets(
        d, "target_chrom", "target_end")
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 120)
    def sx(row):
        return (source_offsets[str(row.source_chrom)] + row.source_start) / source_total
    def tx(row):
        return (target_offsets[str(row.target_chrom)] + row.target_start) / target_total
    for i, (_, row) in enumerate(d.iterrows()):
        x0, x1 = sx(row), tx(row)
        verts = [(x0, 1), (x0, .62), (x1, .38), (x1, 0)]
        codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4]
        ax.add_patch(PathPatch(MplPath(verts, codes), fill=False,
                               edgecolor=group_color(i % 10), lw=1.0, alpha=.55))
    for y, centers, total, title in [(1, source_centers, source_total, "Source genome"),
                                     (0, target_centers, target_total, "Target genome")]:
        frame = d.source_chrom if y == 1 else d.target_chrom
        end_col = "source_end" if y == 1 else "target_end"
        for chrom, center in centers:
            x0 = (source_offsets if y == 1 else target_offsets)[chrom] / total
            x1 = x0 + float(d.loc[frame.astype(str) == chrom, end_col].max()) / total
            x = center / total
            ax.plot([x0, x1], [y, y], lw=7, solid_capstyle="butt",
                    color=group_color(_natural_chromosomes(frame).index(chrom) % 10))
            ax.text(x, y + (.07 if y == 1 else -.07), chrom, ha="center",
                    va="bottom" if y == 1 else "top", fontsize=8)
        ax.text(-.02, y, title, ha="right", va="center", fontsize=10)
    ax.set_xlim(-.14, 1.06)
    ax.set_ylim(-.25, 1.25)
    ax.axis("off")
    _demo(fig, DEMO_NOTE if demo else "Synteny arcs; intervals are not proof of orthology")
    style_all(fig, kind="genomic_track")
    stats = {"links": len(d), "source_chromosomes": len(source_centers),
             "target_chromosomes": len(target_centers),
             "coordinate_scaling": "each genome independently normalized to [0,1]"}
    return fig, d, ("Source genome", "Target genome"), stats


# ---------------------------------------------------------------------------
# Functional screens, expression matrices and composition
# ---------------------------------------------------------------------------

def draw_crispr(spec, df, rng, demo):
    d = _check(df, ["gene", "score", "pvalue"], ["score", "pvalue"])
    d = d.sort_values("score").reset_index(drop=True)
    d["rank"] = np.arange(1, len(d) + 1)
    fig, ax = _new(spec, d, width="double" if len(d) > 25 else "auto", min_height=68)
    colors = np.where(d.pvalue < .05, PALETTE["red"], "#AAB4BF")
    ax.vlines(d["rank"], 0, d.score, color="#D5DBE1", lw=.7)
    ax.scatter(d["rank"], d.score, s=16, c=colors, edgecolors="none")
    ax.axhline(0, color=INK, lw=.65)
    top = pd.concat([d.head(4), d.tail(2)]).drop_duplicates("rank")
    _greedy_labels(ax, top["rank"].to_numpy(), top.score.to_numpy(),
                   top.gene.astype(str), max_labels=len(top), fontsize=7)
    ax.set(xlabel="Gene rank (sorted by effect score)", ylabel="CRISPR effect score")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    _note(ax, "Red: supplied P < 0.05; no multiple-testing correction implied.", y=-.20)
    _demo(ax, DEMO_NOTE if demo else "Screen rank; validate hits independently")
    style_all(fig, kind="lollipop")
    stats = {"genes": len(d), "nominal_p_lt_0_05": int((d.pvalue < .05).sum()),
             "ranking": "ascending supplied score"}
    return fig, d, ("Gene rank", "CRISPR effect score"), stats


def _expression_matrix(d):
    d = _check(d, ["gene", "sample", "expression"], ["expression"])
    matrix = d.pivot_table(index="gene", columns="sample", values="expression",
                           aggfunc="mean")
    matrix = matrix.reindex(index=_ordered_unique(d.gene),
                            columns=_ordered_unique(d["sample"]))
    if matrix.isna().any().any():
        raise ValueError("expression matrix has missing gene/sample cells")
    row_order = _cluster_order(matrix, axis=0)
    col_order = _cluster_order(matrix, axis=1)
    return matrix.iloc[row_order, col_order]


def draw_deg_heatmap(spec, df, rng, demo):
    d = _check(df, ["gene", "sample", "expression", "condition"], ["expression"])
    matrix = _expression_matrix(d)
    conditions = (d.drop_duplicates("sample").set_index("sample")["condition"]
                  .astype(str).reindex(matrix.columns))
    cats = _ordered_unique(conditions)
    cat_colors = {c: group_color(i) for i, c in enumerate(cats)}
    height = max(spec.height_mm or 145, 30 + len(matrix) * 7)
    fig, axes = _new(spec, d, nrows=2, ncols=1, width="double", height=height,
                     colorbar=True, gridspec_kw={"height_ratios": [.35, 5]})
    track_ax, ax = axes
    for j, sample in enumerate(matrix.columns):
        track_ax.add_patch(Rectangle((j - .5, 0), 1, 1,
                                     facecolor=cat_colors[conditions.loc[sample]],
                                     edgecolor="white", lw=.25))
    track_ax.set_xlim(-.5, matrix.shape[1] - .5)
    track_ax.set_ylim(0, 1)
    track_ax.set_xticks([])
    track_ax.set_yticks([])
    for spine in track_ax.spines.values():
        spine.set_visible(False)
    values = matrix.to_numpy(float)
    limit = max(abs(float(np.nanmin(values))), abs(float(np.nanmax(values))), .1)
    im = _heatmap(ax, matrix, ramp="div_RdBu_r", vmin=-limit, vmax=limit)
    ax.set_xticklabels([_wrap(c, 12) for c in matrix.columns], rotation=90)
    ax.set_xlabel("Sample (hierarchical order)")
    ax.set_ylabel("Gene")
    cb = colorbar(fig, im, ax, "Expression (z-score or supplied scale)")
    handles = [Rectangle((0, 0), 1, 1, fc=cat_colors[c], label=c) for c in cats]
    track_ax.legend(handles=handles, ncol=min(4, len(handles)), loc="lower center",
                    bbox_to_anchor=(.5, 1.0), frameon=False, fontsize=8)
    _demo(fig, DEMO_NOTE if demo else "DEG matrix; values are not re-normalized")
    style_all(fig, kind="heatmap")
    stats = {"genes": matrix.shape[0], "samples": matrix.shape[1],
             "clustering": "average linkage on Euclidean distances",
             "expression_scale": "as supplied; z-scoring not applied"}
    return fig, d, ("Expression", "Sample", "Gene"), stats


def draw_sample_correlation(spec, df, rng, demo):
    d = _check(df, ["sample1", "sample2", "correlation"], ["correlation"])
    if (d.correlation < -1).any() or (d.correlation > 1).any():
        raise ValueError("correlation must be within [-1, 1]")
    names = _ordered_unique(pd.concat([d.sample1, d.sample2]))
    matrix = pd.DataFrame(np.eye(len(names)), index=names, columns=names, dtype=float)
    matrix.loc[:, :] = np.nan
    np.fill_diagonal(matrix.values, 1.0)
    for _, row in d.iterrows():
        a, b, value = str(row.sample1), str(row.sample2), float(row.correlation)
        matrix.loc[a, b] = value
        matrix.loc[b, a] = value
    if matrix.isna().any().any():
        missing = int(matrix.isna().sum().sum())
        raise ValueError(f"sample correlation requires all pairs; missing {missing} matrix cells")
    if len(names) >= 3:
        z = linkage(pdist(matrix.to_numpy(float)), method="average")
        order = dendrogram(z, no_plot=True)["leaves"]
    else:
        z = None
        order = list(range(len(names)))
    matrix = matrix.iloc[order, order]
    n = len(names)
    height = max(spec.height_mm or 135, 70 + n * 5)
    fig, axes = _new(spec, d, nrows=2, ncols=1, width="double", height=height,
                     colorbar=True, gridspec_kw={"height_ratios": [1.1, 4]})
    tree_ax, ax = axes
    if z is not None:
        dend = dendrogram(z, ax=tree_ax, no_labels=True, color_threshold=None,
                          above_threshold_color=GREY)
        tree_ax.set_xlim(0, n * 10)
    tree_ax.axis("off")
    im = ax.imshow(matrix.to_numpy(float), cmap=cmap("div_RdBu_r"), vmin=-1, vmax=1,
                   extent=(0, n * 10, n * 10, 0), aspect="auto")
    centers = np.arange(n) * 10 + 5
    ax.set_xticks(centers, [_wrap(c, 12) for c in matrix.columns], rotation=90)
    ax.set_yticks(centers, [_wrap(c, 18) for c in matrix.index])
    ax.set_xlabel("Sample")
    ax.set_ylabel("Sample")
    cb = colorbar(fig, im, ax, "Pearson correlation (as supplied)")
    tree_ax.set_title("Sample correlation + clustering", fontsize=10, pad=4)
    _demo(fig, DEMO_NOTE if demo else "Sample similarity and average-linkage clustering")
    style_all(fig, kind="heatmap")
    tree_ax.axis("off")
    stats = {"samples": n, "entries": len(d), "linkage": "average",
             "symmetry": "each supplied pair mirrored; diagonal=1; all pairs required"}
    return fig, d, ("Sample correlation + clustering", "Pearson correlation"), stats


def draw_gsea_ridge(spec, df, rng, demo):
    d = _check(df, ["pathway", "rank"], ["rank"])
    pathways = _ordered_unique(d.pathway)
    fig, ax = _new(spec, d, n_items=len(pathways), row_mm=10, min_height=75)
    xmin, xmax = float(d["rank"].min()), float(d["rank"].max())
    if xmax <= xmin:
        xmin, xmax = xmin - .5, xmax + .5
    grid = np.linspace(xmin, xmax, 400)
    offsets = np.arange(len(pathways))[::-1]
    for i, (pathway, offset) in enumerate(zip(pathways, offsets)):
        values = d.loc[d.pathway.astype(str) == pathway, "rank"].to_numpy(float)
        if len(values) >= 3 and np.std(values) > 1e-9:
            try:
                density = st.gaussian_kde(values)(grid)
            except Exception:
                density = np.histogram(values, bins=40, range=(xmin, xmax),
                                       density=True)[0]
                density = np.interp(grid, np.linspace(xmin, xmax, 40), density)
        else:
            hist, edges = np.histogram(values, bins=20, range=(xmin, xmax), density=True)
            centers = (edges[:-1] + edges[1:]) / 2
            density = np.interp(grid, centers, hist, left=0, right=0)
        scale = .78 / max(float(density.max()), 1e-12)
        scaled = density * scale
        color = group_color(i)
        ax.fill_between(grid, offset, offset + scaled, color=color, alpha=.38, lw=0)
        ax.plot(grid, offset + scaled, color=color, lw=.8)
        ax.axhline(offset, color="#E6E9ED", lw=.4, zorder=0)
        median = float(np.median(values))
        ax.plot([median, median], [offset, offset + .62], color=INK, lw=.55,
                ls="--", alpha=.65)
    ax.set_yticks(offsets, [_wrap(p, 30) for p in pathways])
    ax.set(xlabel="Rank in ordered gene list", ylabel="Pathway",
           xlim=(xmin, xmax))
    _demo(ax, DEMO_NOTE if demo else "Ridge shows supplied rank distributions; dashed line=median")
    style_all(fig, kind="density")
    stats = {"pathways": len(pathways), "density": "Gaussian KDE, histogram fallback",
             "median_lines": True}
    return fig, d, ("Rank in ordered gene list", "Pathway"), stats


def draw_deconvolution(spec, df, rng, demo):
    d = _check(df, ["sample", "cell_type", "fraction"], ["fraction"])
    if (d.fraction < 0).any():
        raise ValueError("fractions must be non-negative")
    samples = _ordered_unique(d["sample"])
    cells = _ordered_unique(d.cell_type)
    totals = d.groupby("sample")["fraction"].sum().reindex(samples)
    fig, ax = _new(spec, d, width="double", height=spec.height_mm or 100)
    x = np.arange(len(samples))
    bottom = np.zeros(len(samples))
    for i, cell in enumerate(cells):
        sub = d[d.cell_type.astype(str) == cell]
        values = (sub.groupby("sample")["fraction"].sum()
                  .reindex(samples).fillna(0).to_numpy())
        ax.bar(x, values, bottom=bottom, width=.76, color=group_color(i),
               label=cell, edgecolor="white", linewidth=.35)
        bottom += values
    ax.set_xticks(x, samples, rotation=90 if len(samples) > 6 else 0)
    ax.set(xlabel="Sample", ylabel="Estimated cell fraction",
           ylim=(0, max(1.02, float(totals.max()) * 1.08)))
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    _legend(ax, ncol=min(4, len(cells)), bbox=(.5, 1.09))
    _note(ax, "Fractions plotted as supplied; no renormalization or uncertainty interval inferred.", y=-.24)
    _demo(ax, DEMO_NOTE if demo else "Deconvolution estimates · not measured cell abundance")
    style_all(fig, kind="stacked_bar")
    stats = {"samples": len(samples), "cell_types": len(cells),
             "sample_sum_min": float(totals.min()), "sample_sum_max": float(totals.max()),
             "renormalized": False, "uncertainty_computed": False}
    return fig, d, ("Estimated cell fraction", "Sample"), stats


def draw_communication(spec, df, rng, demo):
    d = _check(df, ["sender", "receiver", "score"], ["score"])
    matrix = d.pivot_table(index="sender", columns="receiver", values="score",
                           aggfunc="mean")
    matrix = matrix.reindex(index=_ordered_unique(d.sender),
                            columns=_ordered_unique(d.receiver))
    fig, ax = _new(spec, d, width="double" if matrix.shape[1] > 5 else "auto",
                   colorbar=True, min_height=65)
    im = _heatmap(ax, matrix, ramp="viridis", annotate=matrix.size <= 64,
                  fmt="{:.2f}")
    ax.set_xlabel("Receiver cell group")
    ax.set_ylabel("Sender cell group")
    cb = colorbar(fig, im, ax, "Aggregated communication score")
    _demo(fig, DEMO_NOTE if demo else "Communication score · not proof of ligand-receptor signaling")
    style_all(fig, kind="heatmap")
    stats = {"senders": matrix.shape[0], "receivers": matrix.shape[1],
             "duplicate_rule": "mean score", "score_units": "as supplied"}
    return fig, d, ("Aggregated communication score", "Sender", "Receiver"), stats


# ---------------------------------------------------------------------------
# Registry entry point
# ---------------------------------------------------------------------------

def _draw_venn_two(spec, d, rng, demo):
    return draw_venn(spec, d, rng, demo, three=False)


def _draw_venn_three(spec, d, rng, demo):
    return draw_venn(spec, d, rng, demo, three=True)


def _draw_network(spec, d, rng, demo):
    return draw_enrichment_network(spec, d, rng, demo, cnet=False)


def _draw_cnet(spec, d, rng, demo):
    return draw_enrichment_network(spec, d, rng, demo, cnet=True)


def _draw_circos(spec, d, rng, demo):
    return draw_chord(spec, d, rng, demo, genomic=True)


_RENDERERS = {
    136: draw_survival_risk,
    137: draw_survival_faceted,
    138: draw_cumulative_incidence,
    139: draw_cox_forest,
    140: draw_swimmer,
    141: draw_spider,
    142: draw_waterfall,
    143: draw_sankey,
    144: draw_sankey,
    145: draw_parallel_sets,
    146: draw_chord,
    147: _draw_circos,
    148: draw_membership,
    149: _draw_venn_two,
    150: _draw_venn_three,
    151: draw_set_similarity,
    152: draw_volcano_faceted,
    153: draw_ma,
    154: draw_volcano_labeled,
    155: draw_volcano_enrichment,
    156: draw_manhattan,
    157: draw_qq,
    158: draw_enrichment_dot,
    159: draw_enrichment_bar,
    160: draw_gsea,
    161: _draw_network,
    162: _draw_cnet,
    163: _draw_network,
    164: draw_wgcna_dendrogram,
    165: draw_module_trait,
    166: draw_eigengene,
    167: draw_oncoprint,
    168: draw_mutation_lollipop,
    169: draw_cnv,
    170: draw_coverage,
    171: draw_circular_tree,
    172: draw_circular_bar,
    173: draw_ideogram,
    174: draw_synteny,
    175: draw_crispr,
    176: draw_deg_heatmap,
    177: draw_sample_correlation,
    178: draw_gsea_ridge,
    179: draw_deconvolution,
    180: draw_communication,
}


def draw(spec, df=None):
    """Draw chart ``spec.number`` and return ``(fig, source, text, stats)``."""
    number = int(spec.number)
    if number not in _RENDERERS:
        raise KeyError(f"chart_extra_c handles 136-180, not {number}")
    demo = df is None
    rng = np.random.default_rng(20261205 + number)
    if demo:
        df = _demo_data(number, rng)
    fig, source_df, required_text, stats = _RENDERERS[number](spec, df, rng, demo)
    stats = dict(stats or {})
    stats["demo"] = bool(demo)
    stats["clinical_not_validated"] = True
    stats["chart_id"] = f"{number:03d}"
    if demo:
        required_text = tuple(required_text) + (DEMO_NOTE,)
    # Keep physical sizing explicit for custom GridSpec figures as well.
    if not hasattr(fig, "_chart_size"):
        from nature_style import SizeSpec
        fig._chart_size = SizeSpec(round(fig.get_figwidth() * 25.4, 2),
                                   round(fig.get_figheight() * 25.4, 2), "custom")
    return fig, source_df, required_text, _plain(stats)

