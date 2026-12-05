# Chart Selection Across Scientific Domains

Choose the relationship first and the chart type second. A chart is appropriate only when its marks match the data type and the statistical unit.

## 1. One variable

| Data | Recommended | Notes |
|---|---|---|
| Continuous | histogram, KDE + rug, ECDF | Show n and bin/bandwidth choice; avoid KDE alone when n is small |
| Discrete counts | dot plot, lollipop, bar with explicit denominator | Show zeros and ordering |
| Categorical proportions | horizontal stacked bar, waffle | Limit categories; combine only with a documented “other” rule |
| Genes/features ranked by score | ranked dot/lollipop, volcano for effect + significance | Do not use a bar for thousands of features |
| Images / matrices | image with color scale and scale bar | Preserve orientation and bit-depth meaning |

## 2. Two or more groups

- **Small n per group**: show every point; use median/IQR or mean/CI only as summaries.
- **Large n**: jitter + box/violin, ECDF, quantile plots or density; do not hide all raw data.
- **Paired/repeated measures**: paired lines or within-pair differences, not unpaired boxes alone.
- **Factorial design**: interaction plot or small multiples; encode factors by position before color.
- **Counts with different denominators**: rates/proportions with denominator, not raw counts only.
- **Many groups**: sort by effect/median, use horizontal labels and consider small multiples.

Do not add significance brackets unless the test matches independence, pairing, distribution and multiplicity.

## 3. Relationships and models

- Two continuous variables: scatter + alpha; density contours when overplotted; regression line with CI only for a stated model.
- Volcano and Manhattan plots are specialized effect/significance and genomic-position views, not ordinary scatter substitutes. Control multiple testing and state the genomic build for real loci.
- Many variables: correlation heatmap, PCA/PCoA/UMAP, pairs plot. State scaling, distance, perplexity or neighborhood parameters. Radar charts require a common scale and only a few axes; do not use them for many correlated metrics.
- Multivariate trajectories: arrows or connected samples; do not imply temporal order unless real.
- Classification: ROC and PR curves with prevalence, confidence interval and held-out scheme. PR-AUC depends on prevalence.
- Calibration: reliability plot plus Brier score; discrimination and calibration answer different questions.
- Survival: Kaplan–Meier with number at risk, censoring marks and time unit; adjusted curves require a stated model.
- Clinical event trajectories: swimmer plot for individual follow-up and events; waterfall for per-patient change; decision curves only from validated predicted risks, with threshold range and net-benefit interpretation.
- Dose response: fit a documented model or show observed means with CI; do not extrapolate beyond tested doses.

## 4. Time, sequence and signals

- Few time series: line + points + CI band; align actual observation times.
- Many series: small multiples or heatmap; avoid spaghetti overlap.
- Periodic signals: phase-folded plot with period and reference epoch.
- Spectra/chromatograms: line traces, explicit offset only if labeled; shared x axis and units.
- Genomic tracks: aligned panels with coordinate convention, assembly and track scale.
- Event sequences: timeline/Gantt; not a continuous line when observations are discrete.

## 5. Composition, sets and flows

- 2–3 sets: Venn only when area approximation does not mislead; label counts.
- 4+ sets or complex intersections: UpSet matrix. A ternary plot is for three components summing to a whole, not for arbitrary three-set overlap.
- Part-to-whole with many categories: sorted horizontal bars or stacked proportions.
- Flow between stages: Sankey/alluvial only when quantities are conserved and links are legible.
- Pathway enrichment: dot plot of effect/gene ratio, significance and count; avoid redundant size+color encodings unless both are explained.

## 6. Maps and spatial data

- Choropleth: use normalized rates with a common denominator and projection appropriate to the region.
- Point maps: show sampling effort and avoid overplotting; use alpha, aggregation or inset.
- Spatial omics/microscopy: preserve tissue coordinates, orientation and scale bar; color by expression with a labeled scale.
- Uncertain boundaries or missing regions: mark no-data distinctly from zero.

## 7. Networks and high-dimensional relations

- Node-link diagrams need meaningful layout and legends for node size/color and edge width/type.
- Dense networks: filter by a predeclared threshold, aggregate modules, or use adjacency matrix/heatmap.
- Trees/phylogenies: explicit scale or “not to scale”; preserve topology and root/outgroup rationale.
- Causal graphs: arrows must represent assumptions or evidence, not correlation.

## 8. 3D, surfaces and volumes

- Use 3D only when the third dimension is spatial or genuinely necessary.
- Prefer multiple 2D slices, projections or contour maps for surfaces.
- For molecular structures: show representation, binding site, orientation and scale where meaningful; do not add decorative reflections.
- Volume rendering needs intensity transfer function and clipping information.

## 9. Mechanisms and workflows

- Use vector shapes and arrows with compartments, labels and causal vs sequential distinction.
- Separate measured evidence from proposed steps; mark hypothetical arrows.
- Do not use AI-generated images that invent molecular interactions, institutional logos or experimental outcomes.
- A graphical abstract should remain legible at column width and not duplicate every result.

## 10. Panels

Assign each panel a role:

1. sample/data overview and quality;
2. primary comparison or model;
3. effect size/uncertainty;
4. validation, sensitivity or mechanism;
5. supporting detail in Extended Data/Supplement.

Do not repeat the same result in bar, pie and table. Remove a panel if it does not change the reader's conclusion.

## 11. Use the 216-entry registry

`chart_catalog.py` and `references/chart-gallery.md` list every supported example with its canonical data contract. Run:

```bash
python scripts/plot_chart.py --list
```

Select by scientific relationship, then map the user's columns to the canonical names. Examples:

| Need | Candidate IDs / families | Minimum data idea |
|---|---|---|
| Raw distribution plus density | 046 raincloud, 047 violin, 051 ridgeline | `group,value`; enough observations for density |
| Agreement / model diagnostics | 057 Bland–Altman, 086–087 residuals, 126–134 classification | paired methods, predictions or scores with outcomes |
| Large matrices / clustering | 091–094, 165, 177 | samples × features or long `row,col,value` |
| Composition hierarchy | 108–114 | group/category/value or parent/child/value |
| Clinical time-to-event | 136–142 | time, event, group; patient intervals and event types |
| Sets and flows | 143–151 | set/member or source/target/value; exact intersection semantics |
| Omics-specific | 152–180 | effect/P values, genomic coordinates, enrichment or module scores |
| Time/signal/space/network | 181–206 | actual units, coordinates, edges or image scale |
| Composite and provenance | 207–216 | panel-specific tables with distinct roles |

Variants such as horizontal, faceted, normalized or annotated charts are counted separately only when they solve a different layout or statistical task. Do not generate a wall of near-duplicates for a real dataset: choose the one variant that makes the claim clearest.

For every selected chart, record sample unit, missing-value handling, aggregation, uncertainty definition, ordering rule, multiple-testing correction and whether validation is internal or external. A registry entry supplies a drawing grammar, not a universal statistical test.
