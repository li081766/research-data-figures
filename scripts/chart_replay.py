"""Honest fallback for replaying already-derived plotting source tables.

A gallery ``source.tsv`` may contain ROC coordinates, a melted heatmap, risk-bin
counts or panel summaries rather than the original observations.  This module
draws those supplied values directly.  It never recomputes p values, survival,
clustering or model fitting and labels the figure as precomputed plotted data.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from chart_common import new_figure, style_all
from nature_style import PALETTE


def _num(df):
    return df.select_dtypes(include=np.number).columns.tolist()


def _first(df, candidates):
    return next((c for c in candidates if c in df.columns), None)


def _matrix(df):
    row = _first(df, ["row", "feature", "gene", "module", "study", "variable"])
    col = _first(df, ["column", "sample", "col", "trait", "condition", "group"])
    value = _first(df, ["value", "correlation", "score", "expression", "estimate"])
    if not (row and col and value):
        return None
    try:
        return df.pivot_table(index=row, columns=col, values=value, aggfunc="mean")
    except Exception:
        return None


def replay(spec, df):
    """Return fig/source/required/stats for a recognizable derived table."""
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Plotted-data replay needs a nonempty source table")
    numeric = _num(df)
    if not numeric:
        date_col = _first(df, ["date", "time", "datetime"])
        if date_col is not None:
            dates = pd.to_datetime(df[date_col], errors="coerce")
            if dates.notna().any():
                df = df.copy()
                df["_time_index"] = (dates - dates.min()).dt.total_seconds() / 86400
                numeric = ["_time_index"]
        if not numeric:
            # Qualitative workflow diagrams have labels but no quantitative
            # scale. Preserve their order as a categorical timeline.
            if "label" in df.columns or "stage" in df.columns:
                df = df.copy()
                df["_order"] = np.arange(len(df), dtype=float)
                numeric = ["_order"]
            else:
                raise ValueError("No numeric or parseable date columns for replay")
    family = spec.family
    fig, ax = new_figure(spec, df, min_height=65)
    notes = ["Precomputed plotted data · no new statistical fit"]

    mat = _matrix(df) if family in {"matrix", "cluster_matrix", "heatmap", "oncoprint",
                                    "composite", "forest"} else None
    if mat is not None and mat.shape[0] >= 2 and mat.shape[1] >= 2:
        im = ax.imshow(mat.to_numpy(float), aspect="auto", cmap="viridis")
        ax.set_xticks(range(mat.shape[1]), [str(x)[:16] for x in mat.columns],
                      rotation=45, ha="right")
        ax.set_yticks(range(mat.shape[0]), [str(x)[:24] for x in mat.index])
        cb = fig.colorbar(im, ax=ax, fraction=.035, pad=.03)
        cb.set_label("Plotted value", fontsize=10)
        required = ("Plotted value",)
    else:
        x = _first(df, ["false_positive_rate", "recall", "population_fraction",
                        "threshold", "bin_center", "bin_left", "probability",
                        "theoretical_quantile", "time", "lag", "position",
                        "population_percent", "x", "dose", "rank"])
        y = _first(df, ["true_positive_rate", "precision", "cumulative_capture",
                        "cumulative_lift", "observed_rate", "coefficient",
                        "observed_quantile", "difference", "value_t_plus_1",
                        "estimate", "value", "count", "correlation", "shap_value"])
        if x is None:
            x = numeric[0]
        if y is None or y == x:
            y = next((c for c in numeric if c != x), numeric[0])
        group = _first(df, ["model", "group", "condition", "outcome", "panel",
                            "row_type", "event_type", "set"])
        # For risk histograms, use bin midpoints and signed counts by outcome.
        if family in {"value_group", "histogram"} and "count" in df and "bin_left" in df:
            df = df.copy()
            df["_bin_center"] = (pd.to_numeric(df["bin_left"], errors="coerce") +
                                 pd.to_numeric(df.get("bin_right", df["bin_left"]), errors="coerce")) / 2
            x, y = "_bin_center", "count"
        if group and df[group].nunique() <= 12:
            for i, (name, sub) in enumerate(df.groupby(group, sort=False)):
                if x == y:
                    continue
                ax.plot(sub[x], sub[y], lw=1.0, marker="o", ms=2.5,
                        color=f"C{i}" if i < 10 else PALETTE["blue"], label=str(name))
            ax.legend(ncol=min(4, df[group].nunique()), fontsize=8)
        elif "label" in df and "estimate" in df and {"low", "high"}.issubset(df.columns):
            d = df.dropna(subset=["estimate", "low", "high"]).copy()
            yy = np.arange(len(d))
            ax.hlines(yy, d["low"], d["high"], color=PALETTE["light_blue"], lw=1.1)
            ax.scatter(d["estimate"], yy, s=22, color=PALETTE["blue"])
            ax.set_yticks(yy, d["label"].astype(str).str.slice(0, 30))
            ax.axvline(1 if spec.number == 139 else 0, color="#8A949E", lw=.6, ls="--")
            x, y = "Effect estimate", "Item"
        else:
            ax.plot(df[x], df[y], lw=1.0, color=PALETTE["blue"])
        ax.set_xlabel(str(x).replace("_", " "))
        ax.set_ylabel(str(y).replace("_", " "))
        required = (str(x).replace("_", " "), str(y).replace("_", " "))
    ax.text(.985, .012, notes[0], transform=fig.transFigure, fontsize=6,
            color=PALETTE["grey"], ha="right", va="bottom")
    style_all(fig, kind=spec.kind, grid="y")
    return fig, df, required, {"replay_mode": "plotted_source",
                               "new_statistical_fit": False}
