# General Plot Recipes

Use these as starting structures, not rigid templates. Import `nature_style.py`, inspect the actual data, and adapt encodings to the scientific question.

## Common setup

```python
from nature_style import (
    PALETTE, GROUP_COLORS, resolve_size, new_axes, style_axis,
    read_table, save_figure, SizeSpec,
)

df = read_table("measurements.csv")
size = resolve_size("auto", n_sources=df["group"].nunique(), n_items=len(df))
fig, ax = new_axes(size)
# draw marks...
style_axis(ax, grid="y")
save_figure(
    fig, "output/figure_name", size,
    source_data=df, inputs=["measurements.csv"],
    filters={"rows": len(df)}, required_text=["Axis label"],
)
```

For a non-Nature journal or slide, use `resolve_size(venue="standard")` (balanced 82–105 mm single panels, 183 mm double) or construct `SizeSpec(width_mm, height_mm, "custom")` explicitly. Use `venue="nature"` for 89/183 mm columns. `save_figure()` applies `refine_figure_aspect()` before export: same-unit coordinates and square matrices use equal aspect, while ordination axes remain independently scaled. `save_figure(..., source_data=df, code=Path(__file__), data_dictionary=...)` now writes XLSX in addition to PDF/SVG/PNG/TSV/manifest; pass `excel=False` only for legacy automation that deliberately does not need a workbook.

## Registry CLI and complete delivery

```bash
python scripts/plot_chart.py --chart 053 --data measurements.xlsx \
  --mapping-json '{"group":"treatment","value":"response"}' \
  --output-dir figures/mean_ci
```

For Python:

```python
from chart_runtime import render_chart

result = render_chart(
    "053", df,
    mapping={"group": "treatment", "value": "response"},
    output_dir="figures/mean_ci",
    caption="Treatment response; points show independent replicates.",
)
print(result["prefix"])
```

The renderer validates required columns and returns the exact plotted table. The output prefix includes `.xlsx`, `.py`, `.pdf`, `.svg`, `.png`, `.source.tsv` and `.manifest.json`. For custom analyses, preserve the analysis script and pass it as `code`; do not replace it with a generated wrapper that cannot reproduce the statistical transformation.

## Scatter with group colors

Use for continuous relationships. Add alpha for overplotting and a fit only when the model is stated.

```python
for group, sub in df.groupby("group", sort=False):
    ax.scatter(sub["x"], sub["y"], s=16, alpha=0.65,
               edgecolor="white", linewidth=0.3, label=group)
ax.set_xlabel("X (unit)"); ax.set_ylabel("Y (unit)")
style_axis(ax); ax.legend(frameon=False)
```

Consider density contours or 2D histograms when points overlap heavily. Do not infer causality from a regression line.

## Grouped distribution with raw points

```python
import numpy as np
rng = np.random.default_rng(42)
groups = list(df["group"].unique())
data = [df.loc[df.group == g, "value"].dropna().to_numpy() for g in groups]
positions = np.arange(len(groups))
ax.boxplot(data, positions=positions, widths=0.38, showfliers=False,
           patch_artist=True, boxprops={"facecolor": "white"},
           medianprops={"color": PALETTE["ink"]})
for i, vals in enumerate(data):
    x = i + rng.uniform(-0.16, 0.16, len(vals))
    ax.scatter(x, vals, s=4, alpha=0.25, edgecolors="none", rasterized=True)
ax.set_xticks(positions, groups); ax.set_ylabel("Value (unit)")
style_axis(ax, grid="y")
```

For paired observations, connect each pair instead of using independent jitter. For n<5, show points and avoid violin.

## Mean and confidence interval over dose/time

```python
summary = df.groupby("dose").agg(mean=("response", "mean"), sd=("response", "sd"),
                                 n=("response", "size")).reset_index()
# Replace SD with a model-based CI when appropriate; label it.
summary["err"] = summary.sd / np.sqrt(summary.n) * 1.96
ax.errorbar(summary.dose, summary["mean"], yerr=summary.err,
            marker="o", ms=4, lw=1.0, capsize=2.5, color=PALETTE["blue"])
ax.set_xlabel("Dose"); ax.set_ylabel("Response (mean ± approximate 95% CI)")
style_axis(ax, grid="y")
```

Keep actual observations when n is small. Do not extrapolate beyond tested x values.

## Horizontal ranking / forest plot

```python
d = df.sort_values("effect")
y = np.arange(len(d))
ax.hlines(y, d["low"], d["high"], color=PALETTE["light_blue"], lw=1.0)
ax.scatter(d["effect"], y, s=20, color=PALETTE["blue"], zorder=3)
ax.axvline(0, color=PALETTE["grey"], lw=0.6)
ax.set_yticks(y, d["label"]); ax.set_xlabel("Effect (95% CI)")
style_axis(ax, grid="x")
```

Use a reference line at the null value, which may be 1 for odds/hazard ratios on a log scale. Log axes must be labeled.

## Correlation matrix heatmap

Use only after choosing scaling and correlation method. Cluster order must be reported. Mask the redundant upper triangle only when it does not hide asymmetric information.

```python
corr = df.select_dtypes("number").corr(method="spearman")
im = ax.imshow(corr, vmin=-1, vmax=1, cmap="RdBu_r")
ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
ax.set_yticks(range(len(corr)), corr.index)
fig.colorbar(im, ax=ax, fraction=0.03, label="Spearman ρ")
```

For large matrices, suppress row labels or use an inset/supplementary version. Do not infer causal modules from clustering alone.

## Generic heatmap with sample/row annotations

Required metadata: row values, column values, normalization, color scale and ordering. Use `seaborn.heatmap` or matplotlib directly; keep colorbar and annotation tracks aligned. Never recover a heatmap matrix from an old PDF.

## Time series / spectra

```python
for sample, sub in df.groupby("sample"):
    ax.plot(sub["time"], sub["signal"], lw=0.8, label=sample)
ax.set_xlabel("Time (unit)"); ax.set_ylabel("Signal (unit)")
style_axis(ax, grid="y")
```

For many traces, use small multiples or a heatmap. Offset spectra only with a labeled scale bar and consistent spacing.

## ROC / precision–recall

Use real out-of-fold or external scores. Plot the no-skill baseline: 0.5 for ROC, prevalence for PR. Report AUC and n. Do not smooth away threshold behavior or reconstruct curves from AUC alone.

## UpSet for many sets

When there are >3 sets, use the standard three-panel layout: intersection-size bars above the membership matrix, set-size bars to the left, and connected dots for each exact combination. Columns are disjoint observed membership regions, not all pairwise overlaps; state whether zero-count combinations and intersections below a threshold are omitted. Set-size totals must reconcile with the underlying sets, and an `A&B` count table must state whether it means exact A-only-with-B or inclusive A∩B. Do not force a 4-circle Venn.

```python
from plot_upset import intersections_from_sets, draw_upset
rows, sizes = intersections_from_sets(sets_dict, min_count=1)
fig, source_df, filters = draw_upset(
    rows, sizes, max_intersections=12, width_mm=183, height_mm=105)
```

CLI: `python plot_upset.py input.tsv output_prefix --max-intersections 12 --height 105`.

## Maps and spatial images

Preserve coordinates and aspect ratio. Add a scale bar, north arrow when relevant, and a color scale. Mark missing regions separately from zero. Use normalized rates for choropleth comparisons.

## Network

Use node size for one quantitative variable only, edge width for confidence/weight, and color for module/type. State the layout algorithm and threshold. If labels collide, filter/aggregate rather than shrinking text below 5 pt.

## Mechanism / workflow schematic

Prefer editable SVG shapes in matplotlib, Illustrator, PowerPoint or vector drawing tools. Use dashed arrows for hypotheses, solid arrows for measured/established steps, and separate compartments. Save PDF/SVG with text unoutlined.

## When no recipe fits

Implement a dedicated figure with the same export contract. Do not force the data into PCA, boxplots or enrichment templates. Record the new input schema in the skill only if it will be reused.
