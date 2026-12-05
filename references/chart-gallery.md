# Chart Example Gallery

Open `gallery/index.html` from a source checkout. Set `GALLERY_OUT` to use another output directory.
The gallery contains **216 examples**. Each has PNG, PDF, SVG, XLSX, Python, source TSV and manifest. All are labelled DEMO where generated from gallery data and use deterministic synthetic data for encoding/layout only.
Regenerate from the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_gallery.py
python scripts/generate_chart_gallery_extensions.py
python scripts/generate_chart_gallery_more.py
python scripts/generate_charts_extra.py
python scripts/build_gallery_index.py
```

Use `ONLY=function_name` for legacy generators or `START=046 END=090` for the registry generator. Never use gallery values as scientific results. For your own tables, `plot_chart.py --chart 046-216` handles column mapping and full delivery directly; 001-045 remain DEMO generators and require a task-specific adapter.

| # | Group | Chart | Data contract | Use |
|---|---|---|---|---|
| 001 | 分布与比较 | Histogram + KDE + rug | `column: value` | Univariate distribution, skew and outliers. |
| 002 | 分布与比较 | ECDF | `long: group,value` | Complete distributions without histogram bins. |
| 003 | 分布与比较 | Jitter + boxplot | `long: group,value` | Raw observations, median and IQR by group. |
| 004 | 分布与比较 | Paired slope | `wide: id,before,after` | Within-subject before/after changes. |
| 005 | 趋势与关系 | Dose response | `dose,mean,sd` | Mean and SD across ordered doses. |
| 006 | 趋势与关系 | Scatter + regression CI | `x,y` | Linear association and mean-response confidence band. |
| 007 | 多元与矩阵 | Correlation heatmap | `wide: variables x samples` | Pairwise Spearman correlations. |
| 008 | 多元与矩阵 | PCA scatter | `PC1,PC2,group` | Sample scores and group separation. |
| 009 | 多元与矩阵 | Feature heatmap | `wide: features x samples` | Feature-by-sample matrix with colour scale. |
| 010 | 多元与矩阵 | Pair plot | `wide numeric columns` | Pairwise relationships and marginal distributions. |
| 011 | 组成与排名 | Stacked proportion | `group,category,proportion` | Composition totals normalized to one. |
| 012 | 组成与排名 | Waffle chart | `category,count` | Part-to-whole encoding on a 100-cell grid. |
| 013 | 组成与排名 | Ranking lollipop | `label,value` | Horizontal ordered scores. |
| 014 | 不确定性与预测 | Forest + CI | `label,estimate,low,high` | Effect estimates and confidence intervals. |
| 015 | 不确定性与预测 | Calibration curve | `predicted,observed` | Observed event frequency against predicted probability. |
| 016 | 不确定性与预测 | ROC curve | `score,outcome` | Classifier discrimination across thresholds. |
| 017 | 不确定性与预测 | Precision-recall curve | `score,outcome` | Precision and recall under class imbalance. |
| 018 | 临床与生存 | Kaplan-Meier | `time,event,group` | Time-to-event probability and censoring. |
| 019 | 集合与流向 | Three-set Venn | `set,member` | Intersections among two or three sets. |
| 020 | 集合与流向 | UpSet | `set,member or sets,count` | Intersection size, set size and membership matrix. |
| 021 | 集合与流向 | Sankey / alluvial | `source,target,value` | Quantity-conserving flows between stages. |
| 022 | 时间与信号 | Time series + CI | `time,mean,low,high` | Mean trajectory and confidence band. |
| 023 | 时间与信号 | Offset spectra | `x,value,group` | Aligned traces with explicit offsets and scale. |
| 024 | 差异、单细胞与组学 | Genomic tracks | `position,value,sample` | Shared genomic coordinates and annotation tracks. |
| 025 | 空间与网络 | Choropleth schematic | `region,rate` | Normalized regional rates on abstract polygons. |
| 026 | 空间与网络 | Network node-link | `source,target,weight` | Nodes, edges and group encoding. |
| 027 | 空间与网络 | Tree / phylogeny | `parent,child,length` | Hierarchical topology and scale bar. |
| 028 | 空间与网络 | Image + scale bar | `image array and scale_um` | Image with physical scale reference. |
| 029 | 空间与网络 | Spatial expression | `x,y,value` | Continuous values at spatial coordinates. |
| 030 | 趋势与关系 | Response surface contour | `x,y,z` | Three-dimensional response on a 2D contour map. |
| 031 | 概念、流程与复合图 | Conceptual workflow | `stages and arrows` | Input, analysis and validation stages. |
| 032 | 概念、流程与复合图 | Multipanel figure | `panel-specific tables` | Panels with distinct inferential roles. |
| 033 | 差异、单细胞与组学 | Volcano | `log2FC,pvalue` | Effect size and significance with thresholds. |
| 034 | 差异、单细胞与组学 | Manhattan plot | `chrom,position,pvalue` | Association signals along genomic coordinates. |
| 035 | 差异、单细胞与组学 | Marker dot plot | `gene,group,expression,percent` | Mean expression and percent expressing cells. |
| 036 | 差异、单细胞与组学 | OncoPrint | `gene,sample,event` | Mutation types across samples and genes. |
| 037 | 组成与排名 | Ternary plot | `component1,component2,component3` | Three components summing to a constant. |
| 038 | 多元与矩阵 | Radar chart | `metric,value,group` | Comparable metrics across a small number of models. |
| 039 | 分布与比较 | Dumbbell chart | `label,before,after` | Two conditions per ranked item. |
| 040 | 临床与生存 | Swimmer plot | `id,start,end,event_time` | Patient follow-up bars and event markers. |
| 041 | 不确定性与预测 | Decision curve | `threshold,net_benefit` | Net benefit across threshold probabilities. |
| 042 | 临床与生存 | Waterfall plot | `id,change` | Per-subject change sorted by magnitude. |
| 043 | 差异、单细胞与组学 | UMAP embedding | `UMAP1,UMAP2,group` | Low-dimensional cell neighborhoods. |
| 044 | 差异、单细胞与组学 | Dual-condition effect comparison | `effect_A,effect_B` | Agreement and condition-specific effects. |
| 045 | 差异、单细胞与组学 | Grouped enrichment bubble | `pathway,group,FDR,count` | Significance, effect and gene count across pathways. |
| 046 | 分布与比较 | Raincloud plot | `group,value` | Half density, box and raw points together. |
| 047 | 分布与比较 | Violin + raw points | `group,value` | Density and observations for adequate group sizes. |
| 048 | 分布与比较 | Boxen plot | `group,value` | Quantile detail for larger samples. |
| 049 | 分布与比较 | Strip plot | `group,value` | Raw observations with deterministic jitter. |
| 050 | 分布与比较 | Beeswarm plot | `group,value` | Non-overlapping points for smaller groups. |
| 051 | 分布与比较 | Ridgeline densities | `group,value` | Aligned densities across many groups. |
| 052 | 分布与比较 | Bar + raw points | `group,value` | Group mean/interval without hiding observations. |
| 053 | 分布与比较 | Mean + 95% CI | `group,value` | Precision of group means with raw sample size. |
| 054 | 分布与比较 | Paired delta distribution | `id,before,after` | Within-subject changes and zero reference. |
| 055 | 趋势与关系 | Repeated-measures interaction | `id,time,group,value` | Two factors and paired trajectories. |
| 056 | 分布与比较 | Split violin | `group,value` | Two conditions within each category. |
| 057 | 趋势与关系 | Bland-Altman agreement | `method1,method2` | Mean difference and limits of agreement. |
| 058 | 趋势与关系 | Normal Q-Q plot | `value` | Distributional assessment against theoretical quantiles. |
| 059 | 趋势与关系 | P-P plot | `value` | Empirical versus theoretical cumulative probabilities. |
| 060 | 时间与信号 | Lag plot | `time,value` | Dependence between consecutive observations. |
| 061 | 时间与信号 | Autocorrelation function | `time,value` | Serial correlation by lag with confidence bounds. |
| 062 | 时间与信号 | Partial autocorrelation | `time,value` | Lag dependence after intermediate lags. |
| 063 | 趋势与关系 | LOWESS smooth | `x,y` | Local trend without assuming linearity. |
| 064 | 趋势与关系 | Segmented regression | `x,y` | Change-point trend with distinct slopes. |
| 065 | 趋势与关系 | Robust Theil-Sen fit | `x,y` | Median-slope robust trend for outliers. |
| 066 | 趋势与关系 | Polynomial fit + CI | `x,y` | Curved trend with explicit model order. |
| 067 | 趋势与关系 | 2D density contours | `x,y` | Joint density when points overplot. |
| 068 | 趋势与关系 | Hexbin density | `x,y` | Binned point counts for large tables. |
| 069 | 趋势与关系 | Scatter + marginal histograms | `x,y` | Joint relationship plus marginal distributions. |
| 070 | 趋势与关系 | Scatter + marginal densities | `x,y` | Joint trend and smooth marginal distributions. |
| 071 | 趋势与关系 | Bubble scatter | `x,y,size,group` | Third continuous variable encoded by area. |
| 072 | 趋势与关系 | Faceted scatter | `x,y,row_group,col_group` | Same axes across categorical panels. |
| 073 | 组成与排名 | Slope chart | `label,before,after` | Rank/value change between two ordered conditions. |
| 074 | 组成与排名 | Bump chart | `label,time,rank` | Rank trajectories over ordered stages. |
| 075 | 时间与信号 | Area chart | `x,y` | Magnitude over a continuous axis with zero baseline. |
| 076 | 组成与排名 | Stacked area | `time,category,value` | Absolute component totals over time. |
| 077 | 时间与信号 | Event raster | `id,time` | Discrete event times across units. |
| 078 | 趋势与关系 | Prediction vs confidence band | `x,y` | Mean CI and wider observation prediction interval. |
| 079 | 趋势与关系 | Horizontal error bars | `x,y,xlow,xhigh` | Uncertainty on a continuous x quantity. |
| 080 | 分布与比较 | Normalized change from baseline | `id,group,baseline,value` | Percent/fold change relative to reference with zero line. |
| 081 | 分布与比较 | Faceted histograms | `value,group` | Comparable distributions across panels. |
| 082 | 分布与比较 | Horizontal box + points | `group,value` | Long category labels and horizontal value scale. |
| 083 | 分布与比较 | Log-scale distribution | `value` | Positive right-skewed measurements on log axis. |
| 084 | 分布与比较 | ECDF difference + zero | `value,group` | Difference between two cumulative distributions. |
| 085 | 趋势与关系 | Quantile comparison | `group,value` | Matched quantiles of two groups against identity. |
| 086 | 趋势与关系 | Residuals vs fitted | `x,y` | Nonlinearity and unequal spread diagnostics. |
| 087 | 趋势与关系 | Scale-location diagnostic | `x,y` | Spread of standardized residuals. |
| 088 | 趋势与关系 | Correlation coefficients | `label,value` | Ranked associations and zero reference. |
| 089 | 趋势与关系 | Added-variable plot | `x,y,covariate` | Partial association after adjusting another predictor. |
| 090 | 趋势与关系 | Four-parameter dose-response | `dose,response` | Sigmoid fit, asymptotes and IC50 reference. |
| 091 | 多元与矩阵 | Hierarchical clustermap | `wide: features x samples` | Matrix reordered by row/column hierarchical trees. |
| 092 | 多元与矩阵 | Annotated sample heatmap | `wide matrix and sample groups` | Matrix plus group annotation strips. |
| 093 | 多元与矩阵 | Sample distance matrix | `wide numeric table` | Pairwise distances and seriation. |
| 094 | 多元与矩阵 | Covariance matrix | `wide numeric table` | Covariance with meaningful zero center. |
| 095 | 多元与矩阵 | PCA loadings | `variable,PC1,PC2` | Variable contributions to principal components. |
| 096 | 多元与矩阵 | PCA biplot | `PC1,PC2,group and loadings` | Samples and variable loading vectors together. |
| 097 | 多元与矩阵 | Scree plot | `component,variance` | Variance explained by component number. |
| 098 | 多元与矩阵 | PCoA ordination | `axis1,axis2,group` | Principal coordinates from a distance matrix. |
| 099 | 多元与矩阵 | NMDS ordination | `axis1,axis2,group,stress` | Rank-based ordination with stress note. |
| 100 | 多元与矩阵 | LDA ordination | `LD1,LD2,group` | Supervised discriminant axes with validation caveat. |
| 101 | 差异、单细胞与组学 | t-SNE embedding | `tSNE1,tSNE2,group` | Local neighborhood embedding and settings. |
| 102 | 差异、单细胞与组学 | UMAP facets by condition | `UMAP1,UMAP2,group,condition` | Separate condition panels on shared coordinates. |
| 103 | 多元与矩阵 | Parallel coordinates | `id,group,metric,value` | Profiles across several normalized variables. |
| 104 | 多元与矩阵 | Andrews curves | `wide numeric columns` | Fourier profiles for multivariate observations. |
| 105 | 多元与矩阵 | Radar small multiples | `metric,value,group` | Metric profiles separated by group to avoid overlap. |
| 106 | 组成与排名 | Polar / rose bars | `category,value` | Cyclic categories with area/angle encoding. |
| 107 | 分布与比较 | Circular histogram | `angle` | Directional or phase frequency on polar axis. |
| 108 | 组成与排名 | 100% stacked bars | `sample,category,value` | Relative composition across many samples. |
| 109 | 组成与排名 | Diverging Likert bars | `item,category,proportion` | Ordered agreement categories around a neutral center. |
| 110 | 组成与排名 | Marimekko / mosaic | `group,category,count` | Two categorical proportions with widths as group size. |
| 111 | 组成与排名 | Treemap | `label,value,parent` | Hierarchical part-to-whole values encoded by rectangle area. |
| 112 | 组成与排名 | Icicle hierarchy | `level,label,parent,value` | Hierarchy levels as adjacent rectangular partitions. |
| 113 | 组成与排名 | Sunburst | `level,label,parent,value` | Nested radial hierarchy; labels limited to readable slices. |
| 114 | 组成与排名 | Packed circles | `label,value,group` | Approximate area encoding for hierarchical contributions. |
| 115 | 组成与排名 | Contribution waterfall | `label,delta` | Sequential positive/negative changes from start to end. |
| 116 | 组成与排名 | Pareto chart | `label,value` | Sorted contributions and cumulative percentage. |
| 117 | 组成与排名 | Stage funnel counts | `stage,count` | Retention counts across ordered conversion stages. |
| 118 | 不确定性与预测 | Bullet chart | `label,value,target` | Actual value, target and qualitative ranges. |
| 119 | 组成与排名 | Ranked dot plot | `label,value` | Lightweight alternative to bars for many labels. |
| 120 | 组成与排名 | Grouped lollipop | `label,group,value` | Two series per category with direct comparison. |
| 121 | 分布与比较 | Connected-dot change + CI | `label,estimate,low,high` | Paired estimates and uncertainty by item. |
| 122 | 不确定性与预测 | Standardized mean difference forest | `label,estimate,low,high` | Comparable effect sizes and 95% CIs. |
| 123 | 不确定性与预测 | Subgroup forest | `label,estimate,low,high,subgroup` | Effects across subgroups and interaction note. |
| 124 | 不确定性与预测 | Multi-model ROC | `score,outcome,model` | Compare ROC curves with AUC and validation unit. |
| 125 | 不确定性与预测 | Multi-model PR | `score,outcome,model` | Compare precision-recall under imbalance. |
| 126 | 不确定性与预测 | Confusion matrix | `true_class,predicted_class,count` | Counts by true and predicted class. |
| 127 | 不确定性与预测 | Normalized confusion matrix | `true_class,predicted_class,count` | Within-true-class recall fractions. |
| 128 | 不确定性与预测 | Cumulative gains | `score,outcome` | Cumulative captured positives by population fraction. |
| 129 | 不确定性与预测 | Lift curve | `score,outcome` | Response ratio versus random baseline by fraction. |
| 130 | 不确定性与预测 | Calibration + score histogram | `score,outcome` | Reliability and prediction-score support together. |
| 131 | 不确定性与预测 | Learning curve | `n,train_score,validation_score` | Training and validation score versus sample size. |
| 132 | 不确定性与预测 | Validation curve | `parameter,train_score,validation_score` | Model complexity and bias-variance trade-off. |
| 133 | 不确定性与预测 | Risk-score distribution | `score,outcome` | Score separation by outcome with threshold. |
| 134 | 不确定性与预测 | Threshold metric trade-off | `threshold,sensitivity,specificity,precision` | Sensitivity, specificity, precision and F1 versus threshold. |
| 135 | 差异、单细胞与组学 | SHAP summary beeswarm | `feature,shap_value,feature_value` | Feature effects and direction for model explanations. |
| 136 | 临床与生存 | Kaplan-Meier + risk table | `time,event,group` | Survival curves and number at risk over time. |
| 137 | 临床与生存 | Faceted Kaplan-Meier | `time,event,group,stratum` | Stratified survival panels on shared axes. |
| 138 | 临床与生存 | Cumulative incidence | `time,event,group` | Event probability with competing-risk distinction. |
| 139 | 临床与生存 | Cox hazard forest | `label,estimate,low,high` | Hazard ratios on log scale with CI and reference 1. |
| 140 | 临床与生存 | Swimmer with multiple events | `id,start,end,event_time,event_type` | Treatment bars, response and several event types. |
| 141 | 临床与生存 | Spider trajectories | `id,time,change` | Longitudinal tumor change per patient. |
| 142 | 临床与生存 | Clinical waterfall + response | `id,change,response` | Sorted change with response categories and thresholds. |
| 143 | 临床与生存 | Response transition Sankey | `source,target,value` | Patient category flows between time points. |
| 144 | 集合与流向 | Alluvial cohort transitions | `source,target,value` | Stratum-preserving flows across stages. |
| 145 | 集合与流向 | Parallel sets | `stage1,stage2,stage3,count` | Categorical membership combinations and counts. |
| 146 | 集合与流向 | Chord relationship diagram | `source,target,value` | Directed/bidirectional aggregate flows among groups. |
| 147 | 差异、单细胞与组学 | Circular genomic links | `source,target,value` | Links and tracks in a circular coordinate layout. |
| 148 | 集合与流向 | Set membership matrix | `item,set,present` | Items by set with compact presence/absence marks. |
| 149 | 集合与流向 | Two-set Venn | `set,member` | Exact overlap of two sets. |
| 150 | 集合与流向 | Three-set Euler approximation | `set,member` | Proportional-ish overlap only when geometry is feasible. |
| 151 | 集合与流向 | Set similarity heatmap | `set,member` | Jaccard/overlap coefficients between sets. |
| 152 | 差异、单细胞与组学 | Faceted volcano | `log2FC,pvalue,condition` | Effect/significance across conditions on shared scales. |
| 153 | 差异、单细胞与组学 | MA plot | `mean_expression,log2FC,pvalue` | Effect size versus mean abundance with zero line. |
| 154 | 差异、单细胞与组学 | Volcano with priority labels | `log2FC,pvalue,feature` | Top annotated features with collision-aware labels. |
| 155 | 差异、单细胞与组学 | Volcano + enrichment composite | `log2FC,pvalue,feature plus enrichment table in DataFrame.attrs or adapter` | Global differential view and selected pathway roles. |
| 156 | 差异、单细胞与组学 | Manhattan with lead labels | `chrom,position,pvalue,feature` | Lead loci and genomic thresholds. |
| 157 | 差异、单细胞与组学 | GWAS Q-Q plot | `pvalue` | Observed versus expected association P values and inflation note. |
| 158 | 差异、单细胞与组学 | Enrichment dot plot | `pathway,FDR,count` | Pathway significance and gene count. |
| 159 | 差异、单细胞与组学 | Enrichment bar + gene count | `pathway,FDR,count` | Ranked significance with count annotation. |
| 160 | 差异、单细胞与组学 | GSEA running enrichment | `rank,running_score,metric,hit` | Running score, hit positions and ranking metric. |
| 161 | 差异、单细胞与组学 | Enrichment gene network | `source,target,weight` | Pathway nodes connected by shared genes. |
| 162 | 差异、单细胞与组学 | Gene-concept network | `gene,pathway,log2FC` | Genes linked to the pathways they support. |
| 163 | 差异、单细胞与组学 | Enrichment similarity map | `source,target,weight` | Pathways grouped by gene-set overlap. |
| 164 | 差异、单细胞与组学 | WGCNA clustering dendrogram | `gene,distance,module` | Gene modules from hierarchical clustering. |
| 165 | 差异、单细胞与组学 | Module-trait heatmap | `module,trait,correlation,pvalue` | Module-trait correlations and P values. |
| 166 | 差异、单细胞与组学 | Module eigengene trajectories | `sample,condition,eigengene` | First module profile across samples or conditions. |
| 167 | 差异、单细胞与组学 | OncoPrint + clinical tracks | `gene,sample,event,response,stage` | Mutation matrix with sample annotations and frequencies. |
| 168 | 差异、单细胞与组学 | Mutation lollipop | `position,count,variant,domain` | Variant positions along a protein/domain axis. |
| 169 | 差异、单细胞与组学 | CNV segment tracks | `chrom,start,end,log2_ratio,sample` | Copy-number segments across genomic bins/samples. |
| 170 | 差异、单细胞与组学 | Coverage + annotation | `position,coverage,sample` | Aligned coverage tracks and gene model. |
| 171 | 差异、单细胞与组学 | Circular tree + heatmap tracks | `tree edges and track values` | Circular hierarchy with several concentric metadata tracks. |
| 172 | 组成与排名 | Circular bar chart | `category,value` | Categories arranged cyclically with radial value scale. |
| 173 | 差异、单细胞与组学 | Genomic ideogram | `chrom,start,end,band` | Chromosome lengths, centromeres and selected loci. |
| 174 | 差异、单细胞与组学 | Synteny / genomic arcs | `source_chrom,source_start,target_chrom,target_start` | Corresponding intervals connected between two genomes. |
| 175 | 差异、单细胞与组学 | CRISPR screen rank | `gene,score,pvalue` | Gene-level effect ranking and selected hits. |
| 176 | 差异、单细胞与组学 | DEG expression heatmap | `wide: features x samples` | Selected genes across samples with condition annotation. |
| 177 | 差异、单细胞与组学 | Sample correlation + clustering | `wide: features x samples` | Sample similarity matrix and hierarchical ordering. |
| 178 | 差异、单细胞与组学 | Pathway enrichment ridge | `pathway,rank` | Distribution of ranked genes across pathways. |
| 179 | 差异、单细胞与组学 | Cell-type composition bars | `sample,cell_type,fraction` | Estimated cell fractions per sample; uncertainty stated. |
| 180 | 差异、单细胞与组学 | Cell communication heatmap | `sender,receiver,score` | Aggregated ligand-receptor scores between sender/receiver groups. |
| 181 | 时间与信号 | Multi-series time plot | `time,value,group` | Several measured series with direct labels and legend. |
| 182 | 时间与信号 | Calendar heatmap | `date,value` | Daily values across weeks and months. |
| 183 | 时间与信号 | Circadian phase profiles | `time,value,group` | Repeated 24 h profiles and phase reference. |
| 184 | 时间与信号 | Gantt / task intervals | `id,start,end,group` | Start/end intervals for tasks or samples. |
| 185 | 时间与信号 | Event sequence plot | `id,time,event_type` | Ordered event types along each row. |
| 186 | 概念、流程与复合图 | Milestone timeline | `date,label,stage` | Chronological stages and decision points. |
| 187 | 时间与信号 | Spectrogram | `time,frequency,power` | Frequency power over time with sequential colour scale. |
| 188 | 时间与信号 | Chromatogram | `retention_time,intensity` | Signal intensity versus retention time. |
| 189 | 差异、单细胞与组学 | qPCR amplification curves | `cycle,fluorescence,sample` | Fluorescence cycles and threshold line. |
| 190 | 差异、单细胞与组学 | qPCR melt curves | `temperature,derivative,sample` | Derivative melt peaks and specificity check. |
| 191 | 趋势与关系 | Dose-response combination matrix | `dose_A,dose_B,response` | Response across two dose axes and zero-centered synergy optional. |
| 192 | 空间与网络 | Spatial point map | `x,y,group` | Coordinates, group labels and scale bar. |
| 193 | 空间与网络 | Spatial grid / raster | `x,y,value` | Gridded continuous field with physical coordinates. |
| 194 | 空间与网络 | Vector field / trajectories | `x,y,u,v` | Direction and magnitude at spatial positions. |
| 195 | 空间与网络 | Regional bubble map schematic | `region,x,y,value,rate` | Counts/rates at abstract region centroids. |
| 196 | 空间与网络 | Module network | `source,target,weight,group` | Dense communities summarized by colour and layout. |
| 197 | 空间与网络 | Bipartite network | `source,target,weight` | Two node classes on opposing layouts. |
| 198 | 空间与网络 | Directed network | `source,target,weight` | Directional edges with arrow encoding. |
| 199 | 空间与网络 | Degree distribution | `degree` | Node degree frequency and tail shape. |
| 200 | 空间与网络 | Centrality ranking | `node,centrality` | Ranked node centrality with direct labels. |
| 201 | 空间与网络 | Hierarchical dendrogram | `leaf,height,parent` | Agglomerative hierarchy and leaf labels. |
| 202 | 空间与网络 | Phylogenetic tree + scale | `parent,child,length` | Branch lengths, topology and scale bar. |
| 203 | 空间与网络 | Circular tree | `parent,child,length` | Radial hierarchy with readable leaf labels. |
| 204 | 空间与网络 | Multichannel image + scale | `x,y` | Separated channels and merged view with scale. |
| 205 | 空间与网络 | Image + ROI quantification | `image,roi,value` | Regions of interest paired with measured values. |
| 206 | 空间与网络 | Colocalization scatter | `channel1,channel2` | Two channel intensities and correlation threshold. |
| 207 | 概念、流程与复合图 | Decision tree | `x,y` | Branching decisions and terminal outcomes. |
| 208 | 概念、流程与复合图 | Study design schematic | `x,y` | Cohorts, assays, time points and analysis units. |
| 209 | 概念、流程与复合图 | Mechanism schematic skeleton | `x,y` | Compartments, molecular nodes and supported/unknown links. |
| 210 | 概念、流程与复合图 | Main-figure multipanel | `panel-specific tables` | Hero result plus quantification and model summary. |
| 211 | 概念、流程与复合图 | Supplementary multipanel | `x,y` | QC, sensitivity and replication panels. |
| 212 | 概念、流程与复合图 | Hero + inset composite | `x,y` | Main relationship with magnified subset and marginal summary. |
| 213 | 概念、流程与复合图 | Data QC multipanel | `x,y` | Library complexity, missingness and sample correlation roles. |
| 214 | 概念、流程与复合图 | Missingness pattern heatmap | `sample,variable,missing` | Missing/observed indicators by sample and variable. |
| 215 | 概念、流程与复合图 | Data provenance flow | `x,y` | Raw input, filters, derived data and outputs. |
| 216 | 不确定性与预测 | Forest + heatmap composite | `effect table and study covariates` | Effect estimates alongside a compact study-level matrix. |
