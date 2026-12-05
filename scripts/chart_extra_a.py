"""Registry-driven charts 046-090: distributions, trends and diagnostics.

``draw(spec, df=None)`` returns the figure and the data actually encoded.  The
demo branch is deliberately synthetic and is always marked in the figure.
Real tables are validated after the runtime has mapped canonical columns.
"""
from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd
from scipy import optimize
from scipy import stats as scipy_stats
from matplotlib.patches import Rectangle

from chart_common import colorbar, demo_tag, new_figure, numeric, require_columns, style_all, zero_lines
from nature_style import PALETTE
from palettes import cmap, group_color


# ---------------------------------------------------------------------------
# Small validation, statistics and layout helpers
# ---------------------------------------------------------------------------

def _f(value):
    """JSON-safe scalar for manifest statistics."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if np.isfinite(value) else None


def _i(value):
    return int(value)


def _prepare(df, required, numeric_cols=()):
    require_columns(df, *required)
    out = df.copy()
    if numeric_cols:
        numeric(out, *numeric_cols)
    missing = {c: int(out[c].isna().sum()) for c in required if out[c].isna().any()}
    if missing:
        raise ValueError(f"Missing values in required column(s): {missing}; "
                         "handle exclusions before rendering")
    nonfinite = {c: int((~np.isfinite(out[c].to_numpy(float))).sum())
                 for c in numeric_cols if (~np.isfinite(out[c].to_numpy(float))).any()}
    if nonfinite:
        raise ValueError(f"Non-finite values in numeric column(s): {nonfinite}")
    if out.empty:
        raise ValueError("No rows supplied for the requested chart")
    out = out.reset_index(drop=True)
    info = {"rows": int(len(out)), "excluded_missing": 0}
    return out, info


def _long(df, group="group", value="value"):
    require_columns(df, group, value)
    out = df.copy()
    numeric(out, value)
    missing = {c: int(out[c].isna().sum()) for c in (group, value) if out[c].isna().any()}
    if missing:
        raise ValueError(f"Missing values in required column(s): {missing}; "
                         "handle exclusions before rendering")
    if not np.isfinite(out[value].to_numpy(float)).all():
        raise ValueError(f"Non-finite values in numeric column {value!r}")
    if out.empty:
        raise ValueError(f"No observations for {group!r}/{value!r}")
    out[group] = out[group].astype(str)
    return out, {"rows": len(out), "groups": out[group].nunique(),
                 "excluded_missing": 0}


def _levels(series):
    return list(dict.fromkeys(series.astype(str)))


def _arrays(df, group, value, levels=None):
    levels = levels or _levels(df[group])
    data = [df.loc[df[group].astype(str) == g, value].to_numpy(float) for g in levels]
    return levels, data


def _basic(spec, n_items=6, *, height=None, colorbar=False, nrows=1, ncols=1,
           double=False, row_mm=5.0, gridspec_kw=None, min_height=58.0):
    # Row count drives categorical height; raw observations do not make a
    # scatter/histogram taller.  Explicit heights still override this cap.
    if spec.family not in {"value_group", "ridge", "rank", "slope", "bump", "events"}:
        n_items = min(max(1, int(n_items)), 8)
    want_double = double or spec.width == "double" or ncols >= 2 or nrows >= 2
    h = max(float(height or 0), float(spec.height_mm or 0)) or None
    return new_figure(
        spec, n_items=max(1, int(n_items)), nrows=nrows, ncols=ncols,
        row_mm=row_mm, colorbar=colorbar, height=h,
        width="double" if want_double else None,
        min_height=min_height, gridspec_kw=gridspec_kw,
    )


def _axes(fig, ax, nrows, ncols):
    if nrows == 1 and ncols == 1:
        return np.asarray([[ax]], dtype=object)
    return np.asarray(fig._chart_axes, dtype=object).reshape(nrows, ncols)


def _wrap(label, width=16):
    return "\n".join(textwrap.wrap(str(label), width=width, break_long_words=False))


def _mark_demo(fig):
    # Keep a dedicated bottom-left footer: top-outside tags collide with
    # ticks, titles, legends and model annotations on single/multi-panel axes.
    fig.text(.012, .012, "DEMO · synthetic data", fontsize=6.5,
             color=PALETTE["grey"], va="bottom", ha="left")


def _reserve_figure_edges(fig, *, top_pt=14, bottom_pt=20):
    """Reserve physical points for figure tags and outside legends."""
    engine = fig.get_layout_engine()
    if engine is None or not hasattr(engine, "set"):
        return
    height_pt = fig.get_figheight() * 72
    bottom = bottom_pt / height_pt
    height = 1 - (top_pt + bottom_pt) / height_pt
    # ConstrainedLayoutEngine expects (left, bottom, width, height).
    engine.set(rect=(0, bottom, 1, height))


def _spread_label_positions(values, min_gap):
    """Monotone packing of direct labels; retains input association by index."""
    values = np.asarray(values, float)
    order = np.argsort(values)
    adjusted = values.copy()
    for k in range(1, len(order)):
        left, current = order[k - 1], order[k]
        adjusted[current] = max(values[current], adjusted[left] + min_gap)
    overflow = max(0.0, float(adjusted[order[-1]] - values.max()))
    if overflow:
        adjusted -= overflow
    return adjusted


def _xtick_groups(ax, levels, width=14):
    labels = [_wrap(x, width) for x in levels]
    ax.set_xticks(np.arange(len(levels)), labels)
    if len(levels) > 5 or max((len(x) for x in labels), default=0) > 18:
        ax.tick_params(axis="x", labelrotation=20)
        for label in ax.get_xticklabels():
            label.set_ha("right")


def _ytick_groups(ax, levels, width=28):
    ax.set_yticks(np.arange(len(levels)), [_wrap(x, width) for x in levels])


def _note(ax, text, *, loc="upper right", fontsize=7):
    if loc == "upper left":
        x, y, ha = .025, .965, "left"
    elif loc == "lower right":
        x, y, ha = .975, .055, "right"
    else:
        x, y, ha = .975, .965, "right"
    return ax.text(x, y, text, transform=ax.transAxes, fontsize=fontsize,
                   color=PALETTE["grey"], ha=ha, va="top" if y > .5 else "bottom",
                   bbox={"facecolor": "white", "edgecolor": "none",
                         "alpha": .78, "pad": 1.2}, zorder=10)


def _jitter(rng, n, spread=.14):
    return rng.uniform(-spread, spread, n)


def _ci_mean(values):
    values = np.asarray(values, float)
    n = len(values)
    mean = float(np.mean(values))
    if n < 2:
        return mean, 0.0
    half = float(scipy_stats.t.ppf(.975, n - 1) * scipy_stats.sem(values))
    return mean, half if np.isfinite(half) else 0.0


def _box(ax, data, positions, *, widths=.32, vert=True, facecolors=None,
         alpha=.75, showfliers=False):
    bp = ax.boxplot(
        data, positions=positions, widths=widths, vert=vert, patch_artist=True,
        showfliers=showfliers,
        boxprops={"edgecolor": PALETTE["ink"], "linewidth": .6},
        medianprops={"color": PALETTE["ink"], "linewidth": .9},
        whiskerprops={"color": PALETTE["grey"], "linewidth": .55},
        capprops={"color": PALETTE["grey"], "linewidth": .55},
        flierprops={"marker": "o", "markersize": 2, "alpha": .35},
    )
    for i, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(facecolors[i] if facecolors is not None else "white")
        patch.set_alpha(alpha)
    return bp


def _kde(values, grid, *, bw_method=None):
    values = np.asarray(values, float)
    if len(values) < 2 or np.nanstd(values) <= 1e-12:
        return np.zeros_like(grid)
    try:
        return scipy_stats.gaussian_kde(values, bw_method=bw_method)(grid)
    except (np.linalg.LinAlgError, ValueError):
        return np.zeros_like(grid)


def _linear(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if len(x) < 2 or np.ptp(x) == 0:
        return np.nan, np.nan
    slope, intercept = np.polyfit(x, y, 1)
    return float(slope), float(intercept)


def _regression_ci(x, y, grid, degree=1, confidence=.95):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    degree = max(1, min(int(degree), len(np.unique(x)) - 1))
    design = np.vander(x, degree + 1)
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    fitted = design @ coef
    resid = y - fitted
    n, p = design.shape
    if n <= p:
        return np.full_like(grid, np.nan), np.full_like(grid, np.nan), coef, resid
    sigma2 = float(resid @ resid / (n - p))
    gdesign = np.vander(grid, degree + 1)
    try:
        cov = sigma2 * np.linalg.inv(design.T @ design)
    except np.linalg.LinAlgError:
        cov = np.linalg.pinv(design.T @ design) * sigma2
    pred = gdesign @ coef
    se = np.sqrt(np.maximum(0, np.einsum("ij,jk,ik->i", gdesign, cov, gdesign)))
    tcrit = scipy_stats.t.ppf(confidence, n - p)
    return pred, tcrit * se, coef, resid


def _lowess(x, y, frac=.4, n_grid=180):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if len(x) < 5 or np.ptp(x) == 0:
        return np.sort(x), np.full_like(x, np.mean(y))
    grid = np.linspace(np.min(x), np.max(x), n_grid)
    k = max(4, min(len(x), int(np.ceil(frac * len(x)))))
    smooth = np.empty_like(grid)
    for i, x0 in enumerate(grid):
        distance = np.abs(x - x0)
        idx = np.argsort(distance)[:k]
        dmax = max(distance[idx].max(), 1e-12)
        u = distance[idx] / dmax
        w = (1 - u ** 3) ** 3
        design = np.column_stack([np.ones(k), x[idx] - x0])
        try:
            coef = np.linalg.lstsq(design * np.sqrt(w[:, None]),
                                   y[idx] * np.sqrt(w), rcond=None)[0]
            smooth[i] = coef[0]
        except np.linalg.LinAlgError:
            smooth[i] = np.mean(y[idx])
    return grid, smooth


def _ecdf_at(values, grid):
    values = np.sort(np.asarray(values, float))
    if not len(values):
        return np.full_like(grid, np.nan)
    return np.searchsorted(values, grid, side="right") / len(values)


# ---------------------------------------------------------------------------
# Deterministic synthetic demonstrations
# ---------------------------------------------------------------------------

def _demo(spec, rng):
    n = spec.number
    if n in (46, 47, 48, 49, 50, 52, 53):
        counts = {46: 52, 47: 46, 48: 170, 49: 26, 50: 20, 52: 30, 53: 34}
        groups = ["Control", "Low dose", "High dose", "Recovery"]
        shifts = [4.1, 4.8, 5.5, 5.0]
        scales = [.65, .75, .95, .7]
        use = 3 if n in (46, 47, 49, 50) else 4
        frames = []
        for i in range(use):
            v = rng.normal(shifts[i], scales[i], counts[n])
            if n == 48:
                v = np.concatenate([v, rng.normal(shifts[i] + 1.8, .35, 20)])
            frames.append(pd.DataFrame({"group": groups[i], "value": v}))
        return pd.concat(frames, ignore_index=True)

    if n == 51:
        frames = []
        for i in range(7):
            v = rng.normal(2.2 + .48 * i, .45 + .06 * (i % 3), 130)
            frames.append(pd.DataFrame({"group": f"Cluster {chr(65 + i)}", "value": v}))
        return pd.concat(frames, ignore_index=True)

    if n == 54:
        before = rng.normal(5.4, .8, 28)
        after = before + rng.normal(.55, .58, 28)
        return pd.DataFrame({"id": [f"S{i+1:02d}" for i in range(28)],
                             "before": before, "after": after})

    if n == 55:
        rows = []
        for gi, g in enumerate(["Vehicle", "Treatment"]):
            for sid in range(10):
                baseline = rng.normal(4 + gi * .2, .45)
                for ti, t in enumerate([0, 1, 2, 3, 4]):
                    value = baseline + (.12 + .25 * gi) * t + rng.normal(0, .22)
                    rows.append({"id": f"{g}-{sid:02d}", "time": t,
                                 "group": g, "value": value})
        return pd.DataFrame(rows)

    if n == 56:
        rows = []
        for ci, cat in enumerate(["Model A", "Model B", "Model C"]):
            for hi, cond in enumerate(["Before", "After"]):
                v = rng.normal(3.5 + .65 * ci + .55 * hi, .55 + .08 * ci, 48)
                rows.append(pd.DataFrame({"group": cat, "condition": cond, "value": v}))
        return pd.concat(rows, ignore_index=True)

    if n == 57:
        m1 = rng.normal(10, 2.1, 76)
        m2 = m1 * .94 + .55 + rng.normal(0, .55, 76)
        return pd.DataFrame({"method1": m1, "method2": m2})

    if n in (58, 59):
        v = rng.normal(0, 1, 130)
        v[:5] += rng.choice([-1, 1], 5) * rng.uniform(1.5, 2.8, 5)
        return pd.DataFrame({"value": v})

    if n in (60, 61, 62):
        eps = rng.normal(0, .65, 160)
        v = np.zeros(160)
        for i in range(1, 160):
            v[i] = .62 * v[i - 1] + eps[i]
        return pd.DataFrame({"time": np.arange(160), "value": v})

    if n == 63:
        x = np.linspace(0, 10, 110)
        y = 2 + 2.4 * np.sin(x / 1.8) + .25 * x + rng.normal(0, .65, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 64:
        x = rng.uniform(0, 10, 120)
        y = 1 + .45 * x + 1.05 * np.maximum(x - 5, 0) + rng.normal(0, .55, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 65:
        x = np.linspace(0, 10, 85)
        y = 1.4 + .58 * x + rng.normal(0, .55, len(x))
        y[:4] += rng.uniform(5, 8, 4)
        return pd.DataFrame({"x": x, "y": y})

    if n == 66:
        x = np.linspace(-3, 3, 100)
        y = 1.2 + .8 * x - .32 * x ** 2 + rng.normal(0, .45, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n in (67, 68, 69, 70):
        x = rng.normal(0, 1.2, 360 if n in (67, 68) else 150)
        y = .65 * x + rng.normal(0, .8, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 71:
        x = rng.uniform(0, 10, 85)
        y = 2 + .5 * x + rng.normal(0, .9, len(x))
        size = rng.uniform(5, 40, len(x))
        group = rng.choice(["Alpha", "Beta", "Gamma"], len(x))
        return pd.DataFrame({"x": x, "y": y, "size": size, "group": group})

    if n == 72:
        rows = []
        for row in ["Wild type", "Knockout"]:
            for col in ["Vehicle", "Treated"]:
                x = rng.normal(0, 1, 32)
                shift = .7 if (row == "Knockout" and col == "Treated") else 0
                y = .55 * x + shift + rng.normal(0, .7, len(x))
                rows.append(pd.DataFrame({"x": x, "y": y, "row_group": row,
                                          "col_group": col}))
        return pd.concat(rows, ignore_index=True)

    if n == 73:
        labels = [f"Metric {i+1}" for i in range(9)]
        before = rng.uniform(2, 8, 9)
        after = before + rng.normal(.3, 1.1, 9)
        return pd.DataFrame({"label": labels, "before": before, "after": after})

    if n == 74:
        labels = [f"Item {chr(65+i)}" for i in range(8)]
        rows = []
        base = rng.normal(0, 1, len(labels))
        for ti, t in enumerate(range(1, 6)):
            score = base + .22 * ti * rng.normal(0, 1, len(labels)) + .08 * ti
            ranks = scipy_stats.rankdata(-score, method="ordinal")
            for label, rank, value in zip(labels, ranks, score):
                rows.append({"label": label, "time": t, "rank": rank, "value": value})
        return pd.DataFrame(rows)

    if n == 75:
        x = np.linspace(0, 24, 120)
        y = 3 + .08 * x + 1.1 * np.sin(x / 3.2) + rng.normal(0, .12, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 76:
        times = np.arange(0, 11)
        rows = []
        for i, cat in enumerate(["Product", "Service", "Research", "Operations"]):
            values = 2 + i * .7 + .18 * times + .4 * np.sin(times / 2 + i)
            for t, v in zip(times, values):
                rows.append({"time": t, "category": cat, "value": max(.1, v)})
        return pd.DataFrame(rows)

    if n == 77:
        rows = []
        for unit in range(9):
            count = rng.integers(5, 15)
            times = np.sort(rng.uniform(0, 60, count))
            rows.append(pd.DataFrame({"id": f"Unit {unit+1}", "time": times}))
        return pd.concat(rows, ignore_index=True)

    if n == 78:
        x = np.linspace(0, 10, 90)
        y = 1.8 + .72 * x + rng.normal(0, .9, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 79:
        x = np.linspace(1, 10, 12)
        y = 2 + .45 * x + rng.normal(0, .5, len(x))
        err = rng.uniform(.25, .8, len(x))
        return pd.DataFrame({"x": x, "y": y, "xlow": x - err, "xhigh": x + err})

    if n == 80:
        rows = []
        for gi, group in enumerate(["Control", "Treatment A", "Treatment B"]):
            for sid in range(16):
                baseline = rng.uniform(8, 14)
                value = baseline * (1 + [0.02, -.12, .18][gi] + rng.normal(0, .09))
                rows.append({"id": f"{group}-{sid:02d}", "group": group,
                             "baseline": baseline, "value": value})
        return pd.DataFrame(rows)

    if n == 81:
        frames = []
        for i, group in enumerate(["Group A", "Group B", "Group C", "Group D"]):
            frames.append(pd.DataFrame({"group": group,
                                        "value": rng.normal(3 + .5 * i, .8, 70)}))
        return pd.concat(frames, ignore_index=True)

    if n == 82:
        labels = ["Intrinsic growth rate", "Cell viability under stress",
                  "Pathway activation score", "Mitochondrial respiration",
                  "Inflammatory cytokine release", "Colony formation efficiency",
                  "Wound closure migration"]
        frames = []
        for label, center in zip(labels, rng.normal(4.5, 1.1, len(labels))):
            # A box needs replicate observations; one summary value per row
            # would collapse to a median stroke and hide the distribution.
            values = rng.normal(center, .42, 28)
            frames.append(pd.DataFrame({"group": label, "value": values}))
        return pd.concat(frames, ignore_index=True)

    if n == 83:
        return pd.DataFrame({"value": rng.lognormal(1.2, .65, 210)})

    if n in (84, 85):
        a = rng.normal(4.2, .8, 110)
        b = rng.normal(4.9, 1.15, 125)
        return pd.concat([pd.DataFrame({"group": "Control", "value": a}),
                          pd.DataFrame({"group": "Treatment", "value": b})],
                         ignore_index=True)

    if n in (86, 87):
        x = np.linspace(1, 10, 105)
        y = 2 + .55 * x + rng.normal(0, .25 + .075 * x, len(x))
        return pd.DataFrame({"x": x, "y": y})

    if n == 88:
        labels = [f"Feature {i+1}" for i in range(11)]
        value = np.array([.72, -.61, .48, -.39, .31, -.24, .18, -.12, .08, -.04, .02])
        return pd.DataFrame({"label": labels, "value": value})

    if n == 89:
        covariate = rng.normal(0, 1, 100)
        x = .65 * covariate + rng.normal(0, .85, 100)
        y = .45 * x + .75 * covariate + rng.normal(0, .65, 100)
        return pd.DataFrame({"x": x, "y": y, "covariate": covariate})

    if n == 90:
        doses = np.repeat(np.array([.01, .03, .1, .3, 1, 3, 10, 30, 100]), 4)
        logd = np.log10(doses)
        response = .18 + .92 / (1 + np.exp(1.15 * (logd - np.log10(1.4))))
        response += rng.normal(0, .045, len(doses))
        return pd.DataFrame({"dose": doses, "response": response})

    raise ValueError(f"No DEMO generator for chart {n}")


# ---------------------------------------------------------------------------
# 046-056: distributions, paired change and repeated measures
# ---------------------------------------------------------------------------

def _value_group(spec, df, rng):
    variant = spec.variant
    horizontal = variant == "horizontal"
    if variant in {"split_violin"}:
        # The generic value-group contract historically names only group/value.
        # Accept both common mappings for the two condition-within-category roles.
        if "condition" not in df.columns and "category" in df.columns and "group" in df.columns:
            df = df.rename(columns={"group": "condition", "category": "group"})
        elif "group" not in df.columns and "category" in df.columns and "condition" in df.columns:
            df = df.rename(columns={"category": "group"})
        df, info = _prepare(df, ["group", "condition", "value"], ["value"])
        df[["group", "condition"]] = df[["group", "condition"]].astype(str)
        levels = _levels(df["group"])
        conditions = _levels(df["condition"])
        if len(conditions) != 2:
            raise ValueError("Split violin requires exactly two condition levels")
        fig, ax = _basic(spec, len(levels), min_height=64)
        colors = [group_color(0), group_color(1)]
        all_values = df["value"].to_numpy(float)
        lo, hi = float(np.min(all_values)), float(np.max(all_values))
        pad = max((hi - lo) * .08, .2)
        grid = np.linspace(lo - pad, hi + pad, 180)
        width = .34
        for i, level in enumerate(levels):
            for j, condition in enumerate(conditions):
                vals = df.loc[(df["group"] == level) &
                             (df["condition"] == condition), "value"].to_numpy(float)
                dens = _kde(vals, grid)
                if dens.max() > 0:
                    dens = dens / dens.max() * width
                side = -1 if j == 0 else 1
                x = i + side * dens
                if j == 0:
                    x = np.concatenate([np.full(1, i), x, np.full(1, i)])
                    y = np.concatenate([grid[:1], grid, grid[-1:]])
                else:
                    x = np.concatenate([np.full(1, i), x[::-1], np.full(1, i)])
                    y = np.concatenate([grid[:1], grid[::-1], grid[-1:]])
                ax.fill(x, y, color=colors[j], alpha=.32, lw=0)
                ax.plot(x, y, color=colors[j], lw=.7)
                q1, med, q3 = np.quantile(vals, [.25, .5, .75])
                ax.plot([i + side * .05, i + side * .16], [med, med],
                        color=PALETTE["ink"], lw=1.0)
                ax.plot([i + side * .08, i + side * .08], [q1, q3],
                        color=PALETTE["ink"], lw=1.4)
        ax.set_xlim(-.55, len(levels) - .45)
        _xtick_groups(ax, levels)
        ax.set(xlabel="Category", ylabel="Measured value (unit)")
        handles = [plt_handle(color=colors[j], label=conditions[j]) for j in range(2)]
        ax.legend(handles=handles, title="Condition", ncol=2,
                  loc="upper center", bbox_to_anchor=(.5, 1.13))
        stats = {**info, "categories": len(levels), "conditions": conditions}
        return fig, df, stats

    df, info = _long(df)
    levels, data = _arrays(df, "group", "value")
    if not levels:
        raise ValueError("No groups to plot")
    if horizontal:
        labels = levels
        fig, ax = _basic(spec, len(levels), height=105, row_mm=10, min_height=78)
        _box(ax, data, np.arange(len(levels)), widths=.42, vert=False,
             facecolors=[group_color(i) for i in range(len(levels))], alpha=.22)
        for i, vals in enumerate(data):
            y = i + _jitter(rng, len(vals), .16)
            ax.scatter(vals, y, s=8, alpha=.38, color=group_color(i),
                       edgecolors="none", rasterized=len(vals) > 300)
        ax.set_ylim(len(levels) - .5, -.5)
        _ytick_groups(ax, labels, 30)
        ax.set(xlabel="Measured value (unit)", ylabel="Group")
        stats = {**info, "group_n": {g: len(v) for g, v in zip(levels, data)}}
        return fig, df, stats

    fig, ax = _basic(spec, len(levels), min_height=64)
    positions = np.arange(len(levels))
    colors = [group_color(i) for i in range(len(levels))]
    all_values = np.concatenate(data) if data else np.array([0.0])
    yrange = float(np.ptp(all_values)) or 1.0

    if variant == "raincloud":
        grid = np.linspace(all_values.min() - .08 * yrange,
                           all_values.max() + .08 * yrange, 180)
        for i, vals in enumerate(data):
            dens = _kde(vals, grid)
            if dens.max() > 0:
                dens = dens / dens.max() * .27
            ax.fill_betweenx(grid, i, i + dens, color=colors[i], alpha=.30, lw=0)
            ax.plot(i + dens, grid, color=colors[i], lw=.65)
            _box(ax, [vals], [i], widths=.15, facecolors=["white"], alpha=.9)
            x = i - rng.uniform(.055, .25, len(vals))
            ax.scatter(x, vals, s=7, alpha=.38, color=colors[i],
                       edgecolors="none", rasterized=len(vals) > 300)
        ax.set_xlim(-.55, len(levels) - .35)
        ax.set(xlabel="Group", ylabel="Measured value (unit)")
    elif variant == "violin_points":
        parts = ax.violinplot(data, positions=positions, widths=.62,
                              showmeans=False, showmedians=False, showextrema=False)
        for i, body in enumerate(parts["bodies"]):
            body.set_facecolor(colors[i])
            body.set_alpha(.28)
            body.set_edgecolor(colors[i])
            body.set_linewidth(.7)
        for i, vals in enumerate(data):
            ax.scatter(i + _jitter(rng, len(vals), .16), vals, s=8,
                       alpha=.42, color=colors[i], edgecolors="none")
            q1, med, q3 = np.quantile(vals, [.25, .5, .75])
            ax.vlines(i, q1, q3, color=PALETTE["ink"], lw=2.0, zorder=4)
            ax.scatter([i], [med], s=13, color="white", edgecolor=PALETTE["ink"],
                       linewidth=.6, zorder=5)
        ax.set(xlabel="Group", ylabel="Measured value (unit)")
    elif variant == "boxen":
        pairs = [(.25, .75), (.125, .875), (.0625, .9375), (.03125, .96875),
                 (.015625, .984375)]
        for i, vals in enumerate(data):
            for depth, (lo_q, hi_q) in enumerate(pairs):
                if len(vals) < 20 * 2 ** depth:
                    continue
                lo, hi = np.quantile(vals, [lo_q, hi_q])
                width = .52 * (1 - .13 * depth)
                ax.add_patch(Rectangle((i - width / 2, lo), width, hi - lo,
                                           facecolor=colors[i],
                                           alpha=.16 + .09 * depth,
                                           edgecolor=PALETTE["grey"], lw=.45))
            med = np.median(vals)
            ax.hlines(med, i - .28, i + .28, color=PALETTE["ink"], lw=1.0)
            ax.text(i, .015, f"n={len(vals)}", transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=6, color=PALETTE["grey"])
        ax.set(xlim=(-.55, len(levels) - .45), xlabel="Group",
               ylabel="Measured value (unit)")
    elif variant == "strip":
        for i, vals in enumerate(data):
            ax.scatter(i + _jitter(rng, len(vals), .23), vals, s=12,
                       alpha=.55, color=colors[i], edgecolor="white", linewidth=.2)
            med = np.median(vals)
            ax.hlines(med, i - .29, i + .29, color=PALETTE["ink"], lw=1.0, zorder=4)
        ax.set(xlim=(-.5, len(levels) - .5), xlabel="Group",
               ylabel="Measured value (unit)")
    elif variant == "swarm":
        gap = max(yrange * .035, .06)
        for i, vals in enumerate(data):
            ordered = np.sort(vals)
            placed = []
            for value in ordered:
                candidates = [0.0]
                for k in range(1, 9):
                    candidates.extend([.045 * k, -.045 * k])
                offset = 0.0
                for candidate in candidates:
                    collision = any(abs(value - old_y) < gap and
                                    abs(candidate - old_x) < .052
                                    for old_y, old_x in placed)
                    if not collision and abs(candidate) <= .32:
                        offset = candidate
                        break
                placed.append((value, offset))
            xx = i + np.array([p[1] for p in placed])
            yy = np.array([p[0] for p in placed])
            ax.scatter(xx, yy, s=13, alpha=.68, color=colors[i],
                       edgecolor="white", linewidth=.2)
        ax.set(xlim=(-.55, len(levels) - .45), xlabel="Group",
               ylabel="Measured value (unit)")
    elif variant in {"bar_points", "mean_ci"}:
        means, halves, ns = [], [], []
        for vals in data:
            mean, half = _ci_mean(vals)
            means.append(mean)
            halves.append(half)
            ns.append(len(vals))
        if variant == "bar_points":
            bars = ax.bar(positions, means, width=.52, color=colors, alpha=.28,
                          edgecolor=colors, linewidth=.8, zorder=2)
            ax.errorbar(positions, means, yerr=halves, fmt="none", ecolor=PALETTE["ink"],
                        elinewidth=.7, capsize=3, zorder=4)
            for i, vals in enumerate(data):
                ax.scatter(i + _jitter(rng, len(vals), .18), vals, s=8,
                           alpha=.38, color=colors[i], edgecolors="none", zorder=3)
            ax.axhline(0, color=PALETTE["light_grey"], lw=.55, zorder=0)
        else:
            ax.errorbar(positions, means, yerr=halves, fmt="none",
                        ecolor=PALETTE["grey"], elinewidth=.8, capsize=3, zorder=2)
            ax.scatter(positions, means, s=30, c=colors, edgecolor="white",
                       linewidth=.45, zorder=3)
            for i, n in enumerate(ns):
                ax.text(i, .015, f"n={n}", transform=ax.get_xaxis_transform(),
                        ha="center", va="bottom", fontsize=6, color=PALETTE["grey"])
            ax.margins(y=.16)
        ax.set(xlim=(-.55, len(levels) - .45), xlabel="Group",
               ylabel="Mean measured value" if variant == "mean_ci"
               else "Measured value (mean ± 95% CI)")
    else:
        raise ValueError(f"Unknown value_group variant {variant!r}")

    _xtick_groups(ax, levels)
    stats = {**info, "group_n": {g: len(v) for g, v in zip(levels, data)}}
    if variant in {"bar_points", "mean_ci"}:
        stats["mean_95ci"] = {
            g: {"mean": _f(m), "half_width": _f(h), "n": n}
            for g, m, h, n in zip(levels, means, halves, ns)
        }
    return fig, df, stats


def _paired_delta(spec, df):
    df, info = _prepare(df, ["id", "before", "after"], ["before", "after"])
    before = df["before"].to_numpy(float)
    after = df["after"].to_numpy(float)
    delta = after - before
    out = df.copy()
    out["delta"] = delta
    fig, ax = _basic(spec, len(df), min_height=62)
    bins = min(24, max(7, int(np.sqrt(len(df)) * 1.6)))
    ax.hist(delta, bins=bins, color=PALETTE["light_blue"], edgecolor="white",
            linewidth=.45, alpha=.85)
    ymax = ax.get_ylim()[1]
    ax.plot(delta, np.full(len(delta), -ymax * .025), "|", ms=4,
            color=PALETTE["grey"], alpha=.65)
    mean, half = _ci_mean(delta)
    zero_lines(ax, x=True, y=False)
    ax.axvline(mean, color=PALETTE["blue"], lw=1.1, label="Mean change")
    ax.axvspan(mean - half, mean + half, color=PALETTE["blue"], alpha=.13,
               label="95% CI")
    ax.set(xlabel="Paired change (after − before)", ylabel="Frequency")
    ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.12))
    stats = {**info, "mean_delta": _f(mean), "ci95_half_width": _f(half),
             "median_delta": _f(np.median(delta)), "n_pairs": len(df)}
    return fig, out, stats


def _interaction(spec, df):
    df, info = _prepare(df, ["id", "time", "group", "value"], ["time", "value"])
    df[["id", "group"]] = df[["id", "group"]].astype(str)
    groups = _levels(df["group"])
    times = sorted(df["time"].unique())
    if len(groups) < 1 or len(times) < 2:
        raise ValueError("Interaction plot needs at least one group and two time points")
    fig, ax = _basic(spec, len(times), min_height=66)
    colors = [group_color(i) for i in range(len(groups))]
    for gi, group in enumerate(groups):
        sub = df[df["group"] == group]
        for _, trajectory in sub.groupby("id", sort=False):
            trajectory = trajectory.sort_values("time")
            ax.plot(trajectory["time"], trajectory["value"], color=colors[gi],
                    lw=.45, alpha=.18, zorder=1)
        means, lows, highs = [], [], []
        for time in times:
            vals = sub.loc[sub["time"] == time, "value"].to_numpy(float)
            mean, half = _ci_mean(vals)
            means.append(mean)
            lows.append(mean - half)
            highs.append(mean + half)
        ax.fill_between(times, lows, highs, color=colors[gi], alpha=.13, lw=0)
        ax.plot(times, means, color=colors[gi], lw=1.3, marker="o", ms=4,
                label=str(group), zorder=4)
    ax.set_xticks(times, [_wrap(f"T {t:g}", 12) for t in times])
    ax.set(xlabel="Time", ylabel="Measured response (unit)")
    ax.legend(title="Group", ncol=min(3, len(groups)), loc="upper center",
              bbox_to_anchor=(.5, 1.14))
    stats = {**info, "times": len(times), "groups": len(groups),
             "trajectories": int(df["id"].nunique()), "interval": "mean ± 95% CI"}
    return fig, df, stats


def _ridge(spec, df):
    df, info = _long(df)
    levels, data = _arrays(df, "group", "value")
    n = len(levels)
    fig, ax = _basic(spec, n, height=max(105, n * 15), row_mm=9, min_height=82)
    grid = np.linspace(df["value"].min(), df["value"].max(), 260)
    for i, (level, vals) in enumerate(zip(levels, data)):
        base = n - 1 - i
        dens = _kde(vals, grid)
        if dens.max() > 0:
            dens = dens / dens.max() * .82
        color = group_color(i)
        ax.fill_between(grid, base, base + dens, color=color, alpha=.34, lw=0)
        ax.plot(grid, base + dens, color=color, lw=.75)
        ax.plot([grid.min(), grid.max()], [base, base], color=PALETTE["light_grey"], lw=.4)
    ax.set_yticks(np.arange(n), [_wrap(x, 24) for x in levels[::-1]])
    ax.set_ylim(-.35, n - .05)
    ax.set(xlabel="Measured value (unit)", ylabel="Distribution group")
    stats = {**info, "group_n": {g: len(v) for g, v in zip(levels, data)},
             "layout": "vertically offset kernel densities"}
    return fig, df, stats


def plt_handle(*, color, label):
    """Small legend handle without importing pyplot solely for a dummy line."""
    from matplotlib.lines import Line2D
    return Line2D([0], [0], marker="s", color="none", markerfacecolor=color,
                  markeredgecolor="none", markersize=7, alpha=.65, label=label)


# ---------------------------------------------------------------------------
# 057-072: agreement, serial dependence, smooth trends and joint distributions
# ---------------------------------------------------------------------------

def _bland_altman(spec, df):
    df, info = _prepare(df, ["method1", "method2"], ["method1", "method2"])
    a = df["method1"].to_numpy(float)
    b = df["method2"].to_numpy(float)
    mean = (a + b) / 2
    diff = a - b
    bias = float(np.mean(diff))
    sd = float(np.std(diff, ddof=1)) if len(diff) > 1 else 0.0
    lo, hi = bias - 1.96 * sd, bias + 1.96 * sd
    out = df.copy()
    out["mean_methods"] = mean
    out["difference"] = diff
    fig, ax = _basic(spec, len(df), min_height=64)
    ax.scatter(mean, diff, s=15, alpha=.58, color=PALETTE["blue"],
               edgecolor="white", linewidth=.25)
    ax.axhline(bias, color=PALETTE["ink"], lw=1.0, label=f"Bias {bias:.2f}")
    ax.axhline(lo, color=PALETTE["orange"], lw=.8, ls="--",
               label=f"Lower LoA {lo:.2f}")
    ax.axhline(hi, color=PALETTE["orange"], lw=.8, ls="--",
               label=f"Upper LoA {hi:.2f}")
    zero_lines(ax, y=True)
    ax.set(xlabel="Mean of two methods", ylabel="Difference (method 1 − method 2)")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.16))
    stats = {**info, "bias": _f(bias), "difference_sd": _f(sd),
             "lower_loa": _f(lo), "upper_loa": _f(hi), "loa": "bias ± 1.96 SD"}
    return fig, out, stats


def _probability_plot(spec, df):
    df, info = _prepare(df, ["value"], ["value"])
    values = np.sort(df["value"].to_numpy(float))
    n = len(values)
    fig, ax = _basic(spec, n, min_height=62)
    if spec.variant == "qq":
        probs = (np.arange(1, n + 1) - .375) / (n + .25)
        theoretical = scipy_stats.norm.ppf(probs)
        slope, intercept = _linear(theoretical, values)
        if np.isfinite(slope):
            line_x = np.array([theoretical.min(), theoretical.max()])
            ax.plot(line_x, intercept + slope * line_x, color=PALETTE["orange"],
                    lw=1.0, label="Linear fit")
        ax.scatter(theoretical, values, s=15, alpha=.62, color=PALETTE["blue"],
                   edgecolor="white", linewidth=.25)
        ax.set(xlabel="Theoretical normal quantiles", ylabel="Observed values")
        stats = {**info, "normal_reference": "standard normal order statistics",
                 "slope": _f(slope), "intercept": _f(intercept)}
        out = pd.DataFrame({"theoretical_quantile": theoretical,
                            "observed_quantile": values, "probability": probs})
        required = ("Theoretical normal quantiles",)
    else:
        mu, sigma = float(np.mean(values)), float(np.std(values, ddof=1))
        if sigma <= 0:
            raise ValueError("P-P plot requires non-constant values")
        empirical = np.arange(1, n + 1) / n
        theoretical = scipy_stats.norm.cdf((values - mu) / sigma)
        ax.plot([0, 1], [0, 1], ls="--", lw=.8, color=PALETTE["grey"], label="Identity")
        ax.scatter(theoretical, empirical, s=15, alpha=.65, color=PALETTE["blue"],
                   edgecolor="white", linewidth=.25)
        ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="Theoretical cumulative probability",
               ylabel="Empirical cumulative probability")
        stats = {**info, "mean": _f(mu), "sd": _f(sigma),
                 "reference": "normal distribution fitted by mean and SD"}
        out = pd.DataFrame({"theoretical_probability": theoretical,
                            "empirical_probability": empirical, "value": values})
        required = ("Theoretical cumulative probability",)
    return fig, out, stats


def _lag(spec, df):
    df, info = _prepare(df, ["time", "value"], ["time", "value"])
    df = df.sort_values("time").reset_index(drop=True)
    values = df["value"].to_numpy(float)
    if len(values) < 3:
        raise ValueError("Lag plot needs at least three ordered observations")
    x, y = values[:-1], values[1:]
    out = pd.DataFrame({"time": df["time"].to_numpy()[:-1], "value_t": x,
                        "value_t_plus_1": y})
    fig, ax = _basic(spec, len(x), min_height=62)
    ax.scatter(x, y, s=17, alpha=.62, color=PALETTE["blue"],
               edgecolor="white", linewidth=.25)
    slope, intercept = _linear(x, y)
    if np.isfinite(slope):
        grid = np.linspace(x.min(), x.max(), 100)
        ax.plot(grid, intercept + slope * grid, color=PALETTE["orange"], lw=1.0)
    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else np.nan
    _note(ax, f"Lag 1 r = {r:.2f}" if np.isfinite(r) else "Lag 1 r undefined")
    ax.set(xlabel="Observation at t", ylabel="Observation at t + 1")
    stats = {**info, "lag": 1, "lag1_correlation": _f(r)}
    return fig, out, stats


def _acf_values(values, max_lag):
    values = np.asarray(values, float)
    centered = values - values.mean()
    denom = float(centered @ centered)
    if denom <= 0:
        raise ValueError("Autocorrelation requires non-constant values")
    acf = np.array([1.0] + [float(centered[:-lag] @ centered[lag:] / denom)
                            for lag in range(1, max_lag + 1)])
    return acf


def _pacf_values(acf):
    max_lag = len(acf) - 1
    if max_lag < 1:
        return acf.copy()
    phi = np.zeros((max_lag + 1, max_lag + 1))
    pacf = acf.copy()
    phi[1, 1] = acf[1]
    pacf[1] = acf[1]
    for k in range(2, max_lag + 1):
        denom = 1 - sum(phi[k - 1, j] * acf[j] for j in range(1, k))
        numerator = acf[k] - sum(phi[k - 1, j] * acf[k - j] for j in range(1, k))
        phi[k, k] = numerator / denom if abs(denom) > 1e-12 else 0.0
        for j in range(1, k):
            phi[k, j] = phi[k - 1, j] - phi[k, k] * phi[k - 1, k - j]
        pacf[k] = phi[k, k]
    return pacf


def _autocorrelation(spec, df):
    df, info = _prepare(df, ["time", "value"], ["time", "value"])
    df = df.sort_values("time").reset_index(drop=True)
    values = df["value"].to_numpy(float)
    n = len(values)
    if n < 8:
        raise ValueError("Autocorrelation needs at least eight observations")
    max_lag = int(spec.options.get("max_lag", min(24, n // 4)))
    max_lag = max(1, min(max_lag, n - 2))
    acf = _acf_values(values, max_lag)
    if spec.variant == "pacf":
        acf = _pacf_values(acf)
    lags = np.arange(max_lag + 1)
    bound = 1.96 / np.sqrt(n)
    fig, ax = _basic(spec, max_lag, min_height=62)
    ax.axhspan(-bound, bound, color=PALETTE["light_blue"], alpha=.18, lw=0,
               label="Approx. 95% bounds")
    ax.vlines(lags, 0, acf, color=PALETTE["blue"], lw=1.0)
    ax.scatter(lags, acf, s=13, color=PALETTE["blue"], zorder=3)
    zero_lines(ax, y=True)
    ax.set(xlabel="Lag (observations)",
           ylabel="Partial autocorrelation" if spec.variant == "pacf"
           else "Autocorrelation", xlim=(-.6, max_lag + .6))
    ax.set_xticks(np.arange(0, max_lag + 1, max(1, max_lag // 8)))
    ax.legend(loc="upper right", ncol=1, bbox_to_anchor=(1, 1.02))
    out = pd.DataFrame({"lag": lags, "coefficient": acf,
                        "ci95_bound": bound, "series_n": n})
    stats = {**info, "max_lag": max_lag, "ci95_bound": _f(bound),
             "definition": spec.variant.upper(),
             "significant_lags": [int(k) for k in range(1, max_lag + 1)
                                  if abs(acf[k]) > bound]}
    return fig, out, stats


def _trend_fit(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    if len(x) < 4 or np.ptp(x) == 0:
        raise ValueError("Trend fit needs at least four rows with varying x")
    fig, ax = _basic(spec, len(df), min_height=64)
    ax.scatter(x, y, s=14, alpha=.48, color=PALETTE["blue"],
               edgecolor="white", linewidth=.2, rasterized=len(x) > 500)
    grid = np.linspace(x.min(), x.max(), 240)
    stats_out = dict(info)
    if spec.variant == "lowess":
        frac = float(spec.options.get("frac", .4))
        frac = min(.95, max(.1, frac))
        gx, smooth = _lowess(x, y, frac=frac)
        ax.plot(gx, smooth, color=PALETTE["orange"], lw=1.3, label=f"LOWESS (f={frac:g})")
        ax.legend(loc="upper left", ncol=1, bbox_to_anchor=(0, 1.03))
        stats_out.update({"method": "local linear LOWESS", "frac": frac})
    elif spec.variant == "segmented":
        unique = np.unique(x)
        if len(unique) >= 6:
            candidates = np.quantile(unique, np.linspace(.18, .82, 45))
        else:
            candidates = unique[1:-1]
        best = None
        for candidate in candidates:
            hinge = np.maximum(x - candidate, 0)
            design = np.column_stack([np.ones(len(x)), x, hinge])
            coef, *_ = np.linalg.lstsq(design, y, rcond=None)
            residual = y - design @ coef
            sse = float(residual @ residual)
            if best is None or sse < best[0]:
                best = (sse, float(candidate), coef)
        if best is None:
            raise ValueError("No admissible segmented breakpoint")
        _, breakpoint, coef = best
        ax.axvline(breakpoint, color=PALETTE["grey"], lw=.75, ls="--")
        ax.plot(grid, coef[0] + coef[1] * grid +
                coef[2] * np.maximum(grid - breakpoint, 0),
                color=PALETTE["orange"], lw=1.25)
        ax.scatter([breakpoint], [coef[0] + coef[1] * breakpoint], s=24,
                   color=PALETTE["red"], zorder=5, edgecolor="white", linewidth=.3)
        _note(ax, f"Breakpoint = {breakpoint:.2g}", loc="lower right")
        stats_out.update({"breakpoint": _f(breakpoint),
                          "slope_before": _f(coef[1]),
                          "slope_after": _f(coef[1] + coef[2]),
                          "slope_change": _f(coef[2]),
                          "selection": "minimum SSE, central 18-82% candidate x"})
    elif spec.variant == "theil_sen":
        result = scipy_stats.theilslopes(y, x)
        slope, intercept, low, high = map(float, result)
        ax.plot(grid, intercept + slope * grid, color=PALETTE["orange"], lw=1.25,
                label="Theil–Sen median slope")
        ax.legend(loc="upper left", ncol=1, bbox_to_anchor=(0, 1.03))
        stats_out.update({"slope": slope, "intercept": intercept,
                          "slope_ci_low": low, "slope_ci_high": high,
                          "method": "robust pairwise median slope"})
    elif spec.variant == "polynomial":
        degree = int(spec.options.get("degree", 2))
        degree = max(2, min(5, degree, len(np.unique(x)) - 1))
        pred, half, coef, resid = _regression_ci(x, y, grid, degree=degree)
        ax.fill_between(grid, pred - half, pred + half, color=PALETTE["light_blue"],
                        alpha=.25, lw=0, label="95% mean CI")
        ax.plot(grid, pred, color=PALETTE["blue"], lw=1.2,
                label=f"Degree {degree} fit")
        ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.14))
        sse = float(resid @ resid)
        sst = float(np.sum((y - y.mean()) ** 2))
        r2 = 1 - sse / sst if sst > 0 else np.nan
        stats_out.update({"degree": degree, "r_squared": _f(r2),
                          "coefficients_descending": [_f(v) for v in coef]})
    else:
        raise ValueError(f"Unknown trend variant {spec.variant!r}")
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    return fig, df, stats_out


def _density_2d(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    fig, ax = _basic(spec, len(df), min_height=66, colorbar=True)
    if len(df) >= 5 and np.std(x) > 0 and np.std(y) > 0:
        try:
            kernel = scipy_stats.gaussian_kde(np.vstack([x, y]))
            gx = np.linspace(x.min(), x.max(), 120)
            gy = np.linspace(y.min(), y.max(), 120)
            xx, yy = np.meshgrid(gx, gy)
            zz = kernel(np.vstack([xx.ravel(), yy.ravel()])).reshape(xx.shape)
            levels = np.linspace(zz.max() * .08, zz.max() * .96, 8)
            contour = ax.contourf(xx, yy, zz, levels=levels, cmap=cmap("viridis"),
                                  alpha=.88, extend="max")
            ax.contour(xx, yy, zz, levels=levels[1::2], colors="white",
                       linewidths=.35, alpha=.65)
            colorbar(fig, contour, ax, "Kernel density")
        except (np.linalg.LinAlgError, ValueError):
            hb = ax.hist2d(x, y, bins=24, cmap=cmap("viridis"), cmin=1)
            colorbar(fig, hb[3], ax, "Observation count")
    else:
        hb = ax.hist2d(x, y, bins=12, cmap=cmap("viridis"), cmin=1)
        colorbar(fig, hb[3], ax, "Observation count")
    ax.scatter(x, y, s=4, color="white", alpha=.22, edgecolors="none", rasterized=True)
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    stats = {**info, "method": "Gaussian 2D kernel density"}
    return fig, df, stats


def _hexbin(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    fig, ax = _basic(spec, len(df), min_height=66, colorbar=True)
    hb = ax.hexbin(x, y, gridsize=26, mincnt=1, cmap=cmap("viridis"),
                   edgecolors="white", linewidths=.18)
    colorbar(fig, hb, ax, "Observation count")
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    stats = {**info, "gridsize": 26, "bins_with_observations": int(len(hb.get_array()))}
    return fig, df, stats


def _marginal(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    fig, ax0 = _basic(spec, len(df), height=150, nrows=2, ncols=2,
                      gridspec_kw={"width_ratios": [4.2, 1.0],
                                   "height_ratios": [1.0, 4.2],
                                   "wspace": .06, "hspace": .06})
    axes = _axes(fig, ax0, 2, 2)
    ax = axes[1, 0]
    axt = axes[0, 0]
    axr = axes[1, 1]
    axes[0, 1].axis("off")
    color = PALETTE["blue"]
    ax.scatter(x, y, s=13, alpha=.5, color=color, edgecolor="white",
               linewidth=.2, rasterized=len(x) > 500)
    slope, intercept = _linear(x, y)
    if np.isfinite(slope):
        grid = np.linspace(x.min(), x.max(), 150)
        ax.plot(grid, intercept + slope * grid, color=PALETTE["orange"], lw=1.0)
    xpad = max(np.ptp(x) * .04, .05)
    ypad = max(np.ptp(y) * .04, .05)
    ax.set_xlim(x.min() - xpad, x.max() + xpad)
    ax.set_ylim(y.min() - ypad, y.max() + ypad)
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    bins = min(28, max(8, int(np.sqrt(len(x)) * 1.5)))
    if spec.variant == "marginal_hist":
        axt.hist(x, bins=bins, color=color, alpha=.45, edgecolor="white", lw=.35)
        axr.hist(y, bins=bins, orientation="horizontal", color=color, alpha=.45,
                 edgecolor="white", lw=.35)
        axt.set_ylabel("Count")
        axr.set_xlabel("Count")
    else:
        gx = np.linspace(*ax.get_xlim(), 240)
        gy = np.linspace(*ax.get_ylim(), 240)
        dx, dy = _kde(x, gx), _kde(y, gy)
        axt.fill_between(gx, 0, dx, color=color, alpha=.35)
        axt.plot(gx, dx, color=color, lw=.8)
        axr.fill_betweenx(gy, 0, dy, color=color, alpha=.35)
        axr.plot(dy, gy, color=color, lw=.8)
        axt.set_ylabel("Density")
        axr.set_xlabel("Density")
    axt.set_xlim(ax.get_xlim())
    axr.set_ylim(ax.get_ylim())
    axt.tick_params(axis="x", labelbottom=False)
    axr.tick_params(axis="y", labelleft=False)
    axt.spines[["right", "top"]].set_visible(False)
    axr.spines[["right", "top"]].set_visible(False)
    stats = {**info, "marginal": "histogram" if spec.variant == "marginal_hist"
             else "kernel density", "linear_slope": _f(slope)}
    return fig, df, stats


def _bubble(spec, df):
    df, info = _prepare(df, ["x", "y", "size", "group"], ["x", "y", "size"])
    sizes = df["size"].to_numpy(float)
    smin, smax = float(np.min(sizes)), float(np.max(sizes))
    area = 22 + 150 * (sizes - smin) / (smax - smin) if smax > smin else np.full(len(sizes), 60.0)
    fig, ax = _basic(spec, len(df), height=76, min_height=66)
    groups = _levels(df["group"])
    for i, group in enumerate(groups):
        mask = df["group"].astype(str).to_numpy() == group
        ax.scatter(df.loc[mask, "x"], df.loc[mask, "y"], s=area[mask],
                   color=group_color(i), alpha=.55, edgecolor="white",
                   linewidth=.3, label=group)
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    # Both legends stay inside the axes/figure canvas; outside anchors were
    # clipped by the PDF physical canvas in the previous gallery QA.
    leg1 = ax.legend(title="Group", ncol=min(3, len(groups)), loc="upper left",
                     bbox_to_anchor=(.015, .985), fontsize=8, title_fontsize=10)
    ax.add_artist(leg1)
    quantiles = np.quantile(sizes, [.1, .5, .9])
    handles = []
    for value in quantiles:
        scaled = 22 + 150 * (value - smin) / (smax - smin) if smax > smin else 60
        handles.append(ax.scatter([], [], s=scaled, facecolor=PALETTE["grey"],
                                  alpha=.35, edgecolor="white", linewidth=.3))
    ax.legend(handles, [f"{v:.3g}" for v in quantiles], title="Size variable",
              ncol=3, loc="lower right", bbox_to_anchor=(.985, .025),
              fontsize=8, title_fontsize=10, labelspacing=1.0,
              borderpad=.6, handletextpad=.8)
    stats = {**info, "size_min": _f(smin), "size_max": _f(smax),
             "area_encoding": "linear in normalized size variable"}
    return fig, df, stats


def _facet(spec, df):
    df, info = _prepare(df, ["x", "y", "row_group", "col_group"], ["x", "y"])
    df[["row_group", "col_group"]] = df[["row_group", "col_group"]].astype(str)
    rows = _levels(df["row_group"])
    cols = _levels(df["col_group"])
    if len(rows) > 6 or len(cols) > 6:
        raise ValueError("Faceted scatter supports at most 6 row and 6 column levels")
    fig, ax0 = _basic(spec, len(df), height=max(120, 48 * len(rows) + 35),
                      nrows=len(rows), ncols=len(cols), row_mm=4)
    axes = _axes(fig, ax0, len(rows), len(cols))
    xlim = (df["x"].min(), df["x"].max())
    ylim = (df["y"].min(), df["y"].max())
    for ri, row in enumerate(rows):
        for ci, col in enumerate(cols):
            ax = axes[ri, ci]
            sub = df[(df["row_group"] == row) & (df["col_group"] == col)]
            ax.scatter(sub["x"], sub["y"], s=11, alpha=.55,
                       color=group_color(ri * len(cols) + ci),
                       edgecolor="white", linewidth=.2)
            if len(sub) >= 4:
                slope, intercept = _linear(sub["x"], sub["y"])
                if np.isfinite(slope):
                    gx = np.linspace(xlim[0], xlim[1], 80)
                    ax.plot(gx, intercept + slope * gx, color=PALETTE["grey"],
                            lw=.7, ls="--")
            ax.set_xlim(xlim)
            ax.set_ylim(ylim)
            if ri == 0:
                ax.set_title(_wrap(col, 18), fontsize=10, pad=6)
            if ci == 0:
                ax.set_ylabel(f"{_wrap(row, 16)}\nOutcome y")
            else:
                ax.tick_params(axis="y", labelleft=False)
            if ri < len(rows) - 1:
                ax.tick_params(axis="x", labelbottom=False)
            else:
                ax.set_xlabel("Predictor x")
    stats = {**info, "row_levels": rows, "col_levels": cols,
             "panels": len(rows) * len(cols), "scales": "shared x and y limits"}
    return fig, df, stats


# ---------------------------------------------------------------------------
# 073-090: ranking, time composition, uncertainty and regression diagnostics
# ---------------------------------------------------------------------------

def _slope(spec, df):
    df, info = _prepare(df, ["label", "before", "after"], ["before", "after"])
    before = df["before"].to_numpy(float)
    after = df["after"].to_numpy(float)
    change = after - before
    out = df.copy()
    out["change"] = change
    n = len(df)
    fig, ax = _basic(spec, n, height=max(78, n * 8 + 38), row_mm=7, min_height=76)
    for i in range(n):
        color = PALETTE["red"] if change[i] > 0 else PALETTE["blue"]
        ax.plot([0, 1], [before[i], after[i]], color=color, lw=.8, alpha=.65,
                marker="o", ms=3.2, markeredgecolor="white", markeredgewidth=.25)
    ypad = max(np.ptp(np.concatenate([before, after])) * .12, .3)
    ax.set_xlim(-.28, 1.48)
    ax.set_ylim(min(before.min(), after.min()) - ypad,
                max(before.max(), after.max()) + ypad)
    label_y = _spread_label_positions(after, ypad * 1.15)
    for i in range(n):
        if abs(label_y[i] - after[i]) > ypad * .25:
            ax.plot([1.01, 1.045], [after[i], label_y[i]], color=PALETTE["grey"],
                    lw=.45, zorder=2)
        ax.text(1.06, label_y[i], _wrap(df["label"].iloc[i], 22), fontsize=7,
                va="center", ha="left", color=PALETTE["ink"])
    ax.set_ylim(min(before.min(), label_y.min()) - ypad,
                max(before.max(), label_y.max()) + ypad)
    ax.set_xticks([0, 1], ["Before", "After"])
    ax.set(xlabel="Condition (before → after)", ylabel="Value (unit)")
    zero_lines(ax, x=False, y=False)
    stats = {**info, "median_change": _f(np.median(change)),
             "increased": int(np.sum(change > 0)), "decreased": int(np.sum(change < 0))}
    return fig, out, stats


def _bump(spec, df):
    df, info = _prepare(df, ["label", "time", "rank"], ["time", "rank"])
    df["label"] = df["label"].astype(str)
    labels = _levels(df["label"])
    times = sorted(df["time"].unique())
    fig, ax = _basic(spec, len(labels), height=max(76, len(labels) * 8 + 35),
                     row_mm=7, min_height=76)
    last_ranks = []
    for i, label in enumerate(labels):
        sub = df[df["label"] == label].sort_values("time")
        ax.plot(sub["time"], sub["rank"], marker="o", ms=3.8, lw=1.1,
                color=group_color(i), markeredgecolor="white", markeredgewidth=.3)
        last_ranks.append(float(sub.iloc[-1]["rank"]))
    rank_gap = max(.42, .07 * np.ptp(df["rank"]))
    label_y = _spread_label_positions(last_ranks, rank_gap)
    last_time = max(times)
    for i, label in enumerate(labels):
        ax.text(last_time + .08, label_y[i], _wrap(label, 18), fontsize=7,
                va="center", ha="left", color=group_color(i))
    ax.invert_yaxis()
    ranks = sorted(df["rank"].dropna().unique())
    ax.set_yticks(ranks, [f"{r:g}" for r in ranks])
    ax.set_xticks(times, [f"{t:g}" for t in times])
    ax.set_xlim(min(times) - .2, max(times) + .2 + .18 * np.ptp(times))
    ax.set(xlabel="Ordered stage", ylabel="Rank (1 = highest)")
    ax.grid(axis="y", color="#E6E9ED", lw=.45)
    stats = {**info, "items": len(labels), "stages": len(times),
             "rank_range": [_f(min(ranks)), _f(max(ranks))]}
    return fig, df, stats


def _area(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    df = df.sort_values("x").reset_index(drop=True)
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    fig, ax = _basic(spec, len(df), min_height=62)
    ax.fill_between(x, 0, y, color=PALETTE["light_blue"], alpha=.45, zorder=2)
    ax.plot(x, y, color=PALETTE["blue"], lw=1.15, zorder=3)
    zero_lines(ax, y=True)
    ax.margins(x=.02)
    ax.set(xlabel="Continuous x (unit)", ylabel="Magnitude (unit)")
    stats = {**info, "area_under_curve": _f(np.trapezoid(y, x)) if hasattr(np, "trapezoid")
             else _f(np.trapz(y, x)), "baseline": 0}
    return fig, df, stats


def _stacked_area(spec, df):
    df, info = _prepare(df, ["time", "category", "value"], ["time", "value"])
    df["category"] = df["category"].astype(str)
    if (df["value"] < 0).any():
        raise ValueError("Stacked absolute area requires non-negative values")
    categories = _levels(df["category"])
    times = sorted(df["time"].unique())
    duplicated = df.duplicated(["time", "category"])
    if duplicated.any():
        raise ValueError("Stacked area requires one value per time/category cell")
    matrix = df.pivot(index="time", columns="category", values="value")
    matrix = matrix.reindex(index=times, columns=categories)
    if matrix.isna().any().any():
        raise ValueError("Stacked area requires a complete time × category grid")
    fig, ax = _basic(spec, len(times), height=max(76, 58 + 5 * len(categories)),
                     min_height=66)
    colors = [group_color(i) for i in range(len(categories))]
    ax.stackplot(times, [matrix[c].to_numpy(float) for c in categories],
                 labels=categories, colors=colors, alpha=.72,
                 edgecolor="white", linewidth=.35)
    ax.set(xlabel="Time (unit)", ylabel="Component total (unit)")
    ax.set_xlim(min(times), max(times))
    ax.legend(title="Category", ncol=min(4, len(categories)), loc="upper center",
              bbox_to_anchor=(.5, 1.17))
    totals = matrix.sum(axis=1)
    stats = {**info, "categories": len(categories), "times": len(times),
             "peak_total": _f(totals.max()), "baseline": 0,
             "missing_cells": 0}
    return fig, df, stats


def _event_raster(spec, df):
    df, info = _prepare(df, ["id", "time"], ["time"])
    df["id"] = df["id"].astype(str)
    units = _levels(df["id"])
    fig, ax = _basic(spec, len(units), height=max(68, len(units) * 9 + 30),
                     row_mm=8, min_height=68)
    for i, unit in enumerate(units):
        times = df.loc[df["id"] == unit, "time"].to_numpy(float)
        ax.vlines(times, i - .28, i + .28, color=group_color(i), lw=.8, alpha=.8)
    ax.set_yticks(np.arange(len(units)), [_wrap(x, 26) for x in units])
    ax.set_ylim(len(units) - .6, -.6)
    ax.set(xlabel="Event time (unit)", ylabel="Unit")
    stats = {**info, "units": len(units), "events": len(df),
             "events_per_unit": {u: int((df["id"] == u).sum()) for u in units}}
    return fig, df, stats


def _prediction_band(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    n = len(x)
    if n < 5 or np.ptp(x) == 0:
        raise ValueError("Prediction band needs at least five rows with varying x")
    grid = np.linspace(x.min(), x.max(), 240)
    fitted, mean_half, coef, resid = _regression_ci(x, y, grid, degree=1)
    p = 2
    sigma2 = float(resid @ resid / (n - p))
    sxx = float(np.sum((x - x.mean()) ** 2))
    tcrit = scipy_stats.t.ppf(.975, n - p)
    pred_half = tcrit * np.sqrt(sigma2 * (1 + 1 / n + (grid - x.mean()) ** 2 / sxx))
    fig, ax = _basic(spec, n, min_height=64)
    ax.scatter(x, y, s=14, alpha=.48, color=PALETTE["blue"],
               edgecolor="white", linewidth=.2)
    ax.fill_between(grid, fitted - pred_half, fitted + pred_half,
                    color=PALETTE["light_grey"], alpha=.30, lw=0,
                    label="95% prediction")
    ax.fill_between(grid, fitted - mean_half, fitted + mean_half,
                    color=PALETTE["light_blue"], alpha=.32, lw=0,
                    label="95% CI for mean")
    ax.plot(grid, fitted, color=PALETTE["blue"], lw=1.15, label="Linear fit")
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.18))
    ax.set(xlabel="Predictor x (unit)", ylabel="Outcome y (unit)")
    stats = {**info, "slope": _f(coef[0]), "intercept": _f(coef[1]),
             "mean_interval": "95% mean-response CI",
             "prediction_interval": "95% observation prediction interval"}
    return fig, df, stats


def _x_errorbar(spec, df):
    df, info = _prepare(df, ["x", "y", "xlow", "xhigh"],
                        ["x", "y", "xlow", "xhigh"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    xlow = df["xlow"].to_numpy(float)
    xhigh = df["xhigh"].to_numpy(float)
    lower, upper = x - xlow, xhigh - x
    if np.any(lower < -1e-10) or np.any(upper < -1e-10):
        raise ValueError("xlow/xhigh must be lower/upper bounds containing x")
    fig, ax = _basic(spec, len(df), min_height=62)
    ax.errorbar(x, y, xerr=np.vstack([np.maximum(lower, 0), np.maximum(upper, 0)]),
                fmt="o", ms=4.5, color=PALETTE["blue"], ecolor=PALETTE["grey"],
                elinewidth=.8, capsize=2.5, markeredgecolor="white",
                markeredgewidth=.35)
    ax.set(xlabel="Continuous x quantity (95% interval)", ylabel="Measured y (unit)")
    stats = {**info, "interval": "xlow/xhigh plotted as asymmetric x limits"}
    return fig, df, stats


def _normalized_change(spec, df, rng):
    df, info = _prepare(df, ["id", "group", "baseline", "value"],
                        ["baseline", "value"])
    df["group"] = df["group"].astype(str)
    baseline = df["baseline"].to_numpy(float)
    if np.any(baseline == 0):
        raise ValueError("Normalized change requires non-zero baseline values")
    out = df.copy()
    out["fold_change"] = out["value"] / baseline
    out["change_pct"] = 100 * (out["value"] - baseline) / baseline
    groups = _levels(out["group"])
    data = [out.loc[out["group"] == g, "change_pct"].to_numpy(float) for g in groups]
    fig, ax = _basic(spec, len(groups), min_height=64)
    _box(ax, data, np.arange(len(groups)), widths=.34,
         facecolors=[group_color(i) for i in range(len(groups))], alpha=.22)
    for i, vals in enumerate(data):
        ax.scatter(i + _jitter(rng, len(vals), .17), vals, s=10, alpha=.5,
                   color=group_color(i), edgecolor="white", linewidth=.2)
    zero_lines(ax, x=True, y=True)
    _xtick_groups(ax, groups)
    ax.set(xlabel="Group", ylabel="Change from baseline (%)")
    stats = {**info, "baseline": "same-subject baseline",
             "group_median_pct": {g: _f(np.median(v)) for g, v in zip(groups, data)}}
    return fig, out, stats


def _facet_hist(spec, df):
    df, info = _long(df)
    groups = _levels(df["group"])
    if len(groups) > 8:
        raise ValueError("Faceted histogram supports at most eight groups")
    ncols = 2 if len(groups) <= 4 else 3
    nrows = int(np.ceil(len(groups) / ncols))
    fig, ax0 = _basic(spec, len(df), height=max(120, nrows * 48 + 30),
                      nrows=nrows, ncols=ncols)
    axes = _axes(fig, ax0, nrows, ncols)
    values = df["value"].to_numpy(float)
    bins = np.linspace(values.min(), values.max(), 22)
    for k, group in enumerate(groups):
        ri, ci = divmod(k, ncols)
        ax = axes[ri, ci]
        vals = df.loc[df["group"] == group, "value"].to_numpy(float)
        ax.hist(vals, bins=bins, color=group_color(k), alpha=.48,
                edgecolor="white", linewidth=.35)
        ax.axvline(np.median(vals), color=PALETTE["ink"], lw=.8, ls="--")
        ax.set_xlim(bins[0], bins[-1])
        ax.set_title(_wrap(group, 24), fontsize=10, pad=5)
        ax.text(.97, .93, f"n={len(vals)}", transform=ax.transAxes, fontsize=6,
                ha="right", va="top", color=PALETTE["grey"])
        if ri == nrows - 1:
            ax.set_xlabel("Measured value (unit)")
        if ci == 0:
            ax.set_ylabel("Frequency")
    ymax = max(ax.get_ylim()[1] for ax in list(axes.flat)[:len(groups)])
    for k in range(len(groups)):
        axes.flat[k].set_ylim(0, ymax)
    for k in range(len(groups), nrows * ncols):
        axes.flat[k].axis("off")
    stats = {**info, "groups": len(groups), "bins": len(bins) - 1,
             "scales": "common x bins and shared y scale"}
    return fig, df, stats


def _log_hist(spec, df):
    df, info = _prepare(df, ["value"], ["value"])
    values = df["value"].to_numpy(float)
    if np.any(values <= 0):
        raise ValueError("Log-scale histogram requires strictly positive values")
    fig, ax = _basic(spec, len(df), min_height=62)
    lo, hi = values.min(), values.max()
    if hi / lo < 1.05:
        bins = np.linspace(lo * .95, hi * 1.05, 14)
    else:
        bins = np.logspace(np.log10(lo), np.log10(hi), 24)
    ax.hist(values, bins=bins, color=PALETTE["light_blue"], edgecolor="white",
            linewidth=.4)
    ax.set_xscale("log")
    median = float(np.median(values))
    ax.axvline(median, color=PALETTE["blue"], lw=1.0, ls="--")
    _note(ax, f"Median = {median:.3g}", loc="upper right")
    ax.set(xlabel="Positive measured value (log scale)", ylabel="Frequency")
    stats = {**info, "median": _f(median), "scale": "log10 x",
             "bins": "log-spaced"}
    return fig, df, stats


def _ecdf_difference(spec, df):
    df, info = _long(df)
    groups = _levels(df["group"])
    if len(groups) != 2:
        raise ValueError("ECDF difference requires exactly two groups")
    first, second = groups
    a = df.loc[df["group"] == first, "value"].to_numpy(float)
    b = df.loc[df["group"] == second, "value"].to_numpy(float)
    grid = np.unique(np.quantile(np.concatenate([a, b]), np.linspace(0, 1, 301)))
    fa, fb = _ecdf_at(a, grid), _ecdf_at(b, grid)
    difference = fa - fb
    ks = scipy_stats.ks_2samp(a, b)
    fig, ax = _basic(spec, len(grid), min_height=62)
    ax.axhline(0, color=PALETTE["grey"], lw=.7, ls="--")
    ax.fill_between(grid, 0, difference, where=difference >= 0,
                    color=PALETTE["blue"], alpha=.22, interpolate=True)
    ax.fill_between(grid, 0, difference, where=difference < 0,
                    color=PALETTE["orange"], alpha=.22, interpolate=True)
    ax.step(grid, difference, where="post", color=PALETTE["blue"], lw=1.1)
    ax.set(xlabel="Measured value (unit)",
           ylabel=f"ECDF difference ({first} − {second})")
    ax.set_ylim(min(-.05, difference.min() * 1.15),
                max(.05, difference.max() * 1.15))
    _note(ax, f"KS D = {ks.statistic:.3f}", loc="upper right")
    out = pd.DataFrame({"value": grid, f"ecdf_{first}": fa,
                        f"ecdf_{second}": fb, "difference": difference})
    stats = {**info, "first_group": first, "second_group": second,
             "ks_statistic": _f(ks.statistic), "ks_pvalue": _f(ks.pvalue),
             "definition": "ECDF(first) - ECDF(second)"}
    return fig, out, stats


def _quantile_compare(spec, df):
    df, info = _long(df)
    groups = _levels(df["group"])
    if len(groups) != 2:
        raise ValueError("Quantile comparison requires exactly two groups")
    first, second = groups
    a = np.sort(df.loc[df["group"] == first, "value"].to_numpy(float))
    b = np.sort(df.loc[df["group"] == second, "value"].to_numpy(float))
    nq = min(len(a), len(b), 199)
    probs = (np.arange(1, nq + 1) - .5) / nq
    qa = np.quantile(a, probs)
    qb = np.quantile(b, probs)
    fig, ax = _basic(spec, nq, min_height=64)
    ax.scatter(qa, qb, s=16, alpha=.62, color=PALETTE["blue"],
               edgecolor="white", linewidth=.25)
    lo = min(qa.min(), qb.min())
    hi = max(qa.max(), qb.max())
    pad = (hi - lo) * .06 or 1
    ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], ls="--", lw=.8,
            color=PALETTE["grey"], label="Identity")
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(lo - pad, hi + pad)
    ax.set_aspect("equal", adjustable="box")
    ax.set(xlabel=f"{first} quantiles (unit)", ylabel=f"{second} quantiles (unit)")
    ax.legend(loc="upper left", ncol=1, bbox_to_anchor=(0, 1.03))
    out = pd.DataFrame({"probability": probs, f"quantile_{first}": qa,
                        f"quantile_{second}": qb})
    stats = {**info, "quantiles": nq, "n_first": len(a), "n_second": len(b),
             "interpolation": "linear numpy quantiles at common probabilities"}
    return fig, out, stats


def _diagnostic_residuals(spec, df):
    df, info = _prepare(df, ["x", "y"], ["x", "y"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    n = len(x)
    if n < 5 or np.ptp(x) == 0:
        raise ValueError("Residual diagnostics need at least five varying x values")
    design = np.column_stack([np.ones(n), x])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    fitted = design @ coef
    resid = y - fitted
    sigma2 = float(resid @ resid / (n - 2))
    leverage = np.einsum("ij,jk,ik->i", design, np.linalg.pinv(design.T @ design), design)
    standardized = resid / np.sqrt(np.maximum(sigma2 * (1 - leverage), 1e-30))
    df = df.copy()
    df["fitted"] = fitted
    df["residual"] = resid
    df["standardized_residual"] = standardized
    yplot = resid if spec.variant == "residual_fitted" else np.sqrt(np.abs(standardized))
    fig, ax = _basic(spec, n, min_height=62)
    ax.scatter(fitted, yplot, s=15, alpha=.55, color=PALETTE["blue"],
               edgecolor="white", linewidth=.2)
    if len(np.unique(fitted)) >= 5:
        gx, smooth = _lowess(fitted, yplot, frac=.55)
        ax.plot(gx, smooth, color=PALETTE["orange"], lw=1.1)
    if spec.variant == "residual_fitted":
        zero_lines(ax, y=True)
        ylabel = "Residual (observed − fitted)"
    else:
        ylabel = "sqrt(|standardized residual|)"
    ax.set(xlabel="Fitted value", ylabel=ylabel)
    stats = {**info, "slope": _f(coef[1]), "intercept": _f(coef[0]),
             "residual_sigma": _f(np.sqrt(sigma2)),
             "diagnostic": spec.variant, "smooth": "LOWESS f=0.55"}
    return fig, df, stats


def _correlation_lollipop(spec, df):
    df, info = _prepare(df, ["label", "value"], ["value"])
    df = df.sort_values("value", ascending=True).reset_index(drop=True)
    labels = df["label"].astype(str).tolist()
    values = df["value"].to_numpy(float)
    fig, ax = _basic(spec, len(df), height=max(70, len(df) * 8 + 28),
                     row_mm=7, min_height=66)
    y = np.arange(len(df))
    colors = [PALETTE["red"] if v >= 0 else PALETTE["blue"] for v in values]
    ax.hlines(y, 0, values, color=PALETTE["light_grey"], lw=1.0)
    ax.scatter(values, y, s=28, c=colors, edgecolor="white", linewidth=.35, zorder=3)
    ax.axvline(0, color=PALETTE["grey"], lw=.7)
    ax.set_yticks(y, [_wrap(label, 28) for label in labels])
    limit = max(1.05, np.max(np.abs(values)) * 1.18)
    ax.set_xlim(-limit, limit)
    ax.grid(axis="x", color="#E6E9ED", lw=.45)
    ax.set(xlabel="Correlation coefficient", ylabel="Feature")
    stats = {**info, "sorted": "ascending coefficient",
             "max_abs": _f(np.max(np.abs(values)))}
    return fig, df, stats


def _added_variable(spec, df):
    df, info = _prepare(df, ["x", "y", "covariate"], ["x", "y", "covariate"])
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    z = df["covariate"].to_numpy(float)
    design = np.column_stack([np.ones(len(z)), z])
    rx = x - design @ np.linalg.lstsq(design, x, rcond=None)[0]
    ry = y - design @ np.linalg.lstsq(design, y, rcond=None)[0]
    if np.std(rx) == 0:
        raise ValueError("x has no residual variation after adjusting for covariate")
    slope = float(rx @ ry / (rx @ rx))
    intercept = float(np.mean(ry) - slope * np.mean(rx))
    fig, ax = _basic(spec, len(df), min_height=64)
    ax.scatter(rx, ry, s=15, alpha=.55, color=PALETTE["blue"],
               edgecolor="white", linewidth=.25)
    grid = np.linspace(rx.min(), rx.max(), 160)
    ax.plot(grid, intercept + slope * grid, color=PALETTE["orange"], lw=1.1)
    zero_lines(ax, x=True, y=True)
    _note(ax, f"Adjusted slope = {slope:.3g}", loc="upper right")
    ax.set(xlabel="x residual after covariate adjustment",
           ylabel="y residual after covariate adjustment")
    out = df.copy()
    out["x_residual"] = rx
    out["y_residual"] = ry
    stats = {**info, "covariate": "covariate", "adjusted_slope": _f(slope),
             "method": "OLS residualization of x and y on intercept + covariate"}
    return fig, out, stats


def _four_pl(x, bottom, top, log_ic50, hill):
    return bottom + (top - bottom) / (1 + np.exp(-hill * (x - log_ic50)))


def _four_parameter(spec, df):
    df, info = _prepare(df, ["dose", "response"], ["dose", "response"])
    dose = df["dose"].to_numpy(float)
    response = df["response"].to_numpy(float)
    if np.any(dose <= 0):
        raise ValueError("Four-parameter dose-response requires strictly positive doses")
    logd = np.log10(dose)
    if len(np.unique(dose)) < 4 or np.ptp(logd) == 0:
        raise ValueError("4PL fit needs at least four distinct positive dose levels")
    ymin, ymax = float(np.min(response)), float(np.max(response))
    span = max(ymax - ymin, .1)
    xmin, xmax = float(logd.min()), float(logd.max())
    xspan = xmax - xmin
    p0 = [ymin, ymax, float(np.median(logd)), 1.0]
    lower = [ymin - 2 * span, ymin - 2 * span, xmin - xspan, -20.0]
    upper = [ymax + 2 * span, ymax + 2 * span, xmax + xspan, 20.0]
    p0 = [min(max(v, lo + 1e-8), hi - 1e-8) for v, lo, hi in zip(p0, lower, upper)]
    try:
        popt, pcov = optimize.curve_fit(_four_pl, logd, response, p0=p0,
                                        bounds=(lower, upper), maxfev=30000)
    except (RuntimeError, ValueError) as exc:
        raise ValueError(f"4PL fitting failed: {exc}") from exc
    bottom, top, log_ic50, hill = map(float, popt)
    ic50 = 10 ** log_ic50
    grid_log = np.linspace(xmin, xmax, 300)
    grid_y = _four_pl(grid_log, *popt)
    fig, ax = _basic(spec, len(df), min_height=64)
    ax.scatter(dose, response, s=22, alpha=.68, color=PALETTE["blue"],
               edgecolor="white", linewidth=.3, zorder=4)
    ax.plot(10 ** grid_log, grid_y, color=PALETTE["orange"], lw=1.25,
            label="4PL fit")
    ax.axvline(ic50, color=PALETTE["grey"], lw=.8, ls="--")
    ax.axhline(bottom, color=PALETTE["light_grey"], lw=.6, ls=":")
    ax.axhline(top, color=PALETTE["light_grey"], lw=.6, ls=":")
    ax.set_xscale("log")
    ax.set(xlabel="Dose (log scale)", ylabel="Response (unit)")
    _note(ax, f"IC50 = {ic50:.3g}", loc="lower right")
    ax.legend(loc="upper left", ncol=1, bbox_to_anchor=(0, 1.03))
    perr = np.sqrt(np.maximum(np.diag(pcov), 0))
    stats = {**info, "bottom": _f(bottom), "top": _f(top),
             "log10_ic50": _f(log_ic50), "ic50": _f(ic50), "hill": _f(hill),
             "parameter_se": [_f(v) for v in perr],
             "equation": "bottom + (top-bottom)/(1+exp(-hill*(log10(dose)-log10(IC50))))"}
    return fig, df, stats


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def draw(spec, df=None):
    """Draw chart 046-090 and return ``(fig, source_df, required_text, stats)``."""
    if not 46 <= spec.number <= 90:
        raise ValueError(f"chart_extra_a cannot draw chart {spec.number}")
    demo = df is None
    rng = np.random.default_rng(20261205 + spec.number)
    if demo:
        data = _demo(spec, rng)
    else:
        if not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df)
        data = df

    n = spec.number
    if n in (46, 47, 48, 49, 50, 52, 53, 56, 82):
        fig, source, stats = _value_group(spec, data, rng)
    elif n == 51:
        fig, source, stats = _ridge(spec, data)
    elif n == 54:
        fig, source, stats = _paired_delta(spec, data)
    elif n == 55:
        fig, source, stats = _interaction(spec, data)
    elif n == 57:
        fig, source, stats = _bland_altman(spec, data)
    elif n in (58, 59):
        fig, source, stats = _probability_plot(spec, data)
    elif n == 60:
        fig, source, stats = _lag(spec, data)
    elif n in (61, 62):
        fig, source, stats = _autocorrelation(spec, data)
    elif n in (63, 64, 65, 66):
        fig, source, stats = _trend_fit(spec, data)
    elif n == 67:
        fig, source, stats = _density_2d(spec, data)
    elif n == 68:
        fig, source, stats = _hexbin(spec, data)
    elif n in (69, 70):
        fig, source, stats = _marginal(spec, data)
    elif n == 71:
        fig, source, stats = _bubble(spec, data)
    elif n == 72:
        fig, source, stats = _facet(spec, data)
    elif n == 73:
        fig, source, stats = _slope(spec, data)
    elif n == 74:
        fig, source, stats = _bump(spec, data)
    elif n == 75:
        fig, source, stats = _area(spec, data)
    elif n == 76:
        fig, source, stats = _stacked_area(spec, data)
    elif n == 77:
        fig, source, stats = _event_raster(spec, data)
    elif n == 78:
        fig, source, stats = _prediction_band(spec, data)
    elif n == 79:
        fig, source, stats = _x_errorbar(spec, data)
    elif n == 80:
        fig, source, stats = _normalized_change(spec, data, rng)
    elif n == 81:
        fig, source, stats = _facet_hist(spec, data)
    elif n == 83:
        fig, source, stats = _log_hist(spec, data)
    elif n == 84:
        fig, source, stats = _ecdf_difference(spec, data)
    elif n == 85:
        fig, source, stats = _quantile_compare(spec, data)
    elif n in (86, 87):
        fig, source, stats = _diagnostic_residuals(spec, data)
    elif n == 88:
        fig, source, stats = _correlation_lollipop(spec, data)
    elif n == 89:
        fig, source, stats = _added_variable(spec, data)
    elif n == 90:
        fig, source, stats = _four_parameter(spec, data)
    else:  # pragma: no cover - guarded by range and explicit dispatch
        raise ValueError(f"No renderer for chart {n}")

    stats = {"demo": demo, **stats}
    style_all(fig, kind=spec.kind, grid="y")
    _reserve_figure_edges(fig, top_pt=24 if n in {55, 56, 57, 66, 76, 78, 90} else 14,
                          bottom_pt=22 if n in {69, 70, 81} else 20)
    # Restore grid direction for horizontal quantitative charts.
    if n in (73, 74, 77, 82, 88):
        for ax in fig.axes:
            if hasattr(ax, "xaxis") and ax.get_xlabel():
                ax.grid(axis="x", color="#E6E9ED", linewidth=.45, zorder=0)
                ax.grid(axis="y", visible=False)
    if demo:
        _mark_demo(fig)
    labels = []
    for ax in fig.axes:
        if not hasattr(ax, "get_xlabel"):
            continue
        for label in (ax.get_xlabel(), ax.get_ylabel()):
            label = str(label or "").strip()
            if label and "\n" not in label and label not in labels:
                labels.append(label)
    required_text = tuple(labels)
    return fig, source, required_text, stats
