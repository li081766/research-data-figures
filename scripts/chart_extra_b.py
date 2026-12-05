"""Registry renderers for charts 091-135.

Every public ``draw(spec, df=None)`` returns ``(fig, source, required_text,
statistics)``.  DEMO tables are deterministic and explicitly marked; supplied
tables are validated against their canonical contract and never replaced by
synthetic observations.
"""
from __future__ import annotations

import math
import re
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize, TwoSlopeNorm
from matplotlib.patches import Polygon, Rectangle
from scipy.cluster.hierarchy import dendrogram, leaves_list, linkage
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import (auc, average_precision_score,
                             precision_recall_curve, roc_curve)

from chart_common import (cmap, colorbar, colors_for, demo_tag, legend,
                          new_figure, numeric, require_columns, style_all)
from nature_style import PALETTE, pca_confidence_ellipse
from palettes import group_color

SEED_BASE = 20261205


# ---------------------------------------------------------------------------
# Data and layout helpers
# ---------------------------------------------------------------------------

def _rng(spec):
    return np.random.default_rng(SEED_BASE + int(spec.number))


def _wrap(value, width=22):
    return textwrap.fill(str(value), width=width, break_long_words=False,
                         break_on_hyphens=False)


def _clean_df(df, required, numeric_cols=()):
    df = df.copy()
    if df.empty:
        raise ValueError("Input table has no rows")
    require_columns(df, *required)
    if numeric_cols:
        numeric(df, *numeric_cols)
        arr = df[list(numeric_cols)].to_numpy(float)
        if not np.isfinite(arr).all():
            raise ValueError("Required numeric columns contain missing or infinite values")
    for col in required:
        if col not in numeric_cols and df[col].isna().any():
            raise ValueError(f"Required categorical column {col!r} contains missing values")
    return df


def _demo_matrix(rng, n_features=12, n_samples=10):
    features = [f"Feature {i + 1:02d}" for i in range(n_features)]
    samples = [f"Sample {i + 1:02d}" for i in range(n_samples)]
    latent = rng.normal(0, 1, n_samples)
    values = rng.normal(0, .65, (n_features, n_samples))
    values[:4] += latent * 1.25
    values[4:8] -= latent * .9
    return pd.DataFrame(values, index=features, columns=samples)


def _wide_matrix(df, *, observations=False, min_cols=2):
    """Return a numeric matrix and preserve a unique label column if present."""
    if df is None:
        mat = _demo_matrix(np.random.default_rng(SEED_BASE + 991))
        return mat.T if observations else mat

    if {"feature", "sample", "value"}.issubset(df.columns):
        work = _clean_df(df, ["feature", "sample", "value"], ["value"])
        mat = work.pivot_table(index="feature", columns="sample", values="value",
                               aggfunc="mean")
    elif {"row", "col", "value"}.issubset(df.columns):
        work = _clean_df(df, ["row", "col", "value"], ["value"])
        mat = work.pivot_table(index="row", columns="col", values="value",
                               aggfunc="mean")
    else:
        work = df.copy()
        numeric_cols = list(work.select_dtypes(include=np.number).columns)
        if not numeric_cols:
            raise ValueError("Wide matrix needs at least one numeric column")
        numeric(work, *numeric_cols)
        label_col = None
        # Sample metadata commonly identifies rows as observations; feature
        # labels instead identify rows in the registry's feature x sample form.
        preferred = [c for c in ("sample", "id", "feature", "row") if c in work.columns]
        for col in preferred:
            if col not in numeric_cols and work[col].nunique(dropna=False) == len(work):
                label_col = col
                break
        if label_col is None:
            for col in work.columns:
                if col not in numeric_cols and work[col].nunique(dropna=False) == len(work):
                    label_col = col
                    break
        if label_col:
            mat = work.set_index(label_col)
        else:
            mat = work
        mat = mat.select_dtypes(include=np.number)
        if not np.isfinite(mat.to_numpy(float)).all():
            raise ValueError("Matrix values must be finite and complete")
        if "sample" in work.columns and label_col == "sample":
            observations = True
    if mat.shape[1] < min_cols or mat.shape[0] < 2:
        raise ValueError(f"Matrix needs at least 2 rows and {min_cols} numeric columns")
    if mat.isna().any().any():
        raise ValueError("Matrix input is incomplete; missing cells are not clustered implicitly")
    return mat.T if observations else mat


def _matrix_source(mat, *, row_order=None, col_order=None, value_name="value"):
    out = mat.rename_axis("row").reset_index().melt(
        id_vars="row", var_name="column", value_name=value_name)
    if row_order is not None:
        mapping = {label: i for i, label in enumerate(row_order)}
        out["row_order"] = out["row"].map(mapping)
    if col_order is not None:
        mapping = {label: i for i, label in enumerate(col_order)}
        out["column_order"] = out["column"].map(mapping)
    return out


def _matrix_groups(df, labels, mat=None):
    """Use supplied sample groups or an explicit data-driven cluster strip."""
    from scipy.cluster.hierarchy import fcluster

    n = len(labels)
    if df is not None:
        if {"sample", "group"}.issubset(df.columns):
            mapping = (df[["sample", "group"]].dropna().drop_duplicates("sample")
                       .set_index("sample")["group"].astype(str).to_dict())
            vals = [mapping.get(str(x)) for x in labels]
            if all(v is not None for v in vals):
                return np.asarray(vals), "supplied sample groups"
        elif "group" in df.columns:
            values = df["group"].astype(str).tolist()
            if len(values) == n:
                return np.asarray(values), "supplied row groups"
    if df is None:
        return np.asarray(["A" if i < n // 2 else "B" for i in range(n)]), "DEMO groups"
    if mat is not None and n >= 3:
        try:
            z = linkage(np.asarray(mat, float).T, method="average", metric="euclidean")
            return np.asarray([f"Cluster {c}" for c in fcluster(z, 2, criterion="maxclust")]), \
                "data-driven two-cluster annotation (average linkage)"
        except Exception:
            pass
    return np.asarray([f"Item {i + 1}" for i in range(n)]), "item labels; no group metadata"


def _ordered_linkage(mat, axis=0):
    values = np.asarray(mat, float)
    if axis == 1:
        values = values.T
    if values.shape[0] < 3:
        order = list(range(values.shape[0]))
        return None, order
    z = linkage(values, method="average", metric="euclidean")
    return z, leaves_list(z).tolist()


def _assign_tree(node, x0, x1, depth, children, weights, rects):
    rects[node] = (float(x0), float(x1), int(depth))
    kids = children.get(node, [])
    total = sum(weights[k] for k in kids)
    if kids and total > 0:
        cursor = x0
        for kid in kids:
            width = (x1 - x0) * weights[kid] / total
            _assign_tree(kid, cursor, cursor + width, depth + 1,
                         children, weights, rects)
            cursor += width


def _hierarchy(rows):
    """Return nodes, children and leaf-derived weights for level tables."""
    records = []
    for _, row in rows.iterrows():
        label = str(row["label"])
        parent = "" if pd.isna(row["parent"]) or str(row["parent"]) in {"", "nan", "None"} else str(row["parent"])
        raw_level = row.get("level", np.nan) if hasattr(row, "get") else np.nan
        try:
            level = int(raw_level) if pd.notna(raw_level) else None
        except (TypeError, ValueError):
            level = None
        records.append({"label": label, "parent": parent,
                        "level": level, "value": float(row["value"])})
    labels = [r["label"] for r in records]
    if len(set(labels)) != len(labels):
        raise ValueError("Hierarchy labels must be unique")
    # Flat child tables may name parents without repeating their total rows.
    known = set(labels)
    implicit = sorted({r["parent"] for r in records if r["parent"] and r["parent"] not in known})
    for parent in implicit:
        records.append({"label": parent, "parent": "", "level": None, "value": np.nan})
    labels = [r["label"] for r in records]
    nodes = {r["label"]: r for r in records}
    children = {label: [] for label in labels}
    for r in records:
        if r["parent"] in nodes and r["parent"] != r["label"]:
            children[r["parent"]].append(r["label"])

    def infer_level(label, stack=()):
        rec = nodes[label]
        if rec["level"] is None:
            parent = rec["parent"]
            if parent in stack or parent == label:
                raise ValueError("Hierarchy contains a cycle")
            rec["level"] = 0 if parent not in nodes or parent == label else infer_level(parent, stack + (label,)) + 1
        return rec["level"]

    for label in labels:
        infer_level(label)
    weights = {}

    def weight(label, stack=()):
        if label in weights:
            return weights[label]
        if label in stack:
            raise ValueError("Hierarchy contains a cycle")
        kids = children[label]
        if kids:
            value = sum(weight(k, stack + (label,)) for k in kids)
        else:
            value = float(nodes[label]["value"])
            if not np.isfinite(value) or value <= 0:
                raise ValueError(f"Hierarchy leaf {label!r} must have a finite positive value")
        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"Hierarchy node {label!r} must resolve to a positive value")
        weights[label] = value
        return value

    for label in labels:
        weight(label)
    return records, nodes, children, weights


def _tree_rectangles(records, nodes, children, weights):
    rects = {}
    roots = [r["label"] for r in records
             if r["parent"] not in nodes or r["parent"] == r["label"]]
    if not roots:
        raise ValueError("Hierarchy has no root")
    total = sum(weights[r] for r in roots)
    cursor = 0.0
    for root in roots:
        width = weights[root] / total
        _assign_tree(root, cursor, cursor + width, 0, children, weights, rects)
        cursor += width
    return rects, roots


def _binary_outcome(series):
    values = pd.Series(series)
    uniques = list(dict.fromkeys(values.astype(str)))
    if len(uniques) != 2:
        raise ValueError(f"outcome must have exactly two classes; found {len(uniques)}")
    lower = {u.lower(): u for u in uniques}
    positive_tokens = ("1", "true", "yes", "event", "case", "disease",
                       "positive", "responder", "dead", "recurrence")
    negative_tokens = ("0", "false", "no", "control", "healthy", "negative",
                       "non-event", "censored", "alive")
    positive = next((lower[t] for t in positive_tokens if t in lower), None)
    if positive is None:
        try:
            numeric_vals = sorted(pd.to_numeric(values, errors="raise").unique())
            positive = str(numeric_vals[-1])
        except (ValueError, TypeError):
            positive = sorted(uniques)[1]
    negative = next((u for u in uniques if u != positive), None)
    y = (values.astype(str).to_numpy() == positive).astype(int)
    return y, positive, negative


def _curves_by_model(df, rng=None):
    work = _clean_df(df, ["score", "outcome", "model"], ["score"])
    work["model"] = work["model"].astype(str)
    return work


def _scatter_groups(ax, x, y, group, labels, *, s=15, alpha=.75, ellipses=False,
                    centroids=False, hulls=False, rasterized=True):
    group = np.asarray(group).astype(str)
    palette = colors_for(group)
    for name in labels:
        mask = group == name
        color = palette[name]
        ax.scatter(x[mask], y[mask], s=s, color=color, alpha=alpha,
                   edgecolors="none", label=name, rasterized=rasterized)
        if ellipses:
            pca_confidence_ellipse(ax, x[mask], y[mask], color=color)
        if hulls and mask.sum() >= 3:
            from scipy.spatial import ConvexHull
            pts = np.column_stack([x[mask], y[mask]])
            try:
                hull = ConvexHull(pts)
                verts = np.append(hull.vertices, hull.vertices[0])
                ax.plot(pts[verts, 0], pts[verts, 1], color=color, lw=.65, alpha=.8)
            except Exception:
                pass
        if centroids and mask.sum():
            cx, cy = np.mean(x[mask]), np.mean(y[mask])
            ax.scatter([cx], [cy], s=42, marker="X", color=color,
                       edgecolor="white", linewidth=.6, zorder=5)
    return palette


def _json_safe(value):
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    if isinstance(value, float):
        return value if np.isfinite(value) else None
    if isinstance(value, np.ndarray):
        return _json_safe(value.tolist())
    return value


def _set_chart_rect(fig, *, bottom=.065, top=1.0):
    """Reserve figure margins for annotations outside Cartesian axes."""
    fig._chart_rect = (bottom, top)
    engine = fig.get_layout_engine()
    if engine is not None and hasattr(engine, "set"):
        try:
            engine.set(rect=(0, bottom, 1, max(.05, top - bottom)))
        except (TypeError, ValueError):
            pass


def _finish(spec, fig, kind, required, stats, demo):
    style_all(fig, kind=kind)
    if demo:
        demo_tag(fig)
        for text in fig.texts:
            if text.get_text().startswith("DEMO"):
                text.set_position((.985, .016))
                text.set_fontsize(6.5)
                text.set_va("bottom")
    bottom, top = getattr(fig, "_chart_rect", (.065, 1.0))
    _set_chart_rect(fig, bottom=bottom, top=top)
    stats = {**stats, "demo": bool(demo)}
    return fig, required, stats


def _single(spec, *, height=None, n_items=8, colorbar=False, legend_items=0,
            width=None, nrows=1, ncols=1, gridspec_kw=None, polar=False):
    fig, ax = new_figure(spec, nrows=nrows, ncols=ncols, n_items=n_items,
                         height=height, colorbar=colorbar,
                         legend_items=legend_items, width=width,
                         gridspec_kw=gridspec_kw, polar=polar)
    return fig, getattr(fig, "_chart_axes", ax)


def _save_matrix_groups(mat, groups, axis="columns"):
    if axis == "columns":
        return pd.DataFrame({"sample": mat.columns.astype(str), "group": groups})
    return pd.DataFrame({"row": mat.index.astype(str), "group": groups})


# ---------------------------------------------------------------------------
# 091-100: multivariate matrices and ordination
# ---------------------------------------------------------------------------

def _clustermap(spec, df, rng):
    demo = df is None
    if demo:
        mat = _demo_matrix(rng)
    else:
        mat = _wide_matrix(df)
    row_z, row_order = _ordered_linkage(mat, 0)
    col_z, col_order = _ordered_linkage(mat, 1)
    ordered = mat.iloc[row_order, col_order]
    fig, axes = _single(spec, nrows=2, ncols=2, width="double", n_items=len(mat),
                        height=spec.height_mm,
                        gridspec_kw={"width_ratios": [1.1, 8.0],
                                    "height_ratios": [1.0, 8.0],
                                    "wspace": .03, "hspace": .03})
    ax_col, ax_empty, ax_row, ax_heat = axes[0, 1], axes[0, 0], axes[1, 0], axes[1, 1]
    ax_empty.axis("off")
    if col_z is not None:
        dendrogram(col_z, ax=ax_col, no_labels=True, color_threshold=0,
                   above_threshold_color=PALETTE["grey"], link_color_func=lambda _: PALETTE["grey"])
    ax_col.axis("off")
    if row_z is not None:
        dendrogram(row_z, ax=ax_row, orientation="left", no_labels=True,
                   color_threshold=0, above_threshold_color=PALETTE["grey"],
                   link_color_func=lambda _: PALETTE["grey"])
    ax_row.axis("off")
    values = ordered.to_numpy(float)
    lim = np.nanmax(np.abs(values)) or 1
    im = ax_heat.imshow(values, aspect="auto", cmap=cmap("div_RdBu_r"),
                        norm=TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim))
    ax_heat.set_xticks(range(len(ordered.columns)),
                       [_wrap(x, 12) for x in ordered.columns], rotation=45, ha="right")
    ax_heat.set_yticks(range(len(ordered.index)), [_wrap(x, 24) for x in ordered.index])
    ax_heat.tick_params(length=0)
    for spine in ax_heat.spines.values():
        spine.set_visible(False)
    colorbar(fig, im, ax_heat, "Row z / centered value")
    ax_heat.set_xlabel("Samples (column linkage order)")
    ax_heat.set_ylabel("Features (row linkage order)")
    source = _matrix_source(mat, row_order=ordered.index, col_order=ordered.columns)
    required = ["Samples (column linkage order)", "Features (row linkage order)"]
    stats = {"rows": mat.shape[0], "columns": mat.shape[1],
             "clustering": "average linkage, Euclidean distance", "center": 0}
    finished = _finish(spec, fig, "heatmap", required, stats, demo)
    ax_col.axis("off")
    ax_row.axis("off")
    ax_empty.axis("off")
    return finished, source


def _annotated_heatmap(spec, df, rng):
    demo = df is None
    mat = _demo_matrix(rng) if demo else _wide_matrix(df)
    groups, group_note = _matrix_groups(df, mat.columns, mat)
    group_levels = list(dict.fromkeys(groups))
    palette = colors_for(group_levels)
    fig, axes = _single(spec, nrows=2, ncols=1, width="double", n_items=len(mat),
                        height=spec.height_mm,
                        gridspec_kw={"height_ratios": [.32, 12], "hspace": .025})
    ax_strip, ax = axes
    values = mat.to_numpy(float)
    lim = np.nanmax(np.abs(values)) or 1
    im = ax.imshow(values, aspect="auto", cmap=cmap("div_RdBu_r"),
                   norm=TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim))
    ax_strip.set_xlim(-.5, len(mat.columns) - .5)
    ax_strip.set_ylim(0, 1)
    for j, group in enumerate(groups):
        ax_strip.add_patch(Rectangle((j - .5, 0), 1, 1, facecolor=palette[group],
                                     edgecolor="white", linewidth=.4))
    ax_strip.set_xticks([])
    ax_strip.set_yticks([])
    for spine in ax_strip.spines.values():
        spine.set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, facecolor=palette[g], label=g) for g in group_levels]
    ax_strip.legend(handles=handles, ncol=min(4, len(handles)), loc="lower left",
                    bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8)
    ax.set_xticks(range(len(mat.columns)), [_wrap(x, 12) for x in mat.columns],
                  rotation=45, ha="right")
    ax.set_yticks(range(len(mat.index)), [_wrap(x, 24) for x in mat.index])
    ax.tick_params(length=0)
    ax.set_xlabel("Sample")
    ax.set_ylabel("Feature")
    colorbar(fig, im, ax, "Centered value")
    source = _matrix_source(mat)
    source = source.merge(_save_matrix_groups(mat, groups), left_on="column",
                          right_on="sample", how="left").drop(columns=["sample"])
    required = ["Sample", "Feature"]
    stats = {"rows": mat.shape[0], "columns": mat.shape[1], "annotation": group_note}
    finished = _finish(spec, fig, "heatmap", required, stats, demo)
    ax_strip.axis("off")
    return finished, source


def _distance_matrix(spec, df, rng):
    demo = df is None
    if demo:
        mat = pd.DataFrame(rng.normal(size=(10, 7)),
                           index=[f"Sample {i + 1:02d}" for i in range(10)],
                           columns=[f"V{i + 1}" for i in range(7)])
    else:
        mat = _wide_matrix(df, observations=True)
    dist = squareform(pdist(mat.to_numpy(float), metric="euclidean"))
    order = leaves_list(linkage(squareform(dist, checks=False), method="average")) if len(dist) > 2 else list(range(len(dist)))
    labels = mat.index.astype(str)[order]
    dist = dist[np.ix_(order, order)]
    fig, ax = _single(spec, width="double", n_items=len(mat), colorbar=True,
                      height=spec.height_mm or 105)
    im = ax.imshow(dist, cmap=cmap("blues"))
    ax.set_xticks(range(len(labels)), [_wrap(x, 12) for x in labels], rotation=45, ha="right")
    ax.set_yticks(range(len(labels)), [_wrap(x, 20) for x in labels])
    ax.tick_params(length=0)
    colorbar(fig, im, ax, "Euclidean distance")
    source = pd.DataFrame({"row": np.repeat(labels, len(labels)),
                           "column": np.tile(labels, len(labels)),
                           "distance": dist.ravel()})
    required = ["Euclidean distance"]
    stats = {"metric": "Euclidean", "seriation": "average-linkage leaf order",
             "samples": len(labels)}
    return _finish(spec, fig, "heatmap", required, stats, demo), source


def _covariance(spec, df, rng):
    demo = df is None
    if demo:
        mat = pd.DataFrame(rng.normal(size=(12, 6)),
                           columns=[f"V{i + 1}" for i in range(6)])
    else:
        mat = _wide_matrix(df, observations=True)
    cov = mat.cov().to_numpy(float)
    labels = mat.columns.astype(str)
    lim = np.max(np.abs(cov)) or 1
    fig, ax = _single(spec, n_items=len(labels), colorbar=True,
                      height=spec.height_mm or 90)
    im = ax.imshow(cov, cmap=cmap("div_RdBu_r"),
                   norm=TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim))
    for i in range(len(labels)):
        for j in range(len(labels)):
            if len(labels) <= 12:
                ax.text(j, i, f"{cov[i, j]:.2f}", ha="center", va="center",
                        fontsize=6, color="white" if abs(cov[i, j]) > .55 * lim else PALETTE["ink"])
    ax.set_xticks(range(len(labels)), [_wrap(x, 12) for x in labels], rotation=45, ha="right")
    ax.set_yticks(range(len(labels)), [_wrap(x, 18) for x in labels])
    ax.tick_params(length=0)
    colorbar(fig, im, ax, "Covariance (zero centered)")
    source = pd.DataFrame({"row": np.repeat(labels, len(labels)),
                           "column": np.tile(labels, len(labels)),
                           "covariance": cov.ravel()})
    required = ["Covariance (zero centered)"]
    stats = {"center": 0, "ddof": 1, "variables": len(labels)}
    return _finish(spec, fig, "heatmap", required, stats, demo), source


def _pca_loadings(spec, df, rng):
    demo = df is None
    if demo:
        variables = [f"Variable {i + 1:02d}" for i in range(10)]
        pc1 = np.sin(np.linspace(0, np.pi, len(variables))) * rng.uniform(.5, 1, len(variables))
        pc2 = np.cos(np.linspace(0, np.pi, len(variables))) * rng.uniform(.5, 1, len(variables))
        df = pd.DataFrame({"variable": variables, "PC1": pc1, "PC2": pc2})
    else:
        df = _clean_df(df, ["variable", "PC1", "PC2"], ["PC1", "PC2"])
    work = df.copy()
    work["_order"] = work["PC1"]
    work = work.sort_values("_order", ascending=True).reset_index(drop=True)
    y = np.arange(len(work))
    fig, ax = _single(spec, n_items=len(work), height=spec.height_mm or 105,
                      legend_items=2)
    h = .34
    ax.barh(y + h / 2, work["PC1"], height=h, color=PALETTE["blue"], label="PC1")
    ax.barh(y - h / 2, work["PC2"], height=h, color=PALETTE["orange"], label="PC2")
    ax.axvline(0, color=PALETTE["grey"], lw=.6)
    ax.set_yticks(y, [_wrap(v, 24) for v in work["variable"]])
    ax.set_xlabel("PCA loading")
    ax.set_ylabel("Variable (ordered by PC1)")
    legend(ax, title="Component", ncol=2)
    source = work.drop(columns="_order")
    required = ["PCA loading", "Variable (ordered by PC1)"]
    stats = {"order": "PC1 ascending", "variables": len(work)}
    return _finish(spec, fig, "lollipop", required, stats, demo), source


def _loading_table(df, rng, n=8):
    if df is not None:
        if {"loading_variable", "loading_PC1", "loading_PC2"}.issubset(df.columns):
            loads = df[["loading_variable", "loading_PC1", "loading_PC2"]].copy()
            loads = loads.dropna(subset=["loading_variable", "loading_PC1", "loading_PC2"])
            loads = loads.rename(columns={"loading_variable": "variable",
                                          "loading_PC1": "PC1", "loading_PC2": "PC2"})
            if len(loads):
                numeric(loads, "PC1", "PC2")
                return loads.drop_duplicates()
        if "variable" in df and {"PC1", "PC2"}.issubset(df.columns):
            loads = df.loc[df["variable"].notna(), ["variable", "PC1", "PC2"]].copy()
            if len(loads):
                numeric(loads, "PC1", "PC2")
                return loads
        return pd.DataFrame(columns=["variable", "PC1", "PC2"])
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return pd.DataFrame({"variable": [f"V{i + 1}" for i in range(n)],
                          "PC1": np.cos(angles), "PC2": np.sin(angles)})


def _pca_biplot(spec, df, rng):
    demo = df is None
    if demo:
        n = 90
        group = np.repeat(["A", "B", "C"], n // 3)
        pc1 = rng.normal(0, 1.7, n) + np.where(group == "A", -1.4, np.where(group == "B", .4, 1.5))
        pc2 = .55 * pc1 + rng.normal(0, .8, n)
        scores = pd.DataFrame({"PC1": pc1, "PC2": pc2, "group": group})
        loads = _loading_table(None, rng)
    else:
        scores = _clean_df(df, ["PC1", "PC2"], ["PC1", "PC2"])
        if "group" not in scores:
            scores["group"] = "Samples"
        scores["group"] = scores["group"].astype(str)
        loads = _loading_table(scores, rng)
    fig, ax = _single(spec, width="double", n_items=len(scores), height=125,
                      legend_items=scores["group"].nunique())
    groups_list = list(dict.fromkeys(scores["group"]))
    _scatter_groups(ax, scores["PC1"].to_numpy(), scores["PC2"].to_numpy(),
                    scores["group"].to_numpy(), groups_list, s=17, ellipses=True)
    span_x = np.ptp(scores["PC1"]) or 1
    span_y = np.ptp(scores["PC2"]) or 1
    if len(loads):
        scale = .32 * min(span_x, span_y)
        for _, row in loads.iterrows():
            vx, vy = float(row["PC1"]), float(row["PC2"])
            norm = math.hypot(vx, vy) or 1
            x, y = vx / norm * scale, vy / norm * scale
            ax.annotate("", xy=(x, y), xytext=(0, 0),
                        arrowprops={"arrowstyle": "-|>", "color": PALETTE["ink"],
                                    "lw": .65, "mutation_scale": 8})
            ax.text(x * 1.08, y * 1.08, _wrap(row["variable"], 12), fontsize=6,
                    ha="center", va="center", color=PALETTE["ink"])
    ax.axhline(0, color=PALETTE["light_grey"], lw=.5, zorder=0)
    ax.axvline(0, color=PALETTE["light_grey"], lw=.5, zorder=0)
    ax.set_xlabel("PC1 score")
    ax.set_ylabel("PC2 score")
    legend(ax, title="Group", ncol=min(3, len(groups_list)))
    score_source = scores[["PC1", "PC2", "group"]].copy()
    score_source.insert(0, "row_type", "score")
    score_source.insert(1, "name", [f"Sample {i + 1}" for i in range(len(score_source))])
    load_source = loads.copy()
    load_source.columns = ["name", "PC1", "PC2"]
    load_source["group"] = "loading"
    load_source.insert(0, "row_type", "loading")
    source = pd.concat([score_source, load_source[score_source.columns]], ignore_index=True)
    required = ["PC1 score", "PC2 score"]
    stats = {"scores": len(scores), "loadings": len(loads),
             "ellipse": "95% Gaussian ellipse for groups with n >= 3"}
    return _finish(spec, fig, "pca", required, stats, demo), source


def _pca_scree(spec, df, rng):
    demo = df is None
    if demo:
        variance = np.array([4.8, 2.7, 1.5, .9, .55, .35, .22, .13])
        variance = variance / variance.sum() * 100
        df = pd.DataFrame({"component": [f"PC{i + 1}" for i in range(len(variance))],
                           "variance": variance})
    else:
        df = _clean_df(df, ["component", "variance"], ["variance"])
    variance = df["variance"].to_numpy(float)
    if np.any(variance < 0):
        raise ValueError("variance must be nonnegative")
    total = variance.sum()
    if total <= 0:
        raise ValueError("variance total must be positive")
    pct = variance / total * 100
    cumulative = np.cumsum(pct)
    x = np.arange(len(df))
    fig, ax = _single(spec, n_items=len(df), height=spec.height_mm or 78)
    bars = ax.bar(x, pct, color=PALETTE["blue"], width=.68, label="Explained variance")
    ax.plot(x, cumulative, color=PALETTE["orange"], marker="o", ms=3.5, lw=1,
            label="Cumulative variance")
    for xi, value in zip(x, cumulative):
        if xi in {0, len(x) - 1} or value >= 80 and (xi == 0 or cumulative[xi - 1] < 80):
            ax.annotate(f"{value:.0f}%", (xi, value), xytext=(0, 5),
                        textcoords="offset points", ha="center", fontsize=7)
    ax.set_xticks(x, df["component"].astype(str), rotation=35, ha="right")
    ax.set_ylim(0, 108)
    ax.set_ylabel("Variance explained (%)")
    ax.set_xlabel("Principal component")
    legend(ax, ncol=2)
    source = df.copy()
    source["explained_percent"] = pct
    source["cumulative_percent"] = cumulative
    required = ["Variance explained (%)", "Cumulative variance"]
    stats = {"components": len(df), "variance_input_total": total,
             "variance_normalized_to_100": True}
    return _finish(spec, fig, "bar", required, stats, demo), source


def _ordination(spec, df, rng, variant):
    demo = df is None
    axis1, axis2 = {"pcoa": ("axis1", "axis2"), "nmds": ("axis1", "axis2"),
                    "lda": ("LD1", "LD2"), "tsne": ("tSNE1", "tSNE2")}[variant]
    labels = {"pcoa": ("PCoA 1", "PCoA 2"), "nmds": ("NMDS 1", "NMDS 2"),
              "lda": ("LD1", "LD2"), "tsne": ("t-SNE 1", "t-SNE 2")}[variant]
    if demo:
        n = 72
        groups = np.repeat(["A", "B", "C"], n // 3)
        centers = {"A": (-2.2, -.8), "B": (.4, 1.5), "C": (2.0, -.7)}
        xy = np.array([centers[g] for g in groups]) + rng.normal(0, .65, (n, 2))
        if variant == "nmds":
            stress = np.full(n, .14)
            df = pd.DataFrame({axis1: xy[:, 0], axis2: xy[:, 1],
                               "group": groups, "stress": stress})
        else:
            data = {axis1: xy[:, 0], axis2: xy[:, 1], "group": groups}
            df = pd.DataFrame(data)
    required_cols = [axis1, axis2, "group"] + (["stress"] if variant == "nmds" else [])
    df = _clean_df(df, required_cols, [axis1, axis2] + (["stress"] if variant == "nmds" else []))
    df["group"] = df["group"].astype(str)
    groups_list = list(dict.fromkeys(df["group"]))
    x, y = df[axis1].to_numpy(), df[axis2].to_numpy()
    fig, ax = _single(spec, width="double" if variant == "lda" else "auto",
                      n_items=len(df), height=(108 if variant != "tsne" else 118),
                      legend_items=len(groups_list))
    _set_chart_rect(fig, bottom=.085, top=.86)
    stats = {"ordinates": len(df), "group_count": len(groups_list)}
    if variant == "lda" and len(groups_list) >= 2 and len(df) > len(groups_list):
        from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
        try:
            model = LinearDiscriminantAnalysis().fit(np.column_stack([x, y]), df["group"])
            xx, yy = np.meshgrid(np.linspace(x.min() - .5, x.max() + .5, 180),
                                 np.linspace(y.min() - .5, y.max() + .5, 180))
            z = model.predict(np.column_stack([xx.ravel(), yy.ravel()]))
            levels = np.zeros(z.shape)
            for i, group in enumerate(groups_list):
                levels[z == group] = i
            ax.contourf(xx, yy, levels.reshape(xx.shape), levels=np.arange(-.5, len(groups_list) + .5, 1),
                        colors=[colors_for(groups_list)[g] for g in groups_list], alpha=.10, zorder=0)
            stats["decision_boundary"] = "in-sample LDA regions; not validation performance"
        except Exception:
            stats["decision_boundary"] = "not estimable for supplied classes"
    _scatter_groups(ax, x, y, df["group"].to_numpy(), groups_list,
                    s=18 if variant != "tsne" else 10,
                    ellipses=variant in {"pcoa", "lda"},
                    centroids=variant in {"pcoa", "lda"},
                    hulls=variant == "nmds")
    ax.set_xlabel(labels[0])
    ax.set_ylabel(labels[1])
    note = ""
    if variant == "pcoa":
        note = "Principal coordinates; distance metric is defined upstream"
    elif variant == "nmds":
        stress = float(df["stress"].iloc[0])
        if not np.allclose(df["stress"].to_numpy(float), stress):
            stress = float(np.nanmean(df["stress"]))
        note = f"NMDS stress = {stress:.3f} · interpret ranks, not exact distances"
        stats["stress"] = stress
    elif variant == "lda":
        note = "Supervised axes · boundaries are in-sample; use held-out validation"
    elif variant == "tsne":
        if "perplexity" in df:
            perplexity = pd.to_numeric(df["perplexity"], errors="coerce").dropna().unique()
            setting = f"perplexity={perplexity[0]:g}" if len(perplexity) else "perplexity not supplied"
        else:
            setting = "perplexity not supplied"
        note = f"Local neighborhood embedding · {setting}"
        stats["settings"] = setting
    if note:
        fig.text(.015, .975, _wrap(note, 82), fontsize=6.5,
                 va="top", ha="left", color=PALETTE["grey"])
    ax.legend(title="Group", ncol=min(3, len(groups_list)), loc="upper left",
              bbox_to_anchor=(0, 1.075), frameon=False, fontsize=8)
    source = df.copy()
    required = list(labels) + (["NMDS stress"] if variant == "nmds" else [])
    if variant == "lda":
        required.append("Supervised axes")
    stats["method"] = variant.upper()
    return _finish(spec, fig, "pca", required, stats, demo), source


# ---------------------------------------------------------------------------
# 101-114: embeddings, profiles, polar and hierarchy
# ---------------------------------------------------------------------------

def _embedding_facets(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        for condition in ["Control", "Treatment A", "Treatment B", "Recovery"]:
            n = 42
            group = np.tile(["Naive", "Memory", "Effector"], n // 3)
            shift = {"Control": (0, 0), "Treatment A": (1.2, .5),
                     "Treatment B": (-.8, 1.0), "Recovery": (.4, -.8)}[condition]
            centers = {"Naive": (-2, -.5), "Memory": (.2, 1.3), "Effector": (2, -.5)}
            xy = np.array([centers[g] for g in group]) + rng.normal(0, .52, (n, 2)) + shift
            rows.append(pd.DataFrame({"UMAP1": xy[:, 0], "UMAP2": xy[:, 1],
                                       "group": group, "condition": condition}))
        df = pd.concat(rows, ignore_index=True)
    else:
        df = _clean_df(df, ["UMAP1", "UMAP2", "group", "condition"], ["UMAP1", "UMAP2"])
        df["group"] = df["group"].astype(str)
        df["condition"] = df["condition"].astype(str)
    conditions = list(dict.fromkeys(df["condition"]))
    ncols = 2
    nrows = math.ceil(len(conditions) / ncols)
    fig, axes = _single(spec, nrows=nrows, ncols=ncols, width="double",
                        n_items=len(df), height=max(spec.height_mm or 120, nrows * 58),
                        legend_items=df["group"].nunique(),
                        gridspec_kw={"hspace": .32, "wspace": .18})
    axes = np.asarray(axes).ravel()
    xmin, xmax = df["UMAP1"].min(), df["UMAP1"].max()
    ymin, ymax = df["UMAP2"].min(), df["UMAP2"].max()
    groups_list = list(dict.fromkeys(df["group"]))
    palette = colors_for(groups_list)
    for i, condition in enumerate(conditions):
        ax = axes[i]
        sub = df[df["condition"] == condition]
        _scatter_groups(ax, sub["UMAP1"].to_numpy(), sub["UMAP2"].to_numpy(),
                        sub["group"].to_numpy(), groups_list, s=9, alpha=.72)
        ax.set_xlim(xmin - .5, xmax + .5)
        ax.set_ylim(ymin - .5, ymax + .5)
        ax.set_title(_wrap(condition, 28), fontsize=10)
        ax.set_xlabel("UMAP 1")
        ax.set_ylabel("UMAP 2")
    for j in range(len(conditions), len(axes)):
        axes[j].axis("off")
    handles = [plt.Line2D([], [], marker="o", ls="", ms=4, color=palette[g], label=g)
               for g in groups_list]
    fig.legend(handles=handles, title="Group", ncol=min(4, len(handles)),
               loc="upper center", bbox_to_anchor=(.5, 1.01), frameon=False)
    source = df.copy()
    required = ["UMAP 1", "UMAP 2"]
    stats = {"conditions": len(conditions), "shared_coordinates": True,
             "ordinates": len(df)}
    return _finish(spec, fig, "pca", required, stats, demo), source


def _parallel_coordinates(spec, df, rng):
    demo = df is None
    if demo:
        metrics = ["Signal", "Viability", "Response", "Toxicity", "Recovery"]
        ids = [f"Sample {i + 1:02d}" for i in range(24)]
        group = np.repeat(["Control", "Treatment"], 12)
        base = rng.normal(0, 1, (24, len(metrics)))
        base[group == "Treatment", 2] += 1.2
        base[group == "Treatment", 3] += .6
        rows = []
        for i, sample in enumerate(ids):
            for j, metric in enumerate(metrics):
                rows.append({"id": sample, "group": group[i], "metric": metric,
                             "value": base[i, j]})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["id", "group", "metric", "value"], ["value"])
        df["id"] = df["id"].astype(str)
        df["group"] = df["group"].astype(str)
        df["metric"] = df["metric"].astype(str)
    metrics = list(dict.fromkeys(df["metric"]))
    if len(metrics) < 2:
        raise ValueError("parallel coordinates require at least 2 metrics")
    pivot = df.pivot_table(index=["id", "group"], columns="metric", values="value", aggfunc="mean")
    pivot = pivot.reindex(columns=metrics)
    if pivot.isna().any().any():
        raise ValueError("Each id/group must have a value for every parallel-coordinate metric")
    values = pivot.to_numpy(float)
    mins, maxs = values.min(axis=0), values.max(axis=0)
    span = np.where(maxs - mins == 0, 1, maxs - mins)
    scaled = (values - mins) / span
    groups_list = list(dict.fromkeys(pivot.index.get_level_values("group")))
    palette = colors_for(groups_list)
    fig, ax = _single(spec, width="double", n_items=len(pivot), height=100,
                      legend_items=len(groups_list))
    xs = np.arange(len(metrics))
    for i, ((sample, group), row) in enumerate(pivot.iterrows()):
        ax.plot(xs, scaled[i], color=palette[group], lw=.65, alpha=.48,
                marker="o", ms=2.0, rasterized=True)
    # Legend handles are independent of individual profile lines.
    handles = [plt.Line2D([], [], color=palette[g], lw=1.3, label=g) for g in groups_list]
    ax.legend(handles=handles, title="Group", ncol=min(4, len(handles)),
              loc="upper center", bbox_to_anchor=(.5, 1.08), frameon=False)
    ax.set_xticks(xs, [_wrap(m, 16) for m in metrics])
    ax.set_xlim(0, len(metrics) - 1)
    ax.set_ylim(-.04, 1.08)
    ax.set_ylabel("Min–max normalized value")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    source = pivot.reset_index()
    for j, metric in enumerate(metrics):
        source[f"{metric}__scaled"] = scaled[:, j]
    required = ["Min–max normalized value"]
    stats = {"rows": len(pivot), "metrics": len(metrics), "normalization": "per metric min-max",
             "missing_profile_policy": "error on incomplete profiles"}
    finished = _finish(spec, fig, "line", required, stats, demo)
    if demo:
        for text in fig.texts:
            if text.get_text().startswith("DEMO"):
                text.set_position((.985, .985))
                text.set_va("top")
    return finished, source


def _andrews(spec, df, rng):
    demo = df is None
    if demo:
        values = rng.normal(size=(48, 5))
        group = np.repeat(["A", "B"], 24)
        values[group == "B", 0] += 1.5
        values[group == "B", 2] -= .8
        cols = [f"V{i + 1}" for i in range(5)]
        df = pd.DataFrame(values, columns=cols)
        df["group"] = group
    else:
        require_columns(df, "group") if "group" in df else None
        numeric_cols = list(df.select_dtypes(include=np.number).columns)
        if len(numeric_cols) < 2:
            raise ValueError("Andrews curves require at least two numeric columns")
        numeric(df, *numeric_cols)
        if not np.isfinite(df[numeric_cols].to_numpy(float)).all():
            raise ValueError("Andrews curves require complete finite numeric values")
        if "group" not in df:
            df = df.copy()
            df["group"] = "Samples"
        df["group"] = df["group"].astype(str)
    cols = [c for c in df.columns if c != "group" and pd.api.types.is_numeric_dtype(df[c])]
    if len(cols) < 2:
        raise ValueError("Andrews curves require at least two numeric columns")
    values = df[cols].to_numpy(float)
    means, scales = values.mean(axis=0), values.std(axis=0)
    scales = np.where(scales == 0, 1, scales)
    z = (values - means) / scales
    t = np.linspace(-np.pi, np.pi, 240)
    # f(t)=z1/sqrt(2)+z2 sin(t)+z3 cos(t)+z4 sin(2t)+...
    basis = [np.full_like(t, 1 / math.sqrt(2))]
    k = 1
    while len(basis) < len(cols):
        basis.append(np.sin(k * t))
        if len(basis) < len(cols):
            basis.append(np.cos(k * t))
        k += 1
    basis = np.asarray(basis[:len(cols)])
    curves = z @ basis
    groups_list = list(dict.fromkeys(df["group"]))
    palette = colors_for(groups_list)
    fig, ax = _single(spec, width="double", n_items=len(df), height=95,
                      legend_items=len(groups_list))
    for i, group in enumerate(df["group"]):
        ax.plot(t, curves[i], color=palette[group], lw=.6, alpha=.45, rasterized=True)
    handles = [plt.Line2D([], [], color=palette[g], lw=1.2, label=g) for g in groups_list]
    ax.legend(handles=handles, title="Group", ncol=min(4, len(handles)),
              loc="upper center", bbox_to_anchor=(.5, 1.04), frameon=False)
    ax.set_xlim(-np.pi, np.pi)
    ticks = [-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi]
    ax.set_xticks(ticks, ["−π", "−π/2", "0", "π/2", "π"])
    ax.set_xlabel("Fourier parameter t")
    ax.set_ylabel("Andrews f(t) · standardized coefficients")
    source = df[["group", *cols]].copy()
    source["curve_min"] = curves.min(axis=1)
    source["curve_max"] = curves.max(axis=1)
    required = ["Andrews f(t)", "Fourier parameter t"]
    stats = {"observations": len(df), "coefficients": len(cols),
             "normalization": "z-score each numeric column"}
    return _finish(spec, fig, "line", required, stats, demo), source


def _radar_facets(spec, df, rng):
    demo = df is None
    metrics = ["Accuracy", "Precision", "Recall", "F1", "Calibration", "Speed"]
    if demo:
        rows = []
        groups = ["Model A", "Model B", "Model C", "Model D"]
        for gi, group in enumerate(groups):
            vals = np.clip(rng.uniform(.45, .92, len(metrics)) + gi * .015, 0, 1)
            for metric, value in zip(metrics, vals):
                rows.append({"metric": metric, "value": value, "group": group})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["metric", "value", "group"], ["value"])
        df["metric"] = df["metric"].astype(str)
        df["group"] = df["group"].astype(str)
    metrics = list(dict.fromkeys(df["metric"]))
    groups = list(dict.fromkeys(df["group"]))
    if len(metrics) < 3:
        raise ValueError("radar charts require at least 3 metrics")
    pivot = df.pivot_table(index="group", columns="metric", values="value", aggfunc="mean").reindex(columns=metrics)
    if pivot.isna().any().any():
        raise ValueError("Every group must have a value for every radar metric")
    ncols = min(2, len(groups))
    nrows = math.ceil(len(groups) / ncols)
    fig = plt.figure(figsize=(183 / 25.4, max(spec.height_mm or 135, nrows * 58) / 25.4),
                     constrained_layout=True)
    from nature_style import resolve_size
    fig._chart_size = resolve_size("double", n_items=len(groups), height_mm=max(spec.height_mm or 135, nrows * 58))
    gs = fig.add_gridspec(nrows, ncols)
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    closed = angles + angles[:1]
    palette = colors_for(groups)
    axes = []
    for i, group in enumerate(groups):
        ax = fig.add_subplot(gs[i // ncols, i % ncols], projection="polar")
        axes.append(ax)
        values = pivot.loc[group].to_numpy(float).tolist()
        values += values[:1]
        ax.plot(closed, values, color=palette[group], lw=1.2)
        ax.fill(closed, values, color=palette[group], alpha=.18)
        ax.set_xticks(angles, [_wrap(m, 13) for m in metrics], fontsize=8)
        ax.set_ylim(0, max(1.0, float(np.nanmax(pivot.to_numpy())) * 1.08))
        ax.set_yticks([.25, .5, .75, 1.0] if ax.get_ylim()[1] >= 1 else np.linspace(0, ax.get_ylim()[1], 4)[1:])
        ax.set_yticklabels([f"{v:.2g}" for v in ax.get_yticks()], fontsize=6)
        ax.set_title(_wrap(group, 28), fontsize=10, pad=14)
        ax.grid(color="#DDE2E7", lw=.45)
        ax.spines["polar"].set_color("#C8D0D8")
    for i in range(len(groups), nrows * ncols):
        fig.add_subplot(gs[i // ncols, i % ncols]).axis("off")
    source = pivot.reset_index()
    required = ["Radar profiles by group"]
    fig.suptitle("Radar profiles by group", fontsize=12)
    stats = {"groups": len(groups), "metrics": len(metrics),
             "aggregation": "mean if duplicate group/metric rows"}
    # style_all must also handle manually added polar axes.
    return _finish(spec, fig, "radar", required, stats, demo), source


def _polar_bar(spec, df, rng):
    demo = df is None
    if demo:
        categories = [f"Phase {i + 1}" for i in range(12)]
        values = rng.uniform(4, 18, len(categories))
        df = pd.DataFrame({"category": categories, "value": values})
    else:
        df = _clean_df(df, ["category", "value"], ["value"])
        df["category"] = df["category"].astype(str)
    if (df["value"] < 0).any():
        raise ValueError("polar rose values must be nonnegative")
    n = len(df)
    values = df["value"].to_numpy(float)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    width = 2 * np.pi / n * .82
    fig, ax = _single(spec, polar=True, n_items=n, height=spec.height_mm or 100)
    _set_chart_rect(fig, bottom=.11, top=.84)
    colors = [group_color(i) for i in range(n)]
    # Wedge area is theta * r^2 / 2, so sqrt(value) radius makes area proportional to value.
    bars = ax.bar(angles, np.sqrt(values), width=width, bottom=0,
                  color=colors, alpha=.82, edgecolor="white", linewidth=.5)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    short_categories = [re.sub(r"^Phase\s*", "P", str(x)) for x in df["category"]]
    ax.set_xticks(angles, short_categories, fontsize=8)
    tick_values = np.linspace(0, values.max(), 5)
    ax.set_rlabel_position(270)
    ax.set_yticks(np.sqrt(tick_values))
    ax.set_yticklabels([])
    ring_scale = " / ".join(f"{v:.3g}" for v in tick_values)
    fig.text(.015, .022, f"Radial ring values: {ring_scale}", fontsize=6.5,
             color=PALETTE["grey"], ha="left", va="bottom")
    ax.grid(color="#E0E5EA", lw=.45)
    ax.set_title(f"Cyclic categories · area proportional to value\nP1–P{n} denote input category order",
                 fontsize=10, pad=20)
    source = df.copy()
    source["angle_radians"] = angles
    source["plotted_radius"] = np.sqrt(values)
    required = ["Value", "Cyclic categories", "area proportional to value"]
    stats = {"bars": n, "encoding": "equal angular width; radius = sqrt(value), hence wedge area ∝ value"}
    return _finish(spec, fig, "polar", required, stats, demo), source


def _circular_hist(spec, df, rng):
    demo = df is None
    if demo:
        angles = np.concatenate([rng.vonmises(0, 3, 150), rng.vonmises(np.pi, 1.2, 65)])
        df = pd.DataFrame({"angle": angles})
    else:
        df = _clean_df(df, ["angle"], ["angle"])
    angles = df["angle"].to_numpy(float)
    # Degrees are accepted when clearly in [0,360] and outside possible radian range.
    if np.nanmax(np.abs(angles)) > 2 * np.pi + 1e-9:
        radians = np.deg2rad(angles % 360)
        unit = "degrees"
    else:
        radians = np.mod(angles, 2 * np.pi)
        unit = "radians"
    bins = 24
    counts, edges = np.histogram(radians, bins=bins, range=(0, 2 * np.pi))
    centers = (edges[:-1] + edges[1:]) / 2
    width = 2 * np.pi / bins * .92
    fig, ax = _single(spec, polar=True, n_items=bins, height=95)
    ax.bar(centers, counts, width=width, color=PALETTE["blue"], alpha=.78,
           edgecolor="white", linewidth=.35)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.linspace(0, 2 * np.pi, 8, endpoint=False),
                  ["N", "NE", "E", "SE", "S", "SW", "W", "NW"])
    ax.set_ylabel("Count", labelpad=18)
    ax.set_title(f"Circular histogram · {bins} bins ({unit} input)", fontsize=10, pad=18)
    source = pd.DataFrame({"bin_start_radians": edges[:-1], "bin_end_radians": edges[1:],
                           "bin_center_radians": centers, "count": counts})
    required = ["Circular histogram", "Count"]
    stats = {"bins": bins, "input_angle_unit": unit, "observations": len(df)}
    return _finish(spec, fig, "polar", required, stats, demo), source


def _stacked_100(spec, df, rng):
    demo = df is None
    if demo:
        samples = [f"Sample {i + 1:02d}" for i in range(16)]
        categories = ["Epithelial", "Immune", "Stromal", "Endothelial"]
        rows = []
        raw = rng.uniform(.2, 1, (len(samples), len(categories)))
        raw[:, 0] += np.linspace(0, 1.2, len(samples))
        fractions = raw / raw.sum(axis=1, keepdims=True)
        for i, sample in enumerate(samples):
            for j, category in enumerate(categories):
                rows.append({"sample": sample, "category": category,
                             "value": fractions[i, j]})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["sample", "category", "value"], ["value"])
        if (df["value"] < 0).any():
            raise ValueError("composition values must be nonnegative")
    work = df.copy()
    work["sample"] = work["sample"].astype(str)
    work["category"] = work["category"].astype(str)
    totals = work.groupby("sample")["value"].transform("sum")
    if (totals <= 0).any():
        raise ValueError("each sample must have a positive total")
    work["fraction"] = work["value"] / totals
    pivot = work.pivot_table(index="sample", columns="category", values="fraction",
                             aggfunc="sum", fill_value=0)
    samples = list(dict.fromkeys(work["sample"]))
    categories = list(dict.fromkeys(work["category"]))
    pivot = pivot.reindex(index=samples, columns=categories, fill_value=0)
    fig, ax = _single(spec, n_items=len(samples), height=max(spec.height_mm or 100, 112),
                      width="double" if len(samples) > 10 else "auto",
                      legend_items=len(categories))
    _set_chart_rect(fig, bottom=.20 if len(samples) > 10 else .14, top=.78)
    x = np.arange(len(samples))
    bottom = np.zeros(len(samples))
    palette = colors_for(categories)
    for category in categories:
        vals = pivot[category].to_numpy(float)
        ax.bar(x, vals, bottom=bottom, width=.78, label=category,
               color=palette[category], edgecolor="white", linewidth=.35)
        for xi, (v, b) in enumerate(zip(vals, bottom)):
            if v >= .085:
                ax.text(xi, b + v / 2, f"{v * 100:.0f}", ha="center", va="center",
                        fontsize=6, color="white" if category in categories[::2] else PALETTE["ink"])
        bottom += vals
    ax.set_ylim(0, 1)
    ax.set_yticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"])
    ax.set_ylabel("Composition (%)")
    ax.set_xlabel("Sample")
    dense_samples = len(samples) > 10
    ax.set_xticks(x, [_wrap(s, 10) for s in samples],
                  rotation=90 if dense_samples else 35,
                  ha="center" if dense_samples else "right")
    handles, labels_ = ax.get_legend_handles_labels()
    fig_legend = fig.legend(handles, labels_, title="Category",
                            ncol=min(4, len(categories)), loc="upper center",
                            bbox_to_anchor=(.5, .995), frameon=False, fontsize=8)
    fig_legend.get_title().set_fontsize(10)
    source = work[["sample", "category", "value", "fraction"]].copy()
    required = ["Composition (%)"]
    stats = {"normalization": "within-sample total", "samples": len(samples),
             "categories": len(categories), "label_threshold": 0.085}
    return _finish(spec, fig, "stacked_bar", required, stats, demo), source


def _likert(spec, df, rng):
    demo = df is None
    categories = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]
    if demo:
        items = ["Clear question", "Useful feedback", "Workload manageable",
                 "Methods reproducible", "Time well spent", "Would recommend"]
        rows = []
        for i, item in enumerate(items):
            vals = rng.dirichlet([2, 2, 1.1, 2.4, 1.5])
            vals = vals / vals.sum()
            for category, proportion in zip(categories, vals):
                rows.append({"item": item, "category": category, "proportion": proportion})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["item", "category", "proportion"], ["proportion"])
        if (df["proportion"] < 0).any():
            raise ValueError("Likert proportions must be nonnegative")
        # Category row order is the ordered agreement scale.
        categories = list(dict.fromkeys(df["category"].astype(str)))
    df = df.copy()
    df["item"] = df["item"].astype(str)
    df["category"] = df["category"].astype(str)
    items = list(dict.fromkeys(df["item"]))[::-1]
    pivot = df.pivot_table(index="item", columns="category", values="proportion", aggfunc="sum")
    pivot = pivot.reindex(index=items, columns=categories, fill_value=0).fillna(0)
    row_totals = pivot.sum(axis=1)
    if (row_totals <= 0).any():
        raise ValueError("each Likert item needs positive proportions")
    pivot = pivot.div(row_totals, axis=0)
    # Put neutral categories at the center when a conventional five-level scale exists.
    ncat = len(categories)
    neutral_idx = next((i for i, c in enumerate(categories) if c.lower() == "neutral"), None)
    if neutral_idx is None:
        neutral_idx = ncat // 2 if ncat % 2 else None
    left_cats = categories[:neutral_idx] if neutral_idx is not None else categories[:ncat // 2]
    right_cats = categories[neutral_idx + 1:] if neutral_idx is not None else categories[ncat // 2:]
    # An odd ordered scale has one central category, whether or not it is
    # literally named "Neutral".
    neutral_cats = [categories[neutral_idx]] if neutral_idx is not None else []
    fig, ax = _single(spec, n_items=len(items), height=spec.height_mm or 95,
                      width="double", legend_items=ncat)
    y = np.arange(len(items))
    left_totals = pivot[left_cats].sum(axis=1).to_numpy() if left_cats else np.zeros(len(items))
    neutral_values = pivot[neutral_cats[0]].to_numpy() if neutral_cats else np.zeros(len(items))
    cursor = -left_totals - neutral_values / 2
    diverging = ["#BB5544", "#E8B4A8", "#D8DDE3", "#9CCFD0", "#008B8B"]
    palette = {c: diverging[i % len(diverging)] for i, c in enumerate(categories)}
    # More negative categories are drawn outward from the centered negative total.
    for category in left_cats:
        vals = pivot[category].to_numpy()
        ax.barh(y, vals, left=cursor, height=.66, color=palette[category],
                edgecolor="white", linewidth=.3, label=category)
        cursor += vals
    if neutral_cats:
        vals = neutral_values
        ax.barh(y, vals, left=-vals / 2, height=.66, color=palette[neutral_cats[0]],
                edgecolor="white", linewidth=.3, label=neutral_cats[0])
    cursor = neutral_values / 2
    for category in right_cats:
        vals = pivot[category].to_numpy()
        ax.barh(y, vals, left=cursor, height=.66, color=palette[category],
                edgecolor="white", linewidth=.3, label=category)
        cursor += vals
    ax.axvline(0, color=PALETTE["grey"], lw=.6)
    ax.set_yticks(y, [_wrap(item, 30) for item in items])
    ax.set_xlabel("← Disagreement proportion     |     Agreement proportion →")
    left_extent = left_totals + neutral_values / 2
    right_extent = cursor
    max_extent = max(.5, float(np.max(left_extent)), float(np.max(right_extent))) * 1.14
    ax.set_xlim(-max_extent, max_extent)
    tick_limit = min(.5, math.floor(max_extent * 4) / 4)
    ticks = [-tick_limit, -tick_limit / 2, 0, tick_limit / 2, tick_limit]
    ax.set_xticks(ticks, [f"{abs(t) * 100:.0f}%" for t in ticks])
    handles, labels_ = ax.get_legend_handles_labels()
    unique = dict(zip(labels_, handles))
    ax.legend(unique.values(), unique.keys(), title="Response", ncol=min(5, ncat),
              loc="upper center", bbox_to_anchor=(.5, 1.13), frameon=False, fontsize=8)
    source = df.copy()
    source["normalized_proportion"] = (
        source["proportion"] / source.groupby("item")["proportion"].transform("sum")
    )
    required = ["Disagreement proportion", "Agreement proportion"]
    stats = {"normalization": "within item", "neutral_center": neutral_idx is not None,
             "items": len(items), "categories": ncat}
    return _finish(spec, fig, "stacked_bar", required, stats, demo), source


def _mosaic(spec, df, rng):
    demo = df is None
    if demo:
        groups = ["Control", "Treatment", "Follow-up"]
        categories = ["Improved", "Stable", "Worse"]
        sizes = np.array([42, 68, 35])
        probs = np.array([[.25, .55, .20], [.52, .36, .12], [.65, .28, .07]])
        rows = []
        for i, group in enumerate(groups):
            counts = rng.multinomial(sizes[i], probs[i])
            for category, count in zip(categories, counts):
                rows.append({"group": group, "category": category, "count": int(count)})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["group", "category", "count"], ["count"])
        if (df["count"] < 0).any():
            raise ValueError("mosaic counts must be nonnegative")
    df = df.copy()
    df["group"] = df["group"].astype(str)
    df["category"] = df["category"].astype(str)
    groups = list(dict.fromkeys(df["group"]))
    categories = list(dict.fromkeys(df["category"]))
    table = df.pivot_table(index="group", columns="category", values="count", aggfunc="sum", fill_value=0)
    table = table.reindex(index=groups, columns=categories, fill_value=0)
    totals = table.sum(axis=1)
    grand = totals.sum()
    if grand <= 0 or (totals <= 0).any():
        raise ValueError("every mosaic group needs a positive total count")
    widths = totals / grand
    palette = colors_for(categories)
    gap = .012
    fig, ax = _single(spec, width="double", n_items=len(groups), height=105,
                      legend_items=len(categories))
    x = 0.0
    source_rows = []
    for group in groups:
        width = widths.loc[group]
        x0 = x + gap / 2
        w = max(width - gap, .001)
        y = 0.0
        for category in categories:
            count = table.loc[group, category]
            fraction = count / totals.loc[group]
            h = fraction
            if h > 0:
                ax.add_patch(Rectangle((x0, y), w, h, facecolor=palette[category],
                                       edgecolor="white", linewidth=.6))
            if h >= .10 and w > .06:
                ax.text(x0 + w / 2, y + h / 2, f"{count:g}\n{h * 100:.0f}%",
                        ha="center", va="center", fontsize=7,
                        color="white" if categories.index(category) % 2 == 0 else PALETTE["ink"])
            source_rows.append({"group": group, "category": category, "count": count,
                                "group_total": totals.loc[group], "group_width": width,
                                "within_group_fraction": fraction,
                                "x0": x0, "y0": y, "rect_width": w, "rect_height": h})
            y += h
        ax.text(x0 + w / 2, -.055, f"{_wrap(group, 16)}\nn={totals.loc[group]:g}",
                ha="center", va="top", fontsize=8, transform=ax.transData)
        x += width
    ax.set_xlim(0, 1)
    ax.set_ylim(-.15, 1.02)
    ax.set_yticks([0, .25, .5, .75, 1], ["0", "25", "50", "75", "100"])
    ax.set_ylabel("Within-group proportion")
    ax.set_xlabel("Group width proportional to total count")
    ax.set_xticks([])
    handles = [Rectangle((0, 0), 1, 1, facecolor=palette[c], label=c) for c in categories]
    ax.legend(handles=handles, title="Category", ncol=min(4, len(categories)),
              loc="upper center", bbox_to_anchor=(.5, 1.10), frameon=False)
    source = pd.DataFrame(source_rows)
    required = ["Group width proportional to total count", "Within-group proportion"]
    stats = {"groups": len(groups), "categories": len(categories),
             "area": "group width × within-group fraction; zero counts retained in source"}
    return _finish(spec, fig, "stacked_bar", required, stats, demo), source


def _treemap(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        hierarchy = {"Metabolism": ["Glycolysis", "Lipid", "Amino acid"],
                     "Immune": ["Interferon", "T-cell", "Complement"],
                     "Signaling": ["MAPK", "PI3K", "Wnt"],
                     "Structure": ["Matrix", "Cytoskeleton"]}
        for parent, children in hierarchy.items():
            for child in children:
                rows.append({"label": child, "value": float(rng.integers(12, 90)), "parent": parent})
        df = pd.DataFrame(rows)
    else:
        df = df.copy()
        require_columns(df, "label", "value", "parent")
        numeric(df, "value")
    df["label"] = df["label"].astype(str)
    df["parent"] = df["parent"].astype(str).replace({"nan": "", "None": ""})
    records, nodes, children, weights = _hierarchy(df)
    rects, roots = _tree_rectangles(records, nodes, children, weights)
    leaf_rects = {k: v for k, v in rects.items() if not children.get(k)}
    total = sum(weights[r] for r in roots)
    parents = list(dict.fromkeys(r["parent"] for r in records if r["parent"] in nodes))
    palette = colors_for(parents or roots)
    fig, ax = _single(spec, width="double", n_items=len(leaf_rects), height=115)
    for label, (x0, x1, depth) in rects.items():
        if children.get(label):
            continue
        parent = nodes[label]["parent"] or label
        color = palette.get(parent, PALETTE["blue"])
        ax.add_patch(Rectangle((x0, 0), x1 - x0, 1, facecolor=color,
                               edgecolor="white", linewidth=1.0, alpha=.86))
        width, height = x1 - x0, 1.0
        if width * total >= .045 and width > .055:
            max_chars = max(6, int(width * 70))
            ax.text((x0 + x1) / 2, .56, _wrap(label, max_chars), ha="center", va="center",
                    fontsize=7 if width > .1 else 6, color="white" if parent in parents[::2] else PALETTE["ink"])
            ax.text((x0 + x1) / 2, .30, f"{weights[label]:.3g}", ha="center", va="center",
                    fontsize=6, color="white" if parent in parents[::2] else PALETTE["ink"])
    # Parent headers make the hierarchy explicit without nested plotting libraries.
    for parent in parents:
        x0, x1, _ = rects[parent]
        if x1 - x0 > .05:
            ax.text((x0 + x1) / 2, .985, _wrap(parent, max(8, int((x1 - x0) * 60))),
                    ha="center", va="top", fontsize=8, color=PALETTE["ink"],
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": .65, "pad": 1})
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title("Rectangle area encodes value; labels omitted only on narrow tiles", fontsize=10, pad=6)
    source = pd.DataFrame(records)
    source["resolved_value"] = source["label"].map(weights)
    source["x0"] = source["label"].map(lambda k: rects.get(k, (np.nan,))[0])
    source["x1"] = source["label"].map(lambda k: rects.get(k, (np.nan, np.nan))[1])
    source["area_fraction"] = source["label"].map(weights) / total
    required = ["Rectangle area encodes value"]
    stats = {"leaves": len(leaf_rects), "parents": len(parents), "total_value": total,
             "layout": "weighted slice-and-dice rectangles; no squarify dependency"}
    return _finish(spec, fig, "network", required, stats, demo), source


def _icicle(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        for level, parent, labels in [
            (0, "", ["All"]),
            (1, "All", ["Cell", "Host"]),
            (2, "Cell", ["Cycle", "Death", "Signaling"]),
            (2, "Host", ["Immune", "Matrix"]),
        ]:
            for label in labels:
                rows.append({"level": level, "label": label, "parent": parent,
                             "value": np.nan if level < 2 else float(rng.integers(10, 50))})
        df = pd.DataFrame(rows)
    else:
        df = df.copy()
        require_columns(df, "level", "label", "parent", "value")
        numeric(df, "level", "value")
    df["label"] = df["label"].astype(str)
    df["parent"] = df["parent"].astype(str).replace({"nan": "", "None": ""})
    records, nodes, children, weights = _hierarchy(df)
    rects, roots = _tree_rectangles(records, nodes, children, weights)
    levels = sorted({int(r["level"]) for r in records})
    level_to_y = {level: len(levels) - 1 - i for i, level in enumerate(levels)}
    palette = {level: group_color(i) for i, level in enumerate(levels)}
    fig, ax = _single(spec, width="double", n_items=len(records), height=115)
    total = sum(weights[r] for r in roots)
    for label, (x0, x1, depth) in rects.items():
        rec = nodes[label]
        level = int(rec["level"])
        y = level_to_y[level]
        ax.add_patch(Rectangle((x0, y), x1 - x0, .94, facecolor=palette[level],
                               edgecolor="white", linewidth=.7,
                               alpha=.88 if level == 0 else .72 + .06 * level))
        width = x1 - x0
        if width * total > .035 and width > .035:
            ax.text((x0 + x1) / 2, y + .47, _wrap(label, max(7, int(width * 70))),
                    ha="center", va="center", fontsize=7 if width > .1 else 6,
                    color="white" if level in {0, 2} else PALETTE["ink"])
    ax.set_xlim(0, 1)
    ax.set_ylim(-.05, len(levels))
    ax.set_yticks([level_to_y[l] + .47 for l in levels], [f"Level {l}" for l in levels])
    ax.set_xticks([])
    ax.set_xlabel("Partition width within each parent")
    for spine in ["top", "right", "bottom"]:
        ax.spines[spine].set_visible(False)
    source = pd.DataFrame(records)
    source["resolved_value"] = source["label"].map(weights)
    source["x0"] = source["label"].map(lambda k: rects[k][0])
    source["x1"] = source["label"].map(lambda k: rects[k][1])
    source["area_fraction"] = source["label"].map(weights) / total
    required = ["Partition width within each parent"]
    stats = {"levels": len(levels), "nodes": len(records), "orientation": "root at top",
             "labels": "narrow partitions omitted to avoid overlap"}
    return _finish(spec, fig, "none", required, stats, demo), source


def _sunburst(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        branches = {"A": ["A1", "A2", "A3"], "B": ["B1", "B2"], "C": ["C1", "C2", "C3", "C4"]}
        rows.append({"level": 0, "label": "Root", "parent": "", "value": np.nan})
        for parent, kids in branches.items():
            rows.append({"level": 1, "label": parent, "parent": "Root", "value": np.nan})
            for kid in kids:
                rows.append({"level": 2, "label": kid, "parent": parent,
                             "value": float(rng.integers(8, 35))})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["level", "label", "parent"], ["level"])
        if "value" not in df:
            df["value"] = np.nan
        numeric(df, "value")
    df = df.copy()
    df["label"] = df["label"].astype(str)
    df["parent"] = df["parent"].astype(str).replace({"nan": "", "None": ""})
    records, nodes, children, weights = _hierarchy(df)
    rects, roots = _tree_rectangles(records, nodes, children, weights)
    levels = sorted({int(r["level"]) for r in records})
    palette = colors_for([r["parent"] or r["label"] for r in records])
    fig, ax = _single(spec, polar=True, n_items=len(records), height=115)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ring_width = 1.0 / max(1, len(levels))
    level_to_ring = {level: i for i, level in enumerate(levels)}
    total = sum(weights[r] for r in roots)
    for label, (x0, x1, depth) in rects.items():
        level = int(nodes[label]["level"])
        r0 = level_to_ring[level] * ring_width + .04
        r1 = r0 + ring_width * .94
        start, end = x0 * 2 * np.pi, x1 * 2 * np.pi
        ntheta = max(2, int((end - start) * 30))
        theta = np.linspace(start, end, ntheta)
        verts = list(zip(theta, np.full_like(theta, r0))) + list(zip(theta[::-1], np.full_like(theta[::-1], r1)))
        color = palette[nodes[label]["parent"] or label]
        ax.add_patch(Polygon(verts, closed=True, facecolor=color, edgecolor="white",
                             linewidth=.65, alpha=.72 + .07 * level))
        angle = (start + end) / 2
        frac = x1 - x0
        if frac > .055 and end - start > .12:
            rotation = math.degrees(angle)
            if 90 < rotation < 270:
                rotation += 180
            ax.text(angle, (r0 + r1) / 2, _wrap(label, 10), fontsize=6.5,
                    ha="center", va="center", rotation=rotation, rotation_mode="anchor",
                    color=PALETTE["ink"], clip_on=True)
    ax.set_ylim(0, 1.12)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines["polar"].set_visible(False)
    ax.grid(False)
    ax.set_title("Sunburst · angle and area show hierarchical contribution", fontsize=10, pad=12)
    source = df.copy()
    source["resolved_value"] = source["label"].map(weights)
    source["start_fraction"] = source["label"].map(lambda k: rects[k][0])
    source["end_fraction"] = source["label"].map(lambda k: rects[k][1])
    source["angle_start_radians"] = source["start_fraction"] * 2 * np.pi
    source["angle_end_radians"] = source["end_fraction"] * 2 * np.pi
    required = ["Sunburst", "hierarchical contribution"]
    stats = {"levels": len(levels), "nodes": len(records), "total_value": total,
             "labels": "only angularly readable sectors are labeled"}
    return _finish(spec, fig, "polar", required, stats, demo), source


def _packed_circles(spec, df, rng):
    demo = df is None
    if demo:
        groups = ["Pathways", "Cell types", "Targets"]
        rows = []
        for group in groups:
            for i in range(5):
                rows.append({"label": f"{group[0]}{i + 1}", "value": float(rng.uniform(5, 35)),
                             "group": group})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["label", "value", "group"], ["value"])
        if (df["value"] <= 0).any():
            raise ValueError("packed-circle values must be positive")
    df = df.copy()
    df["label"] = df["label"].astype(str)
    df["group"] = df["group"].astype(str)
    groups = list(dict.fromkeys(df["group"]))
    palette = colors_for(groups)
    fig, ax = _single(spec, width="double", n_items=len(df), height=115,
                      legend_items=len(groups))
    _set_chart_rect(fig, bottom=.08, top=.82)
    # Deterministic spiral packing; circle areas are proportional to values.
    radii = np.sqrt(df["value"].to_numpy(float))
    order = np.argsort(-radii)
    placed = []
    for idx in order:
        r = radii[idx]
        if not placed:
            x = y = 0.0
        else:
            best = None
            for ring in range(1, 80):
                candidates = ring * r * .75
                for angle in np.linspace(0, 2 * np.pi, max(12, ring * 18), endpoint=False):
                    cx, cy = candidates * np.cos(angle), candidates * np.sin(angle)
                    if all(math.hypot(cx - px, cy - py) >= r + pr + .10 for px, py, pr in placed):
                        score = math.hypot(cx, cy)
                        if best is None or score < best[0]:
                            best = (score, cx, cy)
                if best is not None:
                    break
            if best is None:
                raise RuntimeError("could not pack circles; reduce number of items")
            _, x, y = best
        placed.append((x, y, r))
        group = df.iloc[idx]["group"]
        ax.add_patch(plt.Circle((x, y), r, facecolor=palette[group], alpha=.82,
                               edgecolor="white", linewidth=.8))
        if r >= np.median(radii) * 1.05:
            ax.text(x, y, _wrap(df.iloc[idx]["label"], 10), ha="center", va="center",
                    fontsize=6.5, color="white")
    xs = [p[0] for p in placed]
    ys = [p[1] for p in placed]
    rs = [p[2] for p in placed]
    ax.set_xlim(min(x - r for x, r in zip(xs, rs)) - .5, max(x + r for x, r in zip(xs, rs)) + .5)
    ax.set_ylim(min(y - r for y, r in zip(ys, rs)) - .5, max(y + r for y, r in zip(ys, rs)) + .5)
    ax.set_aspect("equal")
    ax.axis("off")
    handles = [plt.Line2D([], [], marker="o", ls="", ms=6, color=palette[g], label=g) for g in groups]
    ax.legend(handles=handles, title="Group", ncol=min(4, len(groups)), loc="upper center",
              bbox_to_anchor=(.5, 1.10), frameon=False)
    fig.suptitle("Circle area proportional to value; deterministic approximate packing",
                 fontsize=12, y=.985)
    source = df.copy()
    coordinates = pd.DataFrame(placed, index=order, columns=["x", "y", "radius"]).sort_index()
    source[["x", "y", "radius"]] = coordinates.to_numpy()
    source["area_fraction"] = source["value"] / source["value"].sum()
    required = ["Circle area proportional to value"]
    stats = {"circles": len(df), "packing": "deterministic spiral search; approximate non-overlap",
             "area_scale": "radius = sqrt(value)"}
    return _finish(spec, fig, "network", required, stats, demo), source


# ---------------------------------------------------------------------------
# 115-123: composition, ranking and effect sizes
# ---------------------------------------------------------------------------

def _waterfall(spec, df, rng):
    demo = df is None
    if demo:
        labels = ["Start", "Immune activation", "Cell cycle", "Metabolism", "Stromal", "End", "Unused"]
        labels = labels[:6]
        deltas = [100, 24, -17, 31, -12, 126]
        df = pd.DataFrame({"label": labels, "delta": deltas})
    else:
        df = _clean_df(df, ["label", "delta"], ["delta"])
    labels = df["label"].astype(str).tolist()
    deltas = df["delta"].to_numpy(float)
    is_start = labels[0].strip().lower() in {"start", "baseline", "initial", "total start"}
    is_end = labels[-1].strip().lower() in {"end", "final", "total end", "total"}
    running = 0.0
    rows = []
    fig, ax = _single(spec, n_items=len(df) + 1, height=max(spec.height_mm or 90, 105))
    _set_chart_rect(fig, bottom=.22, top=.94)
    xpos = 0
    xs, ticklabels = [], []

    def draw_total(label, value, x):
        ax.bar(x, value, bottom=0, width=.66, color=PALETTE["grey"], edgecolor="white", lw=.4)
        ax.annotate(f"{value:.3g}", (x, value), ha="center", va="bottom", fontsize=7,
                    xytext=(0, 3), textcoords="offset points")
        xs.append(x)
        ticklabels.append(_wrap(label, 16))
        rows.append({"label": label, "delta": value, "bar_type": "total",
                     "bottom": 0, "bar_height": value, "cumulative": value})

    if is_start:
        running = float(deltas[0])
        draw_total(labels[0], running, xpos)
        xpos += 1
        change_indices = range(1, len(deltas) - (1 if is_end else 0))
    else:
        change_indices = range(len(deltas) - (1 if is_end else 0))
    for i in change_indices:
        delta = float(deltas[i])
        before = running
        after = before + delta
        bottom = min(before, after)
        color = PALETTE["green"] if delta >= 0 else PALETTE["red"]
        ax.bar(xpos, abs(delta), bottom=bottom, width=.66, color=color,
               edgecolor="white", lw=.4)
        if xpos > 0:
            ax.plot([xpos - 1 + .33, xpos - .33], [before, before],
                    color=PALETTE["grey"], lw=.55, ls=":")
        ax.annotate(f"{delta:+.3g}", (xpos, max(before, after)), ha="center",
                    va="bottom" if delta >= 0 else "top", fontsize=7,
                    xytext=(0, 3 if delta >= 0 else -3), textcoords="offset points")
        xs.append(xpos)
        ticklabels.append(_wrap(labels[i], 12))
        rows.append({"label": labels[i], "delta": delta, "bar_type": "change",
                     "bottom": bottom, "bar_height": abs(delta), "cumulative": after})
        running = after
        xpos += 1
    final_supplied = float(deltas[-1]) if is_end else running
    if is_end:
        if not math.isclose(final_supplied, running, rel_tol=1e-7, abs_tol=1e-7):
            raise ValueError(f"Final total {final_supplied:g} does not match cumulative {running:g}")
        draw_total(labels[-1], final_supplied, xpos)
    else:
        draw_total("End", running, xpos)
    ax.axhline(0, color=PALETTE["grey"], lw=.6)
    ax.set_xticks(xs, ticklabels, rotation=0, ha="center")
    ax.set_ylabel("Contribution / total")
    ax.set_xlabel("Sequential change")
    ax.set_ylim(min(0, min(r["bottom"] for r in rows)) * 1.12,
                max(r["bottom"] + r["bar_height"] for r in rows) * 1.18 + 1e-9)
    source = pd.DataFrame(rows)
    required = ["Sequential change", "Contribution / total"]
    stats = {"steps": len(source), "start_total": float(deltas[0]) if is_start else 0.0,
             "end_total": running, "final_added": not is_end}
    return _finish(spec, fig, "bar", required, stats, demo), source


def _pareto(spec, df, rng):
    demo = df is None
    if demo:
        labels = [f"Cause {i + 1}" for i in range(10)]
        values = np.array([46, 31, 22, 16, 12, 9, 7, 5, 3, 2], float)
        df = pd.DataFrame({"label": labels, "value": values})
    else:
        df = _clean_df(df, ["label", "value"], ["value"])
        if (df["value"] < 0).any():
            raise ValueError("Pareto contributions must be nonnegative")
    work = df.groupby("label", as_index=False)["value"].sum()
    work = work.sort_values("value", ascending=False).reset_index(drop=True)
    total = work["value"].sum()
    if total <= 0:
        raise ValueError("Pareto total must be positive")
    work["cumulative_fraction"] = work["value"].cumsum() / total
    x = np.arange(len(work))
    fig, ax = _single(spec, width="double", n_items=len(work), height=90)
    bars = ax.bar(x, work["value"], color=PALETTE["blue"], width=.72)
    ax.set_ylabel("Contribution")
    ax.set_xlabel("Ranked category")
    ax.set_xticks(x, [_wrap(v, 15) for v in work["label"]], rotation=35, ha="right")
    ax2 = ax.twinx()
    ax2.plot(x, work["cumulative_fraction"] * 100, color=PALETTE["orange"],
             marker="o", ms=3.5, lw=1.1)
    ax2.axhline(80, color=PALETTE["grey"], ls="--", lw=.6)
    ax2.set_ylim(0, 108)
    ax2.set_yticks([0, 20, 40, 60, 80, 100])
    ax2.set_ylabel("Cumulative contribution (%)", color=PALETTE["orange"])
    cutoff = int(np.argmax(work["cumulative_fraction"].to_numpy() >= .8)) + 1
    ax2.annotate(f"80% reached at {cutoff}", (cutoff - 1, 80), xytext=(6, -14),
                 textcoords="offset points", fontsize=7, color=PALETTE["grey"])
    required = ["Cumulative contribution (%)", "Ranked category"]
    stats = {"categories": len(work), "total": total, "categories_to_80_percent": cutoff,
             "aggregation": "sum duplicate labels"}
    fig, required, stats = _finish(spec, fig, "bar", required, stats, demo)
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color("#33383F")
    return fig, work, required, stats


def _funnel(spec, df, rng):
    demo = df is None
    if demo:
        stages = ["Visited", "Signed up", "Activated", "Subscribed", "Renewed"]
        counts = [1200, 760, 480, 250, 160]
        df = pd.DataFrame({"stage": stages, "count": counts})
    else:
        df = _clean_df(df, ["stage", "count"], ["count"])
        if (df["count"] < 0).any():
            raise ValueError("funnel counts must be nonnegative")
    df = df.copy()
    df["stage"] = df["stage"].astype(str)
    stages = df["stage"].tolist()
    counts = df["count"].to_numpy(float)
    if counts[0] <= 0:
        raise ValueError("first funnel count must be positive")
    fig, ax = _single(spec, n_items=len(df), height=90)
    y_positions = np.arange(len(stages))[::-1]
    max_count = counts[0]
    for i, (stage, count, y) in enumerate(zip(stages, counts, y_positions)):
        left = -count / max_count / 2
        right = count / max_count / 2
        if i + 1 < len(stages):
            next_count = counts[i + 1]
            next_y = y_positions[i + 1]
            poly = Polygon([(left, y + .38), (right, y + .38),
                            (next_count / max_count / 2, next_y - .38),
                            (-next_count / max_count / 2, next_y - .38)],
                           facecolor=group_color(i), alpha=.72, edgecolor="white", lw=.6)
            ax.add_patch(poly)
        ax.text(0, y, f"{count:,.0f}  ·  {count / max_count * 100:.1f}%",
                ha="center", va="center", fontsize=8,
                color="white" if i < 3 else PALETTE["ink"])
        if i + 1 < len(stages):
            conversion = counts[i + 1] / count if count else np.nan
            ax.text(.54, (y + y_positions[i + 1]) / 2,
                    f"step {conversion * 100:.1f}%", fontsize=7, va="center",
                    color=PALETTE["grey"])
    ax.set_yticks(y_positions, [_wrap(s, 24) for s in stages])
    ax.set_xlim(-.72, .78)
    ax.set_ylim(-.6, len(stages) - .4)
    ax.set_xticks([])
    ax.set_xlabel("Width normalized to first stage")
    source = df.copy()
    source["fraction_of_first"] = counts / max_count
    source["step_conversion"] = np.r_[np.nan, counts[1:] / np.maximum(counts[:-1], 1)]
    required = ["Width normalized to first stage"]
    stats = {"stages": len(stages), "overall_retention": counts[-1] / max_count,
             "order": "input row order is stage order"}
    return _finish(spec, fig, "bar", required, stats, demo), source


def _bullet(spec, df, rng):
    demo = df is None
    if demo:
        labels = ["Precision", "Recall", "F1", "Specificity", "Calibration"]
        value = rng.uniform(.55, .92, len(labels))
        target = rng.uniform(.65, .9, len(labels))
        df = pd.DataFrame({"label": labels, "value": value, "target": target})
    else:
        df = _clean_df(df, ["label", "value", "target"], ["value", "target"])
    df = df.copy()
    df["label"] = df["label"].astype(str)
    n = len(df)
    y = np.arange(n)[::-1]
    fig, ax = _single(spec, n_items=n, height=spec.height_mm or 85)
    target = df["target"].to_numpy(float)
    value = df["value"].to_numpy(float)
    upper = max(float(np.max(value)), float(np.max(target)), 1.0) * 1.12
    # Explicit optional qualitative ranges; otherwise transparent target-relative bands.
    range_cols = [c for c in ["poor", "satisfactory", "good", "range1", "range2", "range3"]
                  if c in df.columns]
    if {"poor", "satisfactory", "good"}.issubset(df.columns):
        numeric(df, "poor", "satisfactory", "good")
        bands = df[["poor", "satisfactory", "good"]].to_numpy(float)
        band_mode = "supplied poor/satisfactory/good thresholds"
    elif {"range1", "range2", "range3"}.issubset(df.columns):
        numeric(df, "range1", "range2", "range3")
        bands = df[["range1", "range2", "range3"]].to_numpy(float)
        band_mode = "supplied qualitative range endpoints"
    else:
        bands = np.column_stack([target * .6, target * .8, target])
        band_mode = "DEMO/visual default: 60%, 80%, 100% of target; replace with domain thresholds"
    for i, yi in enumerate(y):
        b = np.sort(np.maximum(bands[i], 0))
        edges = np.r_[0, b]
        greys = ["#E8EBEF", "#D5DCE2", "#BEC8D1"]
        for j in range(3):
            ax.barh(yi, max(0, edges[j + 1] - edges[j]), left=edges[j], height=.58,
                    color=greys[j], edgecolor="none")
        ax.barh(yi, value[i], height=.24, color=PALETTE["blue"], zorder=3)
        ax.plot([target[i], target[i]], [yi - .32, yi + .32], color=PALETTE["ink"],
                lw=1.2, zorder=4)
        ax.text(upper * 1.01, yi, f"{value[i]:.2g} / {target[i]:.2g}", va="center",
                fontsize=7, color=PALETTE["ink"])
    ax.set_yticks(y, [_wrap(v, 26) for v in df["label"]])
    ax.set_xlim(0, upper * 1.20)
    ax.set_xlabel("Actual value, qualitative range and target marker")
    ax.grid(axis="x", color="#E6E9ED", lw=.4)
    required = ["Actual value, qualitative range and target marker"]
    stats = {"items": n, "ranges": band_mode, "target": "vertical dark marker",
             "value": "blue bar"}
    return _finish(spec, fig, "lollipop", required, stats, demo), df


def _rank_dot(spec, df, rng, grouped=False):
    demo = df is None
    if grouped:
        if demo:
            labels = [f"Pathway {i + 1}" for i in range(10)]
            rows = []
            for i, label in enumerate(labels):
                for group, offset in [("Baseline", 0), ("Treatment", .35)]:
                    rows.append({"label": label, "group": group,
                                 "value": float(i * .25 + offset + rng.normal(0, .12))})
            df = pd.DataFrame(rows)
        else:
            df = _clean_df(df, ["label", "group", "value"], ["value"])
            df["group"] = df["group"].astype(str)
        df["label"] = df["label"].astype(str)
        totals = df.groupby("label")["value"].mean().sort_values()
        labels = totals.index.tolist()
        groups = list(dict.fromkeys(df["group"]))
        palette = colors_for(groups)
        fig, ax = _single(spec, n_items=len(labels), height=100,
                          legend_items=len(groups))
        y = np.arange(len(labels))
        offsets = np.linspace(-.16, .16, len(groups)) if len(groups) > 1 else np.array([0])
        for gi, group in enumerate(groups):
            sub = df[df["group"] == group].set_index("label").reindex(labels)
            yy = y + offsets[gi]
            ax.hlines(yy, 0, sub["value"], color=palette[group], lw=.65, alpha=.65)
            ax.scatter(sub["value"], yy, s=24, color=palette[group], edgecolor="white",
                       linewidth=.45, label=group, zorder=3)
        ax.axvline(0, color=PALETTE["grey"], lw=.55)
        ax.set_yticks(y, [_wrap(v, 28) for v in labels])
        ax.set_xlabel("Value")
        ax.set_ylabel("Label (ordered by mean across groups)")
        legend(ax, title="Group", ncol=min(3, len(groups)))
        required = ["Value", "ordered by mean across groups"]
        stats = {"labels": len(labels), "groups": len(groups), "layout": "grouped stems and dots"}
    else:
        if demo:
            labels = [f"Gene {i + 1:02d}" for i in range(14)]
            values = np.sort(rng.normal(1.2, .8, len(labels)))
            df = pd.DataFrame({"label": labels, "value": values})
        else:
            df = _clean_df(df, ["label", "value"], ["value"])
        work = df.groupby("label", as_index=False)["value"].mean().sort_values("value")
        labels = work["label"].astype(str).tolist()
        y = np.arange(len(work))
        fig, ax = _single(spec, n_items=len(work), height=100)
        ax.scatter(work["value"], y, s=25, color=PALETTE["blue"], edgecolor="white",
                   linewidth=.45, zorder=3)
        ax.axvline(0, color=PALETTE["grey"], lw=.55)
        for yi, value in zip(y, work["value"]):
            ax.text(value, yi + .20, f"{value:.2g}", fontsize=6.5, ha="center", va="bottom")
        ax.set_yticks(y, [_wrap(v, 28) for v in labels])
        ax.set_xlabel("Ranked value")
        ax.set_ylabel("Label")
        ax.grid(axis="x", color="#E6E9ED", lw=.4)
        required = ["Ranked value"]
        stats = {"labels": len(work), "order": "ascending value", "aggregation": "mean duplicate labels"}
    return _finish(spec, fig, "lollipop", required, stats, demo), work if not grouped else df


def _change_ci(spec, df, rng):
    demo = df is None
    if demo:
        labels = [f"Item {i + 1}" for i in range(10)]
        estimate = rng.normal(.35, .55, len(labels))
        err = rng.uniform(.18, .42, len(labels))
        before = rng.uniform(2, 5, len(labels))
        df = pd.DataFrame({"label": labels, "estimate": estimate,
                           "low": estimate - err, "high": estimate + err,
                           "before": before, "after": before + estimate})
    else:
        df = _clean_df(df, ["label", "estimate", "low", "high"],
                       ["estimate", "low", "high"])
        if {"before", "after"}.issubset(df.columns):
            numeric(df, "before", "after")
    df = df.copy()
    df["label"] = df["label"].astype(str)
    if (df["low"] > df["estimate"]).any() or (df["high"] < df["estimate"]).any():
        raise ValueError("CI must satisfy low <= estimate <= high")
    work = df.sort_values("estimate").reset_index(drop=True)
    y = np.arange(len(work))
    paired = {"before", "after"}.issubset(work.columns)
    if paired:
        fig, axes = _single(spec, nrows=1, ncols=2, width="double", n_items=len(work),
                            height=spec.height_mm or 100,
                            gridspec_kw={"width_ratios": [1.05, 1.35], "wspace": .32})
        ax_pair, ax = axes
        for i, row in work.iterrows():
            color = PALETTE["green"] if row["estimate"] >= 0 else PALETTE["red"]
            ax_pair.plot([0, 1], [row["before"], row["after"]], color=color,
                         lw=.65, alpha=.65, marker="o", ms=2.8)
        ax_pair.set_xticks([0, 1], ["Before", "After"])
        ax_pair.set_ylabel("Paired measurement")
        ax_pair.set_title("Within-item change", fontsize=10)
        ax_pair.set_xlim(-.25, 1.25)
    else:
        fig, ax = _single(spec, n_items=len(work), height=spec.height_mm or 95)
    colors = [PALETTE["green"] if e >= 0 else PALETTE["red"] for e in work["estimate"]]
    for i, row in work.iterrows():
        color = colors[i]
        ax.plot([0, row["estimate"]], [i, i], color=color, lw=.7, alpha=.45)
        ax.plot([row["low"], row["high"]], [i, i], color=PALETTE["grey"], lw=.85)
        ax.plot([row["low"], row["low"]], [i - .12, i + .12], color=PALETTE["grey"], lw=.7)
        ax.plot([row["high"], row["high"]], [i - .12, i + .12], color=PALETTE["grey"], lw=.7)
        ax.scatter(row["estimate"], i, s=28, color=color, edgecolor="white", lw=.4, zorder=3)
    ax.axvline(0, color=PALETTE["ink"], lw=.7, ls="--")
    ax.set_yticks(y, [_wrap(v, 27) for v in work["label"]])
    ax.set_xlabel("Change estimate and 95% CI" if paired else
                  "Change estimate from zero reference and 95% CI")
    ax.set_ylabel("Item (ordered by change)")
    ax.set_title("Estimate + interval", fontsize=10)
    required = ["Change estimate", "95% CI"]
    stats = {"items": len(work), "paired_raw_values": paired,
             "reference": "before/after panel" if paired else "zero",
             "interval": "low/high columns as supplied"}
    return _finish(spec, fig, "forest", required, stats, demo), work


def _smd_forest(spec, df, rng):
    demo = df is None
    if demo:
        labels = [f"Outcome {i + 1}" for i in range(12)]
        estimate = np.linspace(-.65, .8, len(labels)) + rng.normal(0, .08, len(labels))
        err = rng.uniform(.12, .25, len(labels))
        df = pd.DataFrame({"label": labels, "estimate": estimate,
                           "low": estimate - 1.96 * err, "high": estimate + 1.96 * err})
    else:
        df = _clean_df(df, ["label", "estimate", "low", "high"], ["estimate", "low", "high"])
    if (df["low"] > df["estimate"]).any() or (df["high"] < df["estimate"]).any():
        raise ValueError("CI must satisfy low <= estimate <= high")
    df = df.copy()
    df["label"] = df["label"].astype(str)
    work = df.sort_values("estimate").reset_index(drop=True)
    y = np.arange(len(work))
    fig, ax = _single(spec, n_items=len(work), height=spec.height_mm or 100,
                      width="double" if any(len(x) > 24 for x in work["label"]) else "auto")
    for threshold in [-.8, -.5, -.2, .2, .5, .8]:
        ax.axvline(threshold, color="#E3E8EC" if abs(threshold) != .8 else "#CBD3DA",
                   lw=.55, ls=":" if abs(threshold) != .8 else "--", zorder=0)
    ax.axvline(0, color=PALETTE["ink"], lw=.75, zorder=1)
    for i, row in work.iterrows():
        color = PALETTE["blue"] if row["estimate"] >= 0 else PALETTE["orange"]
        ax.plot([row["low"], row["high"]], [i, i], color=color, lw=1.0)
        ax.plot([row["low"], row["low"]], [i - .13, i + .13], color=color, lw=.7)
        ax.plot([row["high"], row["high"]], [i - .13, i + .13], color=color, lw=.7)
        size = 30 + 25 / max(row["high"] - row["low"], .05)
        ax.scatter(row["estimate"], i, s=min(90, size), color=color,
                   edgecolor="white", linewidth=.5, zorder=3)
        ax.text(1.01, i, f"{row['estimate']:.2f} [{row['low']:.2f}, {row['high']:.2f}]",
                transform=ax.get_yaxis_transform(), va="center", fontsize=6.5)
    ax.set_yticks(y, [_wrap(v, 28) for v in work["label"]])
    ax.set_xlabel("Standardized mean difference (SMD) · 95% CI")
    ax.set_ylabel("Outcome (ordered by SMD)")
    ax.text(.01, 1.01, "dotted: ±0.2, ±0.5; dashed: ±0.8", transform=ax.transAxes,
            fontsize=6.5, color=PALETTE["grey"], va="bottom")
    required = ["Standardized mean difference", "95% CI"]
    stats = {"outcomes": len(work), "reference": 0,
             "thresholds": [-.8, -.5, -.2, .2, .5, .8],
             "point_size": "inverse CI width; illustrative precision encoding"}
    return _finish(spec, fig, "forest", required, stats, demo), work


def _subgroup_forest(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        subgroups = ["Age", "Sex", "Stage"]
        for si, subgroup in enumerate(subgroups):
            for j, level in enumerate(["Younger / female / early", "Older / male / advanced"][:2]):
                est = .2 + .22 * si + .18 * j
                lo, hi = est - .22, est + .22
                rows.append({"label": f"{level}", "estimate": est, "low": lo, "high": hi,
                             "subgroup": subgroup, "interaction_p": .08 + .07 * si})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["label", "estimate", "low", "high", "subgroup"],
                       ["estimate", "low", "high"])
        df["subgroup"] = df["subgroup"].astype(str)
    if (df["low"] > df["estimate"]).any() or (df["high"] < df["estimate"]).any():
        raise ValueError("CI must satisfy low <= estimate <= high")
    df = df.copy()
    df["label"] = df["label"].astype(str)
    subgroups = list(dict.fromkeys(df["subgroup"]))
    # Retain subgroup blocks, then rows in supplied order.
    df["_y"] = np.arange(len(df))[::-1]
    fig, ax = _single(spec, n_items=len(df) + len(subgroups), height=spec.height_mm or 110,
                      width="double")
    palette = colors_for(subgroups)
    ylabels, ypositions = [], []
    max_y = len(df) + len(subgroups) - 1
    cursor = max_y
    block_separators = []
    for si, subgroup in enumerate(subgroups):
        sub = df[df["subgroup"] == subgroup]
        cursor -= 1
        header_y = cursor
        ax.text(0, header_y, _wrap(subgroup, 40), fontsize=8, fontweight="bold",
                va="center", ha="left", transform=ax.get_yaxis_transform())
        ylabels.append(subgroup)
        ypositions.append(header_y)
        for _, row in sub.iterrows():
            cursor -= 1
            color = palette[subgroup]
            ax.plot([row["low"], row["high"]], [cursor, cursor], color=color, lw=1.0)
            ax.scatter(row["estimate"], cursor, s=30, color=color,
                       edgecolor="white", linewidth=.4, zorder=3)
            ax.text(1.01, cursor, f"{row['estimate']:.2f} [{row['low']:.2f}, {row['high']:.2f}]",
                    transform=ax.get_yaxis_transform(), va="center", fontsize=6.5)
            ylabels.append("    " + _wrap(row["label"], 28))
            ypositions.append(cursor)
        if si < len(subgroups) - 1:
            block_separators.append(cursor - .5)
            cursor -= 1
    for sep in block_separators:
        ax.axhline(sep, color="#E1E6EA", lw=.6)
    ax.axvline(0, color=PALETTE["ink"], lw=.7, ls="--")
    ax.set_yticks(ypositions, ylabels)
    for tick, label in zip(ax.get_yticklabels(), ylabels):
        if not label.startswith("    "):
            tick.set_fontweight("bold")
    ax.set_xlabel("Effect estimate and 95% CI")
    ax.set_ylabel("Subgroup / level")
    if "interaction_p" in df:
        pvals = pd.to_numeric(df["interaction_p"], errors="coerce").dropna().unique()
        if len(pvals):
            # Each interaction p belongs to a subgroup row; display one per block.
            ptext = "; ".join(f"{g}: p={pd.to_numeric(df.loc[df.subgroup == g, 'interaction_p'], errors='coerce').dropna().iloc[0]:.3g}"
                              for g in subgroups
                              if pd.to_numeric(df.loc[df.subgroup == g, 'interaction_p'], errors='coerce').notna().any())
            ax.text(.01, 1.01, f"Interaction tests: {ptext}", transform=ax.transAxes,
                    fontsize=6.5, va="bottom", color=PALETTE["grey"])
    ax.text(.99, .01, "Within-subgroup CIs do not prove interaction", transform=ax.transAxes,
            fontsize=6.5, ha="right", va="bottom", color=PALETTE["grey"])
    required = ["Effect estimate and 95% CI", "interaction"]
    stats = {"subgroups": len(subgroups), "levels": len(df),
             "interaction_note": "only supplied interaction_p values are shown; no test computed"}
    source = df.drop(columns="_y")
    return _finish(spec, fig, "forest", required, stats, demo), source


# ---------------------------------------------------------------------------
# 124-135: prediction, calibration and model explanations
# ---------------------------------------------------------------------------

def _demo_classification(rng, n=260, models=("Model A", "Model B", "Model C")):
    y = rng.binomial(1, .34, n)
    frames = []
    for i, model in enumerate(models):
        separation = .65 + .55 * i
        score = rng.normal(-.35, .85, n) + y * separation
        score = 1 / (1 + np.exp(-score))
        frames.append(pd.DataFrame({"score": score, "outcome": y, "model": model}))
    return pd.concat(frames, ignore_index=True)


def _roc_pr_multi(spec, df, rng, *, precision=False):
    demo = df is None
    if demo:
        df = _demo_classification(rng)
    else:
        df = _clean_df(df, ["score", "outcome", "model"], ["score"])
        df["model"] = df["model"].astype(str)
    y, positive, negative = _binary_outcome(df["outcome"])
    df = df.copy()
    df["_y"] = y
    models = list(dict.fromkeys(df["model"]))
    if len(models) > 8:
        raise ValueError("multi-model comparison supports at most 8 models")
    fig, ax = _single(spec, width="double" if len(models) > 3 else "auto",
                      n_items=len(df), height=95, legend_items=len(models))
    palette = colors_for(models)
    source_rows = []
    metrics = {}
    for model in models:
        sub = df[df["model"] == model]
        y_true = sub["_y"].to_numpy()
        score = sub["score"].to_numpy(float)
        if len(np.unique(y_true)) != 2:
            raise ValueError(f"model {model!r} needs both outcome classes")
        baseline = float(y_true.mean())
        if precision:
            prec, rec, thresholds = precision_recall_curve(y_true, score)
            ap = average_precision_score(y_true, score)
            metrics[model] = ap
            ax.plot(rec, prec, lw=1.2, color=palette[model],
                    label=f"{model} · AP={ap:.3f}")
            n = min(len(rec), len(thresholds) + 1)
            for i in range(n):
                source_rows.append({"model": model, "recall": rec[i], "precision": prec[i],
                                    "threshold": thresholds[i] if i < len(thresholds) else np.nan,
                                    "average_precision": ap})
        else:
            fpr, tpr, thresholds = roc_curve(y_true, score)
            area = auc(fpr, tpr)
            metrics[model] = area
            ax.plot(fpr, tpr, lw=1.2, color=palette[model],
                    label=f"{model} · AUC={area:.3f}")
            for i in range(len(fpr)):
                source_rows.append({"model": model, "false_positive_rate": fpr[i],
                                    "true_positive_rate": tpr[i],
                                    "threshold": thresholds[i], "auc": area})
    if precision:
        ax.axhline(baseline, color=PALETTE["grey"], ls="--", lw=.65,
                   label=f"Prevalence={baseline:.3f}")
        ax.set_xlabel("Recall (sensitivity)")
        ax.set_ylabel("Precision (PPV)")
        ax.set_xlim(0, 1.02)
        ax.set_ylim(0, 1.04)
        ax.set_xticks(np.linspace(0, 1, 6))
        ax.set_yticks(np.linspace(0, 1, 6))
        required = ["Recall (sensitivity)", "Precision (PPV)"]
        stats = {"average_precision": metrics, "prevalence": baseline,
                 "positive_class": positive}
    else:
        ax.plot([0, 1], [0, 1], ls="--", lw=.65, color=PALETTE["grey"], label="Chance")
        ax.set_xlabel("False positive rate (1 − specificity)")
        ax.set_ylabel("True positive rate (sensitivity)")
        ax.set_xlim(-.01, 1.01)
        ax.set_ylim(-.01, 1.02)
        ax.set_xticks(np.linspace(0, 1, 6))
        ax.set_yticks(np.linspace(0, 1, 6))
        required = ["False positive rate", "True positive rate"]
        stats = {"auc": metrics, "positive_class": positive}
    _set_chart_rect(fig, bottom=.12, top=.88)
    fig.text(.015, .975, "Scores per model · no confidence intervals or validation-unit pooling",
             fontsize=6.5, color=PALETTE["grey"], va="top", ha="left")
    legend(ax, title="Model", ncol=1 if len(models) <= 4 else 2, loc="lower left" if precision else "lower right",
           bbox=(.02, .02) if precision else (.98, .02))
    source = pd.DataFrame(source_rows)
    stats.update({"models": len(models), "observations": len(df),
                  "negative_class": negative,
                  "validation": "internal curves only; confirm independent validation unit"})
    return _finish(spec, fig, "pr" if precision else "roc", required, stats, demo), source


def _confusion(spec, df, rng, normalized=False):
    demo = df is None
    if demo:
        classes = ["Low", "Medium", "High"]
        matrix = np.array([[42, 7, 2], [9, 31, 6], [3, 8, 37]])
        rows = []
        for i, true in enumerate(classes):
            for j, pred in enumerate(classes):
                rows.append({"true_class": true, "predicted_class": pred, "count": int(matrix[i, j])})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["true_class", "predicted_class", "count"], ["count"])
        if (df["count"] < 0).any():
            raise ValueError("confusion counts must be nonnegative")
    work = df.copy()
    work["true_class"] = work["true_class"].astype(str)
    work["predicted_class"] = work["predicted_class"].astype(str)
    table = work.pivot_table(index="true_class", columns="predicted_class",
                              values="count", aggfunc="sum", fill_value=0)
    true_classes = list(dict.fromkeys(work["true_class"]))
    pred_classes = list(dict.fromkeys(work["predicted_class"]))
    table = table.reindex(index=true_classes, columns=pred_classes, fill_value=0).fillna(0)
    counts = table.to_numpy(float)
    row_totals = counts.sum(axis=1)
    if (row_totals <= 0).any():
        raise ValueError("every true class needs a positive total count")
    fractions = counts / row_totals[:, None]
    shown = fractions if normalized else counts
    fig, ax = _single(spec, n_items=len(true_classes), colorbar=True,
                      height=spec.height_mm or 85,
                      width="double" if len(pred_classes) > 4 else "auto")
    im = ax.imshow(shown, cmap=cmap("blues"), vmin=0,
                   vmax=1 if normalized else max(1, counts.max()))
    for i in range(len(true_classes)):
        for j in range(len(pred_classes)):
            text = f"{fractions[i, j] * 100:.1f}%" if normalized else f"{counts[i, j]:g}"
            if not normalized and counts[i, j] > 0:
                text += f"\n{fractions[i, j] * 100:.0f}%"
            ax.text(j, i, text, ha="center", va="center", fontsize=7,
                    color="white" if shown[i, j] > .58 * im.norm.vmax else PALETTE["ink"])
    ax.set_xticks(range(len(pred_classes)), [_wrap(x, 16) for x in pred_classes],
                  rotation=35, ha="right")
    ax.set_yticks(range(len(true_classes)), [_wrap(x, 20) for x in true_classes])
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class")
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    colorbar(fig, im, ax, "Within-true-class fraction" if normalized else "Count")
    source_rows = []
    for i, true in enumerate(true_classes):
        for j, pred in enumerate(pred_classes):
            source_rows.append({"true_class": true, "predicted_class": pred,
                                "count": counts[i, j], "true_total": row_totals[i],
                                "recall_fraction": fractions[i, j],
                                "display_value": shown[i, j]})
    source = pd.DataFrame(source_rows)
    correct = np.trace(counts) if counts.shape[0] == counts.shape[1] else np.nan
    accuracy = correct / counts.sum() if counts.shape[0] == counts.shape[1] else np.nan
    required = ["Predicted class", "True class"]
    stats = {"normalized": normalized, "accuracy": accuracy,
             "normalization": "each true-class row sums to 1" if normalized else "raw counts",
             "total_count": counts.sum()}
    return _finish(spec, fig, "heatmap", required, stats, demo), source


def _gains_lift(spec, df, rng, *, lift=False):
    demo = df is None
    if demo:
        df = pd.DataFrame({"score": rng.normal(size=300) + rng.binomial(1, .32, 300) * .9,
                           "outcome": rng.binomial(1, .32, 300)})
        # Keep a deterministic but informative score/outcome relationship.
        y = df["outcome"].to_numpy()
        df["score"] = rng.normal(size=300) + y * 1.1
    else:
        df = _clean_df(df, ["score", "outcome"], ["score"])
    y, positive, _ = _binary_outcome(df["outcome"])
    score = df["score"].to_numpy(float)
    order = np.argsort(-score, kind="stable")
    y = y[order]
    total_pos = y.sum()
    if total_pos <= 0:
        raise ValueError("gains/lift require at least one positive outcome")
    n = len(y)
    selected = np.arange(1, n + 1)
    population = selected / n
    captured = np.cumsum(y) / total_pos
    prevalence = total_pos / n
    response = np.cumsum(y) / selected
    lift_values = response / prevalence
    pop = np.r_[0.0, population]
    gain = np.r_[0.0, captured]
    lift_curve = np.r_[np.nan, lift_values]
    fig, ax = _single(spec, n_items=n, height=90)
    if lift:
        ax.plot(pop[1:], lift_curve[1:], color=PALETTE["blue"], lw=1.3)
        ax.axhline(1, color=PALETTE["grey"], ls="--", lw=.7, label="Random = 1")
        ax.set_ylabel("Cumulative lift")
        ax.set_ylim(0, max(2.0, np.nanmax(lift_values) * 1.12))
        required = ["Cumulative lift", "Population fraction"]
        stats = {"baseline_lift": 1, "maximum_cumulative_lift": float(np.nanmax(lift_values))}
    else:
        ax.plot(pop, gain, color=PALETTE["blue"], lw=1.4, label="Model ranking")
        ax.plot([0, 1], [0, 1], color=PALETTE["grey"], ls="--", lw=.7, label="Random")
        ax.set_ylabel("Cumulative positive capture")
        ax.set_ylim(0, 1.03)
        required = ["Cumulative positive capture", "Population fraction"]
        stats = {"positive_class": positive, "positives": int(total_pos),
                 "capture_at_20_percent": float(captured[max(0, math.ceil(.2 * n) - 1)])}
    ax.set_xlabel("Population fraction selected by descending score")
    ax.set_xlim(0, 1.01)
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    legend(ax, ncol=2, bbox=(.5, 1.04))
    source = pd.DataFrame({"population_fraction": pop, "cumulative_capture": gain,
                          "cumulative_lift": lift_curve,
                          "selected_count": np.r_[0, selected],
                          "score_threshold": np.r_[score[order][0] + 1e-12, score[order]]})
    stats.update({"observations": n, "prevalence": prevalence,
                  "ranking": "descending score; stable ties"})
    return _finish(spec, fig, "roc", required, stats, demo), source


def _calibration_hist(spec, df, rng):
    demo = df is None
    if demo:
        n = 480
        score = rng.beta(2.2, 2.8, n)
        outcome = rng.binomial(1, np.clip(.15 + .75 * score, 0, 1))
        df = pd.DataFrame({"score": score, "outcome": outcome})
    else:
        df = _clean_df(df, ["score", "outcome"], ["score"])
    y, positive, _ = _binary_outcome(df["outcome"])
    score = df["score"].to_numpy(float)
    if score.min() < 0 or score.max() > 1:
        raise ValueError("calibration scores must be probabilities in [0, 1]")
    work = pd.DataFrame({"score": score, "outcome": y})
    # Fixed probability bins make reliability curves comparable across datasets.
    work["bin"] = np.minimum(9, np.floor(score * 10).astype(int))
    grouped = work.groupby("bin", observed=True).agg(
        mean_score=("score", "mean"), observed_rate=("outcome", "mean"),
        n=("outcome", "size")).reset_index()
    grouped["se"] = np.sqrt(grouped["observed_rate"] * (1 - grouped["observed_rate"]) / grouped["n"])
    fig, axes = _single(spec, nrows=2, ncols=1, width="double", n_items=len(df),
                        height=spec.height_mm or 135,
                        gridspec_kw={"height_ratios": [1, 2.3], "hspace": .08})
    ax_hist, ax = axes
    bins = np.linspace(0, 1, 21)
    for outcome, color, label in [(0, PALETTE["blue"], "Negative"), (1, PALETTE["orange"], "Positive")]:
        ax_hist.hist(score[y == outcome], bins=bins, histtype="stepfilled", alpha=.35,
                     color=color, edgecolor=color, linewidth=.6, label=label)
    ax_hist.set_ylabel("Score count")
    ax_hist.tick_params(axis="x", labelbottom=False)
    legend(ax_hist, ncol=2, bbox=(.5, 1.10))
    ax.errorbar(grouped["mean_score"], grouped["observed_rate"],
                yerr=1.96 * grouped["se"], fmt="o-", ms=4, lw=1.1,
                color=PALETTE["blue"], ecolor=PALETTE["light_blue"],
                elinewidth=.8, capsize=2, label="Observed ± 95% normal SE")
    ax.plot([0, 1], [0, 1], ls="--", lw=.7, color=PALETTE["grey"], label="Perfect calibration")
    ax.set_xlim(0, 1)
    ax.set_ylim(-.03, 1.05)
    ax.set_xlabel("Mean predicted probability")
    ax.set_ylabel("Observed event frequency")
    legend(ax, ncol=2, bbox=(.5, 1.04))
    calibration = grouped.copy()
    calibration["row_type"] = "calibration"
    hist_rows = []
    for outcome in [0, 1]:
        counts, edges = np.histogram(score[y == outcome], bins=bins)
        for i, count in enumerate(counts):
            hist_rows.append({"row_type": "histogram", "outcome": outcome,
                              "bin_left": edges[i], "bin_right": edges[i + 1], "count": count})
    hist_source = pd.DataFrame(hist_rows)
    source = pd.concat([calibration, hist_source], ignore_index=True, sort=False)
    brier = float(np.mean((score - y) ** 2))
    required = ["Mean predicted probability", "Observed event frequency"]
    stats = {"bins": 10, "brier_score": brier, "positive_class": positive,
             "uncertainty": "normal approximation 95% SE by bin",
             "empty_bins_omitted": True}
    return _finish(spec, fig, "calibration", required, stats, demo), source


def _learning_validation(spec, df, rng, variant):
    demo = df is None
    if variant == "validation":
        if demo:
            parameter = np.array([0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30])
            train = .98 - .18 * np.exp(-parameter / 3)
            validation = .58 + .25 * (1 - np.exp(-parameter / .4)) - .025 * np.maximum(parameter - 3, 0) / 10
            df = pd.DataFrame({"parameter": parameter, "train_score": train,
                               "validation_score": validation,
                               "train_std": rng.uniform(.008, .02, len(parameter)),
                               "validation_std": rng.uniform(.015, .035, len(parameter))})
        else:
            df = _clean_df(df, ["parameter", "train_score", "validation_score"],
                           ["train_score", "validation_score"])
    else:
        if demo:
            n = np.array([20, 40, 70, 110, 160, 220, 300, 400])
            train = .99 - .20 * np.exp(-n / 80)
            validation = .60 + .24 * (1 - np.exp(-n / 110))
            df = pd.DataFrame({"n": n, "train_score": train, "validation_score": validation,
                               "train_std": rng.uniform(.006, .018, len(n)),
                               "validation_std": rng.uniform(.012, .03, len(n))})
        else:
            df = _clean_df(df, ["n", "train_score", "validation_score"],
                           ["n", "train_score", "validation_score"])
    xcol = "parameter" if variant == "validation" else "n"
    work = df.copy()
    if variant != "validation":
        work = work.sort_values("n").reset_index(drop=True)
    else:
        try:
            work["_xnum"] = pd.to_numeric(work["parameter"], errors="raise")
            work = work.sort_values("_xnum").reset_index(drop=True)
            numeric_x = True
        except (ValueError, TypeError):
            work["_xnum"] = np.arange(len(work))
            numeric_x = False
    x = work["_xnum"].to_numpy(float) if variant == "validation" else work["n"].to_numpy(float)
    fig, ax = _single(spec, width="double" if variant == "validation" else "auto",
                      n_items=len(work), height=90, legend_items=2)
    for score_col, std_col, color, label in [
        ("train_score", "train_std", PALETTE["blue"], "Training score"),
        ("validation_score", "validation_std", PALETTE["orange"], "Validation score"),
    ]:
        y = work[score_col].to_numpy(float)
        ax.plot(x, y, marker="o", ms=3.5, lw=1.15, color=color, label=label)
        if std_col in work.columns:
            numeric(work, std_col)
            std = work[std_col].to_numpy(float)
            if np.isfinite(std).all() and (std >= 0).all():
                ax.fill_between(x, y - std, y + std, color=color, alpha=.16,
                                label=f"{label} ± SD")
    ax.set_ylabel("Score")
    if variant == "validation":
        ax.set_xlabel("Model complexity parameter" if numeric_x else "Parameter category")
        if not numeric_x:
            ax.set_xticks(x, [_wrap(v, 14) for v in work["parameter"]], rotation=30, ha="right")
        else:
            ax.set_xscale("log") if np.all(x > 0) and np.ptp(x) > 10 else None
        best_i = int(work["validation_score"].idxmax())
        best_x = x[best_i]
        ax.axvline(best_x, color=PALETTE["grey"], ls="--", lw=.65)
        ax.annotate(f"Maximum validation\n{work.loc[best_i, 'parameter']}",
                    (best_x, work.loc[best_i, "validation_score"]),
                    xytext=(7, -24), textcoords="offset points", fontsize=7,
                    color=PALETTE["grey"])
        stats = {"best_validation_parameter": str(work.loc[best_i, "parameter"]),
                 "selection": "maximum supplied validation score; optimistic if also used for final reporting"}
        required = (["Model complexity parameter"] if numeric_x else ["Parameter category"]) + ["Validation score"]
    else:
        ax.set_xlabel("Training samples (n)")
        stats = {"training_sizes": len(work),
                 "gap_at_largest_n": float(work["train_score"].iloc[-1] - work["validation_score"].iloc[-1])}
        required = ["Training samples", "Validation score"]
    ax.set_ylim(max(0, np.nanmin(work[["train_score", "validation_score"]].to_numpy()) - .08), 1.04)
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    handles, labels_ = ax.get_legend_handles_labels()
    # Avoid duplicate entries for line and band with the same semantic label.
    unique = {}
    for handle, label in zip(handles, labels_):
        unique.setdefault(label, handle)
    ax.legend(unique.values(), unique.keys(), ncol=2, loc="upper center",
              bbox_to_anchor=(.5, 1.08), frameon=False)
    stats.update({"points": len(work), "uncertainty": "SD bands only if *_std supplied"})
    return _finish(spec, fig, "line", required, stats, demo), work.drop(columns=["_xnum"], errors="ignore")


def _risk_distribution(spec, df, rng):
    demo = df is None
    if demo:
        n = 360
        y = rng.binomial(1, .35, n)
        score = np.clip(rng.beta(2, 2, n) + y * .18, 0, 1)
        df = pd.DataFrame({"score": score, "outcome": y})
    else:
        df = _clean_df(df, ["score", "outcome"], ["score"])
    y, positive, _ = _binary_outcome(df["outcome"])
    score = df["score"].to_numpy(float)
    threshold = None
    if "threshold" in df.columns:
        thresholds = pd.to_numeric(df["threshold"], errors="coerce").dropna().unique()
        if len(thresholds):
            threshold = float(thresholds[0])
    if threshold is None and spec.options.get("threshold") is not None:
        threshold = float(spec.options["threshold"])
    fpr, tpr, thresholds = roc_curve(y, score)
    if threshold is None:
        valid = np.isfinite(thresholds)
        j = np.argmax(tpr[valid] - fpr[valid])
        threshold = float(thresholds[valid][j])
        threshold_source = "Youden J in-sample; validate threshold independently"
    else:
        threshold_source = "supplied threshold"
    fig, ax = _single(spec, n_items=len(df), height=95)
    _set_chart_rect(fig, bottom=.13, top=.85)
    if score.min() >= 0 and score.max() <= 1:
        bins = np.linspace(0, 1, 31)
    else:
        bins = np.histogram_bin_edges(score, bins=30)
    rows = []
    for outcome, color, label in [(0, PALETTE["blue"], "Negative"), (1, PALETTE["orange"], "Positive")]:
        counts, edges = np.histogram(score[y == outcome], bins=bins)
        ax.stairs(counts, edges, fill=True, alpha=.32, color=color, edgecolor=color,
                  linewidth=.7, label=label)
        for i, count in enumerate(counts):
            rows.append({"outcome": outcome, "bin_left": edges[i], "bin_right": edges[i + 1],
                         "count": count, "threshold": threshold})
    ax.axvline(threshold, color=PALETTE["ink"], ls="--", lw=.9)
    ax.annotate(f"threshold={threshold:.3g}", (threshold, 0),
                xytext=(5, 7) if threshold <= .72 else (-5, 7),
                textcoords="offset points", fontsize=7,
                va="bottom", ha="left" if threshold <= .72 else "right",
                color=PALETTE["ink"],
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": .8, "pad": 1.0})
    ax.set_xlabel("Risk score")
    ax.set_ylabel("Count")
    legend(ax, ncol=2, bbox=(.5, 1.04))
    source = pd.DataFrame(rows)
    stats = {"threshold": threshold, "threshold_source": threshold_source,
             "positive_class": positive, "observations": len(df), "bins": len(bins) - 1}
    return _finish(spec, fig, "histogram", ["Risk score", "threshold"], stats, demo), source


def _threshold_metrics(spec, df, rng):
    demo = df is None
    if demo:
        threshold = np.linspace(.05, .95, 19)
        sensitivity = 1 / (1 + np.exp((threshold - .45) * 9))
        specificity = 1 / (1 + np.exp(-(threshold - .5) * 9))
        precision = .25 + .65 * threshold
        df = pd.DataFrame({"threshold": threshold, "sensitivity": sensitivity,
                           "specificity": specificity, "precision": precision})
    else:
        df = _clean_df(df, ["threshold", "sensitivity", "specificity", "precision"],
                       ["threshold", "sensitivity", "specificity", "precision"])
    work = df.copy()
    for col in ["sensitivity", "specificity", "precision"]:
        if work[col].between(0, 100).all() and work[col].max() > 1.5:
            work[col] = work[col] / 100
        if not work[col].between(0, 1).all():
            raise ValueError(f"{col} must be fractions in [0,1] or percentages in [0,100]")
    work["f1"] = 2 * work["sensitivity"] * work["precision"] / np.maximum(
        work["sensitivity"] + work["precision"], 1e-12)
    work = work.sort_values("threshold").reset_index(drop=True)
    fig, ax = _single(spec, width="double", n_items=len(work), height=90)
    metrics = [("sensitivity", "Sensitivity / recall", PALETTE["blue"]),
               ("specificity", "Specificity", PALETTE["green"]),
               ("precision", "Precision / PPV", PALETTE["orange"]),
               ("f1", "F1", PALETTE["purple"])]
    for col, label, color in metrics:
        ax.plot(work["threshold"], work[col], marker="o", ms=2.8, lw=1.1,
                color=color, label=label)
    best = int(work["f1"].idxmax())
    ax.axvline(work.loc[best, "threshold"], color=PALETTE["grey"], ls="--", lw=.7)
    ax.scatter([work.loc[best, "threshold"]], [work.loc[best, "f1"]], s=32,
               facecolor="white", edgecolor=PALETTE["purple"], zorder=4)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Decision threshold")
    ax.set_ylabel("Metric value")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    legend(ax, ncol=4, bbox=(.5, 1.09))
    required = ["Decision threshold", "Sensitivity", "Specificity", "Precision"]
    stats = {"maximum_f1_threshold": float(work.loc[best, "threshold"]),
             "maximum_f1": float(work.loc[best, "f1"]),
             "f1": "computed from supplied sensitivity and precision",
             "threshold_caveat": "selected threshold requires independent validation"}
    return _finish(spec, fig, "line", required, stats, demo), work


def _shap_summary(spec, df, rng):
    demo = df is None
    if demo:
        features = [f"Feature {i + 1:02d}" for i in range(9)]
        rows = []
        n = 48
        for j, feature in enumerate(features):
            fv = rng.normal(size=n)
            effect = rng.uniform(.35, 1.25) * (1 if j % 2 == 0 else -.8)
            shap = effect * fv + rng.normal(0, .22, n)
            for i in range(n):
                rows.append({"feature": feature, "shap_value": shap[i], "feature_value": fv[i]})
        df = pd.DataFrame(rows)
    else:
        df = _clean_df(df, ["feature", "shap_value", "feature_value"],
                       ["shap_value", "feature_value"])
    work = df.copy()
    work["feature"] = work["feature"].astype(str)
    importance = work.groupby("feature")["shap_value"].apply(lambda s: np.mean(np.abs(s)))
    ordered = importance.sort_values().index.tolist()
    ymap = {feature: i for i, feature in enumerate(ordered)}
    fig, ax = _single(spec, n_items=len(ordered), height=spec.height_mm or 105,
                      width="double" if any(len(f) > 20 for f in ordered) else "auto",
                      colorbar=True)
    vmin, vmax = work["feature_value"].min(), work["feature_value"].max()
    if vmin < 0 < vmax:
        norm = TwoSlopeNorm(vmin=vmin, vcenter=0, vmax=vmax)
        cmap_name = "div_RdBu_r"
    else:
        norm = Normalize(vmin=vmin, vmax=vmax if vmax > vmin else vmin + 1)
        cmap_name = "viridis"
    scatter = None
    plot_rows = []
    spacing = .115
    for feature in ordered:
        idx = work.index[work["feature"] == feature]
        sub = work.loc[idx].sort_values("shap_value", kind="stable")
        values = sub["shap_value"].to_numpy(float)
        span = max(np.ptp(values), .2)
        bin_width = span / 55
        bins = np.floor((values - values.min()) / bin_width).astype(int)
        counts = {}
        offsets = []
        for b in bins:
            level = counts.get(int(b), 0)
            counts[int(b)] = level + 1
            offsets.append(spacing * ((level + 1) // 2) * (1 if level % 2 else -1))
        y = ymap[feature] + np.asarray(offsets)
        scatter = ax.scatter(values, y, c=sub["feature_value"], cmap=cmap(cmap_name),
                             norm=norm, s=10, alpha=.78, edgecolors="none", rasterized=True)
        for (row_index, row), yi, offset in zip(sub.iterrows(), y, offsets):
            plot_rows.append({**row.to_dict(), "y_position": ymap[feature],
                              "beeswarm_offset": offset, "plot_y": yi,
                              "mean_abs_shap": importance[feature]})
    ax.axvline(0, color=PALETTE["grey"], lw=.65, ls="--")
    ax.set_yticks(range(len(ordered)), [_wrap(f, 28) for f in ordered])
    ax.set_ylim(-.7, len(ordered) - .3)
    ax.set_xlabel("SHAP value (impact on model output)")
    ax.set_ylabel("Feature (ordered by mean |SHAP|)")
    if scatter is not None:
        colorbar(fig, scatter, ax, "Feature value" + (" (zero centered)" if isinstance(norm, TwoSlopeNorm) else ""))
    source = pd.DataFrame(plot_rows)
    required = ["SHAP value", "mean |SHAP|", "Feature value"]
    stats = {"features": len(ordered), "points": len(work),
             "order": "mean absolute SHAP", "jitter": "deterministic symmetric beeswarm stacking",
             "caveat": "association with model output, not causal effect"}
    return _finish(spec, fig, "scatter", required, stats, demo), source


# ---------------------------------------------------------------------------
# Dispatch
# ---------------------------------------------------------------------------

def _render(spec, df, rng):
    n = spec.number
    family, variant = spec.family, spec.variant
    if n == 91:
        return _clustermap(spec, df, rng)
    if n == 92:
        return _annotated_heatmap(spec, df, rng)
    if family == "matrix" and variant in {"distance", "covariance"}:
        return _distance_matrix(spec, df, rng) if variant == "distance" else _covariance(spec, df, rng)
    if family == "loading":
        return _pca_loadings(spec, df, rng)
    if family == "biplot":
        return _pca_biplot(spec, df, rng)
    if family == "scree":
        return _pca_scree(spec, df, rng)
    if family == "ordination":
        method = variant or "pcoa"
        return _ordination(spec, df, rng, method)
    if family == "embedding":
        return _ordination(spec, df, rng, "tsne")
    if family == "embedding_facet":
        return _embedding_facets(spec, df, rng)
    if family == "parallel":
        return _andrews(spec, df, rng) if variant == "andrews" else _parallel_coordinates(spec, df, rng)
    if family == "radar_facet":
        return _radar_facets(spec, df, rng)
    if family == "polar":
        return _circular_hist(spec, df, rng) if variant == "hist" else _polar_bar(spec, df, rng)
    if family == "stacked" and variant == "percent":
        return _stacked_100(spec, df, rng)
    if family == "likert":
        return _likert(spec, df, rng)
    if family == "mosaic":
        return _mosaic(spec, df, rng)
    if family == "treemap":
        return _treemap(spec, df, rng)
    if family == "icicle":
        return _icicle(spec, df, rng)
    if family == "sunburst":
        return _sunburst(spec, df, rng)
    if family == "packed":
        return _packed_circles(spec, df, rng)
    if family == "waterfall":
        return _waterfall(spec, df, rng)
    if family == "pareto":
        return _pareto(spec, df, rng)
    if family == "funnel":
        return _funnel(spec, df, rng)
    if family == "bullet":
        return _bullet(spec, df, rng)
    if family == "rank":
        return _rank_dot(spec, df, rng, grouped=(variant == "grouped"))
    if family == "forest":
        if variant == "change":
            return _change_ci(spec, df, rng)
        if variant == "smd":
            return _smd_forest(spec, df, rng)
        if variant == "subgroup":
            return _subgroup_forest(spec, df, rng)
    if family in {"roc_multi", "pr_multi"}:
        return _roc_pr_multi(spec, df, rng, precision=(family == "pr_multi"))
    if family == "confusion":
        return _confusion(spec, df, rng, normalized=(variant == "normalized"))
    if family == "gains":
        return _gains_lift(spec, df, rng, lift=(variant == "lift"))
    if family == "calibration_hist":
        return _calibration_hist(spec, df, rng)
    if family == "learning":
        return _learning_validation(spec, df, rng, variant)
    if family == "value_group" and variant == "risk_scores":
        return _risk_distribution(spec, df, rng)
    if family == "threshold":
        return _threshold_metrics(spec, df, rng)
    if family == "shap":
        return _shap_summary(spec, df, rng)
    raise NotImplementedError(f"chart {spec.chart_id} has no chart_extra_b renderer ({family}/{variant})")


def draw(spec, df=None):
    """Draw chart 091-135 and return figure, plotted source, labels and stats."""
    number = int(spec.number)
    if not 91 <= number <= 135:
        raise ValueError(f"chart_extra_b only handles 091-135, not {number:03d}")
    rng = _rng(spec)
    rendered = _render(spec, df, rng)
    # Most helpers return ((fig, required, stats), source); Pareto is normalized here.
    if len(rendered) == 2 and isinstance(rendered[0], tuple):
        (fig, required, stats), source = rendered
    else:
        fig, source, required, stats = rendered
    if not isinstance(source, pd.DataFrame):
        source = pd.DataFrame(source)
    if source.empty:
        raise ValueError(f"chart {spec.chart_id} produced an empty source table")
    stats = _json_safe({**stats, "demo": df is None, "chart_id": spec.chart_id,
                        "source_rows": int(len(source))})
    required = list(required) if isinstance(required, (list, tuple)) else [str(required)]
    return fig, source, required, stats

