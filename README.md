# research-data-figures

**Data preparation first. Publication-quality scientific figures second.**

A portable, agent-ready skill and Python toolkit for auditing tabular scientific data and creating editable PDF/SVG/PNG figures. It is domain-general: experimental biology, clinical tables, omics, chemistry, environmental data, physical sciences and multivariate analysis.

> **DEMO notice:** the bundled gallery uses deterministic synthetic data only. Values, groups, maps and images demonstrate chart grammar, not scientific findings.

## Gallery · 216 charts by scientific task

[Interactive gallery (search/filter/lightbox)](gallery/index.html) · [Plotly data explorer](gallery/plotly.html) · [All-chart contact sheet](gallery/gallery_contact_sheet.jpg)

Choose a task category below, or open the interactive gallery to search all 216 charts and enlarge any figure. In the README, expand **All chart types** to browse every preview and download PDF/SVG/PNG, Excel, Python and the plotted TSV. `plotly.html` works offline: it inspects actual plotted source values with zoom/hover and SVG/PNG export, but is a generic data view rather than a statistical re-fit or an exact redraw of trees, images, maps and composites. Rebuilding that page requires optional `plotly`; viewing it does not.

> DEMO: all values, maps, images and workflows are synthetic for chart-grammar demonstration only.

### Browse by category

<table>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=distributions"><img src="gallery/01_distribution_histogram.png" alt="Distributions &amp; densities" width="330" loading="lazy"></a><br>
<b>01 · Distributions &amp; densities</b> <span style="color:#5b6672">(10)</span><br>
<sub>Histogram, ECDF, ridgeline, Q–Q/P–P and log-scale distributions.</sub><br>
<a href="gallery/index.html?collection=distributions">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=group_comparisons"><img src="gallery/03_comparison_jitter_box.png" alt="Group comparisons &amp; paired changes" width="330" loading="lazy"></a><br>
<b>02 · Group comparisons &amp; paired changes</b> <span style="color:#5b6672">(16)</span><br>
<sub>Box/violin/raincloud, raw points, means, deltas, dumbbells and repeated measures.</sub><br>
<a href="gallery/index.html?collection=group_comparisons">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=correlation_regression"><img src="gallery/06_correlation_scatter_regression.png" alt="Correlation, regression &amp; agreement" width="330" loading="lazy"></a><br>
<b>03 · Correlation, regression &amp; agreement</b> <span style="color:#5b6672">(17)</span><br>
<sub>Scatter fits, smooths, residual diagnostics, density, bubble and Bland–Altman.</sub><br>
<a href="gallery/index.html?collection=correlation_regression">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=dose_response"><img src="gallery/05_trend_dose_response.png" alt="Dose–response &amp; synergy" width="330" loading="lazy"></a><br>
<b>04 · Dose–response &amp; synergy</b> <span style="color:#5b6672">(3)</span><br>
<sub>Dose summaries, four-parameter curves and dose-matrix response surfaces.</sub><br>
<a href="gallery/index.html?collection=dose_response">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=multivariate_ordination"><img src="gallery/07_multivariate_correlation_heatmap.png" alt="Multivariate, matrices &amp; ordination" width="330" loading="lazy"></a><br>
<b>05 · Multivariate, matrices &amp; ordination</b> <span style="color:#5b6672">(18)</span><br>
<sub>Heatmaps, clustering, PCA/PCoA/NMDS/LDA, loadings, radar and parallel coordinates.</sub><br>
<a href="gallery/index.html?collection=multivariate_ordination">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=composition_ranking"><img src="gallery/11_composition_stacked_proportion.png" alt="Composition, ranking &amp; polar" width="330" loading="lazy"></a><br>
<b>06 · Composition, ranking &amp; polar</b> <span style="color:#5b6672">(21)</span><br>
<sub>Stacked proportions, treemap/sunburst, Likert, lollipop, slope, waterfall and Pareto.</sub><br>
<a href="gallery/index.html?collection=composition_ranking">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=uncertainty_estimates"><img src="gallery/14_uncertainty_forest_plot.png" alt="Effect estimates &amp; uncertainty" width="330" loading="lazy"></a><br>
<b>07 · Effect estimates &amp; uncertainty</b> <span style="color:#5b6672">(7)</span><br>
<sub>Forest plots, confidence/prediction bands, error bars, bullets and forest–heatmap composites.</sub><br>
<a href="gallery/index.html?collection=uncertainty_estimates">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=prediction_models"><img src="gallery/15_prediction_calibration.png" alt="Prediction, diagnostics &amp; explainability" width="330" loading="lazy"></a><br>
<b>08 · Prediction, diagnostics &amp; explainability</b> <span style="color:#5b6672">(16)</span><br>
<sub>ROC/PR, calibration, confusion, gains/lift, learning curves, thresholds and SHAP.</sub><br>
<a href="gallery/index.html?collection=prediction_models">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=survival_clinical"><img src="gallery/18_survival_kaplan_meier.png" alt="Survival, oncology &amp; clinical trajectories" width="330" loading="lazy"></a><br>
<b>09 · Survival, oncology &amp; clinical trajectories</b> <span style="color:#5b6672">(10)</span><br>
<sub>Kaplan–Meier, cumulative incidence, risk tables, Cox forest, swimmer, spider and waterfall.</sub><br>
<a href="gallery/index.html?collection=survival_clinical">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=sets_flows"><img src="gallery/19_sets_venn.png" alt="Sets, intersections &amp; flows" width="330" loading="lazy"></a><br>
<b>10 · Sets, intersections &amp; flows</b> <span style="color:#5b6672">(11)</span><br>
<sub>Venn/Euler/UpSet, membership matrices, Sankey/alluvial, parallel sets and chord diagrams.</sub><br>
<a href="gallery/index.html?collection=sets_flows">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=omics_genomics"><img src="gallery/24_signal_genomic_tracks.png" alt="Omics, single-cell &amp; genomics" width="330" loading="lazy"></a><br>
<b>11 · Omics, single-cell &amp; genomics</b> <span style="color:#5b6672">(22)</span><br>
<sub>Embeddings, oncoprint, CNV/coverage/ideogram/synteny, WGCNA, deconvolution and qPCR.</sub><br>
<a href="gallery/index.html?collection=omics_genomics">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=differential_enrichment"><img src="gallery/33_differential_volcano.png" alt="Differential signals &amp; enrichment" width="330" loading="lazy"></a><br>
<b>12 · Differential signals &amp; enrichment</b> <span style="color:#5b6672">(19)</span><br>
<sub>Volcano/MA/Manhattan/GWAS Q–Q, CRISPR screen, GSEA, enrichment dots/bars/networks/maps.</sub><br>
<a href="gallery/index.html?collection=differential_enrichment">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=time_signals"><img src="gallery/22_time_series_ci.png" alt="Time series, events &amp; signals" width="330" loading="lazy"></a><br>
<b>13 · Time series, events &amp; signals</b> <span style="color:#5b6672">(14)</span><br>
<sub>Trajectories, autocorrelation, calendar/Gantt/event sequences, spectra, chromatograms and spectrograms.</sub><br>
<a href="gallery/index.html?collection=time_signals">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=spatial_images"><img src="gallery/25_spatial_choropleth_schematic.png" alt="Spatial data, maps &amp; images" width="330" loading="lazy"></a><br>
<b>14 · Spatial data, maps &amp; images</b> <span style="color:#5b6672">(10)</span><br>
<sub>Coordinates, grids, vector fields, schematic maps, multichannel images, ROI and colocalization.</sub><br>
<a href="gallery/index.html?collection=spatial_images">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=networks_trees"><img src="gallery/26_network_node_link.png" alt="Networks, dendrograms &amp; trees" width="330" loading="lazy"></a><br>
<b>15 · Networks, dendrograms &amp; trees</b> <span style="color:#5b6672">(10)</span><br>
<sub>Modules, bipartite/directed networks, degree/centrality, dendrograms, phylogenies and circular trees.</sub><br>
<a href="gallery/index.html?collection=networks_trees">Browse category →</a>
</td>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=workflows_concepts"><img src="gallery/31_conceptual_workflow.png" alt="Workflows, study design &amp; concepts" width="330" loading="lazy"></a><br>
<b>16 · Workflows, study design &amp; concepts</b> <span style="color:#5b6672">(6)</span><br>
<sub>Decision trees, timelines, study design, mechanism schematics and data provenance.</sub><br>
<a href="gallery/index.html?collection=workflows_concepts">Browse category →</a>
</td>
</tr>
<tr>
<td width="50%" valign="top" style="padding:10px">
<a href="gallery/index.html?collection=multipanel_quality"><img src="gallery/32_multipanel_example.png" alt="Multipanel figures &amp; data quality" width="330" loading="lazy"></a><br>
<b>17 · Multipanel figures &amp; data quality</b> <span style="color:#5b6672">(6)</span><br>
<sub>Main/supplementary layouts, hero/inset and QC composites plus missingness patterns.</sub><br>
<a href="gallery/index.html?collection=multipanel_quality">Browse category →</a>
</td>
<td width="50%"></td>
</tr>
</table>

### All chart types

<details>
<summary><b>01 · Distributions &amp; densities — 10 charts. Histogram, ECDF, ridgeline, Q–Q/P–P and log-scale distributions.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/01_distribution_histogram.png"><img src="gallery/01_distribution_histogram.png" alt="Histogram + KDE + rug" width="250" loading="lazy"></a><br>
<b>001 · Histogram + KDE + rug</b><br>
<sub>Univariate distribution, skew and outliers.</sub><br>
<sub><a href="01_distribution_histogram.pdf">PDF</a> · <a href="01_distribution_histogram.svg">SVG</a> · <a href="01_distribution_histogram.png">PNG</a> · <a href="01_distribution_histogram.xlsx">Excel</a> · <a href="01_distribution_histogram.py">Python</a> · <a href="01_distribution_histogram.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/02_distribution_ecdf.png"><img src="gallery/02_distribution_ecdf.png" alt="ECDF" width="250" loading="lazy"></a><br>
<b>002 · ECDF</b><br>
<sub>Complete distributions without histogram bins.</sub><br>
<sub><a href="02_distribution_ecdf.pdf">PDF</a> · <a href="02_distribution_ecdf.svg">SVG</a> · <a href="02_distribution_ecdf.png">PNG</a> · <a href="02_distribution_ecdf.xlsx">Excel</a> · <a href="02_distribution_ecdf.py">Python</a> · <a href="02_distribution_ecdf.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/051_distribution_ridgeline.png"><img src="gallery/051_distribution_ridgeline.png" alt="Ridgeline densities" width="250" loading="lazy"></a><br>
<b>051 · Ridgeline densities</b><br>
<sub>Aligned densities across many groups.</sub><br>
<sub><a href="051_distribution_ridgeline.pdf">PDF</a> · <a href="051_distribution_ridgeline.svg">SVG</a> · <a href="051_distribution_ridgeline.png">PNG</a> · <a href="051_distribution_ridgeline.xlsx">Excel</a> · <a href="051_distribution_ridgeline.py">Python</a> · <a href="051_distribution_ridgeline.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/058_distribution_qq.png"><img src="gallery/058_distribution_qq.png" alt="Normal Q-Q plot" width="250" loading="lazy"></a><br>
<b>058 · Normal Q-Q plot</b><br>
<sub>Distributional assessment against theoretical quantiles.</sub><br>
<sub><a href="058_distribution_qq.pdf">PDF</a> · <a href="058_distribution_qq.svg">SVG</a> · <a href="058_distribution_qq.png">PNG</a> · <a href="058_distribution_qq.xlsx">Excel</a> · <a href="058_distribution_qq.py">Python</a> · <a href="058_distribution_qq.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/059_distribution_pp.png"><img src="gallery/059_distribution_pp.png" alt="P-P plot" width="250" loading="lazy"></a><br>
<b>059 · P-P plot</b><br>
<sub>Empirical versus theoretical cumulative probabilities.</sub><br>
<sub><a href="059_distribution_pp.pdf">PDF</a> · <a href="059_distribution_pp.svg">SVG</a> · <a href="059_distribution_pp.png">PNG</a> · <a href="059_distribution_pp.xlsx">Excel</a> · <a href="059_distribution_pp.py">Python</a> · <a href="059_distribution_pp.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/081_distribution_facet_histogram.png"><img src="gallery/081_distribution_facet_histogram.png" alt="Faceted histograms" width="250" loading="lazy"></a><br>
<b>081 · Faceted histograms</b><br>
<sub>Comparable distributions across panels.</sub><br>
<sub><a href="081_distribution_facet_histogram.pdf">PDF</a> · <a href="081_distribution_facet_histogram.svg">SVG</a> · <a href="081_distribution_facet_histogram.png">PNG</a> · <a href="081_distribution_facet_histogram.xlsx">Excel</a> · <a href="081_distribution_facet_histogram.py">Python</a> · <a href="081_distribution_facet_histogram.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/083_distribution_log_axis.png"><img src="gallery/083_distribution_log_axis.png" alt="Log-scale distribution" width="250" loading="lazy"></a><br>
<b>083 · Log-scale distribution</b><br>
<sub>Positive right-skewed measurements on log axis.</sub><br>
<sub><a href="083_distribution_log_axis.pdf">PDF</a> · <a href="083_distribution_log_axis.svg">SVG</a> · <a href="083_distribution_log_axis.png">PNG</a> · <a href="083_distribution_log_axis.xlsx">Excel</a> · <a href="083_distribution_log_axis.py">Python</a> · <a href="083_distribution_log_axis.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/084_ecdf_difference.png"><img src="gallery/084_ecdf_difference.png" alt="ECDF difference + zero" width="250" loading="lazy"></a><br>
<b>084 · ECDF difference + zero</b><br>
<sub>Difference between two cumulative distributions.</sub><br>
<sub><a href="084_ecdf_difference.pdf">PDF</a> · <a href="084_ecdf_difference.svg">SVG</a> · <a href="084_ecdf_difference.png">PNG</a> · <a href="084_ecdf_difference.xlsx">Excel</a> · <a href="084_ecdf_difference.py">Python</a> · <a href="084_ecdf_difference.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/085_quantile_comparison.png"><img src="gallery/085_quantile_comparison.png" alt="Quantile comparison" width="250" loading="lazy"></a><br>
<b>085 · Quantile comparison</b><br>
<sub>Matched quantiles of two groups against identity.</sub><br>
<sub><a href="085_quantile_comparison.pdf">PDF</a> · <a href="085_quantile_comparison.svg">SVG</a> · <a href="085_quantile_comparison.png">PNG</a> · <a href="085_quantile_comparison.xlsx">Excel</a> · <a href="085_quantile_comparison.py">Python</a> · <a href="085_quantile_comparison.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/107_circular_histogram.png"><img src="gallery/107_circular_histogram.png" alt="Circular histogram" width="250" loading="lazy"></a><br>
<b>107 · Circular histogram</b><br>
<sub>Directional or phase frequency on polar axis.</sub><br>
<sub><a href="107_circular_histogram.pdf">PDF</a> · <a href="107_circular_histogram.svg">SVG</a> · <a href="107_circular_histogram.png">PNG</a> · <a href="107_circular_histogram.xlsx">Excel</a> · <a href="107_circular_histogram.py">Python</a> · <a href="107_circular_histogram.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>02 · Group comparisons &amp; paired changes — 16 charts. Box/violin/raincloud, raw points, means, deltas, dumbbells and repeated measures.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/03_comparison_jitter_box.png"><img src="gallery/03_comparison_jitter_box.png" alt="Jitter + boxplot" width="250" loading="lazy"></a><br>
<b>003 · Jitter + boxplot</b><br>
<sub>Raw observations, median and IQR by group.</sub><br>
<sub><a href="03_comparison_jitter_box.pdf">PDF</a> · <a href="03_comparison_jitter_box.svg">SVG</a> · <a href="03_comparison_jitter_box.png">PNG</a> · <a href="03_comparison_jitter_box.xlsx">Excel</a> · <a href="03_comparison_jitter_box.py">Python</a> · <a href="03_comparison_jitter_box.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/04_comparison_paired_slope.png"><img src="gallery/04_comparison_paired_slope.png" alt="Paired slope" width="250" loading="lazy"></a><br>
<b>004 · Paired slope</b><br>
<sub>Within-subject before/after changes.</sub><br>
<sub><a href="04_comparison_paired_slope.pdf">PDF</a> · <a href="04_comparison_paired_slope.svg">SVG</a> · <a href="04_comparison_paired_slope.png">PNG</a> · <a href="04_comparison_paired_slope.xlsx">Excel</a> · <a href="04_comparison_paired_slope.py">Python</a> · <a href="04_comparison_paired_slope.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/39_comparison_dumbbell.png"><img src="gallery/39_comparison_dumbbell.png" alt="Dumbbell chart" width="250" loading="lazy"></a><br>
<b>039 · Dumbbell chart</b><br>
<sub>Two conditions per ranked item.</sub><br>
<sub><a href="39_comparison_dumbbell.pdf">PDF</a> · <a href="39_comparison_dumbbell.svg">SVG</a> · <a href="39_comparison_dumbbell.png">PNG</a> · <a href="39_comparison_dumbbell.xlsx">Excel</a> · <a href="39_comparison_dumbbell.py">Python</a> · <a href="39_comparison_dumbbell.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/046_comparison_raincloud.png"><img src="gallery/046_comparison_raincloud.png" alt="Raincloud plot" width="250" loading="lazy"></a><br>
<b>046 · Raincloud plot</b><br>
<sub>Half density, box and raw points together.</sub><br>
<sub><a href="046_comparison_raincloud.pdf">PDF</a> · <a href="046_comparison_raincloud.svg">SVG</a> · <a href="046_comparison_raincloud.png">PNG</a> · <a href="046_comparison_raincloud.xlsx">Excel</a> · <a href="046_comparison_raincloud.py">Python</a> · <a href="046_comparison_raincloud.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/047_comparison_violin_points.png"><img src="gallery/047_comparison_violin_points.png" alt="Violin + raw points" width="250" loading="lazy"></a><br>
<b>047 · Violin + raw points</b><br>
<sub>Density and observations for adequate group sizes.</sub><br>
<sub><a href="047_comparison_violin_points.pdf">PDF</a> · <a href="047_comparison_violin_points.svg">SVG</a> · <a href="047_comparison_violin_points.png">PNG</a> · <a href="047_comparison_violin_points.xlsx">Excel</a> · <a href="047_comparison_violin_points.py">Python</a> · <a href="047_comparison_violin_points.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/048_comparison_boxen.png"><img src="gallery/048_comparison_boxen.png" alt="Boxen plot" width="250" loading="lazy"></a><br>
<b>048 · Boxen plot</b><br>
<sub>Quantile detail for larger samples.</sub><br>
<sub><a href="048_comparison_boxen.pdf">PDF</a> · <a href="048_comparison_boxen.svg">SVG</a> · <a href="048_comparison_boxen.png">PNG</a> · <a href="048_comparison_boxen.xlsx">Excel</a> · <a href="048_comparison_boxen.py">Python</a> · <a href="048_comparison_boxen.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/049_comparison_strip.png"><img src="gallery/049_comparison_strip.png" alt="Strip plot" width="250" loading="lazy"></a><br>
<b>049 · Strip plot</b><br>
<sub>Raw observations with deterministic jitter.</sub><br>
<sub><a href="049_comparison_strip.pdf">PDF</a> · <a href="049_comparison_strip.svg">SVG</a> · <a href="049_comparison_strip.png">PNG</a> · <a href="049_comparison_strip.xlsx">Excel</a> · <a href="049_comparison_strip.py">Python</a> · <a href="049_comparison_strip.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/050_comparison_swarm.png"><img src="gallery/050_comparison_swarm.png" alt="Beeswarm plot" width="250" loading="lazy"></a><br>
<b>050 · Beeswarm plot</b><br>
<sub>Non-overlapping points for smaller groups.</sub><br>
<sub><a href="050_comparison_swarm.pdf">PDF</a> · <a href="050_comparison_swarm.svg">SVG</a> · <a href="050_comparison_swarm.png">PNG</a> · <a href="050_comparison_swarm.xlsx">Excel</a> · <a href="050_comparison_swarm.py">Python</a> · <a href="050_comparison_swarm.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/052_comparison_bar_points.png"><img src="gallery/052_comparison_bar_points.png" alt="Bar + raw points" width="250" loading="lazy"></a><br>
<b>052 · Bar + raw points</b><br>
<sub>Group mean/interval without hiding observations.</sub><br>
<sub><a href="052_comparison_bar_points.pdf">PDF</a> · <a href="052_comparison_bar_points.svg">SVG</a> · <a href="052_comparison_bar_points.png">PNG</a> · <a href="052_comparison_bar_points.xlsx">Excel</a> · <a href="052_comparison_bar_points.py">Python</a> · <a href="052_comparison_bar_points.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/053_comparison_mean_ci.png"><img src="gallery/053_comparison_mean_ci.png" alt="Mean + 95% CI" width="250" loading="lazy"></a><br>
<b>053 · Mean + 95% CI</b><br>
<sub>Precision of group means with raw sample size.</sub><br>
<sub><a href="053_comparison_mean_ci.pdf">PDF</a> · <a href="053_comparison_mean_ci.svg">SVG</a> · <a href="053_comparison_mean_ci.png">PNG</a> · <a href="053_comparison_mean_ci.xlsx">Excel</a> · <a href="053_comparison_mean_ci.py">Python</a> · <a href="053_comparison_mean_ci.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/054_paired_delta.png"><img src="gallery/054_paired_delta.png" alt="Paired delta distribution" width="250" loading="lazy"></a><br>
<b>054 · Paired delta distribution</b><br>
<sub>Within-subject changes and zero reference.</sub><br>
<sub><a href="054_paired_delta.pdf">PDF</a> · <a href="054_paired_delta.svg">SVG</a> · <a href="054_paired_delta.png">PNG</a> · <a href="054_paired_delta.xlsx">Excel</a> · <a href="054_paired_delta.py">Python</a> · <a href="054_paired_delta.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/055_repeated_measures_interaction.png"><img src="gallery/055_repeated_measures_interaction.png" alt="Repeated-measures interaction" width="250" loading="lazy"></a><br>
<b>055 · Repeated-measures interaction</b><br>
<sub>Two factors and paired trajectories.</sub><br>
<sub><a href="055_repeated_measures_interaction.pdf">PDF</a> · <a href="055_repeated_measures_interaction.svg">SVG</a> · <a href="055_repeated_measures_interaction.png">PNG</a> · <a href="055_repeated_measures_interaction.xlsx">Excel</a> · <a href="055_repeated_measures_interaction.py">Python</a> · <a href="055_repeated_measures_interaction.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/056_comparison_split_violin.png"><img src="gallery/056_comparison_split_violin.png" alt="Split violin" width="250" loading="lazy"></a><br>
<b>056 · Split violin</b><br>
<sub>Two conditions within each category.</sub><br>
<sub><a href="056_comparison_split_violin.pdf">PDF</a> · <a href="056_comparison_split_violin.svg">SVG</a> · <a href="056_comparison_split_violin.png">PNG</a> · <a href="056_comparison_split_violin.xlsx">Excel</a> · <a href="056_comparison_split_violin.py">Python</a> · <a href="056_comparison_split_violin.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/080_comparison_normalized_change.png"><img src="gallery/080_comparison_normalized_change.png" alt="Normalized change from baseline" width="250" loading="lazy"></a><br>
<b>080 · Normalized change from baseline</b><br>
<sub>Percent/fold change relative to reference with zero line.</sub><br>
<sub><a href="080_comparison_normalized_change.pdf">PDF</a> · <a href="080_comparison_normalized_change.svg">SVG</a> · <a href="080_comparison_normalized_change.png">PNG</a> · <a href="080_comparison_normalized_change.xlsx">Excel</a> · <a href="080_comparison_normalized_change.py">Python</a> · <a href="080_comparison_normalized_change.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/082_comparison_horizontal_box.png"><img src="gallery/082_comparison_horizontal_box.png" alt="Horizontal box + points" width="250" loading="lazy"></a><br>
<b>082 · Horizontal box + points</b><br>
<sub>Long category labels and horizontal value scale.</sub><br>
<sub><a href="082_comparison_horizontal_box.pdf">PDF</a> · <a href="082_comparison_horizontal_box.svg">SVG</a> · <a href="082_comparison_horizontal_box.png">PNG</a> · <a href="082_comparison_horizontal_box.xlsx">Excel</a> · <a href="082_comparison_horizontal_box.py">Python</a> · <a href="082_comparison_horizontal_box.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/121_comparison_connected_dot_ci.png"><img src="gallery/121_comparison_connected_dot_ci.png" alt="Connected-dot change + CI" width="250" loading="lazy"></a><br>
<b>121 · Connected-dot change + CI</b><br>
<sub>Paired estimates and uncertainty by item.</sub><br>
<sub><a href="121_comparison_connected_dot_ci.pdf">PDF</a> · <a href="121_comparison_connected_dot_ci.svg">SVG</a> · <a href="121_comparison_connected_dot_ci.png">PNG</a> · <a href="121_comparison_connected_dot_ci.xlsx">Excel</a> · <a href="121_comparison_connected_dot_ci.py">Python</a> · <a href="121_comparison_connected_dot_ci.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>03 · Correlation, regression &amp; agreement — 17 charts. Scatter fits, smooths, residual diagnostics, density, bubble and Bland–Altman.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/06_correlation_scatter_regression.png"><img src="gallery/06_correlation_scatter_regression.png" alt="Scatter + regression CI" width="250" loading="lazy"></a><br>
<b>006 · Scatter + regression CI</b><br>
<sub>Linear association and mean-response confidence band.</sub><br>
<sub><a href="06_correlation_scatter_regression.pdf">PDF</a> · <a href="06_correlation_scatter_regression.svg">SVG</a> · <a href="06_correlation_scatter_regression.png">PNG</a> · <a href="06_correlation_scatter_regression.xlsx">Excel</a> · <a href="06_correlation_scatter_regression.py">Python</a> · <a href="06_correlation_scatter_regression.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/30_response_surface_contour.png"><img src="gallery/30_response_surface_contour.png" alt="Response surface contour" width="250" loading="lazy"></a><br>
<b>030 · Response surface contour</b><br>
<sub>Three-dimensional response on a 2D contour map.</sub><br>
<sub><a href="30_response_surface_contour.pdf">PDF</a> · <a href="30_response_surface_contour.svg">SVG</a> · <a href="30_response_surface_contour.png">PNG</a> · <a href="30_response_surface_contour.xlsx">Excel</a> · <a href="30_response_surface_contour.py">Python</a> · <a href="30_response_surface_contour.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/057_agreement_bland_altman.png"><img src="gallery/057_agreement_bland_altman.png" alt="Bland-Altman agreement" width="250" loading="lazy"></a><br>
<b>057 · Bland-Altman agreement</b><br>
<sub>Mean difference and limits of agreement.</sub><br>
<sub><a href="057_agreement_bland_altman.pdf">PDF</a> · <a href="057_agreement_bland_altman.svg">SVG</a> · <a href="057_agreement_bland_altman.png">PNG</a> · <a href="057_agreement_bland_altman.xlsx">Excel</a> · <a href="057_agreement_bland_altman.py">Python</a> · <a href="057_agreement_bland_altman.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/063_trend_lowess.png"><img src="gallery/063_trend_lowess.png" alt="LOWESS smooth" width="250" loading="lazy"></a><br>
<b>063 · LOWESS smooth</b><br>
<sub>Local trend without assuming linearity.</sub><br>
<sub><a href="063_trend_lowess.pdf">PDF</a> · <a href="063_trend_lowess.svg">SVG</a> · <a href="063_trend_lowess.png">PNG</a> · <a href="063_trend_lowess.xlsx">Excel</a> · <a href="063_trend_lowess.py">Python</a> · <a href="063_trend_lowess.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/064_trend_segmented.png"><img src="gallery/064_trend_segmented.png" alt="Segmented regression" width="250" loading="lazy"></a><br>
<b>064 · Segmented regression</b><br>
<sub>Change-point trend with distinct slopes.</sub><br>
<sub><a href="064_trend_segmented.pdf">PDF</a> · <a href="064_trend_segmented.svg">SVG</a> · <a href="064_trend_segmented.png">PNG</a> · <a href="064_trend_segmented.xlsx">Excel</a> · <a href="064_trend_segmented.py">Python</a> · <a href="064_trend_segmented.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/065_trend_theil_sen.png"><img src="gallery/065_trend_theil_sen.png" alt="Robust Theil-Sen fit" width="250" loading="lazy"></a><br>
<b>065 · Robust Theil-Sen fit</b><br>
<sub>Median-slope robust trend for outliers.</sub><br>
<sub><a href="065_trend_theil_sen.pdf">PDF</a> · <a href="065_trend_theil_sen.svg">SVG</a> · <a href="065_trend_theil_sen.png">PNG</a> · <a href="065_trend_theil_sen.xlsx">Excel</a> · <a href="065_trend_theil_sen.py">Python</a> · <a href="065_trend_theil_sen.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/066_trend_polynomial.png"><img src="gallery/066_trend_polynomial.png" alt="Polynomial fit + CI" width="250" loading="lazy"></a><br>
<b>066 · Polynomial fit + CI</b><br>
<sub>Curved trend with explicit model order.</sub><br>
<sub><a href="066_trend_polynomial.pdf">PDF</a> · <a href="066_trend_polynomial.svg">SVG</a> · <a href="066_trend_polynomial.png">PNG</a> · <a href="066_trend_polynomial.xlsx">Excel</a> · <a href="066_trend_polynomial.py">Python</a> · <a href="066_trend_polynomial.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/067_correlation_density_2d.png"><img src="gallery/067_correlation_density_2d.png" alt="2D density contours" width="250" loading="lazy"></a><br>
<b>067 · 2D density contours</b><br>
<sub>Joint density when points overplot.</sub><br>
<sub><a href="067_correlation_density_2d.pdf">PDF</a> · <a href="067_correlation_density_2d.svg">SVG</a> · <a href="067_correlation_density_2d.png">PNG</a> · <a href="067_correlation_density_2d.xlsx">Excel</a> · <a href="067_correlation_density_2d.py">Python</a> · <a href="067_correlation_density_2d.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/068_correlation_hexbin.png"><img src="gallery/068_correlation_hexbin.png" alt="Hexbin density" width="250" loading="lazy"></a><br>
<b>068 · Hexbin density</b><br>
<sub>Binned point counts for large tables.</sub><br>
<sub><a href="068_correlation_hexbin.pdf">PDF</a> · <a href="068_correlation_hexbin.svg">SVG</a> · <a href="068_correlation_hexbin.png">PNG</a> · <a href="068_correlation_hexbin.xlsx">Excel</a> · <a href="068_correlation_hexbin.py">Python</a> · <a href="068_correlation_hexbin.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/069_correlation_marginal_hist.png"><img src="gallery/069_correlation_marginal_hist.png" alt="Scatter + marginal histograms" width="250" loading="lazy"></a><br>
<b>069 · Scatter + marginal histograms</b><br>
<sub>Joint relationship plus marginal distributions.</sub><br>
<sub><a href="069_correlation_marginal_hist.pdf">PDF</a> · <a href="069_correlation_marginal_hist.svg">SVG</a> · <a href="069_correlation_marginal_hist.png">PNG</a> · <a href="069_correlation_marginal_hist.xlsx">Excel</a> · <a href="069_correlation_marginal_hist.py">Python</a> · <a href="069_correlation_marginal_hist.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/070_correlation_marginal_density.png"><img src="gallery/070_correlation_marginal_density.png" alt="Scatter + marginal densities" width="250" loading="lazy"></a><br>
<b>070 · Scatter + marginal densities</b><br>
<sub>Joint trend and smooth marginal distributions.</sub><br>
<sub><a href="070_correlation_marginal_density.pdf">PDF</a> · <a href="070_correlation_marginal_density.svg">SVG</a> · <a href="070_correlation_marginal_density.png">PNG</a> · <a href="070_correlation_marginal_density.xlsx">Excel</a> · <a href="070_correlation_marginal_density.py">Python</a> · <a href="070_correlation_marginal_density.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/071_correlation_bubble.png"><img src="gallery/071_correlation_bubble.png" alt="Bubble scatter" width="250" loading="lazy"></a><br>
<b>071 · Bubble scatter</b><br>
<sub>Third continuous variable encoded by area.</sub><br>
<sub><a href="071_correlation_bubble.pdf">PDF</a> · <a href="071_correlation_bubble.svg">SVG</a> · <a href="071_correlation_bubble.png">PNG</a> · <a href="071_correlation_bubble.xlsx">Excel</a> · <a href="071_correlation_bubble.py">Python</a> · <a href="071_correlation_bubble.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/072_relationship_facet_grid.png"><img src="gallery/072_relationship_facet_grid.png" alt="Faceted scatter" width="250" loading="lazy"></a><br>
<b>072 · Faceted scatter</b><br>
<sub>Same axes across categorical panels.</sub><br>
<sub><a href="072_relationship_facet_grid.pdf">PDF</a> · <a href="072_relationship_facet_grid.svg">SVG</a> · <a href="072_relationship_facet_grid.png">PNG</a> · <a href="072_relationship_facet_grid.xlsx">Excel</a> · <a href="072_relationship_facet_grid.py">Python</a> · <a href="072_relationship_facet_grid.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/086_regression_residual_fitted.png"><img src="gallery/086_regression_residual_fitted.png" alt="Residuals vs fitted" width="250" loading="lazy"></a><br>
<b>086 · Residuals vs fitted</b><br>
<sub>Nonlinearity and unequal spread diagnostics.</sub><br>
<sub><a href="086_regression_residual_fitted.pdf">PDF</a> · <a href="086_regression_residual_fitted.svg">SVG</a> · <a href="086_regression_residual_fitted.png">PNG</a> · <a href="086_regression_residual_fitted.xlsx">Excel</a> · <a href="086_regression_residual_fitted.py">Python</a> · <a href="086_regression_residual_fitted.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/087_regression_scale_location.png"><img src="gallery/087_regression_scale_location.png" alt="Scale-location diagnostic" width="250" loading="lazy"></a><br>
<b>087 · Scale-location diagnostic</b><br>
<sub>Spread of standardized residuals.</sub><br>
<sub><a href="087_regression_scale_location.pdf">PDF</a> · <a href="087_regression_scale_location.svg">SVG</a> · <a href="087_regression_scale_location.png">PNG</a> · <a href="087_regression_scale_location.xlsx">Excel</a> · <a href="087_regression_scale_location.py">Python</a> · <a href="087_regression_scale_location.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/088_correlation_lollipop.png"><img src="gallery/088_correlation_lollipop.png" alt="Correlation coefficients" width="250" loading="lazy"></a><br>
<b>088 · Correlation coefficients</b><br>
<sub>Ranked associations and zero reference.</sub><br>
<sub><a href="088_correlation_lollipop.pdf">PDF</a> · <a href="088_correlation_lollipop.svg">SVG</a> · <a href="088_correlation_lollipop.png">PNG</a> · <a href="088_correlation_lollipop.xlsx">Excel</a> · <a href="088_correlation_lollipop.py">Python</a> · <a href="088_correlation_lollipop.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/089_regression_added_variable.png"><img src="gallery/089_regression_added_variable.png" alt="Added-variable plot" width="250" loading="lazy"></a><br>
<b>089 · Added-variable plot</b><br>
<sub>Partial association after adjusting another predictor.</sub><br>
<sub><a href="089_regression_added_variable.pdf">PDF</a> · <a href="089_regression_added_variable.svg">SVG</a> · <a href="089_regression_added_variable.png">PNG</a> · <a href="089_regression_added_variable.xlsx">Excel</a> · <a href="089_regression_added_variable.py">Python</a> · <a href="089_regression_added_variable.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>04 · Dose–response &amp; synergy — 3 charts. Dose summaries, four-parameter curves and dose-matrix response surfaces.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/05_trend_dose_response.png"><img src="gallery/05_trend_dose_response.png" alt="Dose response" width="250" loading="lazy"></a><br>
<b>005 · Dose response</b><br>
<sub>Mean and SD across ordered doses.</sub><br>
<sub><a href="05_trend_dose_response.pdf">PDF</a> · <a href="05_trend_dose_response.svg">SVG</a> · <a href="05_trend_dose_response.png">PNG</a> · <a href="05_trend_dose_response.xlsx">Excel</a> · <a href="05_trend_dose_response.py">Python</a> · <a href="05_trend_dose_response.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/090_dose_four_parameter.png"><img src="gallery/090_dose_four_parameter.png" alt="Four-parameter dose-response" width="250" loading="lazy"></a><br>
<b>090 · Four-parameter dose-response</b><br>
<sub>Sigmoid fit, asymptotes and IC50 reference.</sub><br>
<sub><a href="090_dose_four_parameter.pdf">PDF</a> · <a href="090_dose_four_parameter.svg">SVG</a> · <a href="090_dose_four_parameter.png">PNG</a> · <a href="090_dose_four_parameter.xlsx">Excel</a> · <a href="090_dose_four_parameter.py">Python</a> · <a href="090_dose_four_parameter.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/191_dose_matrix_synergy.png"><img src="gallery/191_dose_matrix_synergy.png" alt="Dose-response combination matrix" width="250" loading="lazy"></a><br>
<b>191 · Dose-response combination matrix</b><br>
<sub>Response across two dose axes and zero-centered synergy optional.</sub><br>
<sub><a href="191_dose_matrix_synergy.pdf">PDF</a> · <a href="191_dose_matrix_synergy.svg">SVG</a> · <a href="191_dose_matrix_synergy.png">PNG</a> · <a href="191_dose_matrix_synergy.xlsx">Excel</a> · <a href="191_dose_matrix_synergy.py">Python</a> · <a href="191_dose_matrix_synergy.source.tsv">TSV</a></sub>
</td>
</tr>
</table>

</details>

<details>
<summary><b>05 · Multivariate, matrices &amp; ordination — 18 charts. Heatmaps, clustering, PCA/PCoA/NMDS/LDA, loadings, radar and parallel coordinates.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/07_multivariate_correlation_heatmap.png"><img src="gallery/07_multivariate_correlation_heatmap.png" alt="Correlation heatmap" width="250" loading="lazy"></a><br>
<b>007 · Correlation heatmap</b><br>
<sub>Pairwise Spearman correlations.</sub><br>
<sub><a href="07_multivariate_correlation_heatmap.pdf">PDF</a> · <a href="07_multivariate_correlation_heatmap.svg">SVG</a> · <a href="07_multivariate_correlation_heatmap.png">PNG</a> · <a href="07_multivariate_correlation_heatmap.xlsx">Excel</a> · <a href="07_multivariate_correlation_heatmap.py">Python</a> · <a href="07_multivariate_correlation_heatmap.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/08_multivariate_pca.png"><img src="gallery/08_multivariate_pca.png" alt="PCA scatter" width="250" loading="lazy"></a><br>
<b>008 · PCA scatter</b><br>
<sub>Sample scores and group separation.</sub><br>
<sub><a href="08_multivariate_pca.pdf">PDF</a> · <a href="08_multivariate_pca.svg">SVG</a> · <a href="08_multivariate_pca.png">PNG</a> · <a href="08_multivariate_pca.xlsx">Excel</a> · <a href="08_multivariate_pca.py">Python</a> · <a href="08_multivariate_pca.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/09_multivariate_heatmap.png"><img src="gallery/09_multivariate_heatmap.png" alt="Feature heatmap" width="250" loading="lazy"></a><br>
<b>009 · Feature heatmap</b><br>
<sub>Feature-by-sample matrix with colour scale.</sub><br>
<sub><a href="09_multivariate_heatmap.pdf">PDF</a> · <a href="09_multivariate_heatmap.svg">SVG</a> · <a href="09_multivariate_heatmap.png">PNG</a> · <a href="09_multivariate_heatmap.xlsx">Excel</a> · <a href="09_multivariate_heatmap.py">Python</a> · <a href="09_multivariate_heatmap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/10_multivariate_pairplot.png"><img src="gallery/10_multivariate_pairplot.png" alt="Pair plot" width="250" loading="lazy"></a><br>
<b>010 · Pair plot</b><br>
<sub>Pairwise relationships and marginal distributions.</sub><br>
<sub><a href="10_multivariate_pairplot.pdf">PDF</a> · <a href="10_multivariate_pairplot.svg">SVG</a> · <a href="10_multivariate_pairplot.png">PNG</a> · <a href="10_multivariate_pairplot.xlsx">Excel</a> · <a href="10_multivariate_pairplot.py">Python</a> · <a href="10_multivariate_pairplot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/38_multivariate_radar.png"><img src="gallery/38_multivariate_radar.png" alt="Radar chart" width="250" loading="lazy"></a><br>
<b>038 · Radar chart</b><br>
<sub>Comparable metrics across a small number of models.</sub><br>
<sub><a href="38_multivariate_radar.pdf">PDF</a> · <a href="38_multivariate_radar.svg">SVG</a> · <a href="38_multivariate_radar.png">PNG</a> · <a href="38_multivariate_radar.xlsx">Excel</a> · <a href="38_multivariate_radar.py">Python</a> · <a href="38_multivariate_radar.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/091_multivariate_clustermap.png"><img src="gallery/091_multivariate_clustermap.png" alt="Hierarchical clustermap" width="250" loading="lazy"></a><br>
<b>091 · Hierarchical clustermap</b><br>
<sub>Matrix reordered by row/column hierarchical trees.</sub><br>
<sub><a href="091_multivariate_clustermap.pdf">PDF</a> · <a href="091_multivariate_clustermap.svg">SVG</a> · <a href="091_multivariate_clustermap.png">PNG</a> · <a href="091_multivariate_clustermap.xlsx">Excel</a> · <a href="091_multivariate_clustermap.py">Python</a> · <a href="091_multivariate_clustermap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/092_multivariate_annotated_heatmap.png"><img src="gallery/092_multivariate_annotated_heatmap.png" alt="Annotated sample heatmap" width="250" loading="lazy"></a><br>
<b>092 · Annotated sample heatmap</b><br>
<sub>Matrix plus group annotation strips.</sub><br>
<sub><a href="092_multivariate_annotated_heatmap.pdf">PDF</a> · <a href="092_multivariate_annotated_heatmap.svg">SVG</a> · <a href="092_multivariate_annotated_heatmap.png">PNG</a> · <a href="092_multivariate_annotated_heatmap.xlsx">Excel</a> · <a href="092_multivariate_annotated_heatmap.py">Python</a> · <a href="092_multivariate_annotated_heatmap.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/093_multivariate_distance.png"><img src="gallery/093_multivariate_distance.png" alt="Sample distance matrix" width="250" loading="lazy"></a><br>
<b>093 · Sample distance matrix</b><br>
<sub>Pairwise distances and seriation.</sub><br>
<sub><a href="093_multivariate_distance.pdf">PDF</a> · <a href="093_multivariate_distance.svg">SVG</a> · <a href="093_multivariate_distance.png">PNG</a> · <a href="093_multivariate_distance.xlsx">Excel</a> · <a href="093_multivariate_distance.py">Python</a> · <a href="093_multivariate_distance.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/094_multivariate_covariance.png"><img src="gallery/094_multivariate_covariance.png" alt="Covariance matrix" width="250" loading="lazy"></a><br>
<b>094 · Covariance matrix</b><br>
<sub>Covariance with meaningful zero center.</sub><br>
<sub><a href="094_multivariate_covariance.pdf">PDF</a> · <a href="094_multivariate_covariance.svg">SVG</a> · <a href="094_multivariate_covariance.png">PNG</a> · <a href="094_multivariate_covariance.xlsx">Excel</a> · <a href="094_multivariate_covariance.py">Python</a> · <a href="094_multivariate_covariance.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/095_pca_loadings.png"><img src="gallery/095_pca_loadings.png" alt="PCA loadings" width="250" loading="lazy"></a><br>
<b>095 · PCA loadings</b><br>
<sub>Variable contributions to principal components.</sub><br>
<sub><a href="095_pca_loadings.pdf">PDF</a> · <a href="095_pca_loadings.svg">SVG</a> · <a href="095_pca_loadings.png">PNG</a> · <a href="095_pca_loadings.xlsx">Excel</a> · <a href="095_pca_loadings.py">Python</a> · <a href="095_pca_loadings.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/096_pca_biplot.png"><img src="gallery/096_pca_biplot.png" alt="PCA biplot" width="250" loading="lazy"></a><br>
<b>096 · PCA biplot</b><br>
<sub>Samples and variable loading vectors together.</sub><br>
<sub><a href="096_pca_biplot.pdf">PDF</a> · <a href="096_pca_biplot.svg">SVG</a> · <a href="096_pca_biplot.png">PNG</a> · <a href="096_pca_biplot.xlsx">Excel</a> · <a href="096_pca_biplot.py">Python</a> · <a href="096_pca_biplot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/097_pca_scree.png"><img src="gallery/097_pca_scree.png" alt="Scree plot" width="250" loading="lazy"></a><br>
<b>097 · Scree plot</b><br>
<sub>Variance explained by component number.</sub><br>
<sub><a href="097_pca_scree.pdf">PDF</a> · <a href="097_pca_scree.svg">SVG</a> · <a href="097_pca_scree.png">PNG</a> · <a href="097_pca_scree.xlsx">Excel</a> · <a href="097_pca_scree.py">Python</a> · <a href="097_pca_scree.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/098_ordination_pcoa.png"><img src="gallery/098_ordination_pcoa.png" alt="PCoA ordination" width="250" loading="lazy"></a><br>
<b>098 · PCoA ordination</b><br>
<sub>Principal coordinates from a distance matrix.</sub><br>
<sub><a href="098_ordination_pcoa.pdf">PDF</a> · <a href="098_ordination_pcoa.svg">SVG</a> · <a href="098_ordination_pcoa.png">PNG</a> · <a href="098_ordination_pcoa.xlsx">Excel</a> · <a href="098_ordination_pcoa.py">Python</a> · <a href="098_ordination_pcoa.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/099_ordination_nmds.png"><img src="gallery/099_ordination_nmds.png" alt="NMDS ordination" width="250" loading="lazy"></a><br>
<b>099 · NMDS ordination</b><br>
<sub>Rank-based ordination with stress note.</sub><br>
<sub><a href="099_ordination_nmds.pdf">PDF</a> · <a href="099_ordination_nmds.svg">SVG</a> · <a href="099_ordination_nmds.png">PNG</a> · <a href="099_ordination_nmds.xlsx">Excel</a> · <a href="099_ordination_nmds.py">Python</a> · <a href="099_ordination_nmds.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/100_ordination_lda.png"><img src="gallery/100_ordination_lda.png" alt="LDA ordination" width="250" loading="lazy"></a><br>
<b>100 · LDA ordination</b><br>
<sub>Supervised discriminant axes with validation caveat.</sub><br>
<sub><a href="100_ordination_lda.pdf">PDF</a> · <a href="100_ordination_lda.svg">SVG</a> · <a href="100_ordination_lda.png">PNG</a> · <a href="100_ordination_lda.xlsx">Excel</a> · <a href="100_ordination_lda.py">Python</a> · <a href="100_ordination_lda.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/103_multivariate_parallel_coordinates.png"><img src="gallery/103_multivariate_parallel_coordinates.png" alt="Parallel coordinates" width="250" loading="lazy"></a><br>
<b>103 · Parallel coordinates</b><br>
<sub>Profiles across several normalized variables.</sub><br>
<sub><a href="103_multivariate_parallel_coordinates.pdf">PDF</a> · <a href="103_multivariate_parallel_coordinates.svg">SVG</a> · <a href="103_multivariate_parallel_coordinates.png">PNG</a> · <a href="103_multivariate_parallel_coordinates.xlsx">Excel</a> · <a href="103_multivariate_parallel_coordinates.py">Python</a> · <a href="103_multivariate_parallel_coordinates.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/104_multivariate_andrews.png"><img src="gallery/104_multivariate_andrews.png" alt="Andrews curves" width="250" loading="lazy"></a><br>
<b>104 · Andrews curves</b><br>
<sub>Fourier profiles for multivariate observations.</sub><br>
<sub><a href="104_multivariate_andrews.pdf">PDF</a> · <a href="104_multivariate_andrews.svg">SVG</a> · <a href="104_multivariate_andrews.png">PNG</a> · <a href="104_multivariate_andrews.xlsx">Excel</a> · <a href="104_multivariate_andrews.py">Python</a> · <a href="104_multivariate_andrews.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/105_radar_small_multiples.png"><img src="gallery/105_radar_small_multiples.png" alt="Radar small multiples" width="250" loading="lazy"></a><br>
<b>105 · Radar small multiples</b><br>
<sub>Metric profiles separated by group to avoid overlap.</sub><br>
<sub><a href="105_radar_small_multiples.pdf">PDF</a> · <a href="105_radar_small_multiples.svg">SVG</a> · <a href="105_radar_small_multiples.png">PNG</a> · <a href="105_radar_small_multiples.xlsx">Excel</a> · <a href="105_radar_small_multiples.py">Python</a> · <a href="105_radar_small_multiples.source.tsv">TSV</a></sub>
</td>
</tr>
</table>

</details>

<details>
<summary><b>06 · Composition, ranking &amp; polar — 21 charts. Stacked proportions, treemap/sunburst, Likert, lollipop, slope, waterfall and Pareto.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/11_composition_stacked_proportion.png"><img src="gallery/11_composition_stacked_proportion.png" alt="Stacked proportion" width="250" loading="lazy"></a><br>
<b>011 · Stacked proportion</b><br>
<sub>Composition totals normalized to one.</sub><br>
<sub><a href="11_composition_stacked_proportion.pdf">PDF</a> · <a href="11_composition_stacked_proportion.svg">SVG</a> · <a href="11_composition_stacked_proportion.png">PNG</a> · <a href="11_composition_stacked_proportion.xlsx">Excel</a> · <a href="11_composition_stacked_proportion.py">Python</a> · <a href="11_composition_stacked_proportion.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/12_composition_waffle.png"><img src="gallery/12_composition_waffle.png" alt="Waffle chart" width="250" loading="lazy"></a><br>
<b>012 · Waffle chart</b><br>
<sub>Part-to-whole encoding on a 100-cell grid.</sub><br>
<sub><a href="12_composition_waffle.pdf">PDF</a> · <a href="12_composition_waffle.svg">SVG</a> · <a href="12_composition_waffle.png">PNG</a> · <a href="12_composition_waffle.xlsx">Excel</a> · <a href="12_composition_waffle.py">Python</a> · <a href="12_composition_waffle.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/13_ranking_lollipop.png"><img src="gallery/13_ranking_lollipop.png" alt="Ranking lollipop" width="250" loading="lazy"></a><br>
<b>013 · Ranking lollipop</b><br>
<sub>Horizontal ordered scores.</sub><br>
<sub><a href="13_ranking_lollipop.pdf">PDF</a> · <a href="13_ranking_lollipop.svg">SVG</a> · <a href="13_ranking_lollipop.png">PNG</a> · <a href="13_ranking_lollipop.xlsx">Excel</a> · <a href="13_ranking_lollipop.py">Python</a> · <a href="13_ranking_lollipop.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/37_composition_ternary.png"><img src="gallery/37_composition_ternary.png" alt="Ternary plot" width="250" loading="lazy"></a><br>
<b>037 · Ternary plot</b><br>
<sub>Three components summing to a constant.</sub><br>
<sub><a href="37_composition_ternary.pdf">PDF</a> · <a href="37_composition_ternary.svg">SVG</a> · <a href="37_composition_ternary.png">PNG</a> · <a href="37_composition_ternary.xlsx">Excel</a> · <a href="37_composition_ternary.py">Python</a> · <a href="37_composition_ternary.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/073_ranking_slope.png"><img src="gallery/073_ranking_slope.png" alt="Slope chart" width="250" loading="lazy"></a><br>
<b>073 · Slope chart</b><br>
<sub>Rank/value change between two ordered conditions.</sub><br>
<sub><a href="073_ranking_slope.pdf">PDF</a> · <a href="073_ranking_slope.svg">SVG</a> · <a href="073_ranking_slope.png">PNG</a> · <a href="073_ranking_slope.xlsx">Excel</a> · <a href="073_ranking_slope.py">Python</a> · <a href="073_ranking_slope.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/074_ranking_bump.png"><img src="gallery/074_ranking_bump.png" alt="Bump chart" width="250" loading="lazy"></a><br>
<b>074 · Bump chart</b><br>
<sub>Rank trajectories over ordered stages.</sub><br>
<sub><a href="074_ranking_bump.pdf">PDF</a> · <a href="074_ranking_bump.svg">SVG</a> · <a href="074_ranking_bump.png">PNG</a> · <a href="074_ranking_bump.xlsx">Excel</a> · <a href="074_ranking_bump.py">Python</a> · <a href="074_ranking_bump.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/076_composition_stacked_area.png"><img src="gallery/076_composition_stacked_area.png" alt="Stacked area" width="250" loading="lazy"></a><br>
<b>076 · Stacked area</b><br>
<sub>Absolute component totals over time.</sub><br>
<sub><a href="076_composition_stacked_area.pdf">PDF</a> · <a href="076_composition_stacked_area.svg">SVG</a> · <a href="076_composition_stacked_area.png">PNG</a> · <a href="076_composition_stacked_area.xlsx">Excel</a> · <a href="076_composition_stacked_area.py">Python</a> · <a href="076_composition_stacked_area.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/106_polar_bar.png"><img src="gallery/106_polar_bar.png" alt="Polar / rose bars" width="250" loading="lazy"></a><br>
<b>106 · Polar / rose bars</b><br>
<sub>Cyclic categories with area/angle encoding.</sub><br>
<sub><a href="106_polar_bar.pdf">PDF</a> · <a href="106_polar_bar.svg">SVG</a> · <a href="106_polar_bar.png">PNG</a> · <a href="106_polar_bar.xlsx">Excel</a> · <a href="106_polar_bar.py">Python</a> · <a href="106_polar_bar.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/108_composition_stacked_100.png"><img src="gallery/108_composition_stacked_100.png" alt="100% stacked bars" width="250" loading="lazy"></a><br>
<b>108 · 100% stacked bars</b><br>
<sub>Relative composition across many samples.</sub><br>
<sub><a href="108_composition_stacked_100.pdf">PDF</a> · <a href="108_composition_stacked_100.svg">SVG</a> · <a href="108_composition_stacked_100.png">PNG</a> · <a href="108_composition_stacked_100.xlsx">Excel</a> · <a href="108_composition_stacked_100.py">Python</a> · <a href="108_composition_stacked_100.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/109_composition_likert.png"><img src="gallery/109_composition_likert.png" alt="Diverging Likert bars" width="250" loading="lazy"></a><br>
<b>109 · Diverging Likert bars</b><br>
<sub>Ordered agreement categories around a neutral center.</sub><br>
<sub><a href="109_composition_likert.pdf">PDF</a> · <a href="109_composition_likert.svg">SVG</a> · <a href="109_composition_likert.png">PNG</a> · <a href="109_composition_likert.xlsx">Excel</a> · <a href="109_composition_likert.py">Python</a> · <a href="109_composition_likert.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/110_composition_marimekko.png"><img src="gallery/110_composition_marimekko.png" alt="Marimekko / mosaic" width="250" loading="lazy"></a><br>
<b>110 · Marimekko / mosaic</b><br>
<sub>Two categorical proportions with widths as group size.</sub><br>
<sub><a href="110_composition_marimekko.pdf">PDF</a> · <a href="110_composition_marimekko.svg">SVG</a> · <a href="110_composition_marimekko.png">PNG</a> · <a href="110_composition_marimekko.xlsx">Excel</a> · <a href="110_composition_marimekko.py">Python</a> · <a href="110_composition_marimekko.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/111_composition_treemap.png"><img src="gallery/111_composition_treemap.png" alt="Treemap" width="250" loading="lazy"></a><br>
<b>111 · Treemap</b><br>
<sub>Hierarchical part-to-whole values encoded by rectangle area.</sub><br>
<sub><a href="111_composition_treemap.pdf">PDF</a> · <a href="111_composition_treemap.svg">SVG</a> · <a href="111_composition_treemap.png">PNG</a> · <a href="111_composition_treemap.xlsx">Excel</a> · <a href="111_composition_treemap.py">Python</a> · <a href="111_composition_treemap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/112_composition_icicle.png"><img src="gallery/112_composition_icicle.png" alt="Icicle hierarchy" width="250" loading="lazy"></a><br>
<b>112 · Icicle hierarchy</b><br>
<sub>Hierarchy levels as adjacent rectangular partitions.</sub><br>
<sub><a href="112_composition_icicle.pdf">PDF</a> · <a href="112_composition_icicle.svg">SVG</a> · <a href="112_composition_icicle.png">PNG</a> · <a href="112_composition_icicle.xlsx">Excel</a> · <a href="112_composition_icicle.py">Python</a> · <a href="112_composition_icicle.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/113_composition_sunburst.png"><img src="gallery/113_composition_sunburst.png" alt="Sunburst" width="250" loading="lazy"></a><br>
<b>113 · Sunburst</b><br>
<sub>Nested radial hierarchy; labels limited to readable slices.</sub><br>
<sub><a href="113_composition_sunburst.pdf">PDF</a> · <a href="113_composition_sunburst.svg">SVG</a> · <a href="113_composition_sunburst.png">PNG</a> · <a href="113_composition_sunburst.xlsx">Excel</a> · <a href="113_composition_sunburst.py">Python</a> · <a href="113_composition_sunburst.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/114_composition_packed_circles.png"><img src="gallery/114_composition_packed_circles.png" alt="Packed circles" width="250" loading="lazy"></a><br>
<b>114 · Packed circles</b><br>
<sub>Approximate area encoding for hierarchical contributions.</sub><br>
<sub><a href="114_composition_packed_circles.pdf">PDF</a> · <a href="114_composition_packed_circles.svg">SVG</a> · <a href="114_composition_packed_circles.png">PNG</a> · <a href="114_composition_packed_circles.xlsx">Excel</a> · <a href="114_composition_packed_circles.py">Python</a> · <a href="114_composition_packed_circles.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/115_ranking_waterfall_contribution.png"><img src="gallery/115_ranking_waterfall_contribution.png" alt="Contribution waterfall" width="250" loading="lazy"></a><br>
<b>115 · Contribution waterfall</b><br>
<sub>Sequential positive/negative changes from start to end.</sub><br>
<sub><a href="115_ranking_waterfall_contribution.pdf">PDF</a> · <a href="115_ranking_waterfall_contribution.svg">SVG</a> · <a href="115_ranking_waterfall_contribution.png">PNG</a> · <a href="115_ranking_waterfall_contribution.xlsx">Excel</a> · <a href="115_ranking_waterfall_contribution.py">Python</a> · <a href="115_ranking_waterfall_contribution.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/116_ranking_pareto.png"><img src="gallery/116_ranking_pareto.png" alt="Pareto chart" width="250" loading="lazy"></a><br>
<b>116 · Pareto chart</b><br>
<sub>Sorted contributions and cumulative percentage.</sub><br>
<sub><a href="116_ranking_pareto.pdf">PDF</a> · <a href="116_ranking_pareto.svg">SVG</a> · <a href="116_ranking_pareto.png">PNG</a> · <a href="116_ranking_pareto.xlsx">Excel</a> · <a href="116_ranking_pareto.py">Python</a> · <a href="116_ranking_pareto.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/117_composition_funnel.png"><img src="gallery/117_composition_funnel.png" alt="Stage funnel counts" width="250" loading="lazy"></a><br>
<b>117 · Stage funnel counts</b><br>
<sub>Retention counts across ordered conversion stages.</sub><br>
<sub><a href="117_composition_funnel.pdf">PDF</a> · <a href="117_composition_funnel.svg">SVG</a> · <a href="117_composition_funnel.png">PNG</a> · <a href="117_composition_funnel.xlsx">Excel</a> · <a href="117_composition_funnel.py">Python</a> · <a href="117_composition_funnel.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/119_ranking_dot.png"><img src="gallery/119_ranking_dot.png" alt="Ranked dot plot" width="250" loading="lazy"></a><br>
<b>119 · Ranked dot plot</b><br>
<sub>Lightweight alternative to bars for many labels.</sub><br>
<sub><a href="119_ranking_dot.pdf">PDF</a> · <a href="119_ranking_dot.svg">SVG</a> · <a href="119_ranking_dot.png">PNG</a> · <a href="119_ranking_dot.xlsx">Excel</a> · <a href="119_ranking_dot.py">Python</a> · <a href="119_ranking_dot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/120_comparison_grouped_lollipop.png"><img src="gallery/120_comparison_grouped_lollipop.png" alt="Grouped lollipop" width="250" loading="lazy"></a><br>
<b>120 · Grouped lollipop</b><br>
<sub>Two series per category with direct comparison.</sub><br>
<sub><a href="120_comparison_grouped_lollipop.pdf">PDF</a> · <a href="120_comparison_grouped_lollipop.svg">SVG</a> · <a href="120_comparison_grouped_lollipop.png">PNG</a> · <a href="120_comparison_grouped_lollipop.xlsx">Excel</a> · <a href="120_comparison_grouped_lollipop.py">Python</a> · <a href="120_comparison_grouped_lollipop.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/172_circular_bar.png"><img src="gallery/172_circular_bar.png" alt="Circular bar chart" width="250" loading="lazy"></a><br>
<b>172 · Circular bar chart</b><br>
<sub>Categories arranged cyclically with radial value scale.</sub><br>
<sub><a href="172_circular_bar.pdf">PDF</a> · <a href="172_circular_bar.svg">SVG</a> · <a href="172_circular_bar.png">PNG</a> · <a href="172_circular_bar.xlsx">Excel</a> · <a href="172_circular_bar.py">Python</a> · <a href="172_circular_bar.source.tsv">TSV</a></sub>
</td>
</tr>
</table>

</details>

<details>
<summary><b>07 · Effect estimates &amp; uncertainty — 7 charts. Forest plots, confidence/prediction bands, error bars, bullets and forest–heatmap composites.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/14_uncertainty_forest_plot.png"><img src="gallery/14_uncertainty_forest_plot.png" alt="Forest + CI" width="250" loading="lazy"></a><br>
<b>014 · Forest + CI</b><br>
<sub>Effect estimates and confidence intervals.</sub><br>
<sub><a href="14_uncertainty_forest_plot.pdf">PDF</a> · <a href="14_uncertainty_forest_plot.svg">SVG</a> · <a href="14_uncertainty_forest_plot.png">PNG</a> · <a href="14_uncertainty_forest_plot.xlsx">Excel</a> · <a href="14_uncertainty_forest_plot.py">Python</a> · <a href="14_uncertainty_forest_plot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/078_prediction_interval_band.png"><img src="gallery/078_prediction_interval_band.png" alt="Prediction vs confidence band" width="250" loading="lazy"></a><br>
<b>078 · Prediction vs confidence band</b><br>
<sub>Mean CI and wider observation prediction interval.</sub><br>
<sub><a href="078_prediction_interval_band.pdf">PDF</a> · <a href="078_prediction_interval_band.svg">SVG</a> · <a href="078_prediction_interval_band.png">PNG</a> · <a href="078_prediction_interval_band.xlsx">Excel</a> · <a href="078_prediction_interval_band.py">Python</a> · <a href="078_prediction_interval_band.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/079_uncertainty_horizontal_errorbar.png"><img src="gallery/079_uncertainty_horizontal_errorbar.png" alt="Horizontal error bars" width="250" loading="lazy"></a><br>
<b>079 · Horizontal error bars</b><br>
<sub>Uncertainty on a continuous x quantity.</sub><br>
<sub><a href="079_uncertainty_horizontal_errorbar.pdf">PDF</a> · <a href="079_uncertainty_horizontal_errorbar.svg">SVG</a> · <a href="079_uncertainty_horizontal_errorbar.png">PNG</a> · <a href="079_uncertainty_horizontal_errorbar.xlsx">Excel</a> · <a href="079_uncertainty_horizontal_errorbar.py">Python</a> · <a href="079_uncertainty_horizontal_errorbar.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/118_uncertainty_bullet.png"><img src="gallery/118_uncertainty_bullet.png" alt="Bullet chart" width="250" loading="lazy"></a><br>
<b>118 · Bullet chart</b><br>
<sub>Actual value, target and qualitative ranges.</sub><br>
<sub><a href="118_uncertainty_bullet.pdf">PDF</a> · <a href="118_uncertainty_bullet.svg">SVG</a> · <a href="118_uncertainty_bullet.png">PNG</a> · <a href="118_uncertainty_bullet.xlsx">Excel</a> · <a href="118_uncertainty_bullet.py">Python</a> · <a href="118_uncertainty_bullet.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/122_forest_smd.png"><img src="gallery/122_forest_smd.png" alt="Standardized mean difference forest" width="250" loading="lazy"></a><br>
<b>122 · Standardized mean difference forest</b><br>
<sub>Comparable effect sizes and 95% CIs.</sub><br>
<sub><a href="122_forest_smd.pdf">PDF</a> · <a href="122_forest_smd.svg">SVG</a> · <a href="122_forest_smd.png">PNG</a> · <a href="122_forest_smd.xlsx">Excel</a> · <a href="122_forest_smd.py">Python</a> · <a href="122_forest_smd.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/123_forest_subgroup.png"><img src="gallery/123_forest_subgroup.png" alt="Subgroup forest" width="250" loading="lazy"></a><br>
<b>123 · Subgroup forest</b><br>
<sub>Effects across subgroups and interaction note.</sub><br>
<sub><a href="123_forest_subgroup.pdf">PDF</a> · <a href="123_forest_subgroup.svg">SVG</a> · <a href="123_forest_subgroup.png">PNG</a> · <a href="123_forest_subgroup.xlsx">Excel</a> · <a href="123_forest_subgroup.py">Python</a> · <a href="123_forest_subgroup.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/216_forest_heatmap_composite.png"><img src="gallery/216_forest_heatmap_composite.png" alt="Forest + heatmap composite" width="250" loading="lazy"></a><br>
<b>216 · Forest + heatmap composite</b><br>
<sub>Effect estimates alongside a compact study-level matrix.</sub><br>
<sub><a href="216_forest_heatmap_composite.pdf">PDF</a> · <a href="216_forest_heatmap_composite.svg">SVG</a> · <a href="216_forest_heatmap_composite.png">PNG</a> · <a href="216_forest_heatmap_composite.xlsx">Excel</a> · <a href="216_forest_heatmap_composite.py">Python</a> · <a href="216_forest_heatmap_composite.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>08 · Prediction, diagnostics &amp; explainability — 16 charts. ROC/PR, calibration, confusion, gains/lift, learning curves, thresholds and SHAP.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/15_prediction_calibration.png"><img src="gallery/15_prediction_calibration.png" alt="Calibration curve" width="250" loading="lazy"></a><br>
<b>015 · Calibration curve</b><br>
<sub>Observed event frequency against predicted probability.</sub><br>
<sub><a href="15_prediction_calibration.pdf">PDF</a> · <a href="15_prediction_calibration.svg">SVG</a> · <a href="15_prediction_calibration.png">PNG</a> · <a href="15_prediction_calibration.xlsx">Excel</a> · <a href="15_prediction_calibration.py">Python</a> · <a href="15_prediction_calibration.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/16_prediction_roc.png"><img src="gallery/16_prediction_roc.png" alt="ROC curve" width="250" loading="lazy"></a><br>
<b>016 · ROC curve</b><br>
<sub>Classifier discrimination across thresholds.</sub><br>
<sub><a href="16_prediction_roc.pdf">PDF</a> · <a href="16_prediction_roc.svg">SVG</a> · <a href="16_prediction_roc.png">PNG</a> · <a href="16_prediction_roc.xlsx">Excel</a> · <a href="16_prediction_roc.py">Python</a> · <a href="16_prediction_roc.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/17_prediction_pr.png"><img src="gallery/17_prediction_pr.png" alt="Precision-recall curve" width="250" loading="lazy"></a><br>
<b>017 · Precision-recall curve</b><br>
<sub>Precision and recall under class imbalance.</sub><br>
<sub><a href="17_prediction_pr.pdf">PDF</a> · <a href="17_prediction_pr.svg">SVG</a> · <a href="17_prediction_pr.png">PNG</a> · <a href="17_prediction_pr.xlsx">Excel</a> · <a href="17_prediction_pr.py">Python</a> · <a href="17_prediction_pr.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/41_clinical_decision_curve.png"><img src="gallery/41_clinical_decision_curve.png" alt="Decision curve" width="250" loading="lazy"></a><br>
<b>041 · Decision curve</b><br>
<sub>Net benefit across threshold probabilities.</sub><br>
<sub><a href="41_clinical_decision_curve.pdf">PDF</a> · <a href="41_clinical_decision_curve.svg">SVG</a> · <a href="41_clinical_decision_curve.png">PNG</a> · <a href="41_clinical_decision_curve.xlsx">Excel</a> · <a href="41_clinical_decision_curve.py">Python</a> · <a href="41_clinical_decision_curve.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/124_prediction_roc_multi.png"><img src="gallery/124_prediction_roc_multi.png" alt="Multi-model ROC" width="250" loading="lazy"></a><br>
<b>124 · Multi-model ROC</b><br>
<sub>Compare ROC curves with AUC and validation unit.</sub><br>
<sub><a href="124_prediction_roc_multi.pdf">PDF</a> · <a href="124_prediction_roc_multi.svg">SVG</a> · <a href="124_prediction_roc_multi.png">PNG</a> · <a href="124_prediction_roc_multi.xlsx">Excel</a> · <a href="124_prediction_roc_multi.py">Python</a> · <a href="124_prediction_roc_multi.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/125_prediction_pr_multi.png"><img src="gallery/125_prediction_pr_multi.png" alt="Multi-model PR" width="250" loading="lazy"></a><br>
<b>125 · Multi-model PR</b><br>
<sub>Compare precision-recall under imbalance.</sub><br>
<sub><a href="125_prediction_pr_multi.pdf">PDF</a> · <a href="125_prediction_pr_multi.svg">SVG</a> · <a href="125_prediction_pr_multi.png">PNG</a> · <a href="125_prediction_pr_multi.xlsx">Excel</a> · <a href="125_prediction_pr_multi.py">Python</a> · <a href="125_prediction_pr_multi.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/126_prediction_confusion.png"><img src="gallery/126_prediction_confusion.png" alt="Confusion matrix" width="250" loading="lazy"></a><br>
<b>126 · Confusion matrix</b><br>
<sub>Counts by true and predicted class.</sub><br>
<sub><a href="126_prediction_confusion.pdf">PDF</a> · <a href="126_prediction_confusion.svg">SVG</a> · <a href="126_prediction_confusion.png">PNG</a> · <a href="126_prediction_confusion.xlsx">Excel</a> · <a href="126_prediction_confusion.py">Python</a> · <a href="126_prediction_confusion.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/127_prediction_confusion_normalized.png"><img src="gallery/127_prediction_confusion_normalized.png" alt="Normalized confusion matrix" width="250" loading="lazy"></a><br>
<b>127 · Normalized confusion matrix</b><br>
<sub>Within-true-class recall fractions.</sub><br>
<sub><a href="127_prediction_confusion_normalized.pdf">PDF</a> · <a href="127_prediction_confusion_normalized.svg">SVG</a> · <a href="127_prediction_confusion_normalized.png">PNG</a> · <a href="127_prediction_confusion_normalized.xlsx">Excel</a> · <a href="127_prediction_confusion_normalized.py">Python</a> · <a href="127_prediction_confusion_normalized.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/128_prediction_gains.png"><img src="gallery/128_prediction_gains.png" alt="Cumulative gains" width="250" loading="lazy"></a><br>
<b>128 · Cumulative gains</b><br>
<sub>Cumulative captured positives by population fraction.</sub><br>
<sub><a href="128_prediction_gains.pdf">PDF</a> · <a href="128_prediction_gains.svg">SVG</a> · <a href="128_prediction_gains.png">PNG</a> · <a href="128_prediction_gains.xlsx">Excel</a> · <a href="128_prediction_gains.py">Python</a> · <a href="128_prediction_gains.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/129_prediction_lift.png"><img src="gallery/129_prediction_lift.png" alt="Lift curve" width="250" loading="lazy"></a><br>
<b>129 · Lift curve</b><br>
<sub>Response ratio versus random baseline by fraction.</sub><br>
<sub><a href="129_prediction_lift.pdf">PDF</a> · <a href="129_prediction_lift.svg">SVG</a> · <a href="129_prediction_lift.png">PNG</a> · <a href="129_prediction_lift.xlsx">Excel</a> · <a href="129_prediction_lift.py">Python</a> · <a href="129_prediction_lift.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/130_prediction_calibration_hist.png"><img src="gallery/130_prediction_calibration_hist.png" alt="Calibration + score histogram" width="250" loading="lazy"></a><br>
<b>130 · Calibration + score histogram</b><br>
<sub>Reliability and prediction-score support together.</sub><br>
<sub><a href="130_prediction_calibration_hist.pdf">PDF</a> · <a href="130_prediction_calibration_hist.svg">SVG</a> · <a href="130_prediction_calibration_hist.png">PNG</a> · <a href="130_prediction_calibration_hist.xlsx">Excel</a> · <a href="130_prediction_calibration_hist.py">Python</a> · <a href="130_prediction_calibration_hist.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/131_prediction_learning_curve.png"><img src="gallery/131_prediction_learning_curve.png" alt="Learning curve" width="250" loading="lazy"></a><br>
<b>131 · Learning curve</b><br>
<sub>Training and validation score versus sample size.</sub><br>
<sub><a href="131_prediction_learning_curve.pdf">PDF</a> · <a href="131_prediction_learning_curve.svg">SVG</a> · <a href="131_prediction_learning_curve.png">PNG</a> · <a href="131_prediction_learning_curve.xlsx">Excel</a> · <a href="131_prediction_learning_curve.py">Python</a> · <a href="131_prediction_learning_curve.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/132_prediction_validation_curve.png"><img src="gallery/132_prediction_validation_curve.png" alt="Validation curve" width="250" loading="lazy"></a><br>
<b>132 · Validation curve</b><br>
<sub>Model complexity and bias-variance trade-off.</sub><br>
<sub><a href="132_prediction_validation_curve.pdf">PDF</a> · <a href="132_prediction_validation_curve.svg">SVG</a> · <a href="132_prediction_validation_curve.png">PNG</a> · <a href="132_prediction_validation_curve.xlsx">Excel</a> · <a href="132_prediction_validation_curve.py">Python</a> · <a href="132_prediction_validation_curve.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/133_prediction_risk_distribution.png"><img src="gallery/133_prediction_risk_distribution.png" alt="Risk-score distribution" width="250" loading="lazy"></a><br>
<b>133 · Risk-score distribution</b><br>
<sub>Score separation by outcome with threshold.</sub><br>
<sub><a href="133_prediction_risk_distribution.pdf">PDF</a> · <a href="133_prediction_risk_distribution.svg">SVG</a> · <a href="133_prediction_risk_distribution.png">PNG</a> · <a href="133_prediction_risk_distribution.xlsx">Excel</a> · <a href="133_prediction_risk_distribution.py">Python</a> · <a href="133_prediction_risk_distribution.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/134_prediction_threshold_metrics.png"><img src="gallery/134_prediction_threshold_metrics.png" alt="Threshold metric trade-off" width="250" loading="lazy"></a><br>
<b>134 · Threshold metric trade-off</b><br>
<sub>Sensitivity, specificity, precision and F1 versus threshold.</sub><br>
<sub><a href="134_prediction_threshold_metrics.pdf">PDF</a> · <a href="134_prediction_threshold_metrics.svg">SVG</a> · <a href="134_prediction_threshold_metrics.png">PNG</a> · <a href="134_prediction_threshold_metrics.xlsx">Excel</a> · <a href="134_prediction_threshold_metrics.py">Python</a> · <a href="134_prediction_threshold_metrics.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/135_shap_summary.png"><img src="gallery/135_shap_summary.png" alt="SHAP summary beeswarm" width="250" loading="lazy"></a><br>
<b>135 · SHAP summary beeswarm</b><br>
<sub>Feature effects and direction for model explanations.</sub><br>
<sub><a href="135_shap_summary.pdf">PDF</a> · <a href="135_shap_summary.svg">SVG</a> · <a href="135_shap_summary.png">PNG</a> · <a href="135_shap_summary.xlsx">Excel</a> · <a href="135_shap_summary.py">Python</a> · <a href="135_shap_summary.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>09 · Survival, oncology &amp; clinical trajectories — 10 charts. Kaplan–Meier, cumulative incidence, risk tables, Cox forest, swimmer, spider and waterfall.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/18_survival_kaplan_meier.png"><img src="gallery/18_survival_kaplan_meier.png" alt="Kaplan-Meier" width="250" loading="lazy"></a><br>
<b>018 · Kaplan-Meier</b><br>
<sub>Time-to-event probability and censoring.</sub><br>
<sub><a href="18_survival_kaplan_meier.pdf">PDF</a> · <a href="18_survival_kaplan_meier.svg">SVG</a> · <a href="18_survival_kaplan_meier.png">PNG</a> · <a href="18_survival_kaplan_meier.xlsx">Excel</a> · <a href="18_survival_kaplan_meier.py">Python</a> · <a href="18_survival_kaplan_meier.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/40_clinical_swimmer.png"><img src="gallery/40_clinical_swimmer.png" alt="Swimmer plot" width="250" loading="lazy"></a><br>
<b>040 · Swimmer plot</b><br>
<sub>Patient follow-up bars and event markers.</sub><br>
<sub><a href="40_clinical_swimmer.pdf">PDF</a> · <a href="40_clinical_swimmer.svg">SVG</a> · <a href="40_clinical_swimmer.png">PNG</a> · <a href="40_clinical_swimmer.xlsx">Excel</a> · <a href="40_clinical_swimmer.py">Python</a> · <a href="40_clinical_swimmer.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/42_clinical_waterfall.png"><img src="gallery/42_clinical_waterfall.png" alt="Waterfall plot" width="250" loading="lazy"></a><br>
<b>042 · Waterfall plot</b><br>
<sub>Per-subject change sorted by magnitude.</sub><br>
<sub><a href="42_clinical_waterfall.pdf">PDF</a> · <a href="42_clinical_waterfall.svg">SVG</a> · <a href="42_clinical_waterfall.png">PNG</a> · <a href="42_clinical_waterfall.xlsx">Excel</a> · <a href="42_clinical_waterfall.py">Python</a> · <a href="42_clinical_waterfall.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/136_survival_risk_table.png"><img src="gallery/136_survival_risk_table.png" alt="Kaplan-Meier + risk table" width="250" loading="lazy"></a><br>
<b>136 · Kaplan-Meier + risk table</b><br>
<sub>Survival curves and number at risk over time.</sub><br>
<sub><a href="136_survival_risk_table.pdf">PDF</a> · <a href="136_survival_risk_table.svg">SVG</a> · <a href="136_survival_risk_table.png">PNG</a> · <a href="136_survival_risk_table.xlsx">Excel</a> · <a href="136_survival_risk_table.py">Python</a> · <a href="136_survival_risk_table.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/137_survival_faceted.png"><img src="gallery/137_survival_faceted.png" alt="Faceted Kaplan-Meier" width="250" loading="lazy"></a><br>
<b>137 · Faceted Kaplan-Meier</b><br>
<sub>Stratified survival panels on shared axes.</sub><br>
<sub><a href="137_survival_faceted.pdf">PDF</a> · <a href="137_survival_faceted.svg">SVG</a> · <a href="137_survival_faceted.png">PNG</a> · <a href="137_survival_faceted.xlsx">Excel</a> · <a href="137_survival_faceted.py">Python</a> · <a href="137_survival_faceted.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/138_survival_cumulative_incidence.png"><img src="gallery/138_survival_cumulative_incidence.png" alt="Cumulative incidence" width="250" loading="lazy"></a><br>
<b>138 · Cumulative incidence</b><br>
<sub>Event probability with competing-risk distinction.</sub><br>
<sub><a href="138_survival_cumulative_incidence.pdf">PDF</a> · <a href="138_survival_cumulative_incidence.svg">SVG</a> · <a href="138_survival_cumulative_incidence.png">PNG</a> · <a href="138_survival_cumulative_incidence.xlsx">Excel</a> · <a href="138_survival_cumulative_incidence.py">Python</a> · <a href="138_survival_cumulative_incidence.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/139_clinical_cox_forest.png"><img src="gallery/139_clinical_cox_forest.png" alt="Cox hazard forest" width="250" loading="lazy"></a><br>
<b>139 · Cox hazard forest</b><br>
<sub>Hazard ratios on log scale with CI and reference 1.</sub><br>
<sub><a href="139_clinical_cox_forest.pdf">PDF</a> · <a href="139_clinical_cox_forest.svg">SVG</a> · <a href="139_clinical_cox_forest.png">PNG</a> · <a href="139_clinical_cox_forest.xlsx">Excel</a> · <a href="139_clinical_cox_forest.py">Python</a> · <a href="139_clinical_cox_forest.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/140_clinical_swimmer_events.png"><img src="gallery/140_clinical_swimmer_events.png" alt="Swimmer with multiple events" width="250" loading="lazy"></a><br>
<b>140 · Swimmer with multiple events</b><br>
<sub>Treatment bars, response and several event types.</sub><br>
<sub><a href="140_clinical_swimmer_events.pdf">PDF</a> · <a href="140_clinical_swimmer_events.svg">SVG</a> · <a href="140_clinical_swimmer_events.png">PNG</a> · <a href="140_clinical_swimmer_events.xlsx">Excel</a> · <a href="140_clinical_swimmer_events.py">Python</a> · <a href="140_clinical_swimmer_events.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/141_clinical_spider.png"><img src="gallery/141_clinical_spider.png" alt="Spider trajectories" width="250" loading="lazy"></a><br>
<b>141 · Spider trajectories</b><br>
<sub>Longitudinal tumor change per patient.</sub><br>
<sub><a href="141_clinical_spider.pdf">PDF</a> · <a href="141_clinical_spider.svg">SVG</a> · <a href="141_clinical_spider.png">PNG</a> · <a href="141_clinical_spider.xlsx">Excel</a> · <a href="141_clinical_spider.py">Python</a> · <a href="141_clinical_spider.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/142_clinical_waterfall_annotated.png"><img src="gallery/142_clinical_waterfall_annotated.png" alt="Clinical waterfall + response" width="250" loading="lazy"></a><br>
<b>142 · Clinical waterfall + response</b><br>
<sub>Sorted change with response categories and thresholds.</sub><br>
<sub><a href="142_clinical_waterfall_annotated.pdf">PDF</a> · <a href="142_clinical_waterfall_annotated.svg">SVG</a> · <a href="142_clinical_waterfall_annotated.png">PNG</a> · <a href="142_clinical_waterfall_annotated.xlsx">Excel</a> · <a href="142_clinical_waterfall_annotated.py">Python</a> · <a href="142_clinical_waterfall_annotated.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>10 · Sets, intersections &amp; flows — 11 charts. Venn/Euler/UpSet, membership matrices, Sankey/alluvial, parallel sets and chord diagrams.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/19_sets_venn.png"><img src="gallery/19_sets_venn.png" alt="Three-set Venn" width="250" loading="lazy"></a><br>
<b>019 · Three-set Venn</b><br>
<sub>Intersections among two or three sets.</sub><br>
<sub><a href="19_sets_venn.pdf">PDF</a> · <a href="19_sets_venn.svg">SVG</a> · <a href="19_sets_venn.png">PNG</a> · <a href="19_sets_venn.xlsx">Excel</a> · <a href="19_sets_venn.py">Python</a> · <a href="19_sets_venn.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/20_sets_upset.png"><img src="gallery/20_sets_upset.png" alt="UpSet" width="250" loading="lazy"></a><br>
<b>020 · UpSet</b><br>
<sub>Intersection size, set size and membership matrix.</sub><br>
<sub><a href="20_sets_upset.pdf">PDF</a> · <a href="20_sets_upset.svg">SVG</a> · <a href="20_sets_upset.png">PNG</a> · <a href="20_sets_upset.xlsx">Excel</a> · <a href="20_sets_upset.py">Python</a> · <a href="20_sets_upset.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/21_flow_sankey.png"><img src="gallery/21_flow_sankey.png" alt="Sankey / alluvial" width="250" loading="lazy"></a><br>
<b>021 · Sankey / alluvial</b><br>
<sub>Quantity-conserving flows between stages.</sub><br>
<sub><a href="21_flow_sankey.pdf">PDF</a> · <a href="21_flow_sankey.svg">SVG</a> · <a href="21_flow_sankey.png">PNG</a> · <a href="21_flow_sankey.xlsx">Excel</a> · <a href="21_flow_sankey.py">Python</a> · <a href="21_flow_sankey.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/143_flow_response_sankey.png"><img src="gallery/143_flow_response_sankey.png" alt="Response transition Sankey" width="250" loading="lazy"></a><br>
<b>143 · Response transition Sankey</b><br>
<sub>Patient category flows between time points.</sub><br>
<sub><a href="143_flow_response_sankey.pdf">PDF</a> · <a href="143_flow_response_sankey.svg">SVG</a> · <a href="143_flow_response_sankey.png">PNG</a> · <a href="143_flow_response_sankey.xlsx">Excel</a> · <a href="143_flow_response_sankey.py">Python</a> · <a href="143_flow_response_sankey.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/144_flow_alluvial_cohort.png"><img src="gallery/144_flow_alluvial_cohort.png" alt="Alluvial cohort transitions" width="250" loading="lazy"></a><br>
<b>144 · Alluvial cohort transitions</b><br>
<sub>Stratum-preserving flows across stages.</sub><br>
<sub><a href="144_flow_alluvial_cohort.pdf">PDF</a> · <a href="144_flow_alluvial_cohort.svg">SVG</a> · <a href="144_flow_alluvial_cohort.png">PNG</a> · <a href="144_flow_alluvial_cohort.xlsx">Excel</a> · <a href="144_flow_alluvial_cohort.py">Python</a> · <a href="144_flow_alluvial_cohort.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/145_sets_parallel.png"><img src="gallery/145_sets_parallel.png" alt="Parallel sets" width="250" loading="lazy"></a><br>
<b>145 · Parallel sets</b><br>
<sub>Categorical membership combinations and counts.</sub><br>
<sub><a href="145_sets_parallel.pdf">PDF</a> · <a href="145_sets_parallel.svg">SVG</a> · <a href="145_sets_parallel.png">PNG</a> · <a href="145_sets_parallel.xlsx">Excel</a> · <a href="145_sets_parallel.py">Python</a> · <a href="145_sets_parallel.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/146_network_chord.png"><img src="gallery/146_network_chord.png" alt="Chord relationship diagram" width="250" loading="lazy"></a><br>
<b>146 · Chord relationship diagram</b><br>
<sub>Directed/bidirectional aggregate flows among groups.</sub><br>
<sub><a href="146_network_chord.pdf">PDF</a> · <a href="146_network_chord.svg">SVG</a> · <a href="146_network_chord.png">PNG</a> · <a href="146_network_chord.xlsx">Excel</a> · <a href="146_network_chord.py">Python</a> · <a href="146_network_chord.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/148_sets_membership_matrix.png"><img src="gallery/148_sets_membership_matrix.png" alt="Set membership matrix" width="250" loading="lazy"></a><br>
<b>148 · Set membership matrix</b><br>
<sub>Items by set with compact presence/absence marks.</sub><br>
<sub><a href="148_sets_membership_matrix.pdf">PDF</a> · <a href="148_sets_membership_matrix.svg">SVG</a> · <a href="148_sets_membership_matrix.png">PNG</a> · <a href="148_sets_membership_matrix.xlsx">Excel</a> · <a href="148_sets_membership_matrix.py">Python</a> · <a href="148_sets_membership_matrix.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/149_sets_venn_two.png"><img src="gallery/149_sets_venn_two.png" alt="Two-set Venn" width="250" loading="lazy"></a><br>
<b>149 · Two-set Venn</b><br>
<sub>Exact overlap of two sets.</sub><br>
<sub><a href="149_sets_venn_two.pdf">PDF</a> · <a href="149_sets_venn_two.svg">SVG</a> · <a href="149_sets_venn_two.png">PNG</a> · <a href="149_sets_venn_two.xlsx">Excel</a> · <a href="149_sets_venn_two.py">Python</a> · <a href="149_sets_venn_two.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/150_sets_euler_three.png"><img src="gallery/150_sets_euler_three.png" alt="Three-set Euler approximation" width="250" loading="lazy"></a><br>
<b>150 · Three-set Euler approximation</b><br>
<sub>Proportional-ish overlap only when geometry is feasible.</sub><br>
<sub><a href="150_sets_euler_three.pdf">PDF</a> · <a href="150_sets_euler_three.svg">SVG</a> · <a href="150_sets_euler_three.png">PNG</a> · <a href="150_sets_euler_three.xlsx">Excel</a> · <a href="150_sets_euler_three.py">Python</a> · <a href="150_sets_euler_three.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/151_sets_heatmap.png"><img src="gallery/151_sets_heatmap.png" alt="Set similarity heatmap" width="250" loading="lazy"></a><br>
<b>151 · Set similarity heatmap</b><br>
<sub>Jaccard/overlap coefficients between sets.</sub><br>
<sub><a href="151_sets_heatmap.pdf">PDF</a> · <a href="151_sets_heatmap.svg">SVG</a> · <a href="151_sets_heatmap.png">PNG</a> · <a href="151_sets_heatmap.xlsx">Excel</a> · <a href="151_sets_heatmap.py">Python</a> · <a href="151_sets_heatmap.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>11 · Omics, single-cell &amp; genomics — 22 charts. Embeddings, oncoprint, CNV/coverage/ideogram/synteny, WGCNA, deconvolution and qPCR.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/24_signal_genomic_tracks.png"><img src="gallery/24_signal_genomic_tracks.png" alt="Genomic tracks" width="250" loading="lazy"></a><br>
<b>024 · Genomic tracks</b><br>
<sub>Shared genomic coordinates and annotation tracks.</sub><br>
<sub><a href="24_signal_genomic_tracks.pdf">PDF</a> · <a href="24_signal_genomic_tracks.svg">SVG</a> · <a href="24_signal_genomic_tracks.png">PNG</a> · <a href="24_signal_genomic_tracks.xlsx">Excel</a> · <a href="24_signal_genomic_tracks.py">Python</a> · <a href="24_signal_genomic_tracks.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/35_singlecell_marker_dotplot.png"><img src="gallery/35_singlecell_marker_dotplot.png" alt="Marker dot plot" width="250" loading="lazy"></a><br>
<b>035 · Marker dot plot</b><br>
<sub>Mean expression and percent expressing cells.</sub><br>
<sub><a href="35_singlecell_marker_dotplot.pdf">PDF</a> · <a href="35_singlecell_marker_dotplot.svg">SVG</a> · <a href="35_singlecell_marker_dotplot.png">PNG</a> · <a href="35_singlecell_marker_dotplot.xlsx">Excel</a> · <a href="35_singlecell_marker_dotplot.py">Python</a> · <a href="35_singlecell_marker_dotplot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/36_genomics_oncoprint.png"><img src="gallery/36_genomics_oncoprint.png" alt="OncoPrint" width="250" loading="lazy"></a><br>
<b>036 · OncoPrint</b><br>
<sub>Mutation types across samples and genes.</sub><br>
<sub><a href="36_genomics_oncoprint.pdf">PDF</a> · <a href="36_genomics_oncoprint.svg">SVG</a> · <a href="36_genomics_oncoprint.png">PNG</a> · <a href="36_genomics_oncoprint.xlsx">Excel</a> · <a href="36_genomics_oncoprint.py">Python</a> · <a href="36_genomics_oncoprint.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/43_singlecell_umap.png"><img src="gallery/43_singlecell_umap.png" alt="UMAP embedding" width="250" loading="lazy"></a><br>
<b>043 · UMAP embedding</b><br>
<sub>Low-dimensional cell neighborhoods.</sub><br>
<sub><a href="43_singlecell_umap.pdf">PDF</a> · <a href="43_singlecell_umap.svg">SVG</a> · <a href="43_singlecell_umap.png">PNG</a> · <a href="43_singlecell_umap.xlsx">Excel</a> · <a href="43_singlecell_umap.py">Python</a> · <a href="43_singlecell_umap.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/101_singlecell_tsne.png"><img src="gallery/101_singlecell_tsne.png" alt="t-SNE embedding" width="250" loading="lazy"></a><br>
<b>101 · t-SNE embedding</b><br>
<sub>Local neighborhood embedding and settings.</sub><br>
<sub><a href="101_singlecell_tsne.pdf">PDF</a> · <a href="101_singlecell_tsne.svg">SVG</a> · <a href="101_singlecell_tsne.png">PNG</a> · <a href="101_singlecell_tsne.xlsx">Excel</a> · <a href="101_singlecell_tsne.py">Python</a> · <a href="101_singlecell_tsne.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/102_singlecell_umap_facets.png"><img src="gallery/102_singlecell_umap_facets.png" alt="UMAP facets by condition" width="250" loading="lazy"></a><br>
<b>102 · UMAP facets by condition</b><br>
<sub>Separate condition panels on shared coordinates.</sub><br>
<sub><a href="102_singlecell_umap_facets.pdf">PDF</a> · <a href="102_singlecell_umap_facets.svg">SVG</a> · <a href="102_singlecell_umap_facets.png">PNG</a> · <a href="102_singlecell_umap_facets.xlsx">Excel</a> · <a href="102_singlecell_umap_facets.py">Python</a> · <a href="102_singlecell_umap_facets.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/147_genomics_circos_links.png"><img src="gallery/147_genomics_circos_links.png" alt="Circular genomic links" width="250" loading="lazy"></a><br>
<b>147 · Circular genomic links</b><br>
<sub>Links and tracks in a circular coordinate layout.</sub><br>
<sub><a href="147_genomics_circos_links.pdf">PDF</a> · <a href="147_genomics_circos_links.svg">SVG</a> · <a href="147_genomics_circos_links.png">PNG</a> · <a href="147_genomics_circos_links.xlsx">Excel</a> · <a href="147_genomics_circos_links.py">Python</a> · <a href="147_genomics_circos_links.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/164_wgcna_dendrogram.png"><img src="gallery/164_wgcna_dendrogram.png" alt="WGCNA clustering dendrogram" width="250" loading="lazy"></a><br>
<b>164 · WGCNA clustering dendrogram</b><br>
<sub>Gene modules from hierarchical clustering.</sub><br>
<sub><a href="164_wgcna_dendrogram.pdf">PDF</a> · <a href="164_wgcna_dendrogram.svg">SVG</a> · <a href="164_wgcna_dendrogram.png">PNG</a> · <a href="164_wgcna_dendrogram.xlsx">Excel</a> · <a href="164_wgcna_dendrogram.py">Python</a> · <a href="164_wgcna_dendrogram.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/165_wgcna_module_trait.png"><img src="gallery/165_wgcna_module_trait.png" alt="Module-trait heatmap" width="250" loading="lazy"></a><br>
<b>165 · Module-trait heatmap</b><br>
<sub>Module-trait correlations and P values.</sub><br>
<sub><a href="165_wgcna_module_trait.pdf">PDF</a> · <a href="165_wgcna_module_trait.svg">SVG</a> · <a href="165_wgcna_module_trait.png">PNG</a> · <a href="165_wgcna_module_trait.xlsx">Excel</a> · <a href="165_wgcna_module_trait.py">Python</a> · <a href="165_wgcna_module_trait.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/166_wgcna_eigengene.png"><img src="gallery/166_wgcna_eigengene.png" alt="Module eigengene trajectories" width="250" loading="lazy"></a><br>
<b>166 · Module eigengene trajectories</b><br>
<sub>First module profile across samples or conditions.</sub><br>
<sub><a href="166_wgcna_eigengene.pdf">PDF</a> · <a href="166_wgcna_eigengene.svg">SVG</a> · <a href="166_wgcna_eigengene.png">PNG</a> · <a href="166_wgcna_eigengene.xlsx">Excel</a> · <a href="166_wgcna_eigengene.py">Python</a> · <a href="166_wgcna_eigengene.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/167_oncoprint_annotated.png"><img src="gallery/167_oncoprint_annotated.png" alt="OncoPrint + clinical tracks" width="250" loading="lazy"></a><br>
<b>167 · OncoPrint + clinical tracks</b><br>
<sub>Mutation matrix with sample annotations and frequencies.</sub><br>
<sub><a href="167_oncoprint_annotated.pdf">PDF</a> · <a href="167_oncoprint_annotated.svg">SVG</a> · <a href="167_oncoprint_annotated.png">PNG</a> · <a href="167_oncoprint_annotated.xlsx">Excel</a> · <a href="167_oncoprint_annotated.py">Python</a> · <a href="167_oncoprint_annotated.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/168_mutation_lollipop.png"><img src="gallery/168_mutation_lollipop.png" alt="Mutation lollipop" width="250" loading="lazy"></a><br>
<b>168 · Mutation lollipop</b><br>
<sub>Variant positions along a protein/domain axis.</sub><br>
<sub><a href="168_mutation_lollipop.pdf">PDF</a> · <a href="168_mutation_lollipop.svg">SVG</a> · <a href="168_mutation_lollipop.png">PNG</a> · <a href="168_mutation_lollipop.xlsx">Excel</a> · <a href="168_mutation_lollipop.py">Python</a> · <a href="168_mutation_lollipop.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/169_genomics_cnv_segments.png"><img src="gallery/169_genomics_cnv_segments.png" alt="CNV segment tracks" width="250" loading="lazy"></a><br>
<b>169 · CNV segment tracks</b><br>
<sub>Copy-number segments across genomic bins/samples.</sub><br>
<sub><a href="169_genomics_cnv_segments.pdf">PDF</a> · <a href="169_genomics_cnv_segments.svg">SVG</a> · <a href="169_genomics_cnv_segments.png">PNG</a> · <a href="169_genomics_cnv_segments.xlsx">Excel</a> · <a href="169_genomics_cnv_segments.py">Python</a> · <a href="169_genomics_cnv_segments.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/170_genomics_coverage.png"><img src="gallery/170_genomics_coverage.png" alt="Coverage + annotation" width="250" loading="lazy"></a><br>
<b>170 · Coverage + annotation</b><br>
<sub>Aligned coverage tracks and gene model.</sub><br>
<sub><a href="170_genomics_coverage.pdf">PDF</a> · <a href="170_genomics_coverage.svg">SVG</a> · <a href="170_genomics_coverage.png">PNG</a> · <a href="170_genomics_coverage.xlsx">Excel</a> · <a href="170_genomics_coverage.py">Python</a> · <a href="170_genomics_coverage.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/171_circular_tree_heatmap.png"><img src="gallery/171_circular_tree_heatmap.png" alt="Circular tree + heatmap tracks" width="250" loading="lazy"></a><br>
<b>171 · Circular tree + heatmap tracks</b><br>
<sub>Circular hierarchy with several concentric metadata tracks.</sub><br>
<sub><a href="171_circular_tree_heatmap.pdf">PDF</a> · <a href="171_circular_tree_heatmap.svg">SVG</a> · <a href="171_circular_tree_heatmap.png">PNG</a> · <a href="171_circular_tree_heatmap.xlsx">Excel</a> · <a href="171_circular_tree_heatmap.py">Python</a> · <a href="171_circular_tree_heatmap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/173_genomic_ideogram.png"><img src="gallery/173_genomic_ideogram.png" alt="Genomic ideogram" width="250" loading="lazy"></a><br>
<b>173 · Genomic ideogram</b><br>
<sub>Chromosome lengths, centromeres and selected loci.</sub><br>
<sub><a href="173_genomic_ideogram.pdf">PDF</a> · <a href="173_genomic_ideogram.svg">SVG</a> · <a href="173_genomic_ideogram.png">PNG</a> · <a href="173_genomic_ideogram.xlsx">Excel</a> · <a href="173_genomic_ideogram.py">Python</a> · <a href="173_genomic_ideogram.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/174_genome_synteny_arcs.png"><img src="gallery/174_genome_synteny_arcs.png" alt="Synteny / genomic arcs" width="250" loading="lazy"></a><br>
<b>174 · Synteny / genomic arcs</b><br>
<sub>Corresponding intervals connected between two genomes.</sub><br>
<sub><a href="174_genome_synteny_arcs.pdf">PDF</a> · <a href="174_genome_synteny_arcs.svg">SVG</a> · <a href="174_genome_synteny_arcs.png">PNG</a> · <a href="174_genome_synteny_arcs.xlsx">Excel</a> · <a href="174_genome_synteny_arcs.py">Python</a> · <a href="174_genome_synteny_arcs.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/177_sample_correlation_tree.png"><img src="gallery/177_sample_correlation_tree.png" alt="Sample correlation + clustering" width="250" loading="lazy"></a><br>
<b>177 · Sample correlation + clustering</b><br>
<sub>Sample similarity matrix and hierarchical ordering.</sub><br>
<sub><a href="177_sample_correlation_tree.pdf">PDF</a> · <a href="177_sample_correlation_tree.svg">SVG</a> · <a href="177_sample_correlation_tree.png">PNG</a> · <a href="177_sample_correlation_tree.xlsx">Excel</a> · <a href="177_sample_correlation_tree.py">Python</a> · <a href="177_sample_correlation_tree.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/179_deconvolution_stacked.png"><img src="gallery/179_deconvolution_stacked.png" alt="Cell-type composition bars" width="250" loading="lazy"></a><br>
<b>179 · Cell-type composition bars</b><br>
<sub>Estimated cell fractions per sample; uncertainty stated.</sub><br>
<sub><a href="179_deconvolution_stacked.pdf">PDF</a> · <a href="179_deconvolution_stacked.svg">SVG</a> · <a href="179_deconvolution_stacked.png">PNG</a> · <a href="179_deconvolution_stacked.xlsx">Excel</a> · <a href="179_deconvolution_stacked.py">Python</a> · <a href="179_deconvolution_stacked.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/180_cell_communication_heatmap.png"><img src="gallery/180_cell_communication_heatmap.png" alt="Cell communication heatmap" width="250" loading="lazy"></a><br>
<b>180 · Cell communication heatmap</b><br>
<sub>Aggregated ligand-receptor scores between sender/receiver groups.</sub><br>
<sub><a href="180_cell_communication_heatmap.pdf">PDF</a> · <a href="180_cell_communication_heatmap.svg">SVG</a> · <a href="180_cell_communication_heatmap.png">PNG</a> · <a href="180_cell_communication_heatmap.xlsx">Excel</a> · <a href="180_cell_communication_heatmap.py">Python</a> · <a href="180_cell_communication_heatmap.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/189_qpcr_amplification.png"><img src="gallery/189_qpcr_amplification.png" alt="qPCR amplification curves" width="250" loading="lazy"></a><br>
<b>189 · qPCR amplification curves</b><br>
<sub>Fluorescence cycles and threshold line.</sub><br>
<sub><a href="189_qpcr_amplification.pdf">PDF</a> · <a href="189_qpcr_amplification.svg">SVG</a> · <a href="189_qpcr_amplification.png">PNG</a> · <a href="189_qpcr_amplification.xlsx">Excel</a> · <a href="189_qpcr_amplification.py">Python</a> · <a href="189_qpcr_amplification.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/190_qpcr_melt.png"><img src="gallery/190_qpcr_melt.png" alt="qPCR melt curves" width="250" loading="lazy"></a><br>
<b>190 · qPCR melt curves</b><br>
<sub>Derivative melt peaks and specificity check.</sub><br>
<sub><a href="190_qpcr_melt.pdf">PDF</a> · <a href="190_qpcr_melt.svg">SVG</a> · <a href="190_qpcr_melt.png">PNG</a> · <a href="190_qpcr_melt.xlsx">Excel</a> · <a href="190_qpcr_melt.py">Python</a> · <a href="190_qpcr_melt.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>12 · Differential signals &amp; enrichment — 19 charts. Volcano/MA/Manhattan/GWAS Q–Q, CRISPR screen, GSEA, enrichment dots/bars/networks/maps.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/33_differential_volcano.png"><img src="gallery/33_differential_volcano.png" alt="Volcano" width="250" loading="lazy"></a><br>
<b>033 · Volcano</b><br>
<sub>Effect size and significance with thresholds.</sub><br>
<sub><a href="33_differential_volcano.pdf">PDF</a> · <a href="33_differential_volcano.svg">SVG</a> · <a href="33_differential_volcano.png">PNG</a> · <a href="33_differential_volcano.xlsx">Excel</a> · <a href="33_differential_volcano.py">Python</a> · <a href="33_differential_volcano.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/34_differential_manhattan.png"><img src="gallery/34_differential_manhattan.png" alt="Manhattan plot" width="250" loading="lazy"></a><br>
<b>034 · Manhattan plot</b><br>
<sub>Association signals along genomic coordinates.</sub><br>
<sub><a href="34_differential_manhattan.pdf">PDF</a> · <a href="34_differential_manhattan.svg">SVG</a> · <a href="34_differential_manhattan.png">PNG</a> · <a href="34_differential_manhattan.xlsx">Excel</a> · <a href="34_differential_manhattan.py">Python</a> · <a href="34_differential_manhattan.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/44_differential_effect_comparison.png"><img src="gallery/44_differential_effect_comparison.png" alt="Dual-condition effect comparison" width="250" loading="lazy"></a><br>
<b>044 · Dual-condition effect comparison</b><br>
<sub>Agreement and condition-specific effects.</sub><br>
<sub><a href="44_differential_effect_comparison.pdf">PDF</a> · <a href="44_differential_effect_comparison.svg">SVG</a> · <a href="44_differential_effect_comparison.png">PNG</a> · <a href="44_differential_effect_comparison.xlsx">Excel</a> · <a href="44_differential_effect_comparison.py">Python</a> · <a href="44_differential_effect_comparison.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/45_enrichment_grouped_bubble.png"><img src="gallery/45_enrichment_grouped_bubble.png" alt="Grouped enrichment bubble" width="250" loading="lazy"></a><br>
<b>045 · Grouped enrichment bubble</b><br>
<sub>Significance, effect and gene count across pathways.</sub><br>
<sub><a href="45_enrichment_grouped_bubble.pdf">PDF</a> · <a href="45_enrichment_grouped_bubble.svg">SVG</a> · <a href="45_enrichment_grouped_bubble.png">PNG</a> · <a href="45_enrichment_grouped_bubble.xlsx">Excel</a> · <a href="45_enrichment_grouped_bubble.py">Python</a> · <a href="45_enrichment_grouped_bubble.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/152_volcano_faceted.png"><img src="gallery/152_volcano_faceted.png" alt="Faceted volcano" width="250" loading="lazy"></a><br>
<b>152 · Faceted volcano</b><br>
<sub>Effect/significance across conditions on shared scales.</sub><br>
<sub><a href="152_volcano_faceted.pdf">PDF</a> · <a href="152_volcano_faceted.svg">SVG</a> · <a href="152_volcano_faceted.png">PNG</a> · <a href="152_volcano_faceted.xlsx">Excel</a> · <a href="152_volcano_faceted.py">Python</a> · <a href="152_volcano_faceted.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/153_differential_ma.png"><img src="gallery/153_differential_ma.png" alt="MA plot" width="250" loading="lazy"></a><br>
<b>153 · MA plot</b><br>
<sub>Effect size versus mean abundance with zero line.</sub><br>
<sub><a href="153_differential_ma.pdf">PDF</a> · <a href="153_differential_ma.svg">SVG</a> · <a href="153_differential_ma.png">PNG</a> · <a href="153_differential_ma.xlsx">Excel</a> · <a href="153_differential_ma.py">Python</a> · <a href="153_differential_ma.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/154_volcano_labeled.png"><img src="gallery/154_volcano_labeled.png" alt="Volcano with priority labels" width="250" loading="lazy"></a><br>
<b>154 · Volcano with priority labels</b><br>
<sub>Top annotated features with collision-aware labels.</sub><br>
<sub><a href="154_volcano_labeled.pdf">PDF</a> · <a href="154_volcano_labeled.svg">SVG</a> · <a href="154_volcano_labeled.png">PNG</a> · <a href="154_volcano_labeled.xlsx">Excel</a> · <a href="154_volcano_labeled.py">Python</a> · <a href="154_volcano_labeled.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/155_volcano_enrichment_composite.png"><img src="gallery/155_volcano_enrichment_composite.png" alt="Volcano + enrichment composite" width="250" loading="lazy"></a><br>
<b>155 · Volcano + enrichment composite</b><br>
<sub>Global differential view and selected pathway roles.</sub><br>
<sub><a href="155_volcano_enrichment_composite.pdf">PDF</a> · <a href="155_volcano_enrichment_composite.svg">SVG</a> · <a href="155_volcano_enrichment_composite.png">PNG</a> · <a href="155_volcano_enrichment_composite.xlsx">Excel</a> · <a href="155_volcano_enrichment_composite.py">Python</a> · <a href="155_volcano_enrichment_composite.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/156_manhattan_labeled.png"><img src="gallery/156_manhattan_labeled.png" alt="Manhattan with lead labels" width="250" loading="lazy"></a><br>
<b>156 · Manhattan with lead labels</b><br>
<sub>Lead loci and genomic thresholds.</sub><br>
<sub><a href="156_manhattan_labeled.pdf">PDF</a> · <a href="156_manhattan_labeled.svg">SVG</a> · <a href="156_manhattan_labeled.png">PNG</a> · <a href="156_manhattan_labeled.xlsx">Excel</a> · <a href="156_manhattan_labeled.py">Python</a> · <a href="156_manhattan_labeled.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/157_gwas_qq.png"><img src="gallery/157_gwas_qq.png" alt="GWAS Q-Q plot" width="250" loading="lazy"></a><br>
<b>157 · GWAS Q-Q plot</b><br>
<sub>Observed versus expected association P values and inflation note.</sub><br>
<sub><a href="157_gwas_qq.pdf">PDF</a> · <a href="157_gwas_qq.svg">SVG</a> · <a href="157_gwas_qq.png">PNG</a> · <a href="157_gwas_qq.xlsx">Excel</a> · <a href="157_gwas_qq.py">Python</a> · <a href="157_gwas_qq.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/158_enrichment_dot.png"><img src="gallery/158_enrichment_dot.png" alt="Enrichment dot plot" width="250" loading="lazy"></a><br>
<b>158 · Enrichment dot plot</b><br>
<sub>Pathway significance and gene count.</sub><br>
<sub><a href="158_enrichment_dot.pdf">PDF</a> · <a href="158_enrichment_dot.svg">SVG</a> · <a href="158_enrichment_dot.png">PNG</a> · <a href="158_enrichment_dot.xlsx">Excel</a> · <a href="158_enrichment_dot.py">Python</a> · <a href="158_enrichment_dot.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/159_enrichment_bar_count.png"><img src="gallery/159_enrichment_bar_count.png" alt="Enrichment bar + gene count" width="250" loading="lazy"></a><br>
<b>159 · Enrichment bar + gene count</b><br>
<sub>Ranked significance with count annotation.</sub><br>
<sub><a href="159_enrichment_bar_count.pdf">PDF</a> · <a href="159_enrichment_bar_count.svg">SVG</a> · <a href="159_enrichment_bar_count.png">PNG</a> · <a href="159_enrichment_bar_count.xlsx">Excel</a> · <a href="159_enrichment_bar_count.py">Python</a> · <a href="159_enrichment_bar_count.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/160_gsea_running_score.png"><img src="gallery/160_gsea_running_score.png" alt="GSEA running enrichment" width="250" loading="lazy"></a><br>
<b>160 · GSEA running enrichment</b><br>
<sub>Running score, hit positions and ranking metric.</sub><br>
<sub><a href="160_gsea_running_score.pdf">PDF</a> · <a href="160_gsea_running_score.svg">SVG</a> · <a href="160_gsea_running_score.png">PNG</a> · <a href="160_gsea_running_score.xlsx">Excel</a> · <a href="160_gsea_running_score.py">Python</a> · <a href="160_gsea_running_score.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/161_enrichment_network.png"><img src="gallery/161_enrichment_network.png" alt="Enrichment gene network" width="250" loading="lazy"></a><br>
<b>161 · Enrichment gene network</b><br>
<sub>Pathway nodes connected by shared genes.</sub><br>
<sub><a href="161_enrichment_network.pdf">PDF</a> · <a href="161_enrichment_network.svg">SVG</a> · <a href="161_enrichment_network.png">PNG</a> · <a href="161_enrichment_network.xlsx">Excel</a> · <a href="161_enrichment_network.py">Python</a> · <a href="161_enrichment_network.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/162_enrichment_cnet.png"><img src="gallery/162_enrichment_cnet.png" alt="Gene-concept network" width="250" loading="lazy"></a><br>
<b>162 · Gene-concept network</b><br>
<sub>Genes linked to the pathways they support.</sub><br>
<sub><a href="162_enrichment_cnet.pdf">PDF</a> · <a href="162_enrichment_cnet.svg">SVG</a> · <a href="162_enrichment_cnet.png">PNG</a> · <a href="162_enrichment_cnet.xlsx">Excel</a> · <a href="162_enrichment_cnet.py">Python</a> · <a href="162_enrichment_cnet.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/163_enrichment_map.png"><img src="gallery/163_enrichment_map.png" alt="Enrichment similarity map" width="250" loading="lazy"></a><br>
<b>163 · Enrichment similarity map</b><br>
<sub>Pathways grouped by gene-set overlap.</sub><br>
<sub><a href="163_enrichment_map.pdf">PDF</a> · <a href="163_enrichment_map.svg">SVG</a> · <a href="163_enrichment_map.png">PNG</a> · <a href="163_enrichment_map.xlsx">Excel</a> · <a href="163_enrichment_map.py">Python</a> · <a href="163_enrichment_map.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/175_crispr_screen_rank.png"><img src="gallery/175_crispr_screen_rank.png" alt="CRISPR screen rank" width="250" loading="lazy"></a><br>
<b>175 · CRISPR screen rank</b><br>
<sub>Gene-level effect ranking and selected hits.</sub><br>
<sub><a href="175_crispr_screen_rank.pdf">PDF</a> · <a href="175_crispr_screen_rank.svg">SVG</a> · <a href="175_crispr_screen_rank.png">PNG</a> · <a href="175_crispr_screen_rank.xlsx">Excel</a> · <a href="175_crispr_screen_rank.py">Python</a> · <a href="175_crispr_screen_rank.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/176_differential_heatmap.png"><img src="gallery/176_differential_heatmap.png" alt="DEG expression heatmap" width="250" loading="lazy"></a><br>
<b>176 · DEG expression heatmap</b><br>
<sub>Selected genes across samples with condition annotation.</sub><br>
<sub><a href="176_differential_heatmap.pdf">PDF</a> · <a href="176_differential_heatmap.svg">SVG</a> · <a href="176_differential_heatmap.png">PNG</a> · <a href="176_differential_heatmap.xlsx">Excel</a> · <a href="176_differential_heatmap.py">Python</a> · <a href="176_differential_heatmap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/178_gsea_ridge.png"><img src="gallery/178_gsea_ridge.png" alt="Pathway enrichment ridge" width="250" loading="lazy"></a><br>
<b>178 · Pathway enrichment ridge</b><br>
<sub>Distribution of ranked genes across pathways.</sub><br>
<sub><a href="178_gsea_ridge.pdf">PDF</a> · <a href="178_gsea_ridge.svg">SVG</a> · <a href="178_gsea_ridge.png">PNG</a> · <a href="178_gsea_ridge.xlsx">Excel</a> · <a href="178_gsea_ridge.py">Python</a> · <a href="178_gsea_ridge.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>13 · Time series, events &amp; signals — 14 charts. Trajectories, autocorrelation, calendar/Gantt/event sequences, spectra, chromatograms and spectrograms.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/22_time_series_ci.png"><img src="gallery/22_time_series_ci.png" alt="Time series + CI" width="250" loading="lazy"></a><br>
<b>022 · Time series + CI</b><br>
<sub>Mean trajectory and confidence band.</sub><br>
<sub><a href="22_time_series_ci.pdf">PDF</a> · <a href="22_time_series_ci.svg">SVG</a> · <a href="22_time_series_ci.png">PNG</a> · <a href="22_time_series_ci.xlsx">Excel</a> · <a href="22_time_series_ci.py">Python</a> · <a href="22_time_series_ci.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/23_signal_spectra.png"><img src="gallery/23_signal_spectra.png" alt="Offset spectra" width="250" loading="lazy"></a><br>
<b>023 · Offset spectra</b><br>
<sub>Aligned traces with explicit offsets and scale.</sub><br>
<sub><a href="23_signal_spectra.pdf">PDF</a> · <a href="23_signal_spectra.svg">SVG</a> · <a href="23_signal_spectra.png">PNG</a> · <a href="23_signal_spectra.xlsx">Excel</a> · <a href="23_signal_spectra.py">Python</a> · <a href="23_signal_spectra.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/060_time_lag_plot.png"><img src="gallery/060_time_lag_plot.png" alt="Lag plot" width="250" loading="lazy"></a><br>
<b>060 · Lag plot</b><br>
<sub>Dependence between consecutive observations.</sub><br>
<sub><a href="060_time_lag_plot.pdf">PDF</a> · <a href="060_time_lag_plot.svg">SVG</a> · <a href="060_time_lag_plot.png">PNG</a> · <a href="060_time_lag_plot.xlsx">Excel</a> · <a href="060_time_lag_plot.py">Python</a> · <a href="060_time_lag_plot.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/061_time_autocorrelation.png"><img src="gallery/061_time_autocorrelation.png" alt="Autocorrelation function" width="250" loading="lazy"></a><br>
<b>061 · Autocorrelation function</b><br>
<sub>Serial correlation by lag with confidence bounds.</sub><br>
<sub><a href="061_time_autocorrelation.pdf">PDF</a> · <a href="061_time_autocorrelation.svg">SVG</a> · <a href="061_time_autocorrelation.png">PNG</a> · <a href="061_time_autocorrelation.xlsx">Excel</a> · <a href="061_time_autocorrelation.py">Python</a> · <a href="061_time_autocorrelation.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/062_time_partial_autocorrelation.png"><img src="gallery/062_time_partial_autocorrelation.png" alt="Partial autocorrelation" width="250" loading="lazy"></a><br>
<b>062 · Partial autocorrelation</b><br>
<sub>Lag dependence after intermediate lags.</sub><br>
<sub><a href="062_time_partial_autocorrelation.pdf">PDF</a> · <a href="062_time_partial_autocorrelation.svg">SVG</a> · <a href="062_time_partial_autocorrelation.png">PNG</a> · <a href="062_time_partial_autocorrelation.xlsx">Excel</a> · <a href="062_time_partial_autocorrelation.py">Python</a> · <a href="062_time_partial_autocorrelation.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/075_trend_area.png"><img src="gallery/075_trend_area.png" alt="Area chart" width="250" loading="lazy"></a><br>
<b>075 · Area chart</b><br>
<sub>Magnitude over a continuous axis with zero baseline.</sub><br>
<sub><a href="075_trend_area.pdf">PDF</a> · <a href="075_trend_area.svg">SVG</a> · <a href="075_trend_area.png">PNG</a> · <a href="075_trend_area.xlsx">Excel</a> · <a href="075_trend_area.py">Python</a> · <a href="075_trend_area.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/077_events_raster.png"><img src="gallery/077_events_raster.png" alt="Event raster" width="250" loading="lazy"></a><br>
<b>077 · Event raster</b><br>
<sub>Discrete event times across units.</sub><br>
<sub><a href="077_events_raster.pdf">PDF</a> · <a href="077_events_raster.svg">SVG</a> · <a href="077_events_raster.png">PNG</a> · <a href="077_events_raster.xlsx">Excel</a> · <a href="077_events_raster.py">Python</a> · <a href="077_events_raster.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/181_time_multiseries.png"><img src="gallery/181_time_multiseries.png" alt="Multi-series time plot" width="250" loading="lazy"></a><br>
<b>181 · Multi-series time plot</b><br>
<sub>Several measured series with direct labels and legend.</sub><br>
<sub><a href="181_time_multiseries.pdf">PDF</a> · <a href="181_time_multiseries.svg">SVG</a> · <a href="181_time_multiseries.png">PNG</a> · <a href="181_time_multiseries.xlsx">Excel</a> · <a href="181_time_multiseries.py">Python</a> · <a href="181_time_multiseries.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/182_time_calendar_heatmap.png"><img src="gallery/182_time_calendar_heatmap.png" alt="Calendar heatmap" width="250" loading="lazy"></a><br>
<b>182 · Calendar heatmap</b><br>
<sub>Daily values across weeks and months.</sub><br>
<sub><a href="182_time_calendar_heatmap.pdf">PDF</a> · <a href="182_time_calendar_heatmap.svg">SVG</a> · <a href="182_time_calendar_heatmap.png">PNG</a> · <a href="182_time_calendar_heatmap.xlsx">Excel</a> · <a href="182_time_calendar_heatmap.py">Python</a> · <a href="182_time_calendar_heatmap.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/183_time_circadian.png"><img src="gallery/183_time_circadian.png" alt="Circadian phase profiles" width="250" loading="lazy"></a><br>
<b>183 · Circadian phase profiles</b><br>
<sub>Repeated 24 h profiles and phase reference.</sub><br>
<sub><a href="183_time_circadian.pdf">PDF</a> · <a href="183_time_circadian.svg">SVG</a> · <a href="183_time_circadian.png">PNG</a> · <a href="183_time_circadian.xlsx">Excel</a> · <a href="183_time_circadian.py">Python</a> · <a href="183_time_circadian.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/184_time_gantt.png"><img src="gallery/184_time_gantt.png" alt="Gantt / task intervals" width="250" loading="lazy"></a><br>
<b>184 · Gantt / task intervals</b><br>
<sub>Start/end intervals for tasks or samples.</sub><br>
<sub><a href="184_time_gantt.pdf">PDF</a> · <a href="184_time_gantt.svg">SVG</a> · <a href="184_time_gantt.png">PNG</a> · <a href="184_time_gantt.xlsx">Excel</a> · <a href="184_time_gantt.py">Python</a> · <a href="184_time_gantt.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/185_time_event_sequence.png"><img src="gallery/185_time_event_sequence.png" alt="Event sequence plot" width="250" loading="lazy"></a><br>
<b>185 · Event sequence plot</b><br>
<sub>Ordered event types along each row.</sub><br>
<sub><a href="185_time_event_sequence.pdf">PDF</a> · <a href="185_time_event_sequence.svg">SVG</a> · <a href="185_time_event_sequence.png">PNG</a> · <a href="185_time_event_sequence.xlsx">Excel</a> · <a href="185_time_event_sequence.py">Python</a> · <a href="185_time_event_sequence.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/187_signal_spectrogram.png"><img src="gallery/187_signal_spectrogram.png" alt="Spectrogram" width="250" loading="lazy"></a><br>
<b>187 · Spectrogram</b><br>
<sub>Frequency power over time with sequential colour scale.</sub><br>
<sub><a href="187_signal_spectrogram.pdf">PDF</a> · <a href="187_signal_spectrogram.svg">SVG</a> · <a href="187_signal_spectrogram.png">PNG</a> · <a href="187_signal_spectrogram.xlsx">Excel</a> · <a href="187_signal_spectrogram.py">Python</a> · <a href="187_signal_spectrogram.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/188_signal_chromatogram.png"><img src="gallery/188_signal_chromatogram.png" alt="Chromatogram" width="250" loading="lazy"></a><br>
<b>188 · Chromatogram</b><br>
<sub>Signal intensity versus retention time.</sub><br>
<sub><a href="188_signal_chromatogram.pdf">PDF</a> · <a href="188_signal_chromatogram.svg">SVG</a> · <a href="188_signal_chromatogram.png">PNG</a> · <a href="188_signal_chromatogram.xlsx">Excel</a> · <a href="188_signal_chromatogram.py">Python</a> · <a href="188_signal_chromatogram.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>14 · Spatial data, maps &amp; images — 10 charts. Coordinates, grids, vector fields, schematic maps, multichannel images, ROI and colocalization.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/25_spatial_choropleth_schematic.png"><img src="gallery/25_spatial_choropleth_schematic.png" alt="Choropleth schematic" width="250" loading="lazy"></a><br>
<b>025 · Choropleth schematic</b><br>
<sub>Normalized regional rates on abstract polygons.</sub><br>
<sub><a href="25_spatial_choropleth_schematic.pdf">PDF</a> · <a href="25_spatial_choropleth_schematic.svg">SVG</a> · <a href="25_spatial_choropleth_schematic.png">PNG</a> · <a href="25_spatial_choropleth_schematic.xlsx">Excel</a> · <a href="25_spatial_choropleth_schematic.py">Python</a> · <a href="25_spatial_choropleth_schematic.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/28_image_scale_bar.png"><img src="gallery/28_image_scale_bar.png" alt="Image + scale bar" width="250" loading="lazy"></a><br>
<b>028 · Image + scale bar</b><br>
<sub>Image with physical scale reference.</sub><br>
<sub><a href="28_image_scale_bar.pdf">PDF</a> · <a href="28_image_scale_bar.svg">SVG</a> · <a href="28_image_scale_bar.png">PNG</a> · <a href="28_image_scale_bar.xlsx">Excel</a> · <a href="28_image_scale_bar.py">Python</a> · <a href="28_image_scale_bar.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/29_spatial_expression.png"><img src="gallery/29_spatial_expression.png" alt="Spatial expression" width="250" loading="lazy"></a><br>
<b>029 · Spatial expression</b><br>
<sub>Continuous values at spatial coordinates.</sub><br>
<sub><a href="29_spatial_expression.pdf">PDF</a> · <a href="29_spatial_expression.svg">SVG</a> · <a href="29_spatial_expression.png">PNG</a> · <a href="29_spatial_expression.xlsx">Excel</a> · <a href="29_spatial_expression.py">Python</a> · <a href="29_spatial_expression.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/192_spatial_point_map.png"><img src="gallery/192_spatial_point_map.png" alt="Spatial point map" width="250" loading="lazy"></a><br>
<b>192 · Spatial point map</b><br>
<sub>Coordinates, group labels and scale bar.</sub><br>
<sub><a href="192_spatial_point_map.pdf">PDF</a> · <a href="192_spatial_point_map.svg">SVG</a> · <a href="192_spatial_point_map.png">PNG</a> · <a href="192_spatial_point_map.xlsx">Excel</a> · <a href="192_spatial_point_map.py">Python</a> · <a href="192_spatial_point_map.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/193_spatial_grid.png"><img src="gallery/193_spatial_grid.png" alt="Spatial grid / raster" width="250" loading="lazy"></a><br>
<b>193 · Spatial grid / raster</b><br>
<sub>Gridded continuous field with physical coordinates.</sub><br>
<sub><a href="193_spatial_grid.pdf">PDF</a> · <a href="193_spatial_grid.svg">SVG</a> · <a href="193_spatial_grid.png">PNG</a> · <a href="193_spatial_grid.xlsx">Excel</a> · <a href="193_spatial_grid.py">Python</a> · <a href="193_spatial_grid.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/194_spatial_vector_field.png"><img src="gallery/194_spatial_vector_field.png" alt="Vector field / trajectories" width="250" loading="lazy"></a><br>
<b>194 · Vector field / trajectories</b><br>
<sub>Direction and magnitude at spatial positions.</sub><br>
<sub><a href="194_spatial_vector_field.pdf">PDF</a> · <a href="194_spatial_vector_field.svg">SVG</a> · <a href="194_spatial_vector_field.png">PNG</a> · <a href="194_spatial_vector_field.xlsx">Excel</a> · <a href="194_spatial_vector_field.py">Python</a> · <a href="194_spatial_vector_field.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/195_spatial_region_bubbles.png"><img src="gallery/195_spatial_region_bubbles.png" alt="Regional bubble map schematic" width="250" loading="lazy"></a><br>
<b>195 · Regional bubble map schematic</b><br>
<sub>Counts/rates at abstract region centroids.</sub><br>
<sub><a href="195_spatial_region_bubbles.pdf">PDF</a> · <a href="195_spatial_region_bubbles.svg">SVG</a> · <a href="195_spatial_region_bubbles.png">PNG</a> · <a href="195_spatial_region_bubbles.xlsx">Excel</a> · <a href="195_spatial_region_bubbles.py">Python</a> · <a href="195_spatial_region_bubbles.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/204_image_multichannel.png"><img src="gallery/204_image_multichannel.png" alt="Multichannel image + scale" width="250" loading="lazy"></a><br>
<b>204 · Multichannel image + scale</b><br>
<sub>Separated channels and merged view with scale.</sub><br>
<sub><a href="204_image_multichannel.pdf">PDF</a> · <a href="204_image_multichannel.svg">SVG</a> · <a href="204_image_multichannel.png">PNG</a> · <a href="204_image_multichannel.xlsx">Excel</a> · <a href="204_image_multichannel.py">Python</a> · <a href="204_image_multichannel.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/205_image_roi_quantification.png"><img src="gallery/205_image_roi_quantification.png" alt="Image + ROI quantification" width="250" loading="lazy"></a><br>
<b>205 · Image + ROI quantification</b><br>
<sub>Regions of interest paired with measured values.</sub><br>
<sub><a href="205_image_roi_quantification.pdf">PDF</a> · <a href="205_image_roi_quantification.svg">SVG</a> · <a href="205_image_roi_quantification.png">PNG</a> · <a href="205_image_roi_quantification.xlsx">Excel</a> · <a href="205_image_roi_quantification.py">Python</a> · <a href="205_image_roi_quantification.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/206_image_colocalization.png"><img src="gallery/206_image_colocalization.png" alt="Colocalization scatter" width="250" loading="lazy"></a><br>
<b>206 · Colocalization scatter</b><br>
<sub>Two channel intensities and correlation threshold.</sub><br>
<sub><a href="206_image_colocalization.pdf">PDF</a> · <a href="206_image_colocalization.svg">SVG</a> · <a href="206_image_colocalization.png">PNG</a> · <a href="206_image_colocalization.xlsx">Excel</a> · <a href="206_image_colocalization.py">Python</a> · <a href="206_image_colocalization.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>15 · Networks, dendrograms &amp; trees — 10 charts. Modules, bipartite/directed networks, degree/centrality, dendrograms, phylogenies and circular trees.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/26_network_node_link.png"><img src="gallery/26_network_node_link.png" alt="Network node-link" width="250" loading="lazy"></a><br>
<b>026 · Network node-link</b><br>
<sub>Nodes, edges and group encoding.</sub><br>
<sub><a href="26_network_node_link.pdf">PDF</a> · <a href="26_network_node_link.svg">SVG</a> · <a href="26_network_node_link.png">PNG</a> · <a href="26_network_node_link.xlsx">Excel</a> · <a href="26_network_node_link.py">Python</a> · <a href="26_network_node_link.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/27_network_tree.png"><img src="gallery/27_network_tree.png" alt="Tree / phylogeny" width="250" loading="lazy"></a><br>
<b>027 · Tree / phylogeny</b><br>
<sub>Hierarchical topology and scale bar.</sub><br>
<sub><a href="27_network_tree.pdf">PDF</a> · <a href="27_network_tree.svg">SVG</a> · <a href="27_network_tree.png">PNG</a> · <a href="27_network_tree.xlsx">Excel</a> · <a href="27_network_tree.py">Python</a> · <a href="27_network_tree.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/196_network_modules.png"><img src="gallery/196_network_modules.png" alt="Module network" width="250" loading="lazy"></a><br>
<b>196 · Module network</b><br>
<sub>Dense communities summarized by colour and layout.</sub><br>
<sub><a href="196_network_modules.pdf">PDF</a> · <a href="196_network_modules.svg">SVG</a> · <a href="196_network_modules.png">PNG</a> · <a href="196_network_modules.xlsx">Excel</a> · <a href="196_network_modules.py">Python</a> · <a href="196_network_modules.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/197_network_bipartite.png"><img src="gallery/197_network_bipartite.png" alt="Bipartite network" width="250" loading="lazy"></a><br>
<b>197 · Bipartite network</b><br>
<sub>Two node classes on opposing layouts.</sub><br>
<sub><a href="197_network_bipartite.pdf">PDF</a> · <a href="197_network_bipartite.svg">SVG</a> · <a href="197_network_bipartite.png">PNG</a> · <a href="197_network_bipartite.xlsx">Excel</a> · <a href="197_network_bipartite.py">Python</a> · <a href="197_network_bipartite.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/198_network_directed.png"><img src="gallery/198_network_directed.png" alt="Directed network" width="250" loading="lazy"></a><br>
<b>198 · Directed network</b><br>
<sub>Directional edges with arrow encoding.</sub><br>
<sub><a href="198_network_directed.pdf">PDF</a> · <a href="198_network_directed.svg">SVG</a> · <a href="198_network_directed.png">PNG</a> · <a href="198_network_directed.xlsx">Excel</a> · <a href="198_network_directed.py">Python</a> · <a href="198_network_directed.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/199_network_degree_distribution.png"><img src="gallery/199_network_degree_distribution.png" alt="Degree distribution" width="250" loading="lazy"></a><br>
<b>199 · Degree distribution</b><br>
<sub>Node degree frequency and tail shape.</sub><br>
<sub><a href="199_network_degree_distribution.pdf">PDF</a> · <a href="199_network_degree_distribution.svg">SVG</a> · <a href="199_network_degree_distribution.png">PNG</a> · <a href="199_network_degree_distribution.xlsx">Excel</a> · <a href="199_network_degree_distribution.py">Python</a> · <a href="199_network_degree_distribution.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/200_network_centrality.png"><img src="gallery/200_network_centrality.png" alt="Centrality ranking" width="250" loading="lazy"></a><br>
<b>200 · Centrality ranking</b><br>
<sub>Ranked node centrality with direct labels.</sub><br>
<sub><a href="200_network_centrality.pdf">PDF</a> · <a href="200_network_centrality.svg">SVG</a> · <a href="200_network_centrality.png">PNG</a> · <a href="200_network_centrality.xlsx">Excel</a> · <a href="200_network_centrality.py">Python</a> · <a href="200_network_centrality.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/201_tree_dendrogram.png"><img src="gallery/201_tree_dendrogram.png" alt="Hierarchical dendrogram" width="250" loading="lazy"></a><br>
<b>201 · Hierarchical dendrogram</b><br>
<sub>Agglomerative hierarchy and leaf labels.</sub><br>
<sub><a href="201_tree_dendrogram.pdf">PDF</a> · <a href="201_tree_dendrogram.svg">SVG</a> · <a href="201_tree_dendrogram.png">PNG</a> · <a href="201_tree_dendrogram.xlsx">Excel</a> · <a href="201_tree_dendrogram.py">Python</a> · <a href="201_tree_dendrogram.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/202_tree_phylogeny.png"><img src="gallery/202_tree_phylogeny.png" alt="Phylogenetic tree + scale" width="250" loading="lazy"></a><br>
<b>202 · Phylogenetic tree + scale</b><br>
<sub>Branch lengths, topology and scale bar.</sub><br>
<sub><a href="202_tree_phylogeny.pdf">PDF</a> · <a href="202_tree_phylogeny.svg">SVG</a> · <a href="202_tree_phylogeny.png">PNG</a> · <a href="202_tree_phylogeny.xlsx">Excel</a> · <a href="202_tree_phylogeny.py">Python</a> · <a href="202_tree_phylogeny.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/203_tree_circular.png"><img src="gallery/203_tree_circular.png" alt="Circular tree" width="250" loading="lazy"></a><br>
<b>203 · Circular tree</b><br>
<sub>Radial hierarchy with readable leaf labels.</sub><br>
<sub><a href="203_tree_circular.pdf">PDF</a> · <a href="203_tree_circular.svg">SVG</a> · <a href="203_tree_circular.png">PNG</a> · <a href="203_tree_circular.xlsx">Excel</a> · <a href="203_tree_circular.py">Python</a> · <a href="203_tree_circular.source.tsv">TSV</a></sub>
</td>
<td width="33%"></td>
<td width="33%"></td>
</tr>
</table>

</details>

<details>
<summary><b>16 · Workflows, study design &amp; concepts — 6 charts. Decision trees, timelines, study design, mechanism schematics and data provenance.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/31_conceptual_workflow.png"><img src="gallery/31_conceptual_workflow.png" alt="Conceptual workflow" width="250" loading="lazy"></a><br>
<b>031 · Conceptual workflow</b><br>
<sub>Input, analysis and validation stages.</sub><br>
<sub><a href="31_conceptual_workflow.pdf">PDF</a> · <a href="31_conceptual_workflow.svg">SVG</a> · <a href="31_conceptual_workflow.png">PNG</a> · <a href="31_conceptual_workflow.xlsx">Excel</a> · <a href="31_conceptual_workflow.py">Python</a> · <a href="31_conceptual_workflow.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/186_concept_timeline.png"><img src="gallery/186_concept_timeline.png" alt="Milestone timeline" width="250" loading="lazy"></a><br>
<b>186 · Milestone timeline</b><br>
<sub>Chronological stages and decision points.</sub><br>
<sub><a href="186_concept_timeline.pdf">PDF</a> · <a href="186_concept_timeline.svg">SVG</a> · <a href="186_concept_timeline.png">PNG</a> · <a href="186_concept_timeline.xlsx">Excel</a> · <a href="186_concept_timeline.py">Python</a> · <a href="186_concept_timeline.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/207_concept_decision_tree.png"><img src="gallery/207_concept_decision_tree.png" alt="Decision tree" width="250" loading="lazy"></a><br>
<b>207 · Decision tree</b><br>
<sub>Branching decisions and terminal outcomes.</sub><br>
<sub><a href="207_concept_decision_tree.pdf">PDF</a> · <a href="207_concept_decision_tree.svg">SVG</a> · <a href="207_concept_decision_tree.png">PNG</a> · <a href="207_concept_decision_tree.xlsx">Excel</a> · <a href="207_concept_decision_tree.py">Python</a> · <a href="207_concept_decision_tree.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/208_concept_study_design.png"><img src="gallery/208_concept_study_design.png" alt="Study design schematic" width="250" loading="lazy"></a><br>
<b>208 · Study design schematic</b><br>
<sub>Cohorts, assays, time points and analysis units.</sub><br>
<sub><a href="208_concept_study_design.pdf">PDF</a> · <a href="208_concept_study_design.svg">SVG</a> · <a href="208_concept_study_design.png">PNG</a> · <a href="208_concept_study_design.xlsx">Excel</a> · <a href="208_concept_study_design.py">Python</a> · <a href="208_concept_study_design.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/209_concept_mechanism.png"><img src="gallery/209_concept_mechanism.png" alt="Mechanism schematic skeleton" width="250" loading="lazy"></a><br>
<b>209 · Mechanism schematic skeleton</b><br>
<sub>Compartments, molecular nodes and supported/unknown links.</sub><br>
<sub><a href="209_concept_mechanism.pdf">PDF</a> · <a href="209_concept_mechanism.svg">SVG</a> · <a href="209_concept_mechanism.png">PNG</a> · <a href="209_concept_mechanism.xlsx">Excel</a> · <a href="209_concept_mechanism.py">Python</a> · <a href="209_concept_mechanism.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/215_concept_data_provenance.png"><img src="gallery/215_concept_data_provenance.png" alt="Data provenance flow" width="250" loading="lazy"></a><br>
<b>215 · Data provenance flow</b><br>
<sub>Raw input, filters, derived data and outputs.</sub><br>
<sub><a href="215_concept_data_provenance.pdf">PDF</a> · <a href="215_concept_data_provenance.svg">SVG</a> · <a href="215_concept_data_provenance.png">PNG</a> · <a href="215_concept_data_provenance.xlsx">Excel</a> · <a href="215_concept_data_provenance.py">Python</a> · <a href="215_concept_data_provenance.source.tsv">TSV</a></sub>
</td>
</tr>
</table>

</details>

<details>
<summary><b>17 · Multipanel figures &amp; data quality — 6 charts. Main/supplementary layouts, hero/inset and QC composites plus missingness patterns.</b></summary>

<table>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/32_multipanel_example.png"><img src="gallery/32_multipanel_example.png" alt="Multipanel figure" width="250" loading="lazy"></a><br>
<b>032 · Multipanel figure</b><br>
<sub>Panels with distinct inferential roles.</sub><br>
<sub><a href="32_multipanel_example.pdf">PDF</a> · <a href="32_multipanel_example.svg">SVG</a> · <a href="32_multipanel_example.png">PNG</a> · <a href="32_multipanel_example.xlsx">Excel</a> · <a href="32_multipanel_example.py">Python</a> · <a href="32_multipanel_example.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/210_multipanel_main_figure.png"><img src="gallery/210_multipanel_main_figure.png" alt="Main-figure multipanel" width="250" loading="lazy"></a><br>
<b>210 · Main-figure multipanel</b><br>
<sub>Hero result plus quantification and model summary.</sub><br>
<sub><a href="210_multipanel_main_figure.pdf">PDF</a> · <a href="210_multipanel_main_figure.svg">SVG</a> · <a href="210_multipanel_main_figure.png">PNG</a> · <a href="210_multipanel_main_figure.xlsx">Excel</a> · <a href="210_multipanel_main_figure.py">Python</a> · <a href="210_multipanel_main_figure.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/211_multipanel_supplementary.png"><img src="gallery/211_multipanel_supplementary.png" alt="Supplementary multipanel" width="250" loading="lazy"></a><br>
<b>211 · Supplementary multipanel</b><br>
<sub>QC, sensitivity and replication panels.</sub><br>
<sub><a href="211_multipanel_supplementary.pdf">PDF</a> · <a href="211_multipanel_supplementary.svg">SVG</a> · <a href="211_multipanel_supplementary.png">PNG</a> · <a href="211_multipanel_supplementary.xlsx">Excel</a> · <a href="211_multipanel_supplementary.py">Python</a> · <a href="211_multipanel_supplementary.source.tsv">TSV</a></sub>
</td>
</tr>
<tr>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/212_multipanel_hero_inset.png"><img src="gallery/212_multipanel_hero_inset.png" alt="Hero + inset composite" width="250" loading="lazy"></a><br>
<b>212 · Hero + inset composite</b><br>
<sub>Main relationship with magnified subset and marginal summary.</sub><br>
<sub><a href="212_multipanel_hero_inset.pdf">PDF</a> · <a href="212_multipanel_hero_inset.svg">SVG</a> · <a href="212_multipanel_hero_inset.png">PNG</a> · <a href="212_multipanel_hero_inset.xlsx">Excel</a> · <a href="212_multipanel_hero_inset.py">Python</a> · <a href="212_multipanel_hero_inset.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/213_multipanel_qc.png"><img src="gallery/213_multipanel_qc.png" alt="Data QC multipanel" width="250" loading="lazy"></a><br>
<b>213 · Data QC multipanel</b><br>
<sub>Library complexity, missingness and sample correlation roles.</sub><br>
<sub><a href="213_multipanel_qc.pdf">PDF</a> · <a href="213_multipanel_qc.svg">SVG</a> · <a href="213_multipanel_qc.png">PNG</a> · <a href="213_multipanel_qc.xlsx">Excel</a> · <a href="213_multipanel_qc.py">Python</a> · <a href="213_multipanel_qc.source.tsv">TSV</a></sub>
</td>
<td width="33%" valign="top" style="padding:8px">
<a href="gallery/214_data_missingness.png"><img src="gallery/214_data_missingness.png" alt="Missingness pattern heatmap" width="250" loading="lazy"></a><br>
<b>214 · Missingness pattern heatmap</b><br>
<sub>Missing/observed indicators by sample and variable.</sub><br>
<sub><a href="214_data_missingness.pdf">PDF</a> · <a href="214_data_missingness.svg">SVG</a> · <a href="214_data_missingness.png">PNG</a> · <a href="214_data_missingness.xlsx">Excel</a> · <a href="214_data_missingness.py">Python</a> · <a href="214_data_missingness.source.tsv">TSV</a></sub>
</td>
</tr>
</table>

</details>

Every entry includes a four-sheet Excel workbook, runnable Python, editable PDF/SVG, 600 dpi PNG, plotted source TSV and a size/font-audit manifest.

Reproduce the complete gallery:

```bash
python scripts/generate_chart_gallery.py            # 001-032
python scripts/generate_chart_gallery_extensions.py # 033-042
python scripts/generate_chart_gallery_more.py       # 043-045
python scripts/generate_charts_extra.py             # 046-216
python scripts/build_gallery_index.py
python scripts/validate_gallery.py
```

Set `GALLERY_OUT` to write elsewhere and `FIGURE_VENUE=nature` for Nature-column widths.

## What is included

- **Data-preparation workflow**: immutable inputs, analysis-unit checks, data dictionary, missingness, duplicate keys, unit/ID conventions, exclusion lineage and leakage-safe splits.
- **`prep_data.py`**: read-only audit plus conservative optional cleaning; row-level issue index and SHA-256 provenance.
- **216 reproducible chart examples**: distributions, comparisons, regression, multivariate matrices, ordination, composition, ranking, prediction, clinical survival, sets, flow, time series, spectra, spatial data, networks, images, genomics, enrichment, circular layouts and complex multipanel figures. Variants represent distinct layouts, facets, directions or statistical views—not recolours.
- **Personal visual system**: 8 pt ticks, 10 pt axis/legend titles, 12 pt figure titles; semantic palettes; automatic full/open/none frame selection.
- **Adaptive physical sizes**: balanced 82–105 mm standard single panels and 183 mm double/multi-panel widths, 89/183 mm in Nature mode, heights based on rows/facets/labels/legends, and semantic aspect rules (equal scales for shared-unit axes and square matrix cells, not for distinct ordination axes).
- **Complete delivery**: processed Excel workbook (`plotted_data`, `input_data` when distinct, `data_dictionary`, `figure_metadata`), runnable Python, embedded-font PDF/SVG, 600 dpi PNG, plotted TSV and machine-readable manifest.
- **Standard UpSet**: intersection bars, set-size bars and connected membership matrix, with reusable Python API and CLI.
- **Optional RNA-seq recipes**: PCA, DEG, counts, enrichment, GSEA and Venn commands without hard-coded project paths.

## Quick start

Python 3.10+ is recommended. Use a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
```

Audit a table before plotting:

```bash
python scripts/prep_data.py audit examples/measurements.tsv \
  --output-dir qc --config examples/qc_rules.json
```

Review the generated data dictionary and issue rows. Only after review:

```bash
python scripts/prep_data.py clean examples/measurements.tsv \
  --output-dir qc --strip-whitespace --normalize-missing
```

The cleaner does **not** impute missing values, delete outliers, clip ranges or remove rule-violating samples. Exact duplicate removal is opt-in.

## Plot your own data

Audit the input first, then choose an entry from `python scripts/plot_chart.py --list`. Map your column names to the canonical names shown for that chart:

```bash
python scripts/plot_chart.py --chart 053 --data my_data.xlsx \
  --mapping-json '{"group":"treatment","value":"response"}' \
  --output-dir figures/group_mean_ci
```

The output prefix receives `.xlsx`, `.py`, `.pdf`, `.svg`, `.png`, `.source.tsv` and `.manifest.json`, plus `.input.tsv` when pre-plotting input is preserved. Missing required columns fail explicitly; the runtime does not silently drop rows. **046–216 are directly data-driven through this CLI; 001–045 are the original DEMO gallery entries** and require a task-specific adapter around their generator functions (or a newer equivalent, e.g. 049 for jitter/strip charts) before use with real observations. Specialized tree, image, map and composite inputs likewise need a small adapter following the data contract in `references/chart-gallery.md`.

Delivered Python entries prefer an adjacent `.input.tsv`; when only derived `.source.tsv` exists, they use an explicitly labelled precomputed-data replay mode. Gallery DEMO entries rebuild deterministic synthetic data. Inside the repository they run directly; elsewhere set `RESEARCH_DATA_FIGURES_SCRIPTS=/path/to/scripts`.

## Use as an agent skill

The repository root contains [`SKILL.md`](SKILL.md) and can be installed as the `research-data-figures` skill in supporting agent products. In TRAE CN, a user-level installation is:

```bash
mkdir -p ~/.trae-cn/skills
cp -R /path/to/research-data-figures ~/.trae-cn/skills/research-data-figures
```

Then ask for a data QC, scientific plot, manuscript figure or chart-type recommendation. Agents should read `references/data-preparation.md` before interpreting a new dataset and `references/chart-selection.md` before choosing an encoding.

## UpSet CLI

Accepted inputs include gene-by-set memberships, `set,gene` long tables and disjoint `sets,count` tables:

```bash
python scripts/plot_upset.py examples/upset_counts.tsv output/upset \
  --max-intersections 12 --height 105
```

For exact membership regions from Python:

```python
from plot_upset import intersections_from_sets, draw_upset

rows, sizes = intersections_from_sets(sets_dict, min_count=1)
fig, source_df, metadata = draw_upset(
    rows, sizes, max_intersections=12, width_mm=183, height_mm=105)
```

Count-table semantics matter: `A&B` must be documented as either the exact A-and-B-only region or inclusive A∩B. The plotting function treats supplied count rows as disjoint combinations.

## Visual defaults

| Element | Default |
|---|---:|
| Tick labels | 8 pt |
| Axis titles | 10 pt |
| Legend title / items | 10 / 8 pt |
| Figure title | 12 pt |
| Standard single / double width | 82–105 / 183 mm |
| Nature single / double column | 89 / 183 mm |
| Full-page canvas | 183 × 247 mm maximum |
| PNG | 600 dpi |
| Manuscript font | Arial, with installed compatible fallbacks for rendering |

See [`references/design-system.md`](references/design-system.md). Chinese labels can fall back to PingFang SC, Noto Sans CJK SC or another installed CJK font; install fonts locally for exact journal appearance.

The palette registry includes journal-inspired categorical sets, ColorBrewer-like ramps and perceptually common scientific maps. Semantic rules matter more than a palette name: categorical for unordered groups, sequential for magnitude and diverging only around a meaningful midpoint.

## Optional collision and alignment audits

`save_figure()` always performs its built-in PDF text/font checks. Independent geometric collision and panel-alignment audits require the separate `nature-figure` scripts:

```bash
export NATURE_FIGURE_SCRIPTS=/path/to/nature-figure/scripts
```

Without this variable, panel-alignment requests are explicitly recorded as skipped rather than silently passed. The shipped gallery includes the audit results already obtained with those external scripts.

## Tests

```bash
python -m pytest -q
```

The tests use small synthetic tables and temporary directories. They do not access the network or real study data.

## Data privacy and scope

- `prep_data.py` does not upload data.
- Example values in profiles are opt-in; identifiers are not included by default.
- Do not commit raw human/patient data, credentials, private study identifiers or unpublished sequences.
- Synthetic examples must remain labelled `DEMO`.
- QC thresholds are study-specific; the included rules are examples, not universal acceptance criteria.
- This package does not infer causality, clinical validity or external generalizability from a plot.

## License

MIT © 2026 research-data-figures contributors. Contact: **li081766@gmail.com**.

Bundled palette data includes ColorBrewer-derived color specifications; see [`NOTICE.md`](NOTICE.md). Third-party Python packages retain their own licenses.
