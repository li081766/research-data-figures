# Personal Scientific Visual Design System

This is Jiali's restrained scientific style: white background, dark ink, muted blues with orange/green/purple supports, direct labels where practical, and no decorative dashboard chrome.

For the separate dark-blue PowerPoint work-report style, see `personal-ppt.md`.

## Typography

Default: **Arial** for Latin text and **PingFang SC** for Chinese when a Chinese label is necessary. Prefer English labels for manuscript figures.

| Element | Size |
|---|---:|
| Axis tick labels (x/y, major/minor) | **8 pt** |
| X/Y axis titles | **10 pt** |
| Legend title | **10 pt** |
| Legend item text | **8 pt** |
| Figure/axes title when used | **12 pt** |
| Panel letter | 10–12 pt bold |
| Data annotations / small labels | 8 pt when space permits; never below 5 pt |
| Small footnote | ≥5.5 pt; avoid below 5 pt |

These are physical PDF points at final figure size. Do not shrink tick/axis text below these values merely to fit; enlarge the canvas, shorten labels, wrap text semantically, or split the figure. Figure titles inside axes are usually omitted in manuscript figures because captions carry the title; when a title is present, use 12 pt.

### Canvas sizing v2

Use `resolve_size(venue="standard")` for reports, slides and the gallery: **82–105 mm** for one panel and **183 mm** for two or more columns. Use `venue="nature"` (or `FIGURE_VENUE=nature`) for journal columns: **89 mm** and **183 mm**. The full-page ceiling is **183 × 247 mm**, not a default target. Estimate height from row count, facet rows/columns, wrapped labels, colorbars and legends. A 20-row horizontal chart may need roughly 130–160 mm; a 3 × 2 facet grid usually needs at least 100–120 mm. Never use `bbox_inches="tight"` to conceal overflow because it changes physical output dimensions.

### Panel aspect and equal-scale rule

Do not stretch every chart to the column width. `refine_figure_aspect()` measures the drawn axes and, for a single coordinate panel, trims excess width toward a content-appropriate axes ratio (roughly 1.2–1.45, matrix ratio, or 1 for same-unit coordinates). Multi-panel figures and genuinely horizontal layouts (forests with numeric tables, workflows, timelines, oncoprints, genomic tracks, calendars, networks) retain their required width.

Use equal data aspect only when x and y share meaning/units: lag plots, spatial coordinates, method/method or effect A/B comparisons, ROC/PR/calibration and other 0–1 rate spaces, and square correlation/distance/confusion cells. **Do not** equalize PC1 vs PC2, PCoA axes, NMDS axes, UMAP1 vs UMAP2, volcano/logFC vs −log10P, time vs value, or genomic position vs value; those are different quantities and should use data-driven limits with a balanced panel rather than a forced square.

### Automatic frame rule

| Frame | Chart types | Treatment |
|---|---|---|
| `full` | scatter, regression, PCA/ordination, volcano, ROC/PR, calibration, survival, response surface/contour, spatial coordinate scatter, ternary | show all four spines; ticks may point outward |
| `open` | histogram, density/ECDF, box/violin/jitter, paired lines, dose/time series, counts, lollipop/forest, enrichment, spectra, genomic tracks | show left and bottom only; hide top/right |
| `none` | network/tree, maps, microscopy/images, Venn, schematic/workflow/Sankey, polar/radar | hide spines and tick marks; retain category labels where needed (for example UpSet matrix rows) |

Call `style_axis(ax, kind="scatter")` or `apply_frame(ax, "full")`. If no kind is supplied, the safe default is `open`. Do not mechanically apply a full box to every plot or remove category labels with `none`.

At 89 mm width, do not use long full-sentence titles inside axes. Shorten labels while preserving units. Wrap long pathway terms at semantic boundaries and allocate enough left margin.

## Color

Use `scripts/palettes.py` as the single registry, adapted from `palettes.js`.

### Categorical

Default `nature` order: `#DD7733`, `#4477BB`, `#88DDBB`, `#BB5544`, `#556677`, `#006633`, `#0077BB`, `#EE7733`, `#009988`, `#CC3311`, `#33AA66`, `#3399CC`, `#FF9944`, `#44BBAA`, `#DD5544`, `#117744`, `#2255AA`, `#CC8833`, `#66CC99`, `#AA66CC`.

Alternatives: `science`, `cell`, `pnas`, `teal`, `vivid`, `classic`, `gray`, `pastel`. Same group = same color across panels; use marker/line style as a second channel for grayscale.

### Sequential and diverging

- Continuous magnitude: `viridis` (default for matrices/heatmaps), `magma`, `cividis`, `blues`, `greens`, `reds`, `oranges`, `purples`, `ylgnbu`, or registered single-hue ramps.
- True center only: `div_RdBu`, `div_BrBG`, `div_PRGn`, `div_PuOr`, `div_RdYlBu`, `div_RdYlGn`, `div_Spectral`, etc. `_r` reverses a ramp; `bwr` aliases reversed RdBu.
- Never use categorical journal colors as a heatmap ramp. Never use a white-centered diverging scale without a meaningful midpoint.
- Light ends of sequential ramps are for fills, not strokes or text. Never use turbo/rainbow as the default for quantitative encoding.
- Do not encode both count and significance by size and color unless both legends are needed and readable.
- Check contrast and grayscale conversion for important distinctions.

## Axes and grids

- Apply the automatic frame rule above: full frame for coordinate-plane plots, left/bottom only for statistical axes, and no axis frame for diagrams/images/networks.
- Axis line 0.6 pt; ticks 0.5 pt width, 2.2 pt length.
- Grid only when it helps read values: light grey `#E6E9ED`, 0.45 pt, behind marks.
- Use zero reference lines for log fold change and differences, but not a heavy line through labels.
- Include units in axis labels; for log axes state the base.
- Do not truncate a bar axis to exaggerate differences. For point/line axes, choose limits from data and annotate any break.
- Avoid dual y axes unless two different quantities share a genuine axis and the mapping is unambiguous.

## Marks

- Points: 12–22 pt² for small groups; smaller with alpha for dense data.
- Lines: 0.8–1.2 pt; error bars 0.5–0.7 pt with small caps.
- Boxplots: white fill, thin colored/dark outline, visible median; show raw points whenever feasible.
- Violins require enough data; do not use them for n=3.
- Lollipop stems should be lighter than their endpoint; value labels sit outside the marker.
- Rasterize only dense scatter/heatmap image layers at ≥600 dpi; keep text and axes vector.

## Layout

- Use constrained layout or explicit gridspec; after final draw, verify actual plot areas and labels.
- Minimum gap between panels generally 2–4 mm; reserve space for long labels and colorbars.
- Align shared axes, units and panel letters. Panel letters sit outside the plotting area at a consistent anchor.
- At single-column width, prefer one panel or a compact vertical stack. At double-column width, avoid shrinking 6 independent panels into unreadable text.
- Full-page height 247 mm is a maximum canvas, not a requirement to fill.
- For multi-panel figures, run the render-time alignment gate for comparable panels at 1.5 pt tolerance. Intentional unequal widths/free-position insets need a recorded exemption.

## Legends and annotations

- Prefer direct labels for a few series; otherwise use a compact legend without a frame.
- State n, error-bar definition and statistical test in the caption or a small footnote.
- Significance notation: exact adjusted P where possible; `ns` only when needed. Never use stars without a threshold/test definition.
- Do not use opaque white boxes to hide collisions. Fix the layout instead.
- Annotations must point to the correct mark and not cross unrelated data.

## Captions

A useful caption has:

1. one sentence stating the comparison and main result;
2. panel-by-panel explanation;
3. sample size, replicates and statistical unit;
4. error bars/CI and test/multiple-testing correction;
5. thresholds, normalization and any abbreviations.

Do not interpret correlation as causation or internal cross-validation as external generalization.
