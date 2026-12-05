"""Registry charts 181-216: time, signals, space, networks and composites.

Every renderer has the public ``draw(spec, df=None)`` contract.  ``df=None``
creates deterministic synthetic DEMO data for visual testing only.  A supplied
data frame is used as already mapped input and is never replaced by DEMO data.
"""
from __future__ import annotations

import math
import textwrap
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap, TwoSlopeNorm
from matplotlib.ticker import MaxNLocator
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon
from scipy import stats as st
from scipy.signal import find_peaks, spectrogram
from scipy.spatial import Delaunay

from chart_common import (categorical, colorbar, colors_for, demo_tag,
                          horizontal_labels, legend, new_figure, numeric,
                          panel_label, require_columns, scale_bar, style_all,
                          zero_lines)
from nature_style import PALETTE, group_color
from palettes import cmap


DEMO_TEXT = "DEMO · synthetic data"
GREY = PALETTE["grey"]
INK = PALETTE["ink"]
LIGHT = "#E7EBEF"


# ---------------------------------------------------------------------------
# Shared mechanics
# ---------------------------------------------------------------------------

def _rng(spec):
    return np.random.default_rng(20261205 + int(spec.number))


def _nonempty(df):
    if len(df) == 0:
        raise ValueError("Input data must contain at least one row")
    return df


def _new(spec, *, n_items=6, height=None, width=None, nrows=1, ncols=1,
         min_height=58, **kwargs):
    fig, ax = new_figure(spec, n_items=max(1, int(n_items)), height=height,
                         width=width, nrows=nrows, ncols=ncols,
                         min_height=min_height, **kwargs)
    if nrows == 1 and ncols == 1:
        return fig, ax
    return fig, np.asarray(fig._chart_axes)


def _flat_axes(fig):
    axes = getattr(fig, "_chart_axes", None)
    if axes is None:
        return [fig.axes[0]]
    return list(np.asarray(axes).flat)


def _style(fig, kind="open"):
    style_all(fig, kind=kind)


def _off(ax):
    ax.axis("off")


def _panel(ax, label, *, inside=False, color=None):
    if inside:
        ax.text(.025, .975, label, transform=ax.transAxes, fontsize=12,
                fontweight="bold", va="top", ha="left",
                color=color or "white",
                bbox=dict(boxstyle="round,pad=0.12", facecolor=INK,
                          edgecolor="none", alpha=.65))
    else:
        ax.text(-.13, 1.035, label, transform=ax.transAxes, fontsize=12,
                fontweight="bold", va="bottom", ha="left", color=INK)


def _note(ax, text, *, x=.985, y=.015, ha="right", va="bottom",
          color=GREY, fontsize=6.5):
    ax.text(x, y, text, transform=ax.transAxes, fontsize=fontsize,
            color=color, ha=ha, va=va)


def _legend(ax, handles=None, labels=None, *, title=None, ncol=None,
            loc="upper center", bbox=(.5, 1.08), **kwargs):
    if handles is not None:
        return ax.legend(handles, labels, title=title, ncol=ncol, loc=loc,
                         bbox_to_anchor=bbox, frameon=False, **kwargs)
    return legend(ax, title=title, ncol=ncol, loc=loc, bbox=bbox, **kwargs)


def _group_handles(labels, color_map, marker="o"):
    return [Line2D([0], [0], marker=marker, color="none",
                   markerfacecolor=color_map[str(label)],
                   markeredgecolor="white", markeredgewidth=.35,
                   markersize=5.5, label=str(label)) for label in labels]


def _date_series(df, col="date"):
    require_columns(df, col)
    dates = pd.to_datetime(df[col], errors="raise")
    if dates.isna().any():
        raise ValueError(f"Column {col!r} contains missing or invalid dates")
    return dates


def _pivot_long(df, row, col, value, *, agg="mean"):
    work = df[[row, col, value]].copy()
    work = work.dropna(subset=[row, col, value])
    if work.empty:
        raise ValueError("No complete rows available for matrix pivot")
    mat = work.pivot_table(index=row, columns=col, values=value, aggfunc=agg)
    return mat.sort_index().sort_index(axis=1)


def _thin_positions(n, maximum=12):
    if n <= maximum:
        return np.arange(n, dtype=int)
    stride = int(math.ceil(n / maximum))
    return np.arange(0, n, stride, dtype=int)


def _matrix_ticks(ax, mat, *, max_x=12, max_y=16, rotate=0,
                  xlabels=None, ylabels=None):
    xpos = _thin_positions(len(mat.columns), max_x)
    ypos = _thin_positions(len(mat.index), max_y)
    xtext = ([str(xlabels[i]) for i in xpos] if xlabels is not None
             else [str(mat.columns[i]) for i in xpos])
    ytext = ([str(ylabels[i]) for i in ypos] if ylabels is not None
             else [str(mat.index[i]) for i in ypos])
    ax.set_xticks(xpos, xtext)
    ax.set_yticks(ypos, ytext)
    if rotate:
        for tick in ax.get_xticklabels():
            tick.set_rotation(rotate)
            tick.set_ha("right")


def _nice_scale(span, fraction=.22):
    raw = max(float(span), 1e-12) * fraction
    exponent = int(math.floor(math.log10(raw)))
    base = raw / (10 ** exponent)
    nice = 1 if base < 1.5 else 2 if base < 3 else 5 if base < 7 else 10
    return nice * (10 ** exponent)


def _data_scale_bar(ax, length=None, *, unit="spatial units", color=INK,
                     location=(.05, .065), label=None):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    span = x1 - x0
    length = length or _nice_scale(span)
    length = min(length, span * .30)
    x = x0 + span * location[0]
    y = y0 + (y1 - y0) * location[1]
    ax.plot([x, x + length], [y, y], color=color, lw=2.0,
            solid_capstyle="butt", zorder=8)
    if label is None:
        label = f"{length:g} {unit}"
    ax.text(x + length / 2, y + (y1 - y0) * .022,
            label, ha="center", va="bottom",
            fontsize=6.5, color=color, zorder=8)


def _spatial_unit(demo):
    return "µm" if demo else "spatial units"


def _ci95(values):
    a = np.asarray(values, dtype=float)
    a = a[np.isfinite(a)]
    n = len(a)
    if n == 0:
        return np.nan, np.nan, 0
    mean = float(a.mean())
    if n == 1:
        return mean, mean, n
    half = float(st.t.ppf(.975, n - 1) * a.std(ddof=1) / math.sqrt(n))
    return mean, mean - half, mean + half, n


def _regression(ax, x, y, *, color=PALETTE["blue"], band=True):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3 or np.ptp(x) == 0:
        return None
    fit = st.linregress(x, y)
    xs = np.linspace(x.min(), x.max(), 160)
    ys = fit.intercept + fit.slope * xs
    if band and len(x) > 2:
        resid = y - (fit.intercept + fit.slope * x)
        sse = float(np.sum(resid ** 2))
        mse = sse / max(1, len(x) - 2)
        sxx = float(np.sum((x - x.mean()) ** 2))
        se_mean = math.sqrt(mse) * np.sqrt(1 / len(x) + (xs - x.mean()) ** 2 / sxx)
        tcrit = st.t.ppf(.975, len(x) - 2)
        ax.fill_between(xs, ys - tcrit * se_mean, ys + tcrit * se_mean,
                        color=color, alpha=.14, linewidth=0, zorder=1)
    ax.plot(xs, ys, color=color, lw=1.2, zorder=3)
    return fit


def _direct_end_labels(ax, endpoints):
    """Spread endpoint labels in data-y space and add subtle leader lines."""
    if not endpoints:
        return
    xmin, xmax = ax.get_xlim()
    ymin, ymax = ax.get_ylim()
    yspan = ymax - ymin
    gap = yspan * .085
    ordered = sorted(endpoints, key=lambda item: item[1])
    ys = [item[1] for item in ordered]
    for i in range(1, len(ys)):
        ys[i] = max(ys[i], ys[i - 1] + gap)
    if ys[-1] > ymax:
        ax.set_ylim(ymin, ys[-1] + gap * .8)
        ymin, ymax = ax.get_ylim()
    xtext = xmax + (xmax - xmin) * .025
    for (x, y, label, color), yt in zip(ordered, ys):
        if abs(yt - y) > gap * .2:
            ax.plot([x, xtext * .98], [y, yt], color=color, lw=.45,
                    alpha=.65, clip_on=False)
        ax.text(xtext, yt, str(label), color=color, fontsize=7,
                va="center", ha="left", clip_on=False)
    ax.set_xlim(xmin, xmax + (xmax - xmin) * .20)


def _empty_matrix_message(ax, text="No matrix values"):
    ax.text(.5, .5, text, transform=ax.transAxes, ha="center", va="center",
            fontsize=8, color=GREY)
    ax.set_xticks([])
    ax.set_yticks([])


# ---------------------------------------------------------------------------
# 181-191: time, events, signals and dose matrix
# ---------------------------------------------------------------------------

def _chart_181(spec, df, rng):
    demo = df is None
    if demo:
        time = np.linspace(0, 24, 49)
        rows = []
        for i, name in enumerate(["Control", "Treatment A", "Treatment B", "Recovery"]):
            baseline = [1.0, 1.25, .85, 1.1][i]
            value = baseline + .22 * np.sin(time / 4.2 + i * .65) + .035 * rng.normal(size=len(time))
            rows.append(pd.DataFrame({"time": time, "value": value, "group": name}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "time", "value")
    require_columns(df, "group")
    df["group"] = df["group"].astype(str)
    group_order = list(dict.fromkeys(df["group"]))
    cmap_groups = colors_for(group_order)
    fig, ax = _new(spec, n_items=len(group_order), height=66)
    endpoints = []
    for group in group_order:
        d = df[df["group"] == group].sort_values("time")
        if d.empty:
            continue
        color = cmap_groups[group]
        ax.plot(d["time"], d["value"], lw=1.25, color=color, marker="o",
                ms=2.6, mfc="white", mew=.55, label=group)
        endpoints.append((float(d["time"].iloc[-1]), float(d["value"].iloc[-1]),
                          group, color))
    ax.set_xlabel("Time")
    ax.set_ylabel("Measured value")
    _legend(ax, title="Series", ncol=min(4, len(group_order)), bbox=(.5, 1.13))
    _direct_end_labels(ax, endpoints)
    if not demo:
        ax.margins(x=.04)
    _style(fig, "time_series")
    return fig, df, ("Time", "Measured value"), {"series": len(group_order)}


def _chart_182(spec, df, rng):
    demo = df is None
    if demo:
        dates = pd.date_range("2025-01-01", "2025-12-31", freq="D")
        day = np.arange(len(dates))
        value = (20 + 8 * np.sin(2 * np.pi * (day - 80) / 365.25)
                 + 4 * np.sin(2 * np.pi * day / 7) + rng.normal(0, 2.2, len(day)))
        df = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "value": value})
    _nonempty(df)
    dates = _date_series(df)
    numeric(df, "value")
    work = pd.DataFrame({"date": dates.dt.normalize(), "value": df["value"].to_numpy()})
    daily = work.groupby("date")["value"].mean().sort_index()
    full = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
    daily = daily.reindex(full)
    start = daily.index[0]
    offsets = (daily.index - start).days.to_numpy()
    week = (offsets + start.weekday()) // 7
    weekday = daily.index.weekday.to_numpy()
    nweeks = int(week.max()) + 1
    mat = np.full((7, nweeks), np.nan)
    mat[weekday, week] = daily.to_numpy()
    ramp = cmap("viridis").copy()
    ramp.set_bad("#EEF1F4")
    fig, ax = _new(spec, n_items=53, height=100, colorbar=True)
    mesh = ax.pcolormesh(np.arange(nweeks + 1), np.arange(8), mat,
                         cmap=ramp, edgecolors="white", linewidth=.35)
    ax.set_ylim(7, 0)
    ax.set_yticks(np.arange(7) + .5, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    month_ticks, month_labels = [], []
    for month in range(1, 13):
        mask = daily.index.month == month
        if not mask.any():
            continue
        cols = np.unique(week[mask])
        month_ticks.append(float(np.mean(cols)) + .5)
        month_labels.append(pd.Timestamp(2000, month, 1).strftime("%b"))
    ax.set_xticks(month_ticks, month_labels)
    ax.set_xlabel("Month")
    ax.set_ylabel("Weekday")
    cb = colorbar(fig, mesh, ax, "Daily value")
    cb.ax.tick_params(labelsize=8)
    cb.ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
    _style(fig, "heatmap")
    source = daily.rename_axis("date").reset_index(name="value")
    source["date"] = source["date"].dt.strftime("%Y-%m-%d")
    return fig, source, ("Month", "Weekday", "Daily value"), {
        "days": int(len(daily)), "missing_days": int(daily.isna().sum())}


def _chart_183(spec, df, rng):
    demo = df is None
    if demo:
        time = np.linspace(0, 48, 193)
        rows = []
        for i, name in enumerate(["Clock gene", "Activity", "Temperature"]):
            phase = [.2, 1.4, 2.3][i]
            value = 1 + [.45, .32, .22][i] * np.sin(2 * np.pi * time / 24 + phase)
            value += .025 * rng.normal(size=len(time))
            rows.append(pd.DataFrame({"time": time, "value": value, "group": name}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "time", "value")
    require_columns(df, "group")
    df["group"] = df["group"].astype(str)
    order = list(dict.fromkeys(df["group"]))
    color_map = colors_for(order)
    fig, ax = _new(spec, n_items=len(order), height=66)
    tmin, tmax = float(df["time"].min()), float(df["time"].max())
    for start in np.arange(math.floor(tmin / 24) * 24, tmax, 24):
        a, b = max(tmin, start + 12), min(tmax, start + 24)
        if b > a:
            ax.axvspan(a, b, color="#EDF0F3", zorder=0)
    for g in order:
        d = df[df["group"] == g].sort_values("time")
        ax.plot(d["time"], d["value"], lw=1.2, color=color_map[g], label=g)
    for ref in np.arange(24, tmax + 1e-9, 24):
        ax.axvline(ref, color=GREY, lw=.65, ls="--", zorder=1)
        ax.text(ref, .98, "phase reference", transform=ax.get_xaxis_transform(),
                rotation=90, fontsize=6, color=GREY, ha="right", va="top")
    ax.set_xlim(tmin, tmax)
    ax.set_xlabel("Time (h)")
    ax.set_ylabel("Signal (a.u.)")
    _legend(ax, title="Profile", ncol=min(3, len(order)), bbox=(.5, 1.13))
    _style(fig, "time_series")
    return fig, df, ("Time (h)", "Signal (a.u.)"), {
        "profiles": len(order), "period_h": 24}


def _chart_184(spec, df, rng):
    demo = df is None
    if demo:
        tasks = ["Cohort QC", "Library prep", "Sequencing", "Alignment",
                 "Peak calling", "Integration", "Validation", "Visualization"]
        starts = [0, 2, 5, 8, 10, 13, 16, 19]
        ends = [2, 6, 9, 12, 14, 17, 20, 23]
        groups = ["QC", "Wet lab", "Wet lab", "Computation", "Computation",
                  "Computation", "Validation", "Output"]
        df = pd.DataFrame({"id": tasks, "start": starts, "end": ends, "group": groups})
    _nonempty(df)
    numeric(df, "start", "end")
    require_columns(df, "id", "group")
    if (df["end"] < df["start"]).any():
        raise ValueError("Gantt 'end' must be greater than or equal to 'start'")
    df["id"] = df["id"].astype(str)
    df["group"] = df["group"].astype(str)
    n = len(df)
    order = list(dict.fromkeys(df["group"]))
    color_map = colors_for(order)
    width = "double" if df["id"].str.len().max() > 18 else "auto"
    height = min(247, max(92, n * 7 + 38))
    fig, ax = _new(spec, n_items=n, height=height, width=width)
    y = np.arange(n)
    for i, row in enumerate(df.itertuples(index=False)):
        ax.barh(i, float(row.end) - float(row.start), left=float(row.start),
                height=.58, color=color_map[str(row.group)],
                edgecolor="white", linewidth=.4)
    ax.set_yticks(y, df["id"])
    ax.invert_yaxis()
    ax.set_xlabel("Time / duration")
    ax.set_ylabel("Task or sample")
    ax.grid(axis="x", color="#E6E9ED", lw=.45, zorder=0)
    _legend(ax, handles=_group_handles(order, color_map, marker="s"),
            labels=order, title="Group", ncol=min(4, len(order)), bbox=(.5, 1.10))
    _style(fig, "genomic_track")
    if n > 20:
        ax.tick_params(axis="y", labelsize=6)
    return fig, df, ("Time / duration", "Task or sample"), {"tasks": n}


def _chart_185(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        event_types = ["Enrollment", "Treatment", "Imaging", "Follow-up"]
        for i in range(8):
            times = np.sort(rng.uniform(0, 24, 5))
            for j, t in enumerate(times):
                rows.append({"id": f"P{i + 1:02d}", "time": round(float(t), 2),
                             "event_type": event_types[(i + j) % len(event_types)]})
        df = pd.DataFrame(rows)
    _nonempty(df)
    numeric(df, "time")
    require_columns(df, "id", "event_type")
    df["id"] = df["id"].astype(str)
    df["event_type"] = df["event_type"].astype(str)
    ids = list(dict.fromkeys(df["id"]))
    events = list(dict.fromkeys(df["event_type"]))
    y_map = {name: i for i, name in enumerate(ids)}
    color_map = colors_for(events)
    markers = ["o", "s", "^", "D", "P", "X"]
    n = len(ids)
    width = "double" if max(map(len, ids)) > 18 else "auto"
    height = min(247, max(92, n * 7 + 38))
    fig, ax = _new(spec, n_items=n, height=height, width=width)
    for k, event in enumerate(events):
        d = df[df["event_type"] == event]
        yy = d["id"].map(y_map)
        ax.scatter(d["time"], yy, s=34, marker=markers[k % len(markers)],
                   color=color_map[event], edgecolors="white", linewidths=.4,
                   label=event, zorder=3)
    ax.set_yticks(np.arange(n), ids)
    ax.invert_yaxis()
    ax.set_xlabel("Time")
    ax.set_ylabel("Entity")
    ax.grid(axis="x", color="#E6E9ED", lw=.45, zorder=0)
    _legend(ax, title="Event type", ncol=min(4, len(events)), bbox=(.5, 1.11))
    _style(fig, "genomic_track")
    if n > 20:
        ax.tick_params(axis="y", labelsize=6)
    return fig, df, ("Time", "Entity", "Event type"), {
        "events": len(df), "entities": n, "event_types": len(events)}


def _chart_186(spec, df, rng):
    demo = df is None
    if demo:
        df = pd.DataFrame({
            "date": ["2026-01-12", "2026-03-02", "2026-05-18", "2026-08-04",
                     "2026-10-12", "2026-12-01", "2027-02-15"],
            "label": ["Cohort defined", "Assay locked", "Interim QC",
                      "Primary analysis", "Independent validation",
                      "Manuscript draft", "Release"],
            "stage": ["Setup", "Wet lab", "QC", "Analysis", "Validation",
                      "Communication", "Release"]})
    _nonempty(df)
    dates = _date_series(df)
    require_columns(df, "label", "stage")
    df = df.copy()
    df["date"] = dates
    df["label"] = df["label"].astype(str)
    df["stage"] = df["stage"].astype(str)
    df = df.sort_values("date").reset_index(drop=True)
    stages = list(dict.fromkeys(df["stage"]))
    color_map = colors_for(stages)
    n = len(df)
    vertical = n > 8
    height = min(247, max(85, (n * 9 + 30) if vertical else 85))
    fig, ax = _new(spec, n_items=n, height=height, width="double")
    ax.set_xlim(0, 1)
    if vertical:
        ax.set_ylim(-.8, n - .2)
        ys = np.arange(n)[::-1]
        ax.plot([.17, .17], [-.4, n - .6], color=LIGHT, lw=2, zorder=0)
        for y, row in zip(ys, df.itertuples(index=False)):
            color = color_map[str(row.stage)]
            ax.scatter([.17], [y], s=55, color=color, edgecolor="white",
                       linewidth=.6, zorder=3)
            ax.text(.145, y, row.date.strftime("%Y-%m-%d"), ha="right",
                    va="center", fontsize=7, color=GREY)
            ax.text(.205, y, str(row.label), ha="left", va="center",
                    fontsize=8, color=INK)
    else:
        ax.set_ylim(-.05, 1.38)
        xs = np.linspace(.06, .94, n) if n > 1 else np.array([.5])
        ax.plot([.04, .96], [.43, .43], color=LIGHT, lw=2, zorder=0)
        for i, (x, row) in enumerate(zip(xs, df.itertuples(index=False))):
            color = color_map[str(row.stage)]
            y = .72 if i % 2 == 0 else 1.03
            ax.plot([x, x], [.47, y - .07], color=color, lw=.7, alpha=.75)
            ax.scatter([x], [.43], s=52, color=color, edgecolor="white",
                       linewidth=.6, zorder=3)
            label = "\n".join(textwrap.wrap(str(row.label), 18)[:2])
            ax.text(x, y, label, ha="center", va="bottom", fontsize=7,
                    color=INK, linespacing=1.15)
            ax.text(x, .31, row.date.strftime("%b %d\n%Y"), ha="center",
                    va="top", fontsize=6.5, color=GREY, linespacing=1.1)
    _off(ax)
    _legend(ax, handles=_group_handles(stages, color_map), labels=stages,
            title="Stage", ncol=min(5, len(stages)), loc="lower center",
            bbox=(.5, 1.0))
    _style(fig, "workflow")
    source = df.copy()
    source["date"] = source["date"].dt.strftime("%Y-%m-%d")
    return fig, source, ("Stage",), {
        "milestones": n, "layout": "vertical" if vertical else "horizontal"}


def _chart_187(spec, df, rng):
    demo = df is None
    if demo:
        fs = 256
        t = np.arange(0, 8, 1 / fs)
        signal = (np.sin(2 * np.pi * (8 * t + 2.2 * t ** 2))
                  + .55 * np.sin(2 * np.pi * 32 * t)
                  + .18 * rng.normal(size=len(t)))
        freq, times, power = spectrogram(signal, fs=fs, nperseg=128,
                                         noverlap=96, scaling="density")
        power_db = 10 * np.log10(power + 1e-10)
        tt, ff = np.meshgrid(times, freq)
        df = pd.DataFrame({"time": tt.ravel(), "frequency": ff.ravel(),
                           "power": power_db.ravel()})
    _nonempty(df)
    numeric(df, "time", "frequency", "power")
    mat = _pivot_long(df, "frequency", "time", "power")
    fig, ax = _new(spec, n_items=len(mat.index), height=82, colorbar=True)
    im = ax.imshow(mat.to_numpy(), origin="lower", aspect="auto",
                   interpolation="nearest", cmap=cmap("magma"))
    _matrix_ticks(ax, mat, max_x=9, max_y=9)
    ax.set_xlabel("Time")
    ax.set_ylabel("Frequency")
    cb = colorbar(fig, im, ax, "Power")
    _style(fig, "heatmap")
    return fig, df, ("Time", "Frequency", "Power"), {
        "time_bins": len(mat.columns), "frequency_bins": len(mat.index)}


def _chart_188(spec, df, rng):
    demo = df is None
    if demo:
        x = np.linspace(0, 30, 1200)
        y = .03 + .015 * rng.random(len(x))
        for center, width, height in [(4.2, .18, .35), (9.7, .32, 1.0),
                                      (15.1, .22, .62), (22.4, .45, .82),
                                      (27.0, .18, .28)]:
            y += height * np.exp(-.5 * ((x - center) / width) ** 2)
        df = pd.DataFrame({"retention_time": x, "intensity": y})
    _nonempty(df)
    numeric(df, "retention_time", "intensity")
    d = df.sort_values("retention_time")
    x = d["retention_time"].to_numpy(float)
    y = d["intensity"].to_numpy(float)
    fig, ax = _new(spec, n_items=8, height=64)
    ax.plot(x, y, color=PALETTE["blue"], lw=1.05)
    ax.fill_between(x, 0, y, color=PALETTE["light_blue"], alpha=.18, lw=0)
    if len(y) > 5 and np.ptp(y) > 0:
        peaks, props = find_peaks(y, prominence=np.ptp(y) * .06)
        if len(peaks):
            top = peaks[np.argsort(y[peaks])[-4:]]
            ax.scatter(x[top], y[top], s=15, color=PALETTE["orange"],
                       edgecolor="white", linewidth=.3, zorder=4)
    ax.set_xlabel("Retention time")
    ax.set_ylabel("Intensity")
    ax.set_xlim(x.min(), x.max())
    ax.set_ylim(bottom=0)
    _style(fig, "spectra")
    return fig, df, ("Retention time", "Intensity"), {
        "points": len(df), "peaks_marked": int(len(peaks)) if len(y) > 5 and np.ptp(y) > 0 and len(peaks) else 0}


def _chart_189(spec, df, rng):
    demo = df is None
    if demo:
        cycles = np.arange(1, 41)
        rows = []
        for i, sample in enumerate(["NTC", "Sample A", "Sample B", "Sample C"]):
            if sample == "NTC":
                fluor = .025 + .002 * cycles + .004 * rng.normal(size=len(cycles))
            else:
                ct = [24, 28, 32][i - 1]
                fluor = .035 + .85 / (1 + np.exp(-(cycles - ct) / 1.45))
                fluor += .006 * rng.normal(size=len(cycles))
            rows.append(pd.DataFrame({"cycle": cycles, "fluorescence": fluor,
                                       "sample": sample}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "cycle", "fluorescence")
    require_columns(df, "sample")
    df["sample"] = df["sample"].astype(str)
    order = list(dict.fromkeys(df["sample"]))
    color_map = colors_for(order)
    threshold = spec.options.get("threshold")
    if threshold is None and "threshold" in df.columns:
        numeric(df, "threshold")
        threshold = float(df["threshold"].dropna().iloc[0]) if df["threshold"].notna().any() else None
    if threshold is None:
        positive = df.loc[df["fluorescence"] > 0, "fluorescence"]
        threshold = float(positive.max() * .2) if len(positive) else 0.0
    threshold = float(threshold)
    fig, ax = _new(spec, n_items=len(order), height=68)
    ct_rows = []
    for sample in order:
        d = df[df["sample"] == sample].sort_values("cycle")
        ax.plot(d["cycle"], d["fluorescence"], lw=1.15, marker="o", ms=2.2,
                color=color_map[sample], label=sample)
        crossed = d[d["fluorescence"] >= threshold]
        ct = float(crossed["cycle"].iloc[0]) if len(crossed) else None
        ct_rows.append({"sample": sample, "ct": ct})
    ax.axhline(threshold, color=GREY, ls="--", lw=.75)
    ax.text(.99, threshold, f" threshold = {threshold:.3g}",
            transform=ax.get_yaxis_transform(), ha="right", va="bottom",
            fontsize=6.5, color=GREY)
    ax.set_xlabel("Cycle")
    ax.set_ylabel("Fluorescence")
    _legend(ax, title="Sample", ncol=min(4, len(order)), bbox=(.5, 1.12))
    _style(fig, "line")
    stats = {"samples": len(order), "threshold": threshold,
             "ct": {r["sample"]: r["ct"] for r in ct_rows}}
    return fig, df, ("Cycle", "Fluorescence", "threshold"), stats


def _chart_190(spec, df, rng):
    demo = df is None
    if demo:
        temp = np.linspace(55, 95, 401)
        rows = []
        for i, sample in enumerate(["Sample A", "Sample B", "Sample C"]):
            tm = [78.2, 81.0, 84.3][i]
            derivative = (.08 + [1.2, .95, .75][i] * np.exp(-.5 * ((temp - tm) / .72) ** 2)
                          + .18 * np.exp(-.5 * ((temp - 72) / 1.6) ** 2)
                          + .008 * rng.normal(size=len(temp)))
            rows.append(pd.DataFrame({"temperature": temp, "derivative": derivative,
                                       "sample": sample}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "temperature", "derivative")
    require_columns(df, "sample")
    df["sample"] = df["sample"].astype(str)
    order = list(dict.fromkeys(df["sample"]))
    color_map = colors_for(order)
    fig, ax = _new(spec, n_items=len(order), height=66)
    peak_values = []
    for sample in order:
        d = df[df["sample"] == sample].sort_values("temperature")
        ax.plot(d["temperature"], d["derivative"], lw=1.1,
                color=color_map[sample], label=sample)
        if len(d):
            peak_values.append((float(d["derivative"].max()),
                                float(d.loc[d["derivative"].idxmax(), "temperature"])))
    if peak_values:
        tm = max(peak_values)[1]
        ax.axvline(tm, color=GREY, ls="--", lw=.65)
        ax.text(tm, .97, f" peak {tm:.1f} °C", transform=ax.get_xaxis_transform(),
                rotation=90, fontsize=6, ha="right", va="top", color=GREY)
    ax.set_xlabel("Temperature (°C)")
    ax.set_ylabel("Derivative fluorescence")
    _legend(ax, title="Melt curve", ncol=min(3, len(order)), bbox=(.5, 1.13))
    _style(fig, "line")
    return fig, df, ("Temperature (°C)", "Derivative fluorescence"), {
        "samples": len(order)}


def _chart_191(spec, df, rng):
    demo = df is None
    if demo:
        doses_a = np.array([0, .25, .5, 1, 2, 4])
        doses_b = np.array([0, .125, .25, .5, 1, 2])
        rows = []
        for a in doses_a:
            for b in doses_b:
                response = 1 / (1 + (a / 1.3) ** 1.4 + (b / .65) ** 1.2)
                response += rng.normal(0, .018)
                rows.append({"dose_A": a, "dose_B": b, "response": response})
        df = pd.DataFrame(rows)
    _nonempty(df)
    numeric(df, "dose_A", "dose_B", "response")
    mat = _pivot_long(df, "dose_A", "dose_B", "response")
    values = mat.to_numpy(float)
    divergent = bool(spec.options.get("synergy")) or (np.nanmin(values) < 0 < np.nanmax(values))
    fig, ax = _new(spec, n_items=len(mat), height=82, colorbar=True)
    if divergent:
        vmax = float(np.nanmax(np.abs(values)))
        norm = TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)
        im = ax.imshow(values, origin="lower", aspect="auto", cmap=cmap("div_RdBu"), norm=norm)
    else:
        im = ax.imshow(values, origin="lower", aspect="auto", cmap=cmap("viridis"))
    _matrix_ticks(ax, mat, max_x=8, max_y=8,
                  xlabels=[f"{v:g}" for v in mat.columns],
                  ylabels=[f"{v:g}" for v in mat.index])
    if mat.size <= 64:
        for i in range(mat.shape[0]):
            for j in range(mat.shape[1]):
                val = values[i, j]
                if np.isfinite(val):
                    rgba = im.cmap(im.norm(val))
                    luminance = .2126 * rgba[0] + .7152 * rgba[1] + .0722 * rgba[2]
                    ax.text(j, i, f"{val:.2f}", ha="center", va="center",
                            fontsize=6.5, color="white" if luminance < .55 else INK)
    ax.set_xlabel("Dose B")
    ax.set_ylabel("Dose A")
    cb = colorbar(fig, im, ax, "Response" + (" (zero-centered)" if divergent else ""))
    _style(fig, "heatmap")
    return fig, df, ("Dose B", "Dose A", "Response"), {
        "dose_A_levels": len(mat.index), "dose_B_levels": len(mat.columns),
        "zero_centered": divergent}


# ---------------------------------------------------------------------------
# 192-200: spatial encodings and networks
# ---------------------------------------------------------------------------

def _chart_192(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        centers = [(25, 30), (65, 55), (45, 80)]
        for i, name in enumerate(["Region A", "Region B", "Region C"]):
            xy = rng.normal(centers[i], (7, 6), (32, 2))
            rows.append(pd.DataFrame({"x": xy[:, 0], "y": xy[:, 1], "group": name}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "x", "y")
    require_columns(df, "group")
    df["group"] = df["group"].astype(str)
    order = list(dict.fromkeys(df["group"]))
    color_map = colors_for(order)
    fig, ax = _new(spec, n_items=len(df), height=88,
                   width="double" if len(order) > 4 else None)
    for group in order:
        d = df[df["group"] == group]
        ax.scatter(d["x"], d["y"], s=25, color=color_map[group],
                   edgecolor="white", linewidth=.35, alpha=.88, label=group,
                   rasterized=len(d) > 500)
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel(f"X coordinate ({_spatial_unit(demo)})")
    ax.set_ylabel(f"Y coordinate ({_spatial_unit(demo)})")
    _data_scale_bar(ax, unit=_spatial_unit(demo))
    _legend(ax, title="Group", ncol=min(4, len(order)), bbox=(.5, 1.12))
    if demo:
        # Short provenance string in the empty lower-right corner; the scale
        # bar occupies the lower-left and the legend sits above the panel.
        ax.text(.98, .025, "DEMO · synthetic coordinates",
                transform=ax.transAxes, fontsize=6, color=GREY,
                ha="right", va="bottom")
    _style(fig, "spatial_scatter")
    return fig, df, ("X coordinate", "Y coordinate", "Group"), {
        "points": len(df), "groups": len(order)}


def _chart_193(spec, df, rng):
    demo = df is None
    if demo:
        xs = np.linspace(0, 90, 19)
        ys = np.linspace(0, 70, 15)
        xx, yy = np.meshgrid(xs, ys)
        value = (1.4 * np.exp(-((xx - 55) ** 2 / 650 + (yy - 40) ** 2 / 420))
                 + .35 * np.sin(xx / 12) + .06 * rng.normal(size=xx.shape))
        df = pd.DataFrame({"x": xx.ravel(), "y": yy.ravel(), "value": value.ravel()})
    _nonempty(df)
    numeric(df, "x", "y", "value")
    mat = _pivot_long(df, "y", "x", "value")
    fig, ax = _new(spec, n_items=len(mat.index), height=84, colorbar=True)
    values = np.ma.masked_invalid(mat.to_numpy(float))
    cmap_grid = cmap("viridis").copy()
    cmap_grid.set_bad("#EEF1F4")
    im = ax.imshow(values, origin="lower", aspect="auto", cmap=cmap_grid,
                   extent=[float(mat.columns.min()), float(mat.columns.max()),
                           float(mat.index.min()), float(mat.index.max())],
                   interpolation="nearest")
    ax.set_xlabel(f"X coordinate ({_spatial_unit(demo)})")
    ax.set_ylabel(f"Y coordinate ({_spatial_unit(demo)})")
    ax.set_aspect("equal", adjustable="box")
    _data_scale_bar(ax, unit=_spatial_unit(demo), color=INK)
    cb = colorbar(fig, im, ax, "Value")
    if demo:
        demo_tag(ax, DEMO_TEXT + " · synthetic grid")
    _style(fig, "spatial_scatter")
    return fig, df, ("X coordinate", "Y coordinate", "Value"), {
        "rows": len(mat.index), "columns": len(mat.columns),
        "missing_cells": int(np.ma.count_masked(values))}


def _chart_194(spec, df, rng):
    demo = df is None
    if demo:
        xs, ys = np.meshgrid(np.linspace(8, 82, 10), np.linspace(8, 62, 8))
        cx, cy = 48, 35
        u = -(ys - cy) / 24 + .18
        v = (xs - cx) / 28
        rows = []
        for x, y, uu, vv in zip(xs.ravel(), ys.ravel(), u.ravel(), v.ravel()):
            rows.append({"x": x, "y": y, "u": uu, "v": vv})
        df = pd.DataFrame(rows)
    _nonempty(df)
    numeric(df, "x", "y", "u", "v")
    speed = np.hypot(df["u"].to_numpy(float), df["v"].to_numpy(float))
    fig, ax = _new(spec, n_items=len(df), height=82, colorbar=True)
    q = ax.quiver(df["x"], df["y"], df["u"], df["v"], speed,
                  cmap=cmap("viridis"), pivot="mid", angles="xy",
                  scale_units="xy", scale=None, width=.0045,
                  edgecolors="none")
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel(f"X coordinate ({_spatial_unit(demo)})")
    ax.set_ylabel(f"Y coordinate ({_spatial_unit(demo)})")
    _data_scale_bar(ax, unit=_spatial_unit(demo))
    cb = colorbar(fig, q, ax, "Vector magnitude")
    if len(df):
        nonzero = speed[np.isfinite(speed) & (speed > 0)]
        if len(nonzero):
            reference = float(np.median(nonzero))
            ax.quiverkey(q, .88, 1.03, reference, f"{reference:.2g} units",
                         labelpos="E", coordinates="axes", fontproperties={"size": 7})
    if demo:
        demo_tag(ax, DEMO_TEXT + " · synthetic field")
    _style(fig, "spatial_scatter")
    return fig, df.assign(magnitude=speed), ("X coordinate", "Y coordinate", "Vector magnitude"), {
        "vectors": len(df), "mean_magnitude": float(np.nanmean(speed))}


def _abstract_region_polygons(points):
    """Small non-geometric cells used only as abstract region backgrounds."""
    points = np.asarray(points, float)
    n = len(points)
    if n == 0:
        return []
    if n == 1:
        dist = max(np.ptp(points[:, 0]), np.ptp(points[:, 1]), 1.0) * .18
    else:
        d = np.sqrt(((points[:, None, :] - points[None, :, :]) ** 2).sum(axis=2))
        d[d == 0] = np.inf
        nearest = d.min(axis=1)
        dist = np.where(np.isfinite(nearest), nearest, 1.0) * .39
        dist = np.maximum(dist, np.nanmedian(dist) * .35)
    polygons = []
    for i, (x, y) in enumerate(points):
        r = dist[i]
        angles = np.linspace(0, 2 * np.pi, 7) + (i % 3) * .12
        radii = r * (1 + .08 * np.cos(3 * angles + i))
        polygons.append(np.column_stack([x + radii * np.cos(angles),
                                         y + .78 * radii * np.sin(angles)]))
    return polygons


def _chart_195(spec, df, rng):
    demo = df is None
    if demo:
        regions = ["North", "East", "South", "West", "Central", "Harbor"]
        xy = [(20, 62), (62, 66), (72, 28), (26, 24), (45, 45), (48, 10)]
        value = [34, 58, 27, 46, 73, 19]
        rate = [8.2, 12.6, 6.1, 10.4, 15.2, 4.8]
        df = pd.DataFrame({"region": regions, "x": [p[0] for p in xy],
                           "y": [p[1] for p in xy], "value": value, "rate": rate})
    _nonempty(df)
    numeric(df, "x", "y", "value", "rate")
    require_columns(df, "region")
    df["region"] = df["region"].astype(str)
    points = df[["x", "y"]].to_numpy(float)
    fig, ax = _new(spec, n_items=len(df), height=92, width="double", colorbar=True)
    rate = df["rate"].to_numpy(float)
    norm = plt.Normalize(np.nanmin(rate), np.nanmax(rate))
    region_cmap = cmap("blues")
    for poly, r in zip(_abstract_region_polygons(points), rate):
        ax.add_patch(Polygon(poly, closed=True, facecolor=region_cmap(norm(r)),
                             edgecolor="white", linewidth=1.0, zorder=1))
    values = df["value"].to_numpy(float)
    vmin, vmax = np.nanmin(values), np.nanmax(values)
    sizes = 90 + 420 * (values - vmin) / (vmax - vmin + 1e-12)
    ax.scatter(df["x"], df["y"], s=sizes, color=PALETTE["orange"],
               alpha=.82, edgecolor="white", linewidth=.8, zorder=3)
    for row in df.itertuples(index=False):
        ax.text(row.x, row.y, f"{row.value:g}", ha="center", va="center",
                fontsize=6.5, color="white", fontweight="bold", zorder=4)
        ax.text(row.x, row.y + 5.0, str(row.region), ha="center", va="bottom",
                fontsize=7.5, color=INK, zorder=4)
    ax.autoscale_view()
    ax.margins(.16)
    ax.set_aspect("equal", adjustable="datalim")
    _off(ax)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=region_cmap)
    sm.set_array([])
    cb = colorbar(fig, sm, ax, "Rate")
    ax.text(.01, .015, "Abstract polygons and coordinates; not geographic boundaries.\nBubble area = value.",
            transform=ax.transAxes, fontsize=6.5, color=GREY, ha="left", va="bottom")
    if demo:
        demo_tag(ax, DEMO_TEXT + " · synthetic regions")
    _style(fig, "map")
    return fig, df, ("Rate", "Bubble area = value", "not geographic boundaries"), {
        "regions": len(df), "geometry": "abstract schematic"}


def _network_graph(df, *, directed=False):
    require_columns(df, "source", "target", "weight")
    numeric(df, "weight")
    if df["weight"].isna().any():
        raise ValueError("Network weights must not be missing")
    graph = nx.DiGraph() if directed else nx.Graph()
    for row in df.itertuples(index=False):
        source, target = str(row.source), str(row.target)
        if source == target:
            continue
        weight = max(float(row.weight), 0.0)
        if graph.has_edge(source, target):
            graph[source][target]["weight"] += weight
        else:
            graph.add_edge(source, target, weight=weight)
    graph.add_nodes_from(map(str, df["source"]))
    graph.add_nodes_from(map(str, df["target"]))
    if graph.number_of_nodes() == 0:
        raise ValueError("Network contains no nodes")
    return graph


def _weight_widths(graph, *, maximum=3.2):
    weights = np.array([max(float(d.get("weight", 1)), 0)
                        for _, _, d in graph.edges(data=True)], float)
    if not len(weights):
        return []
    if np.ptp(weights) == 0:
        return np.full(len(weights), 1.0)
    return .45 + maximum * np.sqrt((weights - weights.min()) / np.ptp(weights))


def _label_nodes(ax, pos, graph, *, max_labels=18, fontsize=7, outside=False):
    if graph.number_of_nodes() <= max_labels:
        labels = list(graph.nodes)
    else:
        degree = dict(graph.degree(weight="weight"))
        labels = sorted(graph.nodes, key=lambda n: degree.get(n, 0), reverse=True)[:max_labels]
    for node in labels:
        x, y = pos[node]
        if outside:
            angle = math.atan2(y, x)
            ha = "left" if math.cos(angle) >= 0 else "right"
            dx, dy = .035 * math.cos(angle), .035 * math.sin(angle)
            rotation = math.degrees(angle)
            if 90 < rotation < 270 or -270 < rotation < -90:
                rotation += 180
            ax.text(x + dx, y + dy, str(node), fontsize=fontsize, ha=ha, va="center",
                    rotation=rotation, rotation_mode="anchor", color=INK)
        else:
            ax.text(x, y - .055, str(node), transform=ax.transData, fontsize=fontsize,
                    ha="center", va="top", color=INK,
                    bbox=dict(boxstyle="round,pad=0.08", facecolor="white",
                              edgecolor="none", alpha=.75))
    if len(labels) < graph.number_of_nodes():
        _note(ax, f"Top {len(labels)} weighted-degree labels shown", y=.01)


def _chart_196(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        modules = ["Module A", "Module B", "Module C"]
        for m, module in enumerate(modules):
            nodes = [f"{module[-1]}{i + 1}" for i in range(6)]
            for i in range(len(nodes)):
                for j in range(i + 1, len(nodes)):
                    if rng.random() < .43:
                        rows.append({"source": nodes[i], "target": nodes[j],
                                     "weight": round(float(rng.uniform(.5, 2)), 2),
                                     "group": module})
        for i in range(7):
            a = f"A{int(rng.integers(1, 7))}"
            b = f"B{int(rng.integers(1, 7))}" if i < 4 else f"C{int(rng.integers(1, 7))}"
            rows.append({"source": a, "target": b, "weight": .5, "group": "Cross-module"})
        df = pd.DataFrame(rows)
    _nonempty(df)
    require_columns(df, "source", "target", "group")
    df["group"] = df["group"].astype(str)
    graph = _network_graph(df)
    if {"node", "module"}.issubset(df.columns):
        module_map = dict(zip(df["node"].astype(str), df["module"].astype(str)))
    elif {"node", "group"}.issubset(df.columns):
        module_map = dict(zip(df["node"].astype(str), df["group"].astype(str)))
    else:
        module_map = {}
        for row in df.itertuples(index=False):
            if str(row.group) != "Cross-module":
                module_map.setdefault(str(row.source), str(row.group))
                module_map.setdefault(str(row.target), str(row.group))
        for node in graph.nodes:
            module_map.setdefault(node, "Unassigned")
    modules = list(dict.fromkeys(module_map.get(n, "Unassigned") for n in graph.nodes))
    color_map = colors_for(modules)
    fig, ax = _new(spec, n_items=graph.number_of_nodes(), height=96, width="double")
    pos = nx.spring_layout(graph, seed=20261205 + spec.number, k=.48,
                           iterations=250, weight="weight")
    widths = _weight_widths(graph)
    for (u, v, data), width in zip(graph.edges(data=True), widths):
        cross = module_map.get(u) != module_map.get(v)
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                color="#AAB4BF" if cross else color_map.get(module_map.get(u), GREY),
                lw=width * (.55 if cross else .75), alpha=.28 if cross else .42,
                zorder=1, solid_capstyle="round")
    degree = dict(graph.degree(weight="weight"))
    sizes = 55 + 220 * np.asarray([degree.get(n, 0) for n in graph.nodes]) / max(degree.values())
    for node, size in zip(graph.nodes, sizes):
        ax.scatter(*pos[node], s=size, color=color_map.get(module_map.get(node), GREY),
                   edgecolor="white", linewidth=.65, zorder=3)
    _label_nodes(ax, pos, graph, max_labels=20)
    ax.margins(.18)
    _off(ax)
    handles = _group_handles(modules, color_map)
    _legend(ax, handles=handles, labels=modules, title="Module",
            ncol=min(4, len(modules)), bbox=(.5, 1.04))
    if demo:
        demo_tag(ax)
    _style(fig, "network")
    return fig, df, ("Module",), {
        "nodes": graph.number_of_nodes(), "edges": graph.number_of_edges(),
        "modules": len(modules)}


def _chart_197(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        sources = [f"Pathway {i + 1}" for i in range(6)]
        targets = [f"Gene {i + 1}" for i in range(10)]
        for source in sources:
            for target in targets:
                if rng.random() < .34:
                    rows.append({"source": source, "target": target,
                                 "weight": round(float(rng.uniform(.4, 2.0)), 2)})
        df = pd.DataFrame(rows)
    _nonempty(df)
    graph = _network_graph(df)
    source_order = list(dict.fromkeys(df["source"].astype(str)))
    target_order = list(dict.fromkeys(df["target"].astype(str)))
    if not source_order or not target_order:
        raise ValueError("Bipartite network needs distinct source and target nodes")
    if set(source_order) & set(target_order):
        raise ValueError("Bipartite source and target labels must be disjoint")
    n = max(len(source_order), len(target_order))
    height = min(247, max(100, n * 8 + 42))
    fig, ax = _new(spec, n_items=n, height=height, width="double")
    pos = {}
    for x, nodes in [(0, source_order), (1, target_order)]:
        ys = np.linspace(.94, .06, len(nodes)) if len(nodes) > 1 else np.array([.5])
        for y, node in zip(ys, nodes):
            pos[node] = (x, y)
    widths = _weight_widths(graph, maximum=3.0)
    for (u, v, data), lw in zip(graph.edges(data=True), widths):
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                color="#8795A3", lw=lw * .65, alpha=.35, zorder=1)
    for side, nodes, color in [(0, source_order, PALETTE["blue"]),
                               (1, target_order, PALETTE["orange"])]:
        for node in nodes:
            x, y = pos[node]
            ax.scatter(x, y, s=70, color=color, edgecolor="white", linewidth=.6, zorder=3)
    max_labels = max(6, min(18, int(height / 12)))
    for nodes, x, ha in [(source_order, -.035, "right"), (target_order, 1.035, "left")]:
        if len(nodes) <= max_labels:
            labeled = nodes
        else:
            deg = dict(graph.degree(weight="weight"))
            labeled = sorted(nodes, key=lambda n: deg[n], reverse=True)[:max_labels]
        for node in labeled:
            ax.text(x, pos[node][1], str(node), ha=ha, va="center", fontsize=7,
                    color=INK)
    ax.text(0, 1.015, "Source / class A", ha="center", va="bottom", fontsize=10)
    ax.text(1, 1.015, "Target / class B", ha="center", va="bottom", fontsize=10)
    ax.set_xlim(-.32, 1.32)
    ax.set_ylim(-.02, 1.05)
    _off(ax)
    if len(source_order) > max_labels or len(target_order) > max_labels:
        _note(ax, f"Top {max_labels} weighted-degree labels per class", x=.5, ha="center")
    if demo:
        demo_tag(ax)
    _style(fig, "network")
    return fig, df, ("Source / class A", "Target / class B"), {
        "source_nodes": len(source_order), "target_nodes": len(target_order),
        "edges": graph.number_of_edges()}


def _chart_198(spec, df, rng):
    demo = df is None
    if demo:
        names = ["A", "B", "C", "D", "E", "F", "G", "H"]
        rows = []
        for i, source in enumerate(names):
            for j in range(1, 4):
                target = names[(i + j) % len(names)]
                if rng.random() < .72:
                    rows.append({"source": source, "target": target,
                                 "weight": round(float(rng.uniform(.5, 2)), 2)})
        df = pd.DataFrame(rows)
    _nonempty(df)
    graph = _network_graph(df, directed=True)
    n = graph.number_of_nodes()
    fig, ax = _new(spec, n_items=n, height=105, width="double" if n > 10 else None)
    if n <= 16:
        pos = nx.circular_layout(graph)
    else:
        pos = nx.spring_layout(graph, seed=20261205 + spec.number, k=.55, iterations=220)
    widths = _weight_widths(graph, maximum=2.4)
    reciprocal_pairs = set()
    for u, v in graph.edges:
        if graph.has_edge(v, u):
            reciprocal_pairs.add(tuple(sorted((u, v))))
    for (u, v, data), lw in zip(graph.edges(data=True), widths):
        rad = .13 if tuple(sorted((u, v))) in reciprocal_pairs else .035
        arrow = FancyArrowPatch(pos[u], pos[v], arrowstyle="-|>", mutation_scale=8 + lw * 1.6,
                                lw=lw * .7, color="#738291", alpha=.66,
                                shrinkA=8, shrinkB=8, connectionstyle=f"arc3,rad={rad}",
                                zorder=1)
        ax.add_patch(arrow)
    degree = dict(graph.degree(weight="weight"))
    sizes = 100 + 260 * np.asarray([degree.get(n, 0) for n in graph.nodes]) / max(degree.values())
    ax.scatter([pos[n][0] for n in graph.nodes], [pos[n][1] for n in graph.nodes],
               s=sizes, color=PALETTE["light_blue"], edgecolor=PALETTE["blue"],
               linewidth=.8, zorder=3)
    _label_nodes(ax, pos, graph, max_labels=20, outside=n <= 16)
    ax.margins(.22)
    _off(ax)
    _note(ax, "Arrow indicates source → target; edge width encodes weight.", x=.5, ha="center")
    if demo:
        demo_tag(ax)
    _style(fig, "network")
    return fig, df, ("source → target",), {
        "nodes": n, "directed_edges": graph.number_of_edges()}


def _chart_199(spec, df, rng):
    demo = df is None
    if demo:
        degrees = np.maximum(0, np.rint(rng.exponential(3.2, 180)).astype(int))
        degrees[:5] = [14, 17, 20, 23, 27]
        df = pd.DataFrame({"degree": degrees})
    _nonempty(df)
    numeric(df, "degree")
    degree = df["degree"].to_numpy(float)
    if not np.all(np.isfinite(degree)):
        raise ValueError("Degree values must be finite")
    fig, ax = _new(spec, n_items=len(df), height=66)
    unique = np.unique(degree)
    if len(unique) <= 18 and np.allclose(degree, np.rint(degree)):
        counts = np.array([(degree == value).sum() for value in unique])
        ax.bar(unique, counts, width=.72, color=PALETTE["blue"],
               edgecolor="white", linewidth=.4)
        ax.set_xlabel("Node degree")
        ax.set_ylabel("Number of nodes")
    else:
        ax.hist(degree, bins=min(30, max(8, int(math.sqrt(len(degree))))),
                color=PALETTE["blue"], edgecolor="white", linewidth=.4)
        ax.set_xlabel("Node degree")
        ax.set_ylabel("Number of nodes")
    mean_degree = float(np.mean(degree))
    ax.axvline(mean_degree, color=PALETTE["orange"], ls="--", lw=.9,
               label=f"Mean = {mean_degree:.2f}")
    _legend(ax, loc="upper right", bbox=(.98, .98), ncol=1)
    if len(unique) >= 5 and degree.max() > 0:
        axins = ax.inset_axes([.57, .48, .39, .43])
        sorted_deg = np.sort(degree)
        survival = 1 - np.arange(1, len(degree) + 1) / len(degree)
        axins.scatter(sorted_deg, np.maximum(survival, 1 / len(degree)), s=6,
                      color=PALETTE["purple"], edgecolors="none")
        axins.set_yscale("log")
        axins.set_xlabel("Degree", fontsize=8)
        axins.set_ylabel("P(K ≥ k)", fontsize=8)
        axins.tick_params(labelsize=8, length=1.8)
        for spine in ["top", "right"]:
            axins.spines[spine].set_visible(False)
        axins.set_title("Tail / CCDF", fontsize=10, pad=3)
    _style(fig, "histogram")
    return fig, df, ("Node degree", "Number of nodes"), {
        "nodes": len(df), "mean_degree": mean_degree, "max_degree": float(degree.max())}


def _chart_200(spec, df, rng):
    demo = df is None
    if demo:
        nodes = [f"Hub {i + 1:02d}" for i in range(16)]
        centrality = np.sort(rng.uniform(.02, .55, len(nodes)))[::-1]
        centrality[:3] += [.18, .10, .04]
        df = pd.DataFrame({"node": nodes, "centrality": centrality})
    _nonempty(df)
    numeric(df, "centrality")
    require_columns(df, "node")
    df["node"] = df["node"].astype(str)
    if df["centrality"].isna().any():
        raise ValueError("Centrality must not be missing")
    d = df.sort_values("centrality", ascending=False).reset_index(drop=True)
    total = len(d)
    shown = d.head(32).copy()
    n = len(shown)
    height = min(247, max(100, total * 6 + 35))
    long_labels = d["node"].str.len().max() > 18
    fig, ax = _new(spec, n_items=total, height=height,
                   width="double" if long_labels or total > 24 else None)
    y = np.arange(n)[::-1]
    values = shown["centrality"].to_numpy(float)
    ax.hlines(y, 0, values, color="#B9C7D4", lw=1.0, zorder=1)
    ax.scatter(values, y, s=34, color=PALETTE["blue"], edgecolor="white",
               linewidth=.45, zorder=3)
    ax.set_yticks(y, shown["node"])
    ax.set_xlabel("Centrality")
    ax.set_ylabel("Node")
    ax.set_ylim(-.7, n - .3)
    xmax = max(values.max(), 1e-9)
    ax.set_xlim(left=0, right=xmax * 1.18)
    for yi, value in zip(y, values):
        ax.text(value + xmax * .018, yi, f"{value:.3f}", va="center",
                ha="left", fontsize=6.5, color=GREY)
    ax.grid(axis="x", color="#E6E9ED", lw=.45, zorder=0)
    if total > n:
        _note(ax, f"Top {n} of {total} nodes; complete ranking retained in source table",
              x=.02, y=.01, ha="left")
    if total > 32:
        ax.tick_params(axis="y", labelsize=6)
    _style(fig, "lollipop")
    return fig, df, ("Centrality", "Node"), {
        "nodes": total, "labeled": n, "top_node": str(d.iloc[0]["node"])}


# ---------------------------------------------------------------------------
# 201-203: hierarchies
# ---------------------------------------------------------------------------

def _tree_graph(df, spec_number):
    """Return directed parent/child graph and optional node x positions."""
    node_height_mode = False
    if {"parent", "child", "length"}.issubset(df.columns):
        numeric(df, "length")
        edges = df[["parent", "child", "length"]].copy()
        edges["parent"] = edges["parent"].astype(str)
        edges["child"] = edges["child"].astype(str)
        if edges["length"].isna().any():
            raise ValueError("Tree branch lengths must not be missing")
        lengths = {(r.parent, r.child): max(0.0, float(r.length))
                   for r in edges.itertuples(index=False)}
    else:
        require_columns(df, "leaf", "height", "parent")
        numeric(df, "height")
        work = df.copy()
        work["leaf"] = work["leaf"].astype(str)
        work["parent"] = work["parent"].astype(str)
        if work["height"].isna().any():
            raise ValueError("Node heights must not be missing")
        heights = dict(zip(work["leaf"], work["height"].astype(float)))
        children_by_parent = {}
        for row in work.itertuples(index=False):
            children_by_parent.setdefault(str(row.parent), []).append(str(row.leaf))
        for parent, children in children_by_parent.items():
            child_heights = [heights.get(c, 0.0) for c in children]
            if parent not in heights:
                heights[parent] = max(child_heights + [0.0]) + .8
            elif heights[parent] + 1e-12 < max(child_heights):
                raise ValueError(f"Parent {parent!r} height must be >= child node heights")
        edges_list = []
        lengths = {}
        for row in work.itertuples(index=False):
            child, parent = str(row.leaf), str(row.parent)
            length = max(0.0, float(heights.get(parent, heights[child])) - heights[child])
            edges_list.append((parent, child, length))
            lengths[(parent, child)] = length
        edges = pd.DataFrame(edges_list, columns=["parent", "child", "length"])
        node_height_mode = True
    graph = nx.DiGraph()
    for row in edges.itertuples(index=False):
        p, c = str(row.parent), str(row.child)
        if p == c:
            raise ValueError("Tree self-loop is not valid")
        graph.add_edge(p, c, length=lengths[(p, c)])
    graph.add_nodes_from(edges["parent"].astype(str))
    graph.add_nodes_from(edges["child"].astype(str))
    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Tree parent/child relations contain a cycle")
    roots = [n for n in graph.nodes if graph.in_degree(n) == 0]
    if len(roots) != 1:
        virtual = "__virtual_root__"
        while virtual in graph:
            virtual += "_"
        for root in roots:
            graph.add_edge(virtual, root, length=0.0)
        roots = [virtual]
    root = roots[0]
    xpos = {root: 0.0}
    for parent, child in nx.dfs_edges(graph, root):
        xpos[child] = xpos[parent] + max(0.0, float(graph[parent][child]["length"]))
    # Branch lengths are measured from the root at x=0, so parent positions
    # precede child positions. Node heights are converted to edge lengths above;
    # replacing cumulative positions with absolute heights would invert that.
    return graph, root, xpos, node_height_mode


def _tree_leaf_positions(graph, root):
    children = {n: list(graph.successors(n)) for n in graph.nodes}
    order = []

    def walk(node):
        if not children[node]:
            order.append(node)
            return
        for child in children[node]:
            walk(child)

    walk(root)
    ypos = {node: float(len(order) - 1 - i) for i, node in enumerate(order)}
    for node in reversed(list(nx.topological_sort(graph))):
        if children[node]:
            ypos[node] = float(np.mean([ypos[c] for c in children[node]]))
    return ypos, order


def _chart_201(spec, df, rng):
    demo = df is None
    if demo:
        df = pd.DataFrame({
            "leaf": ["A", "B", "C", "D", "E", "F", "N1", "N2"],
            "height": [0, 0, 0, 0, 0, 0, 1.3, 1.6],
            "parent": ["N1", "N1", "N2", "N2", "N3", "N3", "N3", "N3"]})
    _nonempty(df)
    graph, root, xpos, height_mode = _tree_graph(df, spec.number)
    ypos, leaves = _tree_leaf_positions(graph, root)
    n = len(leaves)
    height = min(247, max(115, n * 8 + 48))
    fig, ax = _new(spec, n_items=n, height=height, width="double")
    for p, c in graph.edges:
        xp, xc = xpos[p], xpos[c]
        yp, yc = ypos[p], ypos[c]
        ax.plot([xp, xp], [yp, yc], color="#7B8792", lw=.75, zorder=1)
        ax.plot([xp, xc], [yc, yc], color="#7B8792", lw=.75, zorder=1)
    max_x = max(xpos.values()) if xpos else 1
    max_x = max(max_x, 1e-9)
    label_cap = max(8, int((height - 28) / 7))
    labeled = leaves if n <= label_cap else leaves[:label_cap]
    for leaf in leaves:
        if leaf in labeled:
            ax.text(xpos[leaf] + max_x * .018, ypos[leaf], str(leaf),
                    fontsize=7 if n <= 30 else 6, va="center", ha="left")
    ax.set_xlim(min(0, min(xpos.values())), max_x * 1.28)
    ax.set_ylim(-.8, max(n - .2, 1))
    ax.set_xlabel("Height / distance")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    if n > len(labeled):
        _note(ax, f"Labels shown for {len(labeled)} of {n} leaves", x=.02, y=.01, ha="left")
    if demo:
        demo_tag(ax)
    _style(fig, "tree")
    ax.set_xlabel("Height / distance", fontsize=10)
    return fig, df, ("Height / distance",), {
        "leaves": n, "nodes": graph.number_of_nodes(), "all_leaf_labels": n <= len(labeled)}


def _chart_202(spec, df, rng):
    demo = df is None
    if demo:
        df = pd.DataFrame({
            "parent": ["root", "root", "root", "N1", "N1", "N2", "N2", "N3", "N3"],
            "child": ["N1", "N2", "E", "A", "B", "N3", "D", "C", "F"],
            "length": [1.1, .8, 2.0, .7, .9, .6, 1.4, .5, .4]})
    _nonempty(df)
    graph, root, xpos, _ = _tree_graph(df, spec.number)
    ypos, leaves = _tree_leaf_positions(graph, root)
    n = len(leaves)
    height = min(247, max(82, n * 8 + 38))
    fig, ax = _new(spec, n_items=n, height=height)
    for p, c in graph.edges:
        xp, xc = xpos[p], xpos[c]
        yp, yc = ypos[p], ypos[c]
        ax.plot([xp, xp], [yp, yc], color=INK, lw=.75)
        ax.plot([xp, xc], [yc, yc], color=INK, lw=.75)
    max_x = max(xpos.values())
    max_x = max(max_x, 1e-9)
    label_cap = max(6, int((height - 24) / 7))
    labeled = leaves if n <= label_cap else leaves[:label_cap]
    for leaf in labeled:
        ax.text(xpos[leaf] + max_x * .025, ypos[leaf], str(leaf),
                fontsize=7 if n <= 24 else 6, va="center", ha="left")
    ax.set_xlim(-max_x * .03, max_x * 1.32)
    ax.set_ylim(-1.0, max(n - .2, 1))
    _off(ax)
    _data_scale_bar(ax, length=_nice_scale(max_x, .25), unit="branch-length units", color=INK)
    if n > len(labeled):
        _note(ax, f"Labels shown for {len(labeled)} of {n} leaves", x=.98, y=.01)
    if demo:
        demo_tag(ax)
    _style(fig, "tree")
    return fig, df, ("branch-length units",), {
        "leaves": n, "nodes": graph.number_of_nodes(), "scale": "branch length"}


def _polar_xy(radius, angle):
    return radius * np.cos(angle), radius * np.sin(angle)


def _chart_203(spec, df, rng):
    demo = df is None
    if demo:
        leaves = [f"Taxon {i + 1:02d}" for i in range(24)]
        rows = []
        for group in range(4):
            parent = f"Clade {group + 1}"
            for i in range(6):
                rows.append({"parent": parent, "child": leaves[group * 6 + i],
                             "length": rng.uniform(.45, 1.0)})
            rows.append({"parent": "root", "child": parent,
                         "length": .55 + group * .06})
        df = pd.DataFrame(rows)
    _nonempty(df)
    graph, root, xpos, _ = _tree_graph(df, spec.number)
    _, leaves = _tree_leaf_positions(graph, root)
    n = len(leaves)
    fig, ax = _new(spec, n_items=n, height=175, width="double")
    max_x = max(xpos.values()) or 1
    angles = {leaf: 2 * np.pi * i / n for i, leaf in enumerate(leaves)}
    children = {node: list(graph.successors(node)) for node in graph.nodes}
    for node in reversed(list(nx.topological_sort(graph))):
        if children[node]:
            angles[node] = float(np.mean([angles[c] for c in children[node]]))
    for p in graph.nodes:
        if not children[p]:
            continue
        rp = xpos[p] / max_x * .68
        child_angles = [angles[c] for c in children[p]]
        lo, hi = min(child_angles), max(child_angles)
        # For the root, a full arc is unnecessary; draw the observed interval.
        theta = np.linspace(lo, hi, max(20, int((hi - lo) * 30)))
        xs, ys = _polar_xy(rp, theta)
        ax.plot(xs, ys, color="#87939E", lw=.65, zorder=1)
        for c in children[p]:
            rc = xpos[c] / max_x * .68
            angle = angles[c]
            x1, y1 = _polar_xy(rp, angle)
            x2, y2 = _polar_xy(rc, angle)
            ax.plot([x1, x2], [y1, y2], color="#87939E", lw=.65, zorder=1)
    label_cap = 48
    labeled = leaves if n <= label_cap else leaves[::int(math.ceil(n / label_cap))]
    for leaf in leaves:
        if leaf not in labeled:
            continue
        angle = angles[leaf]
        x, y = _polar_xy(.715, angle)
        rotation = math.degrees(angle)
        ha = "left" if math.cos(angle) >= 0 else "right"
        if ha == "right":
            rotation += 180
        label = textwrap.shorten(str(leaf), width=24, placeholder="…")
        ax.text(x, y, label, fontsize=6.5, rotation=rotation, ha=ha, va="center",
                rotation_mode="anchor", color=INK)
    scale_value = _nice_scale(max_x, .25)
    scale_length = scale_value / max_x * .68
    ax.plot([-scale_length / 2, scale_length / 2], [-1.28, -1.28], color=INK, lw=1.0)
    ax.text(0, -1.245, f"{scale_value:g} branch-length units", ha="center",
            va="bottom", fontsize=6.5, color=GREY)
    ax.set_xlim(-1.28, 1.28)
    ax.set_ylim(-1.43, 1.08)
    ax.set_aspect("equal")
    _off(ax)
    if n > len(labeled):
        _note(ax, f"{len(labeled)} of {n} leaf labels shown", x=.5, y=.01, ha="center")
    if demo:
        demo_tag(ax)
    _style(fig, "none")
    return fig, df, ("branch-length units",), {
        "leaves": n, "nodes": graph.number_of_nodes(), "labels": len(labeled)}


# ---------------------------------------------------------------------------
# 204-206: synthetic rasters, ROI quantification and colocalization
# ---------------------------------------------------------------------------

def _synthetic_channels(rng, size=72):
    yy, xx = np.mgrid[0:size, 0:size]
    channels = []
    centers = [(24, 28), (47, 39), (35, 52)]
    for c in range(3):
        field = np.zeros((size, size))
        for j in range(7):
            cx = centers[c][0] + rng.normal(0, 12)
            cy = centers[c][1] + rng.normal(0, 11)
            sigma = rng.uniform(3.0, 8.0)
            field += rng.uniform(.45, 1.0) * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * sigma ** 2))
        field += rng.uniform(0, .08, field.shape)
        channels.append(field)
    return np.asarray(channels)


def _channel_rgb(channels):
    rgb = np.zeros((*channels[0].shape, 3), float)
    tint = [(1.0, .18, .12), (.18, 1.0, .38), (.22, .42, 1.0)]
    for c in range(min(3, len(channels))):
        a = np.asarray(channels[c], float)
        lo, hi = np.percentile(a[np.isfinite(a)], [2, 99]) if np.isfinite(a).any() else (0, 1)
        norm = np.clip((a - lo) / max(hi - lo, 1e-12), 0, 1)
        for k in range(3):
            rgb[..., k] += norm * tint[c][k]
    return np.clip(rgb, 0, 1)


def _image_scale(ax, *, demo):
    if demo:
        _data_scale_bar(ax, length=20, color="white", label="DEMO 20 µm",
                        location=(.07, .075))
    else:
        _data_scale_bar(ax, unit="coordinate units", color="white",
                        location=(.07, .075))


def _chart_204(spec, df, rng):
    demo = df is None
    if demo:
        arrays = _synthetic_channels(rng)
        size = arrays.shape[1]
        yy, xx = np.mgrid[0:size, 0:size]
        names = ["Channel 1", "Channel 2", "Channel 3"]
        rows = []
        for c, name in enumerate(names):
            rows.append(pd.DataFrame({"x": xx.ravel(), "y": yy.ravel(),
                                       "channel": name, "intensity": arrays[c].ravel()}))
        df = pd.concat(rows, ignore_index=True)
    _nonempty(df)
    numeric(df, "x", "y", "intensity")
    require_columns(df, "channel")
    df["channel"] = df["channel"].astype(str)
    channels = list(dict.fromkeys(df["channel"]))[:3]
    if not channels:
        raise ValueError("At least one channel is required")
    fig, axes = _new(spec, n_items=len(df), height=82, width="double",
                     nrows=1, ncols=len(channels) + 1,
                     gridspec_kw={"width_ratios": [1] * len(channels) + [1.12]})
    axes = list(np.asarray(axes).flat)
    images = []
    extent = None
    for c, name in enumerate(channels):
        d = df[df["channel"] == name]
        mat = _pivot_long(d, "y", "x", "intensity", agg="mean")
        arr = mat.to_numpy(float)
        extent = [float(mat.columns.min()), float(mat.columns.max()),
                  float(mat.index.min()), float(mat.index.max())]
        images.append(arr)
        im = axes[c].imshow(arr, origin="lower", cmap="gray", extent=extent,
                            interpolation="bilinear", vmin=np.nanpercentile(arr, 2),
                            vmax=np.nanpercentile(arr, 99))
        axes[c].set_title(str(name), fontsize=10, pad=5)
        axes[c].set_xticks([])
        axes[c].set_yticks([])
        _image_scale(axes[c], demo=demo)
        _panel(axes[c], "abcd"[c], inside=True)
        if c == 0:
            note = "Synthetic rasters; not experimental micrographs" if demo else "Channel maps from supplied long table"
            axes[c].text(.97, .96, note.replace("; ", ";\n"), transform=axes[c].transAxes,
                         fontsize=6, color="white", ha="right", va="top", linespacing=1.15)
    while len(images) < 3:
        images.append(np.zeros_like(images[0]))
    rgb = _channel_rgb(images)
    axes[-1].imshow(rgb, origin="lower", extent=extent, interpolation="bilinear")
    axes[-1].set_title("Merge", fontsize=10, pad=5)
    axes[-1].set_xticks([])
    axes[-1].set_yticks([])
    _image_scale(axes[-1], demo=demo)
    _panel(axes[-1], "abcd"[len(channels)], inside=True)
    if len(channels) < 3:
        _note(axes[-1], "Unavailable RGB channels shown as zero", color="white")
    _style(fig, "image")
    return fig, df, (*channels, "Merge"), {
        "channels": channels, "synthetic": demo, "pixels_long_table": len(df)}


def _chart_205(spec, df, rng):
    demo = df is None
    if demo:
        size = 160
        yy, xx = np.mgrid[0:size, 0:size]
        image = .04 + .02 * rng.random((size, size))
        rois = [f"ROI {i + 1}" for i in range(6)]
        positions = [(38, 42), (82, 36), (121, 53), (45, 105), (91, 105), (126, 119)]
        radii = [15, 13, 17, 14, 18, 12]
        values = []
        rows = []
        for i, (roi, (cx, cy), radius) in enumerate(zip(rois, positions, radii)):
            signal = [.72, .48, .88, .35, .64, .52][i]
            image += signal * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (radius * .55) ** 2))
            mask = (xx - cx) ** 2 + (yy - cy) ** 2 <= radius ** 2
            values.append(float(image[mask].mean()))
            rows.append({"roi": roi, "value": values[-1], "x": cx, "y": cy})
        df = pd.DataFrame(rows)
    _nonempty(df)
    numeric(df, "value")
    require_columns(df, "roi")
    df["roi"] = df["roi"].astype(str)
    has_xy = {"x", "y"}.issubset(df.columns)
    if has_xy:
        numeric(df, "x", "y")
    fig, axes = _new(spec, n_items=len(df), height=120, width="double", nrows=1, ncols=2,
                     gridspec_kw={"width_ratios": [1.25, 1]})
    ax, aq = list(np.asarray(axes).flat)
    if demo:
        ax.imshow(image, origin="lower", cmap="magma", interpolation="bilinear")
        ax.set_xlim(0, size - 1)
        ax.set_ylim(0, size - 1)
    elif has_xy:
        ax.set_facecolor("#F2F4F6")
        span_x = max(np.ptp(df["x"]), 1)
        span_y = max(np.ptp(df["y"]), 1)
        ax.set_xlim(df["x"].min() - .12 * span_x - 1, df["x"].max() + .12 * span_x + 1)
        ax.set_ylim(df["y"].min() - .12 * span_y - 1, df["y"].max() + .12 * span_y + 1)
    else:
        ax.set_facecolor("#F2F4F6")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
    for i, row in enumerate(df.itertuples(index=False)):
        if has_xy:
            x, y = float(row.x), float(row.y)
        elif demo:
            x, y = positions[i]
        else:
            col = i % 3
            r = i // 3
            x, y = .2 + .3 * col, .72 - .30 * r
        radius = 11 if demo else (.045 if not has_xy else max(ax.get_xlim()[1] - ax.get_xlim()[0],
                                                               ax.get_ylim()[1] - ax.get_ylim()[0]) * .035)
        circle = Circle((x, y), radius, fill=False, edgecolor="white" if demo else PALETTE["blue"],
                        lw=1.1, zorder=4)
        ax.add_patch(circle)
        ax.text(x, y + radius * 1.12, str(row.roi), ha="center", va="bottom",
                fontsize=6.5, color="white" if demo else INK, zorder=5,
                bbox=None if demo else dict(facecolor="white", edgecolor="none", alpha=.75, pad=.6))
    ax.set_xticks([])
    ax.set_yticks([])
    _off(ax)
    if demo:
        _image_scale(ax, demo=True)
        demo_tag(ax, DEMO_TEXT + " · synthetic raster")
    else:
        _note(ax, "ROI schematic; no source image supplied" if not has_xy else "ROI coordinates from supplied table",
              x=.03, y=.03, ha="left", color=GREY)
    _panel(ax, "a", inside=demo)
    order = df.sort_values("value", ascending=True)
    y = np.arange(len(order))
    aq.barh(y, order["value"], color=PALETTE["blue"], height=.58)
    aq.set_yticks(y, order["roi"])
    aq.set_xlabel("ROI mean intensity")
    aq.set_ylabel("ROI")
    aq.grid(axis="x", color="#E6E9ED", lw=.45, zorder=0)
    xmax = max(float(order["value"].max()), 1e-9)
    aq.set_xlim(right=xmax * 1.16)
    for yi, value in zip(y, order["value"]):
        aq.text(value + xmax * .015, yi, f"{value:.3g}", va="center", fontsize=6.5)
    _panel(aq, "b")
    if len(df) > 24:
        aq.tick_params(axis="y", labelsize=6)
    _style(fig, "image")
    style_all(fig, kind="bar")
    return fig, df, ("ROI mean intensity", "ROI", "synthetic raster" if demo else "ROI"), {
        "rois": len(df), "synthetic_image": demo, "coordinates_supplied": has_xy}


def _chart_206(spec, df, rng):
    demo = df is None
    if demo:
        n = 360
        c1 = rng.gamma(2.2, .7, n)
        c2 = .72 * c1 + rng.normal(0, .45, n) + rng.gamma(1.2, .25, n)
        df = pd.DataFrame({"channel1": c1, "channel2": c2})
    _nonempty(df)
    numeric(df, "channel1", "channel2")
    x = df["channel1"].to_numpy(float)
    y = df["channel2"].to_numpy(float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3:
        raise ValueError("At least three complete channel pairs are required")
    x, y = x[ok], y[ok]
    fig, ax = _new(spec, n_items=len(x), height=76)
    if len(x) <= 4000 and np.ptp(x) > 0 and np.ptp(y) > 0:
        try:
            values = np.vstack([x, y])
            density = st.gaussian_kde(values)(values)
            order = density.argsort()
            sc = ax.scatter(x[order], y[order], c=density[order], s=13,
                            cmap=cmap("viridis"), edgecolors="none", alpha=.82,
                            rasterized=True)
            colorbar(fig, sc, ax, "Local density")
        except (np.linalg.LinAlgError, ValueError):
            ax.scatter(x, y, s=13, color=PALETTE["blue"], alpha=.55, edgecolors="none")
    else:
        ax.scatter(x, y, s=10, color=PALETTE["blue"], alpha=.45, edgecolors="none",
                   rasterized=True)
    thresholds = {}
    for key, col in [("threshold1", "threshold1"), ("threshold2", "threshold2")]:
        value = spec.options.get(key)
        if value is None and col in df:
            numeric(df, col)
            vals = df[col].dropna().unique()
            if len(vals):
                value = float(vals[0])
        if value is not None:
            thresholds[key] = float(value)
    if "threshold1" in thresholds:
        ax.axvline(thresholds["threshold1"], color=GREY, ls="--", lw=.75)
    if "threshold2" in thresholds:
        ax.axhline(thresholds["threshold2"], color=GREY, ls="--", lw=.75)
    pearson = float(st.pearsonr(x, y).statistic)
    spearman = float(st.spearmanr(x, y).statistic)
    _note(ax, f"Pearson r = {pearson:.3f}\nSpearman ρ = {spearman:.3f}\nn = {len(x)}",
          x=.03, y=.96, ha="left", va="top", color=INK, fontsize=8)
    ax.set_xlabel("Channel 1 intensity")
    ax.set_ylabel("Channel 2 intensity")
    if demo:
        demo_tag(ax, DEMO_TEXT + " · intensity pairs")
    else:
        _note(ax, "Thresholds shown only when supplied", x=.98, y=.01)
    _style(fig, "scatter")
    return fig, df, ("Channel 1 intensity", "Channel 2 intensity", "Pearson", "Spearman"), {
        "n_complete": int(len(x)), "pearson": pearson, "spearman": spearman,
        "thresholds": thresholds}


# ---------------------------------------------------------------------------
# 207-209, 215: conceptual diagrams from x,y,label tables
# ---------------------------------------------------------------------------

def _node_key(row, use_id):
    return str(row.id) if use_id else str(row.label)


def _concept_diagram(ax, df, *, spec, kind="generic", demo=False):
    numeric(df, "x", "y")
    require_columns(df, "label")
    df["label"] = df["label"].astype(str)
    use_id = "id" in df.columns
    if use_id:
        df["id"] = df["id"].astype(str)
    if "parent" in df.columns:
        df["parent"] = df["parent"].astype(str)
    stage_col = next((c for c in ["compartment", "stage", "group", "node_type"] if c in df), None)
    if stage_col:
        df[stage_col] = df[stage_col].astype(str)
        stages = list(dict.fromkeys(df[stage_col]))
    else:
        stages = []
    color_map = colors_for(stages) if stages else {}
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Concept node coordinates must be finite")
    xspan = max(float(np.ptp(x)), 1.0)
    yspan = max(float(np.ptp(y)), 1.0)
    ax.set_xlim(x.min() - .16 * xspan, x.max() + .16 * xspan)
    ax.set_ylim(y.min() - .18 * yspan, y.max() + .16 * yspan)
    ax.set_aspect("auto")
    _off(ax)
    keys = [_node_key(row, use_id) for row in df.itertuples(index=False)]
    by_key = {key: row for key, row in zip(keys, df.itertuples(index=False))}
    children_count = {key: 0 for key in keys}
    if "parent" in df:
        for row in df.itertuples(index=False):
            parent = str(row.parent)
            if parent and parent != "nan" and parent in children_count:
                children_count[parent] += 1
    # Compartment hulls for mechanism diagrams.
    if kind == "mechanism" and "compartment" in df:
        for compartment in dict.fromkeys(df["compartment"]):
            d = df[df["compartment"] == compartment]
            x0, x1 = d["x"].min(), d["x"].max()
            y0, y1 = d["y"].min(), d["y"].max()
            pad_x, pad_y = .10 * xspan, .10 * yspan
            rect = FancyBboxPatch((x0 - pad_x, y0 - pad_y), (x1 - x0) + 2 * pad_x,
                                  (y1 - y0) + 2 * pad_y,
                                  boxstyle="round,pad=0.01,rounding_size=0.02",
                                  facecolor="#F4F6F8", edgecolor="#D4DCE3", lw=.7,
                                  zorder=0)
            ax.add_patch(rect)
            ax.text(x0 - pad_x + .015 * xspan, y1 + .065 * yspan, compartment,
                    fontsize=8, color=GREY, ha="left", va="bottom")
    # Edges first, so boxes remain legible.
    if "parent" in df:
        for key, row in zip(keys, df.itertuples(index=False)):
            parent = str(row.parent)
            if not parent or parent == "nan" or parent not in by_key:
                continue
            prow = by_key[parent]
            supported = True
            link_type = "supported"
            if "link_type" in df:
                link_type = str(row.link_type)
                supported = "unknown" not in link_type.lower() and "hypoth" not in link_type.lower()
            x1, y1 = float(prow.x), float(prow.y)
            x2, y2 = float(row.x), float(row.y)
            style = "--" if not supported else "-"
            color = GREY if not supported else "#738291"
            arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                    mutation_scale=9, lw=.85, color=color,
                                    linestyle=style, shrinkA=31, shrinkB=31,
                                    zorder=1, connectionstyle="arc3,rad=0.0")
            ax.add_patch(arrow)
            if "branch" in df and str(row.branch) not in {"nan", ""}:
                ax.text((x1 + x2) / 2, (y1 + y2) / 2 + .025 * yspan,
                        str(row.branch), fontsize=6.5, color=GREY,
                        ha="center", va="bottom",
                        bbox=dict(facecolor="white", edgecolor="none", pad=.5))
    box_w = .17 * xspan
    box_h = .105 * yspan
    for key, row in zip(keys, df.itertuples(index=False)):
        x0, y0 = float(row.x), float(row.y)
        node_type = str(row.node_type) if "node_type" in df else (
            "outcome" if children_count[key] == 0 and "parent" in df else "process")
        stage_value = str(row.compartment if kind == "mechanism" and "compartment" in df
                          else getattr(row, stage_col)) if stage_col else None
        face = color_map.get(stage_value, "#EDF3F8") if stage_value else "#EDF3F8"
        # Lighten categorical colours by blending with white.
        from matplotlib.colors import to_rgb
        rgb = np.array(to_rgb(face))
        face = tuple(.86 + .14 * rgb)
        edge = color_map.get(stage_value, PALETTE["blue"]) if stage_value else PALETTE["blue"]
        label = "\n".join(textwrap.wrap(str(row.label), 22)[:3])
        if kind == "decision" and node_type in {"decision", "branch"}:
            pts = [(x0, y0 + box_h * .95), (x0 + box_w * .72, y0),
                   (x0, y0 - box_h * .95), (x0 - box_w * .72, y0)]
            patch = Polygon(pts, closed=True, facecolor=face, edgecolor=edge,
                            lw=.9, zorder=2)
        else:
            patch = FancyBboxPatch((x0 - box_w / 2, y0 - box_h / 2), box_w, box_h,
                                   boxstyle="round,pad=0.008,rounding_size=0.018",
                                   facecolor=face, edgecolor=edge, lw=.9, zorder=2)
        ax.add_patch(patch)
        ax.text(x0, y0, label, ha="center", va="center", fontsize=7.5,
                color=INK, zorder=3, linespacing=1.12)
    if kind == "mechanism":
        ax.text(.01, .01, "Solid arrow = supported link; dashed = unknown/hypothesized. Schematic, not evidence.",
                transform=ax.transAxes, fontsize=6.5, color=GREY, ha="left", va="bottom")
    if demo:
        demo_tag(ax)
    return {"nodes": len(df), "stages": len(stage_col and stages or [])}


def _chart_207(spec, df, rng):
    demo = df is None
    if demo:
        df = pd.DataFrame([
            {"id": "Q0", "x": .50, "y": .84, "label": "Eligible and assessed?", "node_type": "decision", "parent": ""},
            {"id": "Q1", "x": .27, "y": .55, "label": "Primary endpoint available?", "node_type": "decision", "parent": "Q0", "branch": "Yes"},
            {"id": "Q2", "x": .73, "y": .55, "label": "Validation cohort?", "node_type": "decision", "parent": "Q0", "branch": "No"},
            {"id": "O1", "x": .10, "y": .20, "label": "Include in primary analysis", "node_type": "outcome", "parent": "Q1", "branch": "Yes"},
            {"id": "O2", "x": .36, "y": .20, "label": "Exclude: missing endpoint", "node_type": "outcome", "parent": "Q1", "branch": "No"},
            {"id": "O3", "x": .64, "y": .20, "label": "Internal sensitivity analysis", "node_type": "outcome", "parent": "Q2", "branch": "No"},
            {"id": "O4", "x": .90, "y": .20, "label": "Independent replication", "node_type": "outcome", "parent": "Q2", "branch": "Yes"}])
    _nonempty(df)
    fig, ax = _new(spec, n_items=len(df), height=110, width="double")
    stats = _concept_diagram(ax, df, spec=spec, kind="decision", demo=demo)
    _style(fig, "workflow")
    return fig, df, (), stats


def _chart_208(spec, df, rng):
    demo = df is None
    if demo:
        rows = []
        cohorts = [("C1", .12, .72, "Discovery cohort\nn = 80"),
                   ("C2", .12, .36, "Validation cohort\nn = 40")]
        assays = [("A1", .38, .78, "Baseline omics"),
                  ("A2", .38, .50, "Longitudinal follow-up"),
                  ("A3", .38, .20, "Clinical endpoints")]
        times = [("T1", .65, .78, "Week 0"), ("T2", .65, .50, "Week 6"),
                 ("T3", .65, .20, "Month 12")]
        outputs = [("U1", .88, .48, "Analysis unit:\nparticipant / visit")]
        for ident, x, y, label in cohorts + assays + times + outputs:
            stage = "Cohort" if ident.startswith("C") else "Assay" if ident.startswith("A") else "Time" if ident.startswith("T") else "Analysis"
            rows.append({"id": ident, "x": x, "y": y, "label": label,
                         "stage": stage, "parent": ""})
        edges = {"A1": "C1", "A2": "C1", "A3": "C2", "T1": "A1", "T2": "A2",
                 "T3": "A3", "U1": "T2"}
        for row in rows:
            row["parent"] = edges.get(row["id"], "")
        df = pd.DataFrame(rows)
    _nonempty(df)
    fig, ax = _new(spec, n_items=len(df), height=110, width="double")
    stats = _concept_diagram(ax, df, spec=spec, kind="study", demo=demo)
    ax.text(.02, .02, "Schematic study design; numbers shown are DEMO only." if demo else "Study design from supplied coordinates and labels.",
            transform=ax.transAxes, fontsize=6.5, color=GREY, ha="left", va="bottom")
    _style(fig, "workflow")
    return fig, df, (), stats


def _chart_209(spec, df, rng):
    demo = df is None
    if demo:
        rows = [
            {"id": "L", "x": .16, "y": .72, "label": "Ligand", "compartment": "Extracellular", "parent": "", "link_type": "supported"},
            {"id": "R", "x": .37, "y": .72, "label": "Receptor", "compartment": "Membrane", "parent": "L", "link_type": "supported"},
            {"id": "P", "x": .58, "y": .58, "label": "Kinase cascade", "compartment": "Cytoplasm", "parent": "R", "link_type": "supported"},
            {"id": "M", "x": .55, "y": .28, "label": "Metabolic response", "compartment": "Cytoplasm", "parent": "P", "link_type": "unknown"},
            {"id": "T", "x": .80, "y": .70, "label": "Transcription factor", "compartment": "Nucleus", "parent": "P", "link_type": "supported"},
            {"id": "G", "x": .84, "y": .38, "label": "Target gene", "compartment": "Nucleus", "parent": "T", "link_type": "unknown"}]
        df = pd.DataFrame(rows)
    _nonempty(df)
    fig, ax = _new(spec, n_items=len(df), height=120, width="double")
    stats = _concept_diagram(ax, df, spec=spec, kind="mechanism", demo=demo)
    _style(fig, "schematic")
    return fig, df, (), stats


def _chart_215(spec, df, rng):
    demo = df is None
    if demo:
        df = pd.DataFrame([
            {"id": "raw", "x": .10, "y": .58, "label": "Raw input\nimmutable files", "stage": "Input", "parent": ""},
            {"id": "qc", "x": .30, "y": .58, "label": "QC and exclusions\nlogged rules", "stage": "Filter", "parent": "raw"},
            {"id": "norm", "x": .50, "y": .58, "label": "Derived matrix\nversioned parameters", "stage": "Transform", "parent": "qc"},
            {"id": "model", "x": .70, "y": .58, "label": "Model results\nseed and environment", "stage": "Analysis", "parent": "norm"},
            {"id": "out", "x": .90, "y": .58, "label": "Figures and tables\nsource + manifest", "stage": "Output", "parent": "model"},
            {"id": "audit", "x": .50, "y": .20, "label": "Audit trail\nhashes · exclusions · statistics", "stage": "Audit", "parent": "qc"}])
    _nonempty(df)
    fig, ax = _new(spec, n_items=len(df), height=95, width="double")
    stats = _concept_diagram(ax, df, spec=spec, kind="provenance", demo=demo)
    ax.text(.02, .03, "Arrows trace data lineage; audit branch records transformations.",
            transform=ax.transAxes, fontsize=6.5, color=GREY, ha="left", va="bottom")
    _style(fig, "workflow")
    return fig, df, (), stats


# ---------------------------------------------------------------------------
# 210-214, 216: composite and data-quality figures
# ---------------------------------------------------------------------------

def _demo_fig(fig, demo):
    if demo:
        fig.text(.985, .992, DEMO_TEXT, fontsize=6.5, color=GREY,
                 ha="right", va="top")


def _select_panel(df, names):
    if "panel" not in df.columns:
        return df.copy()
    panel = df["panel"].astype(str).str.strip().str.lower()
    selected = df[panel.isin([name.lower() for name in names])].copy()
    if selected.empty:
        raise ValueError(f"Panel column has no rows for {names}; "
                         f"available panels: {sorted(panel.unique())}")
    return selected


def _composite_demo_frame(parts):
    """Union panel-specific tables while retaining one round-trippable long table."""
    frames = []
    for panel, table in parts.items():
        d = table.copy()
        d.insert(0, "panel", panel)
        frames.append(d)
    return pd.concat(frames, ignore_index=True, sort=False)


def _box_strip(ax, df, *, group="group", value="value", color=PALETTE["blue"]):
    require_columns(df, group, value)
    numeric(df, value)
    df[group] = df[group].astype(str)
    order = list(dict.fromkeys(df[group]))
    data = [df.loc[df[group] == g, value].dropna().to_numpy(float) for g in order]
    positions = np.arange(len(order))
    bp = ax.boxplot(data, positions=positions, widths=.48, patch_artist=True,
                    showfliers=False, medianprops={"color": INK, "lw": .9},
                    whiskerprops={"color": GREY, "lw": .65},
                    capprops={"color": GREY, "lw": .65},
                    boxprops={"facecolor": "#E7EEF5", "edgecolor": color, "lw": .7})
    rng = np.random.default_rng(20261205 + len(df) + len(order))
    for i, vals in enumerate(data):
        if not len(vals):
            continue
        jitter = rng.uniform(-.13, .13, len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals, s=8, color=color,
                   alpha=.48, edgecolors="none", rasterized=len(vals) > 300)
    ax.set_xticks(positions, order)
    ax.set_xlabel(str(group))
    ax.set_ylabel(str(value))
    ax.grid(axis="y", color="#E6E9ED", lw=.45, zorder=0)


def _forest(ax, df, *, label="label", estimate="estimate", low="low", high="high"):
    require_columns(df, label, estimate, low, high)
    numeric(df, estimate, low, high)
    if df[[estimate, low, high]].isna().any().any():
        raise ValueError("Forest estimates and interval limits must not be missing")
    if (df[low] > df[high]).any():
        raise ValueError("Forest lower limits must not exceed upper limits")
    if ((df[estimate] < df[low]) | (df[estimate] > df[high])).any():
        raise ValueError("Forest estimates must lie within their intervals")
    d = df.copy().reset_index(drop=True)
    n = len(d)
    y = np.arange(n)[::-1]
    for yi, row in zip(y, d.itertuples(index=False)):
        est, lo, hi = float(getattr(row, estimate)), float(getattr(row, low)), float(getattr(row, high))
        color = PALETTE["blue"] if lo <= 0 <= hi else PALETTE["orange"]
        ax.plot([lo, hi], [yi, yi], color=color, lw=1.15, solid_capstyle="round")
        ax.plot([lo, lo], [yi - .10, yi + .10], color=color, lw=.7)
        ax.plot([hi, hi], [yi - .10, yi + .10], color=color, lw=.7)
        ax.scatter([est], [yi], s=30, color=color, edgecolor="white",
                   linewidth=.45, zorder=3)
    zero_lines(ax, x=True, y=False)
    ax.set_yticks(y, d[label].astype(str))
    ax.set_ylim(-.7, n - .3)
    ax.set_xlabel("Effect estimate (95% CI)")
    ax.set_ylabel("Study / item")
    ax.grid(axis="x", color="#E6E9ED", lw=.45, zorder=0)
    return d, y


def _complexity_panel(ax, df):
    numeric(df, "x", "y")
    ax.scatter(df["x"], df["y"], s=12, color=PALETTE["blue"], alpha=.55,
               edgecolors="none", rasterized=len(df) > 500)
    fit = _regression(ax, df["x"], df["y"], band=False)
    ax.set_xlabel("Sequencing depth / x")
    ax.set_ylabel("Detected features / y")
    ax.set_title("Library complexity", fontsize=10, pad=6)
    if fit is not None:
        _note(ax, f"Spearman ρ = {st.spearmanr(df['x'], df['y']).statistic:.2f}",
              x=.03, y=.96, ha="left", va="top")


def _missing_bar_panel(ax, df):
    if {"sample", "missing_rate"}.issubset(df.columns):
        numeric(df, "missing_rate")
        work = df.copy()
        rates = work["missing_rate"].to_numpy(float)
        labels = work["sample"].astype(str)
        ax.bar(np.arange(len(work)), rates, color=PALETTE["orange"], width=.72)
        ax.set_xticks(_thin_positions(len(work), 10))
        ax.set_xticklabels([labels.iloc[i] for i in _thin_positions(len(work), 10)],
                           rotation=35, ha="right")
        ax.set_ylabel("Missing fraction")
        ax.set_xlabel("Sample")
    else:
        missing = df.isna().mean().sort_values(ascending=True)
        ax.barh(np.arange(len(missing)), missing.to_numpy(), color=PALETTE["orange"], height=.6)
        ax.set_yticks(_thin_positions(len(missing), 12))
        pos = _thin_positions(len(missing), 12)
        ax.set_yticks(pos, [str(missing.index[i]) for i in pos])
        ax.set_xlabel("Missing fraction")
        ax.set_ylabel("Variable")
    ax.set_title("Missingness", fontsize=10, pad=6)
    ax.grid(axis="y" if not {"sample", "missing_rate"}.issubset(df.columns) else "x",
            color="#E6E9ED", lw=.45, zorder=0)


def _correlation_panel(ax, df):
    if {"sample1", "sample2", "correlation"}.issubset(df.columns):
        numeric(df, "correlation")
        mat = _pivot_long(df, "sample1", "sample2", "correlation")
    else:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) < 2:
            raise ValueError("Sample correlation needs sample1,sample2,correlation or at least two numeric columns")
        mat = df[numeric_cols].corr()
    im = ax.imshow(mat.to_numpy(float), cmap=cmap("div_RdBu"), vmin=-1, vmax=1,
                   aspect="auto")
    _matrix_ticks(ax, mat, max_x=10, max_y=10, rotate=35)
    ax.set_title("Sample correlation", fontsize=10, pad=6)
    return im


def _chart_210(spec, df, rng):
    demo = df is None
    if demo:
        n = 96
        x = rng.uniform(0, 10, n)
        group = rng.choice(["Ctrl", "Treatment"], n)
        y = .55 * x + np.where(group == "Treatment", 1.1, 0) + rng.normal(0, .8, n)
        hero = pd.DataFrame({"x": x, "y": y, "group": group})
        quant_rows = []
        for g, shift in [("Ctrl", 0), ("Treatment", 1.1)]:
            vals = rng.normal(shift, .8, 36)
            quant_rows.append(pd.DataFrame({"group": g, "value": vals}))
        quant = pd.concat(quant_rows, ignore_index=True)
        model = pd.DataFrame({"label": ["Treatment", "Dose slope", "Intercept"],
                              "estimate": [1.08, .54, .18],
                              "low": [.72, .43, -.12],
                              "high": [1.44, .65, .48]})
        df = _composite_demo_frame({"a": hero, "b": quant, "c": model})
    fig, axes = _new(spec, n_items=len(df), height=180, width="double",
                     nrows=2, ncols=2,
                     gridspec_kw={"height_ratios": [1.35, 1]})
    gs = axes[0, 0].get_subplotspec().get_gridspec()
    axes[0, 0].remove()
    axes[0, 1].remove()
    axh = fig.add_subplot(gs[0, :])
    axq, axm = axes[1, 0], axes[1, 1]
    hero = _select_panel(df, ["a", "hero", "relationship"])
    numeric(hero, "x", "y")
    if "group" in hero:
        hero["group"] = hero["group"].astype(str)
        groups = list(dict.fromkeys(hero["group"]))
        color_map = colors_for(groups)
        for g in groups:
            d = hero[hero["group"] == g]
            axh.scatter(d["x"], d["y"], s=17, color=color_map[g], alpha=.65,
                        edgecolors="white", linewidth=.25, label=g, rasterized=len(d) > 500)
        _legend(axh, title="Group", ncol=min(3, len(groups)), loc="upper left",
                bbox=(.01, .99))
    else:
        axh.scatter(hero["x"], hero["y"], s=17, color=PALETTE["blue"], alpha=.65,
                    edgecolors="white", linewidth=.25)
    fit = _regression(axh, hero["x"], hero["y"])
    axh.set_xlabel("Exposure / x")
    axh.set_ylabel("Response / y")
    axh.set_title("Primary relationship", fontsize=10, pad=6)
    _panel(axh, "a")
    if "panel" in df:
        quant = _select_panel(df, ["b", "quant", "distribution"])
        model = _select_panel(df, ["c", "model", "forest"])
    else:
        quant = (df if {"group", "value"}.issubset(df.columns)
                 else pd.DataFrame({"group": "All", "value": hero["y"]}))
        if {"label", "estimate", "low", "high"}.issubset(df.columns):
            model = df
        elif fit is not None:
            ci = fit.stderr * st.t.ppf(.975, len(hero) - 2)
            model = pd.DataFrame({"label": ["Slope"], "estimate": [fit.slope],
                                  "low": [fit.slope - ci], "high": [fit.slope + ci]})
        else:
            model = pd.DataFrame({"label": ["Slope"], "estimate": [0], "low": [0], "high": [0]})
    _box_strip(axq, quant)
    axq.set_title("Group quantification", fontsize=10, pad=6)
    _panel(axq, "b")
    _forest(axm, model)
    axm.set_title("Model summary", fontsize=10, pad=6)
    _panel(axm, "c")
    _style(fig, "scatter")
    _demo_fig(fig, demo)
    return fig, df, ("Primary relationship", "Group quantification", "Model summary"), {
        "panel_rows": df["panel"].value_counts().to_dict() if "panel" in df else None,
        "regression_slope": None if fit is None else float(fit.slope)}


def _chart_211(spec, df, rng):
    demo = df is None
    if demo:
        qc = pd.DataFrame({"sample": [f"S{i + 1}" for i in range(18)],
                           "missing_rate": rng.uniform(.01, .16, 18)})
        sensitivity = pd.DataFrame({"threshold": np.tile([.05, .1, .2, .3], 3),
                                    "estimate": np.repeat([.8, .65, .45], 4) + rng.normal(0, .04, 12),
                                    "analysis": np.repeat(["Filter 1", "Filter 2", "Filter 3"], 4)})
        replication = pd.DataFrame({"cohort": np.repeat(["Discovery", "Replication"], 40),
                                    "value": np.r_[rng.normal(.4, .9, 40), rng.normal(.55, .85, 40)]})
        effects = pd.DataFrame({"label": [f"Endpoint {i + 1}" for i in range(6)],
                                 "estimate": rng.normal(.25, .35, 6),
                                 "low": rng.normal(-.1, .25, 6),
                                 "high": rng.normal(.6, .25, 6)})
        effects["low"] = effects[["estimate", "low"]].min(axis=1) - .1
        effects["high"] = effects[["estimate", "high"]].max(axis=1) + .1
        df = _composite_demo_frame({"a": qc, "b": sensitivity, "c": replication, "d": effects})
    fig, axes = _new(spec, n_items=len(df), height=180, width="double",
                     nrows=2, ncols=2)
    a, b, c, d = list(np.asarray(axes).flat)
    if "panel" in df:
        qc = _select_panel(df, ["a", "qc"])
        sens = _select_panel(df, ["b", "sensitivity"])
        repl = _select_panel(df, ["c", "replication"])
        eff = _select_panel(df, ["d", "effects"])
    else:
        if not {"x", "y"}.issubset(df.columns):
            raise ValueError("Supplementary composite without panel labels needs x,y at minimum")
        qc = df
        sens = df
        repl = df
        eff = df
    # a: sample-level QC.
    if {"sample", "missing_rate"}.issubset(qc.columns):
        numeric(qc, "missing_rate")
        ax = a
        ax.bar(np.arange(len(qc)), qc["missing_rate"], color=PALETTE["blue"], width=.7)
        ax.set_xticks(_thin_positions(len(qc), 9))
        ax.set_xticklabels([str(qc["sample"].iloc[i]) for i in _thin_positions(len(qc), 9)],
                           rotation=35, ha="right")
        ax.set_ylabel("Missing fraction")
        ax.set_xlabel("Sample")
    else:
        numeric(qc, "x", "y")
        a.scatter(qc["x"], qc["y"], s=10, color=PALETTE["blue"], alpha=.5, edgecolors="none")
        a.set_xlabel("QC metric x")
        a.set_ylabel("QC metric y")
    a.set_title("QC exclusions", fontsize=10, pad=6)
    _panel(a, "a")
    # b: sensitivity across thresholds or fitted residuals.
    if {"threshold", "estimate", "analysis"}.issubset(sens.columns):
        numeric(sens, "threshold", "estimate")
        sens["analysis"] = sens["analysis"].astype(str)
        for i, name in enumerate(dict.fromkeys(sens["analysis"])):
            sub = sens[sens["analysis"] == name].sort_values("threshold")
            b.plot(sub["threshold"], sub["estimate"], marker="o", ms=3, lw=1,
                   color=group_color(i), label=name)
        b.axhline(0, color="#AAB4BF", ls="--", lw=.6)
        b.set_xlabel("Threshold")
        b.set_ylabel("Effect estimate")
        _legend(b, title=None, ncol=min(3, sens["analysis"].nunique()),
                loc="lower center", bbox=(.5, .09))
    else:
        numeric(sens, "x", "y")
        fit = _regression(b, sens["x"], sens["y"], band=False)
        if fit is not None:
            residual = sens["y"] - (fit.intercept + fit.slope * sens["x"])
            b.scatter(sens["x"], residual, s=10, color=PALETTE["purple"], alpha=.55, edgecolors="none")
            b.axhline(0, color=GREY, ls="--", lw=.6)
        b.set_xlabel("x")
        b.set_ylabel("Residual after fit")
    b.set_title("Sensitivity", fontsize=10, pad=6)
    _panel(b, "b")
    # c: replication distributions.
    if {"cohort", "value"}.issubset(repl.columns):
        _box_strip(c, repl, group="cohort", value="value")
    elif {"group", "value"}.issubset(repl.columns):
        _box_strip(c, repl)
    else:
        numeric(repl, "y")
        med = float(repl["x"].median()) if "x" in repl else 0
        repl = repl.copy()
        repl["cohort"] = np.where(repl["x"] >= med, "High x", "Low x") if "x" in repl else "All"
        _box_strip(c, repl, group="cohort", value="y")
    c.set_title("Replication", fontsize=10, pad=6)
    _panel(c, "c")
    # d: endpoint effects or effect distribution.
    if {"label", "estimate", "low", "high"}.issubset(eff.columns):
        _forest(d, eff)
    else:
        numeric(eff, "y")
        d.hist(eff["y"], bins=min(24, max(6, int(math.sqrt(len(eff))))),
               color=PALETTE["blue"], edgecolor="white", linewidth=.35)
        d.axvline(0, color=GREY, ls="--", lw=.65)
        d.set_xlabel("Observed effect / y")
        d.set_ylabel("Count")
    d.set_title("Endpoint consistency", fontsize=10, pad=6)
    _panel(d, "d")
    _style(fig, "scatter")
    _demo_fig(fig, demo)
    return fig, df, ("QC", "Sensitivity", "Replication", "Endpoint consistency"), {
        "panels": 4, "panel_rows": df["panel"].value_counts().to_dict() if "panel" in df else None}


def _chart_212(spec, df, rng):
    demo = df is None
    if demo:
        x = rng.uniform(0, 10, 150)
        y = .7 * x + rng.normal(0, 1.0, 150)
        group = np.where(x > 7.2, "High range", "Full range")
        df = pd.DataFrame({"x": x, "y": y, "group": group})
    _nonempty(df)
    numeric(df, "x", "y")
    if "group" in df:
        df["group"] = df["group"].astype(str)
    fig, axes = _new(spec, n_items=len(df), height=112, width="double", nrows=1, ncols=3,
                     gridspec_kw={"width_ratios": [1.35, 1.15, .9]})
    ax, inset, am = list(np.asarray(axes).flat)
    ax.scatter(df["x"], df["y"], s=18, color=PALETTE["blue"], alpha=.6,
               edgecolors="white", linewidth=.25, rasterized=len(df) > 500)
    fit = _regression(ax, df["x"], df["y"])
    ax.set_xlabel("Exposure / x")
    ax.set_ylabel("Response / y")
    ax.set_title("Full relationship", fontsize=10, pad=6)
    _panel(ax, "a")
    xmin, xmax = float(df["x"].min()), float(df["x"].max())
    ymin, ymax = float(df["y"].min()), float(df["y"].max())
    xspan, yspan = max(xmax - xmin, 1e-9), max(ymax - ymin, 1e-9)
    zoom_x = (xmax - .30 * xspan, xmax)
    near = df[(df["x"] >= zoom_x[0]) & (df["x"] <= zoom_x[1])]
    if len(near) < 3:
        zoom_x = (xmin + .55 * xspan, xmin + .85 * xspan)
        near = df[(df["x"] >= zoom_x[0]) & (df["x"] <= zoom_x[1])]
    if len(near):
        zy0, zy1 = float(near["y"].min()), float(near["y"].max())
        zoom_y = (zy0 - .18 * yspan, zy1 + .18 * yspan)
    else:
        zoom_y = (ymin, ymax)
    rect = plt.Rectangle((zoom_x[0], zoom_y[0]), zoom_x[1] - zoom_x[0],
                         zoom_y[1] - zoom_y[0], fill=False, edgecolor=PALETTE["orange"],
                         lw=.8, ls="--")
    ax.add_patch(rect)
    inset.scatter(near["x"], near["y"], s=16, color=PALETTE["blue"], alpha=.7,
                  edgecolors="none")
    inset.set_xlim(*zoom_x)
    inset.set_ylim(*zoom_y)
    inset.tick_params(labelsize=8, length=1.6)
    inset.set_title("Magnified subset", fontsize=8, pad=3)
    inset.set_ylabel("y", fontsize=8)
    for spine in ["top", "right"]:
        inset.spines[spine].set_visible(False)
    _panel(inset, "b")
    # Marginal summary by x stratum, not a duplicate scatter.
    if "group" in df and df["group"].nunique() > 1:
        groups = list(dict.fromkeys(df["group"]))
        data = [df.loc[df["group"] == g, "y"].dropna().to_numpy() for g in groups]
        for i, (g, vals) in enumerate(zip(groups, data)):
            if len(vals) > 1:
                dense = st.gaussian_kde(vals)
                yy = np.linspace(min(vals), max(vals), 160)
                am.plot(dense(yy), yy, lw=1.1, color=group_color(i), label=g)
        am.set_xlabel("Density")
        am.set_ylabel("Response / y")
        _legend(am, title="Stratum", ncol=1, loc="lower right",
                bbox=(.98, .04))
    else:
        am.hist(df["y"], bins=min(28, max(8, int(math.sqrt(len(df))))),
                orientation="horizontal", color=PALETTE["light_blue"],
                edgecolor="white", linewidth=.35)
        am.set_xlabel("Count")
        am.set_ylabel("Response / y")
    am.set_title("Marginal summary", fontsize=10, pad=6)
    _panel(am, "c")
    _style(fig, "scatter")
    if demo:
        # Place inside the first panel rather than near any title/axis label.
        ax.text(.03, .96, "DEMO · synthetic data", transform=ax.transAxes,
                ha="left", va="top", fontsize=6, color=PALETTE["grey"])
    return fig, df, ("Full relationship", "Marginal summary"), {
        "n": len(df), "zoom_n": len(near), "slope": None if fit is None else float(fit.slope)}


def _chart_213(spec, df, rng):
    demo = df is None
    if demo:
        samples = [f"S{i + 1:02d}" for i in range(16)]
        depth = rng.uniform(8, 30, len(samples))
        detected = 400 + 35 * depth + rng.normal(0, 90, len(samples))
        complexity = pd.DataFrame({"sample": samples, "x": depth, "y": detected})
        missing = pd.DataFrame({"sample": samples,
                                 "missing_rate": rng.uniform(.01, .18, len(samples))})
        base = rng.normal(size=(len(samples), 12))
        corr = np.corrcoef(base + rng.normal(0, .35, base.shape))
        rows = []
        for i, s1 in enumerate(samples):
            for j, s2 in enumerate(samples):
                rows.append({"sample1": s1, "sample2": s2, "correlation": corr[i, j]})
        correlation = pd.DataFrame(rows)
        df = _composite_demo_frame({"a": complexity, "b": missing, "c": correlation})
    fig, axes = _new(spec, n_items=len(df), height=165, width="double",
                     nrows=2, ncols=2, gridspec_kw={"height_ratios": [1, 1.15]})
    gs = axes[0, 0].get_subplotspec().get_gridspec()
    axes[1, 0].remove()
    axes[1, 1].remove()
    axc = fig.add_subplot(gs[1, :])
    axa, axb = axes[0]
    if "panel" in df:
        complexity = _select_panel(df, ["a", "complexity"])
        missing = _select_panel(df, ["b", "missingness"])
        correlation = _select_panel(df, ["c", "correlation"])
    else:
        complexity = df
        missing = df
        correlation = df
    _complexity_panel(axa, complexity)
    _panel(axa, "a")
    _missing_bar_panel(axb, missing)
    _panel(axb, "b")
    im = _correlation_panel(axc, correlation)
    _panel(axc, "c")
    colorbar(fig, im, axc, "Pearson r", fraction=.025, pad=.02)
    _style(fig, "scatter")
    _demo_fig(fig, demo)
    return fig, df, ("Library complexity", "Missingness", "Sample correlation"), {
        "panels": 3, "samples": int(df["sample"].nunique()) if "sample" in df else None}


def _chart_214(spec, df, rng):
    demo = df is None
    if demo:
        samples = [f"S{i + 1:02d}" for i in range(24)]
        variables = [f"Variable {i + 1}" for i in range(10)]
        rows = []
        for i, sample in enumerate(samples):
            for j, variable in enumerate(variables):
                probability = .06 + .20 * (j / (len(variables) - 1)) + .16 * (i % 7 == 0)
                missing = int(rng.random() < probability)
                rows.append({"sample": sample, "variable": variable, "missing": missing})
        df = pd.DataFrame(rows)
    _nonempty(df)
    numeric(df, "missing")
    require_columns(df, "sample", "variable")
    df["sample"] = df["sample"].astype(str)
    df["variable"] = df["variable"].astype(str)
    values = df["missing"].to_numpy(float)
    if not np.isfinite(values).all() or values.min() < 0 or values.max() > 1:
        raise ValueError("Missingness indicator must be finite and between 0 and 1")
    mat = _pivot_long(df, "variable", "sample", "missing", agg="mean")
    # Samples as columns and variables as rows; preserve first appearance order.
    sample_order = list(dict.fromkeys(df["sample"]))
    variable_order = list(dict.fromkeys(df["variable"]))
    mat = mat.reindex(index=[v for v in variable_order if v in mat.index],
                      columns=[s for s in sample_order if s in mat.columns])
    n_samples, n_vars = len(mat.columns), len(mat.index)
    height = min(247, max(120, n_vars * 8 + 62))
    fig, ax = _new(spec, n_items=n_samples, height=height, width="double", colorbar=True)
    cmap_missing = ListedColormap(["#E9EEF3", "#BB5544"])
    im = ax.imshow(mat.to_numpy(float), aspect="auto", cmap=cmap_missing,
                   vmin=0, vmax=1, interpolation="nearest")
    xpos = _thin_positions(n_samples, 22)
    ypos = _thin_positions(n_vars, 18)
    ax.set_xticks(xpos, [str(mat.columns[i]) for i in xpos], rotation=45, ha="right")
    ax.set_yticks(ypos, [str(mat.index[i]) for i in ypos])
    ax.set_xlabel("Sample")
    ax.set_ylabel("Variable")
    ax.set_xticks(np.arange(-.5, n_samples, 1), minor=True)
    ax.set_yticks(np.arange(-.5, n_vars, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=.35)
    ax.tick_params(which="minor", bottom=False, left=False)
    cb = colorbar(fig, im, ax, "Missing indicator", fraction=.025, pad=.02)
    cb.set_ticks([0, 1], labels=["Observed", "Missing"])
    total = float(np.nanmean(mat.to_numpy(float)))
    _note(ax, f"Overall missing fraction = {total:.1%} · labels thinned only",
          x=.01, y=1.075, ha="left", va="bottom")
    if demo:
        demo_tag(ax, DEMO_TEXT)
    _style(fig, "heatmap")
    return fig, df, ("Sample", "Variable", "Missing", "Observed"), {
        "samples": n_samples, "variables": n_vars, "missing_fraction": total}


def _chart_216(spec, df, rng):
    demo = df is None
    if demo:
        labels = [f"Study {chr(65 + i)}" for i in range(10)]
        estimate = rng.normal(.32, .28, len(labels))
        low = estimate - rng.uniform(.18, .38, len(labels))
        high = estimate + rng.uniform(.18, .38, len(labels))
        df = pd.DataFrame({"label": labels, "estimate": estimate, "low": low, "high": high,
                           "n": rng.integers(40, 320, len(labels)),
                           "events": rng.integers(8, 90, len(labels)),
                           "quality": rng.uniform(3, 9, len(labels))})
    _nonempty(df)
    require_columns(df, "label", "estimate", "low", "high")
    numeric(df, "estimate", "low", "high")
    if df[["estimate", "low", "high"]].isna().any().any():
        raise ValueError("216 requires complete estimate/low/high CI columns")
    # Validate and order once; _forest performs the full interval checks.
    order = df.sort_values("estimate", ascending=True).reset_index(drop=True)
    fig, axes = _new(spec, n_items=len(order), height=145, width="double", nrows=1, ncols=2,
                     gridspec_kw={"width_ratios": [1.55, 1]})
    ax, ah = list(np.asarray(axes).flat)
    plotted, y = _forest(ax, order)
    _panel(ax, "a")
    exclude = {"label", "estimate", "low", "high", "panel", "sample", "study"}
    covariates = [c for c in order.columns if c not in exclude and
                  pd.api.types.is_numeric_dtype(order[c]) and order[c].notna().any()]
    if not covariates:
        widths = (order["high"] - order["low"]).astype(float)
        order["precision"] = 1 / widths.replace(0, np.nan)
        order["significant"] = ((order["low"] > 0) | (order["high"] < 0)).astype(int)
        covariates = ["precision", "significant"]
    covariates = covariates[:5]
    raw = order[covariates].apply(pd.to_numeric, errors="coerce")
    normalized = raw.copy()
    for col in covariates:
        lo, hi = raw[col].min(), raw[col].max()
        normalized[col] = .5 if pd.isna(lo) or hi == lo else (raw[col] - lo) / (hi - lo)
    mat = normalized.to_numpy(float)
    im = ah.imshow(mat[::-1], origin="lower", aspect="auto", cmap=cmap("viridis"),
                   vmin=0, vmax=1, extent=(-.5, len(covariates) - .5, -.5, len(order) - .5))
    ah.set_yticks(y, [])
    ah.set_xticks(np.arange(len(covariates)),
                  [textwrap.shorten(c, width=14, placeholder="…") for c in covariates],
                  rotation=35, ha="right")
    ah.set_xlabel("Study-level covariate")
    ah.set_title("Covariate matrix", fontsize=10, pad=6)
    for i in range(len(order)):
        for j, col in enumerate(covariates):
            value = raw[col].iloc[i]
            if pd.isna(value):
                text, color = "NA", GREY
            else:
                text = f"{value:.2g}"
                color = "white" if np.isfinite(mat[i, j]) and mat[i, j] < .55 else INK
            ah.text(j, y[i], text, ha="center", va="center", fontsize=6.5, color=color)
    ah.set_ylim(ax.get_ylim())
    _panel(ah, "b")
    cb = colorbar(fig, im, ah, "Column-scaled value", fraction=.025, pad=.02)
    _style(fig, "forest")
    style_all(fig, kind="heatmap")
    # Reassert forest axes after the shared heatmap style pass.
    ax.spines["left"].set_visible(True)
    ax.spines["bottom"].set_visible(True)
    ah.spines["left"].set_visible(False)
    if demo:
        _demo_fig(fig, True)
    return fig, order, ("Effect estimate (95% CI)", "Study-level covariate", "Column-scaled value"), {
        "studies": len(order), "covariates": covariates,
        "normalization": "min-max within each covariate; annotations show original values"}


# ---------------------------------------------------------------------------
# Public registry dispatch
# ---------------------------------------------------------------------------

_HANDLERS = {
    181: _chart_181, 182: _chart_182, 183: _chart_183, 184: _chart_184,
    185: _chart_185, 186: _chart_186, 187: _chart_187, 188: _chart_188,
    189: _chart_189, 190: _chart_190, 191: _chart_191, 192: _chart_192,
    193: _chart_193, 194: _chart_194, 195: _chart_195, 196: _chart_196,
    197: _chart_197, 198: _chart_198, 199: _chart_199, 200: _chart_200,
    201: _chart_201, 202: _chart_202, 203: _chart_203, 204: _chart_204,
    205: _chart_205, 206: _chart_206, 207: _chart_207, 208: _chart_208,
    209: _chart_209, 210: _chart_210, 211: _chart_211, 212: _chart_212,
    213: _chart_213, 214: _chart_214, 215: _chart_215, 216: _chart_216,
}


def draw(spec, df=None):
    """Draw chart 181-216 and return ``(fig, source_df, required_text, stats)``.

    The figure is neither saved nor closed.  ``stats['demo']`` is always present.
    """
    number = int(spec.number)
    if number not in _HANDLERS:
        raise KeyError(f"chart_extra_d does not implement chart {number}; expected 181-216")
    if df is not None and not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame or None")
    is_demo = df is None
    rng = np.random.default_rng(20261205 + number)
    fig, source_df, required_text, stats = _HANDLERS[number](spec, df, rng)
    stats = {"demo": is_demo, **(stats or {})}
    if is_demo and not any(DEMO_TEXT in t.get_text() for ax in fig.axes for t in ax.texts) \
            and not any(DEMO_TEXT in t.get_text() for t in fig.texts):
        _demo_fig(fig, True)
    # Enforce physical bounds even for unusual registry overrides.
    width_mm = float(fig.get_figwidth() * 25.4)
    height_mm = float(fig.get_figheight() * 25.4)
    if width_mm > 183.05 or height_mm > 247.05:
        raise RuntimeError(f"Chart {number} exceeds 183 x 247 mm: {width_mm:.1f} x {height_mm:.1f}")
    return fig, source_df, tuple(required_text), stats


__all__ = ["draw"]

