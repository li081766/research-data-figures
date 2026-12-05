# Statistics in Figures

A polished figure cannot repair an invalid comparison. Check these before plotting.

## Experimental unit

- Technical replicates do not increase biological n.
- Genes, features, pixels, cells and taxa are often not independent replicates of a treatment effect.
- Repeated measures, paired samples, batches and spatial/temporal autocorrelation need matching models.
- Distinguish number of samples, cells, genes and events in labels and captions.

## Uncertainty

State exactly what error bars represent:

- SD: dispersion of observations;
- SEM: uncertainty of a mean, often visually smaller;
- 95% CI: interval estimate from a stated model/bootstrap;
- IQR / whiskers: distribution quantiles and outlier rule;
- prediction interval: uncertainty for a new observation, not a mean.

Do not switch between them across panels without explanation. For skewed data, median/IQR or bootstrap intervals may be more honest than mean ± SD.

## Comparing groups

- Show raw points for small n.
- Use paired analysis for paired design and visualize paired changes.
- Choose tests based on design and assumptions; do not automatically use t tests for every pair.
- Correct for multiple comparisons across tissues, pathways, genes or features.
- Report effect sizes and intervals alongside P values. Avoid reducing a result to stars.
- Gene-level distributions in common/specific sets are not biological replicates; do not add treatment significance brackets from `ttest_ind(gene_values)`.

## Enrichment and omics

- Identify whether the table contains raw P, adjusted P/FDR or both. Prefer adjusted values for multiple tested terms.
- `Count`, `GeneRatio`, `RichFactor` and `FoldEnrichment` are not interchangeable. Gene ratio is often `k/n`; fold enrichment compares observed with expected.
- Top-N selection must be explicit and reproducible, ideally per source with `top_n` and threshold recorded.
- GSEA pathway significance comes from the GSEA report (NES/FDR), not from the P values of member genes.
- Lead-gene log2FC distributions describe contributing genes; they are not a second pathway significance test.
- PCA coordinates require the underlying scaling/transformation if described. Plotting supplied PC coordinates does not recreate the PCA.

## Predictive models

- Report held-out predictions and the CV scheme: random, scaffold, leave-group-out, nested or external.
- Mean fold AUC is not identical to pooled OOF AUC; label both.
- SD across folds is not a CI for generalization performance.
- PR-AUC depends on prevalence; include baseline prevalence.
- Brier score depends on calibration and prevalence; reliability diagrams help.
- External validation tests a different claim from internal CV and must be labeled by source/assay/time split.
- Do not reconstruct an ROC curve from a reported AUC; use real scores.

## Correlation, regression and causation

- Show enough points to assess outliers and nonlinearity.
- State Pearson vs Spearman and whether P values are adjusted.
- Regression lines require a model and appropriate CI; do not extrapolate beyond the observed range without explicit styling.
- Confounders, batch effects and collider selection can create associations. Correlation does not establish mechanism.

## Maps, proportions and counts

- Compare rates when regions/groups have different denominators.
- Report missingness and zero handling.
- For compositional data, avoid treating every category as independent; use appropriate transformations for inference.
- Rare events need exact intervals or bootstrap rather than unstable proportions.

## Data filtering and transformation

Record:

- rows before/after missing-value and finite-value filtering;
- thresholds for significance, abundance, prevalence and outliers;
- log transform and pseudocount;
- winsorization/clipping, if any, and whether it affects statistics;
- duplicate gene/sample identifier resolution;
- random seed for jitter and permutations.

Never silently remove extreme points to improve the y-axis. Use coordinate limits for display only and state if points are outside the plotted range.

## Figure text examples

- `n = 3 biological replicates; mean ± SD`
- `Points represent genes; boxes show median and IQR; no replicate-level test performed`
- `FDR: Benjamini–Hochberg adjusted P values from enrichment report`
- `Five-fold scaffold CV; points show fold AUC; diamond shows mean`
- `Pooled out-of-fold scores; AUC calculated from all 36,630 samples`
- `Shapley magnitude is associational attribution, not causal importance`
