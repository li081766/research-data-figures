"""Stable registry for the reproducible scientific chart gallery.

The registry describes chart semantics and data contracts, not user data.
Numbers 001-045 preserve the original gallery.  New entries are explicit
layout/statistical variants with a distinct scientific use; colour-only or
seed-only changes are not permitted.
"""
from __future__ import annotations

from dataclasses import dataclass, field

TOTAL_CHARTS = 216


@dataclass(frozen=True)
class ChartSpec:
    number: int
    slug: str
    title: str
    group: str
    description: str
    family: str
    kind: str = "scatter"
    contract: str = "long: group,value"
    variant: str = ""
    renderer: str = "extra"
    height_mm: float | None = None
    width: str = "auto"
    options: dict = field(default_factory=dict)

    @property
    def chart_id(self) -> str:
        return f"{self.number:03d}"

    @property
    def name(self) -> str:
        # Preserve the original two-digit filenames for 001-045. New entries
        # use three digits so the gallery sorts continuously through 216.
        width = 2 if self.number <= 45 else 3
        return f"{self.number:0{width}d}_{self.slug}"

    @property
    def entry_module(self) -> str:
        return ("generate_chart_gallery" if self.number <= 32 else
                "generate_chart_gallery_extensions" if self.number <= 42 else
                "generate_chart_gallery_more" if self.number <= 45 else
                "chart_extra")


GROUP_LABELS = {
    "distribution": "分布与比较",
    "relationship": "趋势与关系",
    "multivariate": "多元与矩阵",
    "composition": "组成与排名",
    "prediction": "不确定性与预测",
    "clinical": "临床与生存",
    "sets_flow": "集合与流向",
    "omics": "差异、单细胞与组学",
    "time_signal": "时间与信号",
    "spatial_network": "空间与网络",
    "concept": "概念、流程与复合图",
}

_CHARTS: list[ChartSpec] = []


def _old(number, slug, title, group, description, family, kind, contract):
    _CHARTS.append(ChartSpec(number, slug, title, group, description, family, kind,
                             contract, renderer="legacy"))


def _new(number, slug, title, group, description, family, kind="scatter",
         contract=None, variant="", height=None, width="auto", **options):
    if contract is None:
        if family in {"value_group", "ridge", "facet_value", "ecdf_compare"}:
            contract = "group,value"
        elif family == "paired":
            contract = "id,before,after"
        elif family in {"time", "timeseries", "acf"}:
            contract = "time,value"
        elif family in {"events"}:
            contract = "id,time"
        elif family in {"rank", "slope", "bump", "waterfall", "bullet"}:
            contract = "label,value"
        elif family in {"forest"}:
            contract = "label,estimate,low,high"
        elif family in {"matrix", "cluster_matrix"}:
            contract = "wide: features x samples"
        elif family in {"network", "bipartite", "chord"}:
            contract = "source,target,weight"
        elif family in {"sankey"}:
            contract = "source,target,value"
        else:
            contract = "x,y"
    _CHARTS.append(ChartSpec(number, slug, title, group, description, family, kind,
                             contract, variant, "extra", height, width, options))


# 001-045: original stable identifiers and filenames.
_old(1, "distribution_histogram", "Histogram + KDE + rug", "distribution",
     "Univariate distribution, skew and outliers.", "histogram", "histogram", "column: value")
_old(2, "distribution_ecdf", "ECDF", "distribution",
     "Complete distributions without histogram bins.", "ecdf", "ecdf", "long: group,value")
_old(3, "comparison_jitter_box", "Jitter + boxplot", "distribution",
     "Raw observations, median and IQR by group.", "grouped", "box", "long: group,value")
_old(4, "comparison_paired_slope", "Paired slope", "distribution",
     "Within-subject before/after changes.", "paired", "paired", "wide: id,before,after")
_old(5, "trend_dose_response", "Dose response", "relationship",
     "Mean and SD across ordered doses.", "dose", "dose_response", "dose,mean,sd")
_old(6, "correlation_scatter_regression", "Scatter + regression CI", "relationship",
     "Linear association and mean-response confidence band.", "regression", "regression", "x,y")
_old(7, "multivariate_correlation_heatmap", "Correlation heatmap", "multivariate",
     "Pairwise Spearman correlations.", "matrix", "heatmap", "wide: variables x samples")
_old(8, "multivariate_pca", "PCA scatter", "multivariate",
     "Sample scores and group separation.", "ordination", "pca", "PC1,PC2,group")
_old(9, "multivariate_heatmap", "Feature heatmap", "multivariate",
     "Feature-by-sample matrix with colour scale.", "matrix", "heatmap", "wide: features x samples")
_old(10, "multivariate_pairplot", "Pair plot", "multivariate",
     "Pairwise relationships and marginal distributions.", "pairs", "heatmap", "wide numeric columns")
_old(11, "composition_stacked_proportion", "Stacked proportion", "composition",
     "Composition totals normalized to one.", "stacked", "stacked_bar", "group,category,proportion")
_old(12, "composition_waffle", "Waffle chart", "composition",
     "Part-to-whole encoding on a 100-cell grid.", "waffle", "proportion", "category,count")
_old(13, "ranking_lollipop", "Ranking lollipop", "composition",
     "Horizontal ordered scores.", "rank", "lollipop", "label,value")
_old(14, "uncertainty_forest_plot", "Forest + CI", "prediction",
     "Effect estimates and confidence intervals.", "forest", "forest", "label,estimate,low,high")
_old(15, "prediction_calibration", "Calibration curve", "prediction",
     "Observed event frequency against predicted probability.", "calibration", "calibration", "predicted,observed")
_old(16, "prediction_roc", "ROC curve", "prediction",
     "Classifier discrimination across thresholds.", "roc", "roc", "score,outcome")
_old(17, "prediction_pr", "Precision-recall curve", "prediction",
     "Precision and recall under class imbalance.", "pr", "pr", "score,outcome")
_old(18, "survival_kaplan_meier", "Kaplan-Meier", "clinical",
     "Time-to-event probability and censoring.", "survival", "survival", "time,event,group")
_old(19, "sets_venn", "Three-set Venn", "sets_flow",
     "Intersections among two or three sets.", "venn", "venn", "set,member")
_old(20, "sets_upset", "UpSet", "sets_flow",
     "Intersection size, set size and membership matrix.", "upset", "upset_matrix", "set,member or sets,count")
_old(21, "flow_sankey", "Sankey / alluvial", "sets_flow",
     "Quantity-conserving flows between stages.", "sankey", "sankey", "source,target,value")
_old(22, "time_series_ci", "Time series + CI", "time_signal",
     "Mean trajectory and confidence band.", "timeseries", "time_series", "time,mean,low,high")
_old(23, "signal_spectra", "Offset spectra", "time_signal",
     "Aligned traces with explicit offsets and scale.", "spectra", "spectra", "x,value,group")
_old(24, "signal_genomic_tracks", "Genomic tracks", "omics",
     "Shared genomic coordinates and annotation tracks.", "tracks", "genomic_track", "position,value,sample")
_old(25, "spatial_choropleth_schematic", "Choropleth schematic", "spatial_network",
     "Normalized regional rates on abstract polygons.", "map", "map", "region,rate")
_old(26, "network_node_link", "Network node-link", "spatial_network",
     "Nodes, edges and group encoding.", "network", "network", "source,target,weight")
_old(27, "network_tree", "Tree / phylogeny", "spatial_network",
     "Hierarchical topology and scale bar.", "tree", "tree", "parent,child,length")
_old(28, "image_scale_bar", "Image + scale bar", "spatial_network",
     "Image with physical scale reference.", "image", "image", "image array and scale_um")
_old(29, "spatial_expression", "Spatial expression", "spatial_network",
     "Continuous values at spatial coordinates.", "spatial", "spatial_scatter", "x,y,value")
_old(30, "response_surface_contour", "Response surface contour", "relationship",
     "Three-dimensional response on a 2D contour map.", "surface", "contour", "x,y,z")
_old(31, "conceptual_workflow", "Conceptual workflow", "concept",
     "Input, analysis and validation stages.", "workflow", "workflow", "stages and arrows")
_old(32, "multipanel_example", "Multipanel figure", "concept",
     "Panels with distinct inferential roles.", "multipanel", "scatter", "panel-specific tables")
_old(33, "differential_volcano", "Volcano", "omics",
     "Effect size and significance with thresholds.", "volcano", "volcano", "log2FC,pvalue")
_old(34, "differential_manhattan", "Manhattan plot", "omics",
     "Association signals along genomic coordinates.", "manhattan", "scatter", "chrom,position,pvalue")
_old(35, "singlecell_marker_dotplot", "Marker dot plot", "omics",
     "Mean expression and percent expressing cells.", "dotmatrix", "heatmap", "gene,group,expression,percent")
_old(36, "genomics_oncoprint", "OncoPrint", "omics",
     "Mutation types across samples and genes.", "oncoprint", "none", "gene,sample,event")
_old(37, "composition_ternary", "Ternary plot", "composition",
     "Three components summing to a constant.", "ternary", "ternary", "component1,component2,component3")
_old(38, "multivariate_radar", "Radar chart", "multivariate",
     "Comparable metrics across a small number of models.", "radar", "radar", "metric,value,group")
_old(39, "comparison_dumbbell", "Dumbbell chart", "distribution",
     "Two conditions per ranked item.", "dumbbell", "lollipop", "label,before,after")
_old(40, "clinical_swimmer", "Swimmer plot", "clinical",
     "Patient follow-up bars and event markers.", "swimmer", "time_series", "id,start,end,event_time")
_old(41, "clinical_decision_curve", "Decision curve", "prediction",
     "Net benefit across threshold probabilities.", "decision", "calibration", "threshold,net_benefit")
_old(42, "clinical_waterfall", "Waterfall plot", "clinical",
     "Per-subject change sorted by magnitude.", "waterfall", "bar", "id,change")
_old(43, "singlecell_umap", "UMAP embedding", "omics",
     "Low-dimensional cell neighborhoods.", "embedding", "pca", "UMAP1,UMAP2,group")
_old(44, "differential_effect_comparison", "Dual-condition effect comparison", "omics",
     "Agreement and condition-specific effects.", "effect_compare", "scatter", "effect_A,effect_B")
_old(45, "enrichment_grouped_bubble", "Grouped enrichment bubble", "omics",
     "Significance, effect and gene count across pathways.", "enrichment", "heatmap", "pathway,group,FDR,count")

# 046-090: distributions, comparisons, trends and relationships.
_new(46, "comparison_raincloud", "Raincloud plot", "distribution", "Half density, box and raw points together.", "value_group", "box", variant="raincloud", contract="group,value")
_new(47, "comparison_violin_points", "Violin + raw points", "distribution", "Density and observations for adequate group sizes.", "value_group", "violin", variant="violin_points")
_new(48, "comparison_boxen", "Boxen plot", "distribution", "Quantile detail for larger samples.", "value_group", "box", variant="boxen")
_new(49, "comparison_strip", "Strip plot", "distribution", "Raw observations with deterministic jitter.", "value_group", "jitter", variant="strip")
_new(50, "comparison_swarm", "Beeswarm plot", "distribution", "Non-overlapping points for smaller groups.", "value_group", "jitter", variant="swarm")
_new(51, "distribution_ridgeline", "Ridgeline densities", "distribution", "Aligned densities across many groups.", "ridge", "density", "group,value", height=105)
_new(52, "comparison_bar_points", "Bar + raw points", "distribution", "Group mean/interval without hiding observations.", "value_group", "bar", variant="bar_points")
_new(53, "comparison_mean_ci", "Mean + 95% CI", "distribution", "Precision of group means with raw sample size.", "value_group", "point", variant="mean_ci")
_new(54, "paired_delta", "Paired delta distribution", "distribution", "Within-subject changes and zero reference.", "paired", "histogram", variant="delta")
_new(55, "repeated_measures_interaction", "Repeated-measures interaction", "relationship", "Two factors and paired trajectories.", "interaction", "line", "id,time,group,value")
_new(56, "comparison_split_violin", "Split violin", "distribution", "Two conditions within each category.", "value_group", "violin", variant="split_violin")
_new(57, "agreement_bland_altman", "Bland-Altman agreement", "relationship", "Mean difference and limits of agreement.", "xy", "scatter", variant="bland_altman", contract="method1,method2")
_new(58, "distribution_qq", "Normal Q-Q plot", "relationship", "Distributional assessment against theoretical quantiles.", "xy", "qq", variant="qq", contract="value")
_new(59, "distribution_pp", "P-P plot", "relationship", "Empirical versus theoretical cumulative probabilities.", "xy", "qq", variant="pp", contract="value")
_new(60, "time_lag_plot", "Lag plot", "time_signal", "Dependence between consecutive observations.", "xy", "scatter", variant="lag", contract="time,value")
_new(61, "time_autocorrelation", "Autocorrelation function", "time_signal", "Serial correlation by lag with confidence bounds.", "acf", "open", variant="acf", contract="time,value")
_new(62, "time_partial_autocorrelation", "Partial autocorrelation", "time_signal", "Lag dependence after intermediate lags.", "acf", "open", variant="pacf", contract="time,value")
_new(63, "trend_lowess", "LOWESS smooth", "relationship", "Local trend without assuming linearity.", "xy", "regression", variant="lowess", contract="x,y")
_new(64, "trend_segmented", "Segmented regression", "relationship", "Change-point trend with distinct slopes.", "xy", "regression", variant="segmented", contract="x,y")
_new(65, "trend_theil_sen", "Robust Theil-Sen fit", "relationship", "Median-slope robust trend for outliers.", "xy", "regression", variant="theil_sen", contract="x,y")
_new(66, "trend_polynomial", "Polynomial fit + CI", "relationship", "Curved trend with explicit model order.", "xy", "regression", variant="polynomial", contract="x,y")
_new(67, "correlation_density_2d", "2D density contours", "relationship", "Joint density when points overplot.", "xy", "contour", variant="kde2d", contract="x,y")
_new(68, "correlation_hexbin", "Hexbin density", "relationship", "Binned point counts for large tables.", "xy", "scatter", variant="hexbin", contract="x,y")
_new(69, "correlation_marginal_hist", "Scatter + marginal histograms", "relationship", "Joint relationship plus marginal distributions.", "xy", "scatter", variant="marginal_hist", contract="x,y", width="double", height=150)
_new(70, "correlation_marginal_density", "Scatter + marginal densities", "relationship", "Joint trend and smooth marginal distributions.", "xy", "scatter", variant="marginal_density", width="double", height=150)
_new(71, "correlation_bubble", "Bubble scatter", "relationship", "Third continuous variable encoded by area.", "xy", "scatter", variant="bubble", contract="x,y,size,group")
_new(72, "relationship_facet_grid", "Faceted scatter", "relationship", "Same axes across categorical panels.", "facet_xy", "scatter", "x,y,row_group,col_group", width="double", height=135)
_new(73, "ranking_slope", "Slope chart", "composition", "Rank/value change between two ordered conditions.", "slope", "line", "label,before,after")
_new(74, "ranking_bump", "Bump chart", "composition", "Rank trajectories over ordered stages.", "bump", "line", "label,time,rank")
_new(75, "trend_area", "Area chart", "time_signal", "Magnitude over a continuous axis with zero baseline.", "time", "line", variant="area", contract="x,y")
_new(76, "composition_stacked_area", "Stacked area", "composition", "Absolute component totals over time.", "time", "stacked_bar", variant="stacked_area", contract="time,category,value")
_new(77, "events_raster", "Event raster", "time_signal", "Discrete event times across units.", "events", "genomic_track", "id,time")
_new(78, "prediction_interval_band", "Prediction vs confidence band", "relationship", "Mean CI and wider observation prediction interval.", "xy", "regression", variant="prediction_band", contract="x,y")
_new(79, "uncertainty_horizontal_errorbar", "Horizontal error bars", "relationship", "Uncertainty on a continuous x quantity.", "xy", "scatter", variant="xerr", contract="x,y,xlow,xhigh")
_new(80, "comparison_normalized_change", "Normalized change from baseline", "distribution", "Percent/fold change relative to reference with zero line.", "value_group", "box", variant="normalized_change", contract="id,group,baseline,value")
_new(81, "distribution_facet_histogram", "Faceted histograms", "distribution", "Comparable distributions across panels.", "facet_value", "histogram", "value,group", width="double", height=130)
_new(82, "comparison_horizontal_box", "Horizontal box + points", "distribution", "Long category labels and horizontal value scale.", "value_group", "box", variant="horizontal", height=105)
_new(83, "distribution_log_axis", "Log-scale distribution", "distribution", "Positive right-skewed measurements on log axis.", "value", "histogram", variant="log_x", contract="value")
_new(84, "ecdf_difference", "ECDF difference + zero", "distribution", "Difference between two cumulative distributions.", "ecdf_compare", "ecdf", "value,group")
_new(85, "quantile_comparison", "Quantile comparison", "relationship", "Matched quantiles of two groups against identity.", "xy", "scatter", variant="quantile", contract="group,value")
_new(86, "regression_residual_fitted", "Residuals vs fitted", "relationship", "Nonlinearity and unequal spread diagnostics.", "xy", "scatter", variant="residual_fitted", contract="x,y")
_new(87, "regression_scale_location", "Scale-location diagnostic", "relationship", "Spread of standardized residuals.", "xy", "scatter", variant="scale_location", contract="x,y")
_new(88, "correlation_lollipop", "Correlation coefficients", "relationship", "Ranked associations and zero reference.", "rank", "lollipop", variant="correlation", contract="label,value")
_new(89, "regression_added_variable", "Added-variable plot", "relationship", "Partial association after adjusting another predictor.", "xy", "regression", variant="added_variable", contract="x,y,covariate")
_new(90, "dose_four_parameter", "Four-parameter dose-response", "relationship", "Sigmoid fit, asymptotes and IC50 reference.", "dose", "dose_response", variant="four_pl", contract="dose,response")

# 091-135: multivariate, composition, ranking, prediction.
_new(91, "multivariate_clustermap", "Hierarchical clustermap", "multivariate", "Matrix reordered by row/column hierarchical trees.", "cluster_matrix", "heatmap", "wide: features x samples", width="double", height=155)
_new(92, "multivariate_annotated_heatmap", "Annotated sample heatmap", "multivariate", "Matrix plus group annotation strips.", "cluster_matrix", "heatmap", "wide matrix and sample groups", width="double", height=135)
_new(93, "multivariate_distance", "Sample distance matrix", "multivariate", "Pairwise distances and seriation.", "matrix", "heatmap", variant="distance", contract="wide numeric table")
_new(94, "multivariate_covariance", "Covariance matrix", "multivariate", "Covariance with meaningful zero center.", "matrix", "heatmap", variant="covariance", contract="wide numeric table")
_new(95, "pca_loadings", "PCA loadings", "multivariate", "Variable contributions to principal components.", "loading", "lollipop", "variable,PC1,PC2")
_new(96, "pca_biplot", "PCA biplot", "multivariate", "Samples and variable loading vectors together.", "biplot", "pca", "PC1,PC2,group and loadings", width="double", height=125)
_new(97, "pca_scree", "Scree plot", "multivariate", "Variance explained by component number.", "scree", "bar", "component,variance")
_new(98, "ordination_pcoa", "PCoA ordination", "multivariate", "Principal coordinates from a distance matrix.", "ordination", "pca", variant="pcoa", contract="axis1,axis2,group")
_new(99, "ordination_nmds", "NMDS ordination", "multivariate", "Rank-based ordination with stress note.", "ordination", "pca", variant="nmds", contract="axis1,axis2,group,stress")
_new(100, "ordination_lda", "LDA ordination", "multivariate", "Supervised discriminant axes with validation caveat.", "ordination", "pca", variant="lda", contract="LD1,LD2,group")
_new(101, "singlecell_tsne", "t-SNE embedding", "omics", "Local neighborhood embedding and settings.", "embedding", "pca", variant="tsne", contract="tSNE1,tSNE2,group")
_new(102, "singlecell_umap_facets", "UMAP facets by condition", "omics", "Separate condition panels on shared coordinates.", "embedding_facet", "pca", "UMAP1,UMAP2,group,condition", width="double", height=120)
_new(103, "multivariate_parallel_coordinates", "Parallel coordinates", "multivariate", "Profiles across several normalized variables.", "parallel", "line", "id,group,metric,value", width="double", height=100)
_new(104, "multivariate_andrews", "Andrews curves", "multivariate", "Fourier profiles for multivariate observations.", "parallel", "line", variant="andrews", contract="wide numeric columns")
_new(105, "radar_small_multiples", "Radar small multiples", "multivariate", "Metric profiles separated by group to avoid overlap.", "radar_facet", "radar", "metric,value,group", width="double", height=135)
_new(106, "polar_bar", "Polar / rose bars", "composition", "Cyclic categories with area/angle encoding.", "polar", "radar", variant="bar", contract="category,value")
_new(107, "circular_histogram", "Circular histogram", "distribution", "Directional or phase frequency on polar axis.", "polar", "radar", variant="hist", contract="angle")
_new(108, "composition_stacked_100", "100% stacked bars", "composition", "Relative composition across many samples.", "stacked", "stacked_bar", variant="percent", contract="sample,category,value", height=100)
_new(109, "composition_likert", "Diverging Likert bars", "composition", "Ordered agreement categories around a neutral center.", "likert", "stacked_bar", "item,category,proportion", height=95)
_new(110, "composition_marimekko", "Marimekko / mosaic", "composition", "Two categorical proportions with widths as group size.", "mosaic", "stacked_bar", "group,category,count", width="double", height=105)
_new(111, "composition_treemap", "Treemap", "composition", "Hierarchical part-to-whole values encoded by rectangle area.", "treemap", "none", "label,value,parent", width="double", height=115)
_new(112, "composition_icicle", "Icicle hierarchy", "composition", "Hierarchy levels as adjacent rectangular partitions.", "icicle", "none", "level,label,parent,value", width="double", height=115)
_new(113, "composition_sunburst", "Sunburst", "composition", "Nested radial hierarchy; labels limited to readable slices.", "sunburst", "radar", "level,label,parent,value")
_new(114, "composition_packed_circles", "Packed circles", "composition", "Approximate area encoding for hierarchical contributions.", "packed", "none", "label,value,group")
_new(115, "ranking_waterfall_contribution", "Contribution waterfall", "composition", "Sequential positive/negative changes from start to end.", "waterfall", "bar", "label,delta")
_new(116, "ranking_pareto", "Pareto chart", "composition", "Sorted contributions and cumulative percentage.", "pareto", "bar", "label,value", width="double")
_new(117, "composition_funnel", "Stage funnel counts", "composition", "Retention counts across ordered conversion stages.", "funnel", "bar", "stage,count")
_new(118, "uncertainty_bullet", "Bullet chart", "prediction", "Actual value, target and qualitative ranges.", "bullet", "lollipop", "label,value,target")
_new(119, "ranking_dot", "Ranked dot plot", "composition", "Lightweight alternative to bars for many labels.", "rank", "lollipop", variant="dot", contract="label,value", height=100)
_new(120, "comparison_grouped_lollipop", "Grouped lollipop", "composition", "Two series per category with direct comparison.", "rank", "lollipop", variant="grouped", contract="label,group,value", height=100)
_new(121, "comparison_connected_dot_ci", "Connected-dot change + CI", "distribution", "Paired estimates and uncertainty by item.", "forest", "forest", variant="change", contract="label,estimate,low,high")
_new(122, "forest_smd", "Standardized mean difference forest", "prediction", "Comparable effect sizes and 95% CIs.", "forest", "forest", variant="smd", contract="label,estimate,low,high", height=100)
_new(123, "forest_subgroup", "Subgroup forest", "prediction", "Effects across subgroups and interaction note.", "forest", "forest", variant="subgroup", contract="label,estimate,low,high,subgroup", height=110)
_new(124, "prediction_roc_multi", "Multi-model ROC", "prediction", "Compare ROC curves with AUC and validation unit.", "roc_multi", "roc", "score,outcome,model")
_new(125, "prediction_pr_multi", "Multi-model PR", "prediction", "Compare precision-recall under imbalance.", "pr_multi", "pr", "score,outcome,model")
_new(126, "prediction_confusion", "Confusion matrix", "prediction", "Counts by true and predicted class.", "confusion", "heatmap", "true_class,predicted_class,count")
_new(127, "prediction_confusion_normalized", "Normalized confusion matrix", "prediction", "Within-true-class recall fractions.", "confusion", "heatmap", variant="normalized", contract="true_class,predicted_class,count")
_new(128, "prediction_gains", "Cumulative gains", "prediction", "Cumulative captured positives by population fraction.", "gains", "roc", "score,outcome")
_new(129, "prediction_lift", "Lift curve", "prediction", "Response ratio versus random baseline by fraction.", "gains", "roc", variant="lift", contract="score,outcome")
_new(130, "prediction_calibration_hist", "Calibration + score histogram", "prediction", "Reliability and prediction-score support together.", "calibration_hist", "calibration", "score,outcome", width="double", height=135)
_new(131, "prediction_learning_curve", "Learning curve", "prediction", "Training and validation score versus sample size.", "learning", "line", "n,train_score,validation_score")
_new(132, "prediction_validation_curve", "Validation curve", "prediction", "Model complexity and bias-variance trade-off.", "learning", "line", variant="validation", contract="parameter,train_score,validation_score")
_new(133, "prediction_risk_distribution", "Risk-score distribution", "prediction", "Score separation by outcome with threshold.", "value_group", "histogram", variant="risk_scores", contract="score,outcome")
_new(134, "prediction_threshold_metrics", "Threshold metric trade-off", "prediction", "Sensitivity, specificity, precision and F1 versus threshold.", "threshold", "line", "threshold,sensitivity,specificity,precision")
_new(135, "shap_summary", "SHAP summary beeswarm", "omics", "Feature effects and direction for model explanations.", "shap", "scatter", "feature,shap_value,feature_value", height=105)

# 136-180: clinical, sets, flows, omics and enrichment.
_new(136, "survival_risk_table", "Kaplan-Meier + risk table", "clinical", "Survival curves and number at risk over time.", "survival_risk", "survival", "time,event,group", width="double", height=135)
_new(137, "survival_faceted", "Faceted Kaplan-Meier", "clinical", "Stratified survival panels on shared axes.", "survival_facet", "survival", "time,event,group,stratum", width="double", height=130)
_new(138, "survival_cumulative_incidence", "Cumulative incidence", "clinical", "Event probability with competing-risk distinction.", "survival", "survival", variant="incidence", contract="time,event,group")
_new(139, "clinical_cox_forest", "Cox hazard forest", "clinical", "Hazard ratios on log scale with CI and reference 1.", "forest", "forest", variant="hazard", contract="label,estimate,low,high")
_new(140, "clinical_swimmer_events", "Swimmer with multiple events", "clinical", "Treatment bars, response and several event types.", "swimmer", "time_series", variant="multi_event", contract="id,start,end,event_time,event_type", height=110)
_new(141, "clinical_spider", "Spider trajectories", "clinical", "Longitudinal tumor change per patient.", "spider", "line", "id,time,change")
_new(142, "clinical_waterfall_annotated", "Clinical waterfall + response", "clinical", "Sorted change with response categories and thresholds.", "waterfall", "bar", variant="annotated", contract="id,change,response")
_new(143, "flow_response_sankey", "Response transition Sankey", "clinical", "Patient category flows between time points.", "sankey", "sankey", variant="response", contract="source,target,value")
_new(144, "flow_alluvial_cohort", "Alluvial cohort transitions", "sets_flow", "Stratum-preserving flows across stages.", "sankey", "sankey", variant="alluvial", contract="source,target,value")
_new(145, "sets_parallel", "Parallel sets", "sets_flow", "Categorical membership combinations and counts.", "parallel_sets", "sankey", "stage1,stage2,stage3,count", width="double", height=110)
_new(146, "network_chord", "Chord relationship diagram", "sets_flow", "Directed/bidirectional aggregate flows among groups.", "chord", "none", "source,target,value")
_new(147, "genomics_circos_links", "Circular genomic links", "omics", "Links and tracks in a circular coordinate layout.", "circular_links", "none", "source,target,value", width="double", height=170)
_new(148, "sets_membership_matrix", "Set membership matrix", "sets_flow", "Items by set with compact presence/absence marks.", "membership", "heatmap", "item,set,present", height=105)
_new(149, "sets_venn_two", "Two-set Venn", "sets_flow", "Exact overlap of two sets.", "venn", "venn", variant="two", contract="set,member")
_new(150, "sets_euler_three", "Three-set Euler approximation", "sets_flow", "Proportional-ish overlap only when geometry is feasible.", "venn", "venn", variant="euler", contract="set,member")
_new(151, "sets_heatmap", "Set similarity heatmap", "sets_flow", "Jaccard/overlap coefficients between sets.", "matrix", "heatmap", variant="set_similarity", contract="set,member")
_new(152, "volcano_faceted", "Faceted volcano", "omics", "Effect/significance across conditions on shared scales.", "volcano_facet", "volcano", "log2FC,pvalue,condition", width="double", height=125)
_new(153, "differential_ma", "MA plot", "omics", "Effect size versus mean abundance with zero line.", "ma", "scatter", "mean_expression,log2FC,pvalue")
_new(154, "volcano_labeled", "Volcano with priority labels", "omics", "Top annotated features with collision-aware labels.", "volcano", "volcano", variant="labeled", contract="log2FC,pvalue,feature")
_new(155, "volcano_enrichment_composite", "Volcano + enrichment composite", "omics", "Global differential view and selected pathway roles.", "composite", "volcano", contract="log2FC,pvalue,feature plus enrichment table in DataFrame.attrs or adapter", width="double", height=135)
_new(156, "manhattan_labeled", "Manhattan with lead labels", "omics", "Lead loci and genomic thresholds.", "manhattan", "scatter", variant="labeled", contract="chrom,position,pvalue,feature")
_new(157, "gwas_qq", "GWAS Q-Q plot", "omics", "Observed versus expected association P values and inflation note.", "qq_pvalue", "qq", "pvalue")
_new(158, "enrichment_dot", "Enrichment dot plot", "omics", "Pathway significance and gene count.", "enrichment", "heatmap", variant="dot", contract="pathway,FDR,count")
_new(159, "enrichment_bar_count", "Enrichment bar + gene count", "omics", "Ranked significance with count annotation.", "enrichment", "bar", variant="bar", contract="pathway,FDR,count", height=100)
_new(160, "gsea_running_score", "GSEA running enrichment", "omics", "Running score, hit positions and ranking metric.", "gsea", "line", "rank,running_score,metric,hit")
_new(161, "enrichment_network", "Enrichment gene network", "omics", "Pathway nodes connected by shared genes.", "network", "network", "source,target,weight")
_new(162, "enrichment_cnet", "Gene-concept network", "omics", "Genes linked to the pathways they support.", "bipartite", "network", "gene,pathway,log2FC")
_new(163, "enrichment_map", "Enrichment similarity map", "omics", "Pathways grouped by gene-set overlap.", "network", "network", variant="similarity", contract="source,target,weight")
_new(164, "wgcna_dendrogram", "WGCNA clustering dendrogram", "omics", "Gene modules from hierarchical clustering.", "dendrogram", "tree", "gene,distance,module", width="double", height=120)
_new(165, "wgcna_module_trait", "Module-trait heatmap", "omics", "Module-trait correlations and P values.", "matrix", "heatmap", variant="module_trait", contract="module,trait,correlation,pvalue")
_new(166, "wgcna_eigengene", "Module eigengene trajectories", "omics", "First module profile across samples or conditions.", "time", "line", variant="eigengene", contract="sample,condition,eigengene")
_new(167, "oncoprint_annotated", "OncoPrint + clinical tracks", "omics", "Mutation matrix with sample annotations and frequencies.", "oncoprint", "none", variant="annotated", contract="gene,sample,event,response,stage", width="double", height=135)
_new(168, "mutation_lollipop", "Mutation lollipop", "omics", "Variant positions along a protein/domain axis.", "mutation", "lollipop", "position,count,variant,domain")
_new(169, "genomics_cnv_segments", "CNV segment tracks", "omics", "Copy-number segments across genomic bins/samples.", "segments", "genomic_track", "chrom,start,end,log2_ratio,sample", width="double", height=120)
_new(170, "genomics_coverage", "Coverage + annotation", "omics", "Aligned coverage tracks and gene model.", "tracks", "genomic_track", variant="coverage", contract="position,coverage,sample")
_new(171, "circular_tree_heatmap", "Circular tree + heatmap tracks", "omics", "Circular hierarchy with several concentric metadata tracks.", "circular_tree", "none", "tree edges and track values", width="double", height=180)
_new(172, "circular_bar", "Circular bar chart", "composition", "Categories arranged cyclically with radial value scale.", "polar", "radar", variant="bar", contract="category,value")
_new(173, "genomic_ideogram", "Genomic ideogram", "omics", "Chromosome lengths, centromeres and selected loci.", "ideogram", "none", "chrom,start,end,band", width="double", height=135)
_new(174, "genome_synteny_arcs", "Synteny / genomic arcs", "omics", "Corresponding intervals connected between two genomes.", "arcs", "none", "source_chrom,source_start,target_chrom,target_start", width="double", height=120)
_new(175, "crispr_screen_rank", "CRISPR screen rank", "omics", "Gene-level effect ranking and selected hits.", "rank", "lollipop", variant="crispr", contract="gene,score,pvalue")
_new(176, "differential_heatmap", "DEG expression heatmap", "omics", "Selected genes across samples with condition annotation.", "cluster_matrix", "heatmap", variant="deg", width="double", height=145)
_new(177, "sample_correlation_tree", "Sample correlation + clustering", "omics", "Sample similarity matrix and hierarchical ordering.", "cluster_matrix", "heatmap", variant="sample_correlation", width="double", height=135)
_new(178, "gsea_ridge", "Pathway enrichment ridge", "omics", "Distribution of ranked genes across pathways.", "ridge", "density", "pathway,rank", height=110)
_new(179, "deconvolution_stacked", "Cell-type composition bars", "omics", "Estimated cell fractions per sample; uncertainty stated.", "stacked", "stacked_bar", variant="deconvolution", contract="sample,cell_type,fraction", width="double", height=100)
_new(180, "cell_communication_heatmap", "Cell communication heatmap", "omics", "Aggregated ligand-receptor scores between sender/receiver groups.", "matrix", "heatmap", "sender,receiver,score")

# 181-216: time, signals, spatial, networks, concepts and composites.
_new(181, "time_multiseries", "Multi-series time plot", "time_signal", "Several measured series with direct labels and legend.", "time", "time_series", variant="multiseries", contract="time,value,group")
_new(182, "time_calendar_heatmap", "Calendar heatmap", "time_signal", "Daily values across weeks and months.", "calendar", "heatmap", "date,value", width="double", height=100)
_new(183, "time_circadian", "Circadian phase profiles", "time_signal", "Repeated 24 h profiles and phase reference.", "time", "time_series", variant="circadian", contract="time,value,group")
_new(184, "time_gantt", "Gantt / task intervals", "time_signal", "Start/end intervals for tasks or samples.", "events", "genomic_track", variant="gantt", contract="id,start,end,group", height=100)
_new(185, "time_event_sequence", "Event sequence plot", "time_signal", "Ordered event types along each row.", "events", "genomic_track", variant="sequence", contract="id,time,event_type", height=100)
_new(186, "concept_timeline", "Milestone timeline", "concept", "Chronological stages and decision points.", "timeline", "workflow", "date,label,stage", width="double", height=85)
_new(187, "signal_spectrogram", "Spectrogram", "time_signal", "Frequency power over time with sequential colour scale.", "spectrogram", "heatmap", "time,frequency,power")
_new(188, "signal_chromatogram", "Chromatogram", "time_signal", "Signal intensity versus retention time.", "time", "spectra", variant="chromatogram", contract="retention_time,intensity")
_new(189, "qpcr_amplification", "qPCR amplification curves", "omics", "Fluorescence cycles and threshold line.", "time", "line", variant="qpcr", contract="cycle,fluorescence,sample")
_new(190, "qpcr_melt", "qPCR melt curves", "omics", "Derivative melt peaks and specificity check.", "time", "line", variant="melt", contract="temperature,derivative,sample")
_new(191, "dose_matrix_synergy", "Dose-response combination matrix", "relationship", "Response across two dose axes and zero-centered synergy optional.", "matrix", "heatmap", "dose_A,dose_B,response")
_new(192, "spatial_point_map", "Spatial point map", "spatial_network", "Coordinates, group labels and scale bar.", "spatial", "spatial_scatter", variant="groups", contract="x,y,group")
_new(193, "spatial_grid", "Spatial grid / raster", "spatial_network", "Gridded continuous field with physical coordinates.", "spatial", "heatmap", variant="grid", contract="x,y,value")
_new(194, "spatial_vector_field", "Vector field / trajectories", "spatial_network", "Direction and magnitude at spatial positions.", "vector", "spatial_scatter", "x,y,u,v")
_new(195, "spatial_region_bubbles", "Regional bubble map schematic", "spatial_network", "Counts/rates at abstract region centroids.", "map", "map", variant="bubbles", contract="region,x,y,value,rate")
_new(196, "network_modules", "Module network", "spatial_network", "Dense communities summarized by colour and layout.", "network", "network", variant="modules", contract="source,target,weight,group")
_new(197, "network_bipartite", "Bipartite network", "spatial_network", "Two node classes on opposing layouts.", "bipartite", "network", "source,target,weight")
_new(198, "network_directed", "Directed network", "spatial_network", "Directional edges with arrow encoding.", "network", "network", variant="directed", contract="source,target,weight")
_new(199, "network_degree_distribution", "Degree distribution", "spatial_network", "Node degree frequency and tail shape.", "distribution", "histogram", variant="degree", contract="degree")
_new(200, "network_centrality", "Centrality ranking", "spatial_network", "Ranked node centrality with direct labels.", "rank", "lollipop", "node,centrality", height=100)
_new(201, "tree_dendrogram", "Hierarchical dendrogram", "spatial_network", "Agglomerative hierarchy and leaf labels.", "dendrogram", "tree", "leaf,height,parent", width="double", height=115)
_new(202, "tree_phylogeny", "Phylogenetic tree + scale", "spatial_network", "Branch lengths, topology and scale bar.", "tree", "tree", variant="phylo", contract="parent,child,length")
_new(203, "tree_circular", "Circular tree", "spatial_network", "Radial hierarchy with readable leaf labels.", "circular_tree", "none", "parent,child,length", width="double", height=175)
_new(204, "image_multichannel", "Multichannel image + scale", "spatial_network", "Separated channels and merged view with scale.", "image", "image", variant="multichannel", width="double", height=105)
_new(205, "image_roi_quantification", "Image + ROI quantification", "spatial_network", "Regions of interest paired with measured values.", "image_roi", "image", "image,roi,value", width="double", height=120)
_new(206, "image_colocalization", "Colocalization scatter", "spatial_network", "Two channel intensities and correlation threshold.", "xy", "scatter", variant="colocalization", contract="channel1,channel2")
_new(207, "concept_decision_tree", "Decision tree", "concept", "Branching decisions and terminal outcomes.", "workflow", "workflow", variant="decision", width="double", height=110)
_new(208, "concept_study_design", "Study design schematic", "concept", "Cohorts, assays, time points and analysis units.", "workflow", "workflow", variant="study_design", width="double", height=110)
_new(209, "concept_mechanism", "Mechanism schematic skeleton", "concept", "Compartments, molecular nodes and supported/unknown links.", "workflow", "workflow", variant="mechanism", width="double", height=120)
_new(210, "multipanel_main_figure", "Main-figure multipanel", "concept", "Hero result plus quantification and model summary.", "composite", "scatter", "panel-specific tables", width="double", height=180)
_new(211, "multipanel_supplementary", "Supplementary multipanel", "concept", "QC, sensitivity and replication panels.", "composite", "scatter", variant="supplementary", width="double", height=180)
_new(212, "multipanel_hero_inset", "Hero + inset composite", "concept", "Main relationship with magnified subset and marginal summary.", "composite", "scatter", variant="hero_inset", width="double", height=120)
_new(213, "multipanel_qc", "Data QC multipanel", "concept", "Library complexity, missingness and sample correlation roles.", "composite", "scatter", variant="qc", width="double", height=165)
_new(214, "data_missingness", "Missingness pattern heatmap", "concept", "Missing/observed indicators by sample and variable.", "missingness", "heatmap", "sample,variable,missing", width="double", height=120)
_new(215, "concept_data_provenance", "Data provenance flow", "concept", "Raw input, filters, derived data and outputs.", "workflow", "workflow", variant="provenance", width="double", height=95)
_new(216, "forest_heatmap_composite", "Forest + heatmap composite", "prediction", "Effect estimates alongside a compact study-level matrix.", "composite", "forest", "effect table and study covariates", width="double", height=145)


def charts() -> list[ChartSpec]:
    if len(_CHARTS) != TOTAL_CHARTS:
        raise RuntimeError(f"Catalog has {len(_CHARTS)} charts, expected {TOTAL_CHARTS}")
    ids = [c.chart_id for c in _CHARTS]
    expected = [f"{i:03d}" for i in range(1, TOTAL_CHARTS + 1)]
    if ids != expected:
        raise RuntimeError("Catalog numbering must be continuous from 001 to 216")
    names = [c.name for c in _CHARTS]
    if len(set(names)) != TOTAL_CHARTS:
        raise RuntimeError("Catalog chart names must be unique")
    slugs = [c.slug for c in _CHARTS]
    if len(set(slugs)) != TOTAL_CHARTS:
        duplicates = sorted({s for s in slugs if slugs.count(s) > 1})
        raise RuntimeError(f"Catalog slugs must be unique: {duplicates}")
    return list(_CHARTS)


def get_chart(chart_id: str | int) -> ChartSpec:
    key = f"{int(chart_id):03d}" if isinstance(chart_id, int) else str(chart_id).zfill(3)
    numeric = key.lstrip("0") or "0"
    for spec in charts():
        if spec.chart_id == key or spec.name.startswith(key + "_"):
            return spec
        # Accept legacy two-digit IDs such as "01" for chart 001.
        if str(spec.number) == numeric:
            return spec
    raise KeyError(f"Unknown chart ID {chart_id!r}; choose 001-216 or a registered name")


def by_group() -> dict[str, list[ChartSpec]]:
    result: dict[str, list[ChartSpec]] = {}
    for spec in charts():
        result.setdefault(spec.group, []).append(spec)
    return result
