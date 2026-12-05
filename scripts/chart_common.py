"""Shared helpers for registry-driven chart implementations."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Rectangle

from nature_style import (PALETTE, SizeSpec, apply_typography,
                          resolve_size, style_axis, MM)
from palettes import cmap, group_color


def require_columns(df: pd.DataFrame, *columns: str) -> None:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(missing)}; "
                         f"available: {', '.join(map(str, df.columns))}")


def numeric(df: pd.DataFrame, *columns: str) -> None:
    require_columns(df, *columns)
    for col in columns:
        try:
            df[col] = pd.to_numeric(df[col], errors="raise")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Column {col!r} must contain numeric values") from exc


def categorical(df: pd.DataFrame, col: str) -> pd.Series:
    require_columns(df, col)
    return df[col].astype(str)


def groups(df: pd.DataFrame, col: str = "group") -> list[str]:
    if col not in df:
        return []
    return list(dict.fromkeys(df[col].astype(str)))


def colors_for(labels) -> dict[str, str]:
    return {str(label): group_color(i) for i, label in enumerate(dict.fromkeys(map(str, labels)))}


def new_figure(spec, df: pd.DataFrame | None = None, *, nrows=1, ncols=1,
               n_items=None, row_mm=5.0, long_labels=None, colorbar=False,
               legend_items=0, height=None, width=None, venue=None,
               min_height=58.0, gridspec_kw=None, polar=False):
    n_items = len(df) if n_items is None and df is not None else (n_items or 6)
    if long_labels is None:
        long_labels = False
        for col in ("label", "pathway", "feature", "gene", "id", "metric"):
            if df is not None and col in df and len(df):
                long_labels = bool(df[col].astype(str).str.len().max() > 18)
                break
    double = (width or spec.width) == "double" or ncols >= 2
    size = resolve_size("double" if double else "auto", n_items=n_items,
                        long_labels=long_labels, row_mm=row_mm,
                        n_rows=nrows, n_cols=ncols, has_colorbar=colorbar,
                        legend_items=legend_items,
                        venue=venue or os.environ.get("FIGURE_VENUE", "standard"),
                        height_mm=height or spec.height_mm,
                        min_height_mm=min_height)
    fig = plt.figure(figsize=size.figsize, constrained_layout=True)
    fig._chart_size = size
    if polar:
        ax = fig.add_subplot(111, projection="polar")
    elif nrows == 1 and ncols == 1:
        ax = fig.add_subplot(111)
    else:
        axes = fig.subplots(nrows, ncols, gridspec_kw=gridspec_kw)
        ax = np.asarray(axes).flat[0]
        fig._chart_axes = axes
    return fig, ax


def size_of(fig) -> SizeSpec:
    return getattr(fig, "_chart_size",
                   SizeSpec(round(fig.get_figwidth() * 25.4, 2),
                            round(fig.get_figheight() * 25.4, 2), "custom"))


def demo_tag(fig_or_ax, text="DEMO · synthetic data"):
    if hasattr(fig_or_ax, "transAxes") and hasattr(fig_or_ax, "text"):
        ax = fig_or_ax
        ax.text(0.01, 1.015, text, transform=ax.transAxes, fontsize=6.5,
                color=PALETTE["grey"], va="bottom", ha="left")
    else:
        # Lower-right figure margin avoids the common top-of-axes legend and
        # long y-axis-title collisions in dense scientific layouts.
        fig_or_ax.text(0.985, 0.012, text, fontsize=6.0,
                       color=PALETTE["grey"], va="bottom", ha="right")


def style_all(fig, kind="scatter", grid=None):
    for ax in fig.axes:
        # Colorbar axes have their own compact scale and must not lose spines.
        if ax.get_label() == "<colorbar>" or not hasattr(ax, "get_xlim"):
            apply_typography(ax)
            continue
        try:
            style_axis(ax, kind=kind, grid=grid)
        except (KeyError, TypeError, ValueError):
            apply_typography(ax)


def legend(ax_or_fig, *, title=None, ncol=None, loc="upper center", bbox=None,
           frameon=False, **kwargs):
    if ncol is None:
        ncol = min(4, max(1, len(getattr(ax_or_fig, "get_legend_handles_labels", lambda: ([], []))()[0])))
    if bbox is None:
        bbox = (0.5, 1.02)
    return ax_or_fig.legend(title=title, ncol=ncol, loc=loc,
                           bbox_to_anchor=bbox, frameon=frameon, **kwargs)


def panel_label(fig, label: str, x=.012, y=.985):
    fig.text(x, y, label, fontsize=11, fontweight="bold", ha="left", va="top",
             color=PALETTE["ink"])


def compact_title(ax, title):
    ax.set_title(title, fontsize=10, pad=8)


def horizontal_labels(ax, labels):
    ax.set_yticks(np.arange(len(labels)), [str(x) for x in labels])


def annotate_bars(ax, bars, fmt="{:.2g}", *, pad=2, fontsize=7):
    for bar in bars:
        value = bar.get_width() if hasattr(bar, "get_width") else bar.get_height()
        if hasattr(bar, "get_width"):
            ax.annotate(fmt.format(value), (value, bar.get_y() + bar.get_height()/2),
                        xytext=(pad, 0), textcoords="offset points", va="center", fontsize=fontsize)
        else:
            ax.annotate(fmt.format(value), (bar.get_x() + bar.get_width()/2, value),
                        xytext=(0, pad), textcoords="offset points", ha="center", fontsize=fontsize)


def colorbar(fig, mappable, ax, label, *, fraction=.035, pad=.03):
    cb = fig.colorbar(mappable, ax=ax, fraction=fraction, pad=pad)
    cb.set_label(label, fontsize=10)
    cb.ax.tick_params(labelsize=8)
    cb.outline.set_linewidth(.5)
    return cb


def zero_lines(ax, x=False, y=True):
    color = "#AAB4BF"
    if x:
        ax.axvline(0, color=color, lw=.6, ls="--", zorder=0)
    if y:
        ax.axhline(0, color=color, lw=.6, ls="--", zorder=0)


def scale_bar(ax, length, label=None, *, location=(.08, .08), color="white"):
    x0, y0 = location
    ax.plot([x0, x0 + length], [y0, y0], transform=ax.transAxes,
            color=color, lw=2.2, solid_capstyle="butt")
    if label:
        ax.text(x0 + length/2, y0 + .025, label, transform=ax.transAxes,
                color=color, fontsize=7, ha="center", va="bottom")


def matrix_long_to_wide(df: pd.DataFrame) -> pd.DataFrame:
    if {"row", "col", "value"}.issubset(df.columns):
        return df.pivot(index="row", columns="col", values="value")
    if {"feature", "sample", "value"}.issubset(df.columns):
        return df.pivot(index="feature", columns="sample", values="value")
    numeric = df.select_dtypes(include=np.number)
    if numeric.shape[1] >= 2:
        return numeric
    raise ValueError("Matrix input needs row,col,value or feature,sample,value columns, "
                     "or at least two numeric columns")


def generate_reproduction_script(path: Path, spec, mapping: dict | None = None,
                                 *, demo=False, legacy_callable=None):
    path = Path(path)
    mapping_repr = json.dumps(mapping or {}, ensure_ascii=False, indent=2)
    if legacy_callable:
        module, function = legacy_callable
        text = f'''#!/usr/bin/env python3
"""Reproduce gallery chart {spec.name}.

The original gallery entry generates deterministic DEMO data. For your own
data, use scripts/plot_chart.py with --chart {spec.chart_id} and --mapping-json.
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
from {module} import {function}

if __name__ == "__main__":
    {function}()
'''
    elif demo:
        text = f'''#!/usr/bin/env python3
"""Reproduce the deterministic DEMO gallery figure {spec.name}.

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
    parser.add_argument("--name", default={path.name!r})
    args = parser.parse_args()
    result = render_chart({spec.chart_id!r}, None, output_dir=args.out_dir,
                          name=args.name)
    print(result["prefix"])
'''
    else:
        text = f'''#!/usr/bin/env python3
"""Reproduce {spec.name} from the delivered input/source TSV.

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

CHART_ID = {spec.chart_id!r}
MAPPING = dict({mapping_repr})
_INPUT_NAME = {path.with_suffix('.input.tsv').name!r}
_HAS_INPUT = (HERE / _INPUT_NAME).exists()
DATA = HERE / (_INPUT_NAME if _HAS_INPUT
               else {path.with_suffix('.source.tsv').name!r})
if not _HAS_INPUT:
    MAPPING["_replay_plotted"] = True

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=HERE / "reproduced")
    parser.add_argument("--name", default={path.name!r})
    args = parser.parse_args()
    result = render_chart(CHART_ID, DATA, mapping=MAPPING,
                          output_dir=args.out_dir, name=args.name)
    print(result["prefix"])
'''
    path.write_text(text, encoding="utf-8")
    try:
        path.chmod(0o755)
    except OSError:
        pass
    return path


def write_data_dictionary(path: Path, df: pd.DataFrame, descriptions: dict | None = None):
    descriptions = descriptions or {}
    rows = [{"column": c, "dtype": str(df[c].dtype),
             "description": descriptions.get(c, "Values used by this chart")}
            for c in df.columns]
    return pd.DataFrame(rows)
