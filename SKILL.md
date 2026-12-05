---
name: research-data-figures
description: Prepare scientific data and create 216 reproducible chart examples with Python, Excel and editable PDF/SVG/PNG. Use for data QC, plotting, visualization, manuscript figures and figure optimization; not dashboards or fabricated data.
---

# research-data-figures

Use this general scientific data-preparation and visualization skill for tabular QC, exploratory analysis, statistical graphics, multivariate data, maps and spatial data, networks, time series, signals, images, 3D scientific data, conceptual schematics, and multi-panel figures across research domains.

Also load `nature-figure` when available for a manuscript figure, journal-specific compliance, or the official collision/alignment/PDF audit scripts. This skill owns data contracts, chart choice, the visual system, reusable code and cross-domain workflow. Export and data-QC tools do not require `nature-figure`; only optional collision and panel-alignment audits do.

## Start with the scientific question

Before coding, identify:

1. **Claim**: What should the viewer learn? If unclear, summarize the data and propose 2–3 honest visual questions rather than making a decorative figure.
2. **Data structure**: rows/columns, sample unit, replicate unit, missingness, time/space coordinates, groups, denominators, uncertainty and source.
3. **Audience and destination**: exploratory notebook, lab meeting, report, slides, poster or journal. Use the requested venue; otherwise default to a publication-style static figure.
4. **Evidence limits**: observational vs causal, independent replicates vs repeated measures, raw vs adjusted P values, multiple testing, class imbalance, and whether a predictive score is internally or externally validated.

Never invent values, error bars, images, coordinates or missing matrices. If source data are absent, provide a clearly labelled template/interface or optimize only visual grammar; do not present synthetic smoke tests as scientific results.

## Choose the encoding by relationship

Read `references/chart-selection.md` for the full decision table. Defaults:

| Scientific question | First choices | Avoid unless justified |
|---|---|---|
| Distribution / skew / outliers | histogram, density, beeswarm/jitter + box or violin | bar-only means, truncated axes that hide spread |
| Comparison across groups | point + interval, box + raw points, paired slope | dynamite bars and unsupported significance stars |
| Dose response / trend | line + points + CI, dose-response curve | unrelated categorical colors for ordered doses |
| Correlation / association | scatter + marginal density, regression with CI | overplotting without alpha/density; causal wording |
| Many variables / samples | PCA/UMAP, heatmap with clustering, pair plot | 3D PCA, unreadable labeled heatmap |
| Composition | stacked proportion, waffle, small multiples | pie charts with many categories |
| Ranking / contribution | horizontal dot/lollipop, grouped dots | dense bars with redundant color/size |
| Flow / overlap / sets | UpSet for many sets; Venn only for 2–3 | Venn with 4+ sets or unclear set definitions |
| Uncertainty / model performance | CI bands, forest plot, calibration and reliability plots | SD vs SE vs CI confusion |
| Spatial / geographic | choropleth only for normalized rates; point maps; scale bar | raw counts by area without denominator |
| Network / relationships | node-link with layout legend, edge encoding | hairball with unlabeled dense edges |
| Spectra / signals | aligned line traces, heatmap for many traces | offset traces without a scale indicator |
| Images / spatial fields | raw image + scale bar + quantification | decorative filters or cropping that misleads |
| Conceptual / workflow | vector schematic with clear regions and arrows | unsupported or invented mechanisms |

One figure should answer one question. Panels must have different inferential roles, not merely repeat the same metric.

## Workflow

1. **Prepare and audit data before plotting.** Read `references/data-preparation.md`; inspect columns, units, one-row entity, replicate unit, missingness, duplicate keys, denominators and exclusions. For a new or ambiguous table, run `scripts/prep_data.py audit` and complete the data dictionary. Preserve the immutable input and record every filter. Never delete outliers or rule-violating rows automatically.
2. **Write a compact figure contract** in your reasoning or a short comment: claim, panel roles, variables, statistical unit, effect/uncertainty, sample size, output size and format. Ask one concise question only if ambiguity would change the conclusion or data semantics.
3. **Choose chart and layout.** Prefer the simplest encoding that exposes the full distribution and uncertainty. Use one hero panel if needed; align comparable axes. Do not force a card grid or dashboard layout onto a scientific figure.
4. **Use the shared visual system.** Read `references/design-system.md` for typography, palette, spacing and panel labels. Import `scripts/nature_style.py` for exact sizes and export helpers. For non-Nature venues, pass the requested width in mm instead of forcing Nature dimensions.
5. **Compute statistics correctly.** Read `references/statistics-in-figures.md` before adding error bars, P values, fits, normalization or classification metrics. Show sample size and uncertainty definition in the caption or figure note.
6. **Implement deterministically.** Keep data preparation, computation and plotting separable. Use fixed seeds only for jitter/permutation, never to alter observations. Keep source tables, exclusion lists and plotting code.
7. **Export once at final physical size.** Use `save_figure()` or the export contract below. Do not use `bbox_inches='tight'` when journal column width matters.
8. **Audit and inspect.** Run text/font audit, collision audit when optional `nature-figure` scripts are available, panel alignment when applicable, and view every panel at final size. Check overflow, clipped labels, unreadable text, overplotting, color meaning, axis units and caption-data agreement.
9. **Deliver reproducibly.** For every figure or coherent figure set provide **processed `.xlsx`** (sheets `plotted_data`, `data_dictionary`, `figure_metadata`), runnable Python source, **PDF + SVG + 600 dpi PNG**, `.source.tsv`, manifest, data-preparation report and a concise caption. State filters, statistics and unresolved limitations. The Python entry must read the delivered data or document the exact canonical input columns; never hand over an isolated screenshot or an unrun code fragment.

## Typography and frame contract

At final physical size: **8 pt** for x/y tick labels, **10 pt** for axis titles and legend titles, **8 pt** for legend item text, and **12 pt** for a figure/axes title when one is used. Do not shrink text to solve collisions; shorten labels, wrap semantically, enlarge the canvas or split the figure.

Select the frame from chart grammar:

- `full` for coordinate-plane graphics such as scatter/regression, PCA, volcano, ROC/PR, calibration, survival, contours and spatial-coordinate plots;
- `open` (left + bottom only) for histograms, distributions, box/jitter, paired lines, dose/time series, counts, forest/lollipop, spectra and genomic tracks;
- `none` for network/tree/map/image/Venn/workflow/Sankey/polar layouts, while retaining meaningful category labels.

Use `style_axis(ax, kind="scatter")` or `apply_frame(ax, "full")`. The default when no kind is known is `open`.

## Size and export contract

Choose the venue before selecting width:

- **standard/gallery default**: single panel **82–105 mm**, selected from axes height and chart semantics; double or multi-panel **183 mm**;
- **Nature submission mode** (`venue="nature"` or `FIGURE_VENUE=nature`): single column **89 mm**, double column **183 mm**, full page **183 × 247 mm**;
- **panel ratio follows meaning**: a single coordinate panel generally keeps axes width/height around 1.2–1.45 rather than stretching to a letterbox. Same-quantity axes (lag plots, spatial coordinates, effect A/B, ROC/PR and other 0–1 rate curves) use equal data aspect; correlation/distance/confusion matrices keep square cells. PC1/PC2 and UMAP1/UMAP2 are different latent axes and are **not** forced to equal units;
- height is content-driven: `resolve_size()` counts categories/rows, facet rows/columns, long labels, colorbars and legends; tall categorical figures may use up to 247 mm, and dense matrices/supplementary figures may use a full page;
- explicit user height is an override, not a request to compress labels. Do not silently crop or shrink below the typography contract;
- for PowerPoint, use the requested slide size; the optional personal dark style is in `references/personal-ppt.md`;
- PNG **600 dpi** for line art/combination figures; photos may use 300 dpi when journal permits.

Editable text is mandatory unless the user explicitly asks for outlined text:

```python
mpl.rcParams.update({
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "pdf.use14corefonts": False,
    "text.usetex": False,
})
```

Embed fonts, keep text as text, and do not convert labels to paths. Dense points/raster images may be rasterized inside a vector figure while axes, labels and annotations remain vector/editable. Verify with PDF text extraction and font inspection; do not claim Adobe Illustrator was tested unless it was actually opened.

## Reusable tools

`scripts/prep_data.py` provides read-only tabular audit, column profiles, data-dictionary skeleton, rule checks, affected-row reports, input hashing and conservative optional cleaning. Start with `audit`; use `clean` only after deciding which explicit operations are appropriate.

`scripts/palettes.py` provides `get_palette()`, `group_color()`, `resolve()`, `ramp_of()`, `sample()` and `cmap()` with categorical/sequential/diverging semantics and `_r` reversal. `scripts/nature_style.py` provides `SizeSpec`, `resolve_size()`, `new_axes()`, `style_axis()`, `apply_frame()`, `apply_typography()`, robust table reading, input hashing, `save_figure()` and PDF text/font audit. `save_figure()` reasserts the 8/10/12 pt hierarchy after legends are created.

`scripts/plot_upset.py` draws a standard three-panel UpSet: intersection-size bars, set-size bars and a connected membership matrix. It accepts gene×set memberships, `set,gene` long tables, or disjoint `sets,count` tables. Use `demo=True` only for synthetic gallery data.

`scripts/chart_catalog.py` is the stable registry for **216 chart examples** (001–216), including data contracts and renderer IDs. Use `python scripts/plot_chart.py --list` to discover types. Charts **046–216** accept mapped real tables directly through the CLI; the original **001–045** entries are deterministic DEMO gallery generators and need a small task-specific adapter (or a data-driven equivalent such as 049 instead of 003) for real data. For registry-driven charts 046–216, run:

```bash
python scripts/plot_chart.py --chart 046 --data my_data.xlsx \
  --mapping-json '{"group":"treatment","value":"response"}' \
  --output-dir figures/my_chart
```

Canonical names shown by `--list` are mapped to the user's columns. Missing required columns raise an explicit error; rows are not dropped implicitly. Chart-specific statistical transformations remain the agent's responsibility: verify units, replicate structure, uncertainty and thresholds before rendering. For special inputs (trees, images, matrices, composite figures), write a small task-specific adapter using the shared helpers rather than forcing an inappropriate flat table.

The 216-example DEMO gallery is reproducible through `generate_chart_gallery.py` (001–032), `generate_chart_gallery_extensions.py` (033–042), `generate_chart_gallery_more.py` (043–045), `generate_charts_extra.py` (046–216), then `build_gallery_index.py`. Use `START=046 END=090` ranges or `ONLY=046,051` for partial runs. Validate all artifacts with `python scripts/validate_gallery.py`.

Load references only when needed:

- `references/data-preparation.md` for input contracts, QC, exclusions, data dictionaries and leakage-safe splits.
- `references/chart-selection.md` for choosing a chart from the data relationship.
- `references/chart-recipes.md` for general plotting structures.
- `references/design-system.md` for typography, color, spacing and layout.
- `references/statistics-in-figures.md` for uncertainty and statistical encoding.
- `references/export-illustrator.md` for PDF/SVG editability and export troubleshooting.
- `references/chart-gallery.md` for 216 visual examples in 17 task-based browsing collections, with data contracts, PNG/PDF/SVG, XLSX, Python and source data. Open `gallery/index.html` for searchable previews and `gallery/plotly.html` for offline interactive inspection of plotted source tables.
- `references/rna-seq-legacy.md` for optional RNA-seq recipes.
- `references/personal-ppt.md` only when that personal dark slide style is explicitly requested.

From a source checkout:

```bash
python -m pip install -r requirements.txt
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
python scripts/prep_data.py audit data.tsv --output-dir qc --config rules.json
```

For optional Nature collision/alignment audits, separately install `nature-figure` and set `NATURE_FIGURE_SCRIPTS` to its scripts directory.

For each new dataset, choose the encoding from its variables and scientific question. Use shared helpers or write a small task-specific module; do not distort data to fit an existing chart template. Add a reusable command only after its input contract is stable.

## Output contract

For each figure or coherent figure set, deliver:

- `.xlsx` with `plotted_data`, `input_data` (when the pre-plotting input differs), `data_dictionary` and `figure_metadata` sheets; this is the processed data workbook, not a renamed original file;
- reproducible Python source (`.py`) by default; R may accompany it only when the user explicitly requires R;
- `.pdf`, `.svg` and **600 dpi `.png`**;
- `.source.tsv` containing values actually plotted, including group and uncertainty columns;
- `.manifest.json` with dimensions, input SHA-256, row counts, column mapping, filters, statistics and font audit;
- a short caption: title-like first sentence, panel roles, n and replicate unit, statistics/error definition, thresholds and data availability;
- data-preparation/exclusion report when source data required nontrivial filtering.

Verify that the Excel `plotted_data` sheet and `.source.tsv` agree, compile the delivered Python entry, and execute representative entries in a fresh process; for a release gallery, run `python scripts/replay_gallery.py` across all registry entries. Preserve `.input.tsv`/`input_data` when the plotted table is derived. A precomputed-source replay must not be presented as recomputing statistics. Do not deliver a zip of unexplained files. Link the main PDF/PNG, Excel and Python, and summarize dimensions, statistical choices and missing source data.

## Avoid

- AI-template look: card grids, KPI walls, decorative stripes, redundant icons and gratuitous gradients.
- Rainbow/jet colormaps, equal-weight dual axes, 3D bar charts, pie charts with many slices and chartjunk.
- Truncated axes without explicit indication, hidden outliers, unexplained top-N selection, or using adjusted and raw P values interchangeably.
- Automatic deletion of outliers, rule violations, missing values or inconvenient samples.
- Claiming causality, mechanism, clinical validity or external generalization from an observational/internal CV plot.
- Switching plotting languages mid-task, installing heavy dependencies without need, or modifying original data/scripts in place.
