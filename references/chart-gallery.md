# Chart Example Gallery

Open `index.html` for searchable previews or `plotly.html` to inspect plotted source data interactively.
Set `GALLERY_OUT` to use another output directory. The gallery contains **216 examples**; each has PNG, PDF, SVG, XLSX, Python, source TSV and manifest.

The 17 task collections below are browsing categories; stable chart IDs and generator groups are unchanged. All values are deterministic synthetic DEMO data.

## 01. Distributions & densities / 分布与密度 (10)

Histogram, ECDF, ridgeline, Q–Q/P–P and log-scale distributions.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 001 | Histogram + KDE + rug | `column: value` | Univariate distribution, skew and outliers. |
| 002 | ECDF | `long: group,value` | Complete distributions without histogram bins. |
| 051 | Ridgeline densities | `group,value` | Aligned densities across many groups. |
| 058 | Normal Q-Q plot | `value` | Distributional assessment against theoretical quantiles. |
| 059 | P-P plot | `value` | Empirical versus theoretical cumulative probabilities. |
| 081 | Faceted histograms | `value,group` | Comparable distributions across panels. |
| 083 | Log-scale distribution | `value` | Positive right-skewed measurements on log axis. |
| 084 | ECDF difference + zero | `value,group` | Difference between two cumulative distributions. |
| 085 | Quantile comparison | `group,value` | Matched quantiles of two groups against identity. |
| 107 | Circular histogram | `angle` | Directional or phase frequency on polar axis. |

## 02. Group comparisons & paired changes / 组间比较与配对变化 (16)

Box/violin/raincloud, raw points, means, deltas, dumbbells and repeated measures.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 003 | Jitter + boxplot | `long: group,value` | Raw observations, median and IQR by group. |
| 004 | Paired slope | `wide: id,before,after` | Within-subject before/after changes. |
| 039 | Dumbbell chart | `label,before,after` | Two conditions per ranked item. |
| 046 | Raincloud plot | `group,value` | Half density, box and raw points together. |
| 047 | Violin + raw points | `group,value` | Density and observations for adequate group sizes. |
| 048 | Boxen plot | `group,value` | Quantile detail for larger samples. |
| 049 | Strip plot | `group,value` | Raw observations with deterministic jitter. |
| 050 | Beeswarm plot | `group,value` | Non-overlapping points for smaller groups. |
| 052 | Bar + raw points | `group,value` | Group mean/interval without hiding observations. |
| 053 | Mean + 95% CI | `group,value` | Precision of group means with raw sample size. |
| 054 | Paired delta distribution | `id,before,after` | Within-subject changes and zero reference. |
| 055 | Repeated-measures interaction | `id,time,group,value` | Two factors and paired trajectories. |
| 056 | Split violin | `group,value` | Two conditions within each category. |
| 080 | Normalized change from baseline | `id,group,baseline,value` | Percent/fold change relative to reference with zero line. |
| 082 | Horizontal box + points | `group,value` | Long category labels and horizontal value scale. |
| 121 | Connected-dot change + CI | `label,estimate,low,high` | Paired estimates and uncertainty by item. |

## 03. Correlation, regression & agreement / 相关、回归与一致性 (17)

Scatter fits, smooths, residual diagnostics, density, bubble and Bland–Altman.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 006 | Scatter + regression CI | `x,y` | Linear association and mean-response confidence band. |
| 030 | Response surface contour | `x,y,z` | Three-dimensional response on a 2D contour map. |
| 057 | Bland-Altman agreement | `method1,method2` | Mean difference and limits of agreement. |
| 063 | LOWESS smooth | `x,y` | Local trend without assuming linearity. |
| 064 | Segmented regression | `x,y` | Change-point trend with distinct slopes. |
| 065 | Robust Theil-Sen fit | `x,y` | Median-slope robust trend for outliers. |
| 066 | Polynomial fit + CI | `x,y` | Curved trend with explicit model order. |
| 067 | 2D density contours | `x,y` | Joint density when points overplot. |
| 068 | Hexbin density | `x,y` | Binned point counts for large tables. |
| 069 | Scatter + marginal histograms | `x,y` | Joint relationship plus marginal distributions. |
| 070 | Scatter + marginal densities | `x,y` | Joint trend and smooth marginal distributions. |
| 071 | Bubble scatter | `x,y,size,group` | Third continuous variable encoded by area. |
| 072 | Faceted scatter | `x,y,row_group,col_group` | Same axes across categorical panels. |
| 086 | Residuals vs fitted | `x,y` | Nonlinearity and unequal spread diagnostics. |
| 087 | Scale-location diagnostic | `x,y` | Spread of standardized residuals. |
| 088 | Correlation coefficients | `label,value` | Ranked associations and zero reference. |
| 089 | Added-variable plot | `x,y,covariate` | Partial association after adjusting another predictor. |

## 04. Dose–response & synergy / 剂量反应与协同 (3)

Dose summaries, four-parameter curves and dose-matrix response surfaces.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 005 | Dose response | `dose,mean,sd` | Mean and SD across ordered doses. |
| 090 | Four-parameter dose-response | `dose,response` | Sigmoid fit, asymptotes and IC50 reference. |
| 191 | Dose-response combination matrix | `dose_A,dose_B,response` | Response across two dose axes and zero-centered synergy optional. |

## 05. Multivariate, matrices & ordination / 多元分析、矩阵与排序 (18)

Heatmaps, clustering, PCA/PCoA/NMDS/LDA, loadings, radar and parallel coordinates.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 007 | Correlation heatmap | `wide: variables x samples` | Pairwise Spearman correlations. |
| 008 | PCA scatter | `PC1,PC2,group` | Sample scores and group separation. |
| 009 | Feature heatmap | `wide: features x samples` | Feature-by-sample matrix with colour scale. |
| 010 | Pair plot | `wide numeric columns` | Pairwise relationships and marginal distributions. |
| 038 | Radar chart | `metric,value,group` | Comparable metrics across a small number of models. |
| 091 | Hierarchical clustermap | `wide: features x samples` | Matrix reordered by row/column hierarchical trees. |
| 092 | Annotated sample heatmap | `wide matrix and sample groups` | Matrix plus group annotation strips. |
| 093 | Sample distance matrix | `wide numeric table` | Pairwise distances and seriation. |
| 094 | Covariance matrix | `wide numeric table` | Covariance with meaningful zero center. |
| 095 | PCA loadings | `variable,PC1,PC2` | Variable contributions to principal components. |
| 096 | PCA biplot | `PC1,PC2,group and loadings` | Samples and variable loading vectors together. |
| 097 | Scree plot | `component,variance` | Variance explained by component number. |
| 098 | PCoA ordination | `axis1,axis2,group` | Principal coordinates from a distance matrix. |
| 099 | NMDS ordination | `axis1,axis2,group,stress` | Rank-based ordination with stress note. |
| 100 | LDA ordination | `LD1,LD2,group` | Supervised discriminant axes with validation caveat. |
| 103 | Parallel coordinates | `id,group,metric,value` | Profiles across several normalized variables. |
| 104 | Andrews curves | `wide numeric columns` | Fourier profiles for multivariate observations. |
| 105 | Radar small multiples | `metric,value,group` | Metric profiles separated by group to avoid overlap. |

## 06. Composition, ranking & polar / 组成、排名与极坐标 (21)

Stacked proportions, treemap/sunburst, Likert, lollipop, slope, waterfall and Pareto.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 011 | Stacked proportion | `group,category,proportion` | Composition totals normalized to one. |
| 012 | Waffle chart | `category,count` | Part-to-whole encoding on a 100-cell grid. |
| 013 | Ranking lollipop | `label,value` | Horizontal ordered scores. |
| 037 | Ternary plot | `component1,component2,component3` | Three components summing to a constant. |
| 073 | Slope chart | `label,before,after` | Rank/value change between two ordered conditions. |
| 074 | Bump chart | `label,time,rank` | Rank trajectories over ordered stages. |
| 076 | Stacked area | `time,category,value` | Absolute component totals over time. |
| 106 | Polar / rose bars | `category,value` | Cyclic categories with area/angle encoding. |
| 108 | 100% stacked bars | `sample,category,value` | Relative composition across many samples. |
| 109 | Diverging Likert bars | `item,category,proportion` | Ordered agreement categories around a neutral center. |
| 110 | Marimekko / mosaic | `group,category,count` | Two categorical proportions with widths as group size. |
| 111 | Treemap | `label,value,parent` | Hierarchical part-to-whole values encoded by rectangle area. |
| 112 | Icicle hierarchy | `level,label,parent,value` | Hierarchy levels as adjacent rectangular partitions. |
| 113 | Sunburst | `level,label,parent,value` | Nested radial hierarchy; labels limited to readable slices. |
| 114 | Packed circles | `label,value,group` | Approximate area encoding for hierarchical contributions. |
| 115 | Contribution waterfall | `label,delta` | Sequential positive/negative changes from start to end. |
| 116 | Pareto chart | `label,value` | Sorted contributions and cumulative percentage. |
| 117 | Stage funnel counts | `stage,count` | Retention counts across ordered conversion stages. |
| 119 | Ranked dot plot | `label,value` | Lightweight alternative to bars for many labels. |
| 120 | Grouped lollipop | `label,group,value` | Two series per category with direct comparison. |
| 172 | Circular bar chart | `category,value` | Categories arranged cyclically with radial value scale. |

## 07. Effect estimates & uncertainty / 效应量与不确定性 (7)

Forest plots, confidence/prediction bands, error bars, bullets and forest–heatmap composites.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 014 | Forest + CI | `label,estimate,low,high` | Effect estimates and confidence intervals. |
| 078 | Prediction vs confidence band | `x,y` | Mean CI and wider observation prediction interval. |
| 079 | Horizontal error bars | `x,y,xlow,xhigh` | Uncertainty on a continuous x quantity. |
| 118 | Bullet chart | `label,value,target` | Actual value, target and qualitative ranges. |
| 122 | Standardized mean difference forest | `label,estimate,low,high` | Comparable effect sizes and 95% CIs. |
| 123 | Subgroup forest | `label,estimate,low,high,subgroup` | Effects across subgroups and interaction note. |
| 216 | Forest + heatmap composite | `effect table and study covariates` | Effect estimates alongside a compact study-level matrix. |

## 08. Prediction, diagnostics & explainability / 预测、模型诊断与可解释性 (16)

ROC/PR, calibration, confusion, gains/lift, learning curves, thresholds and SHAP.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 015 | Calibration curve | `predicted,observed` | Observed event frequency against predicted probability. |
| 016 | ROC curve | `score,outcome` | Classifier discrimination across thresholds. |
| 017 | Precision-recall curve | `score,outcome` | Precision and recall under class imbalance. |
| 041 | Decision curve | `threshold,net_benefit` | Net benefit across threshold probabilities. |
| 124 | Multi-model ROC | `score,outcome,model` | Compare ROC curves with AUC and validation unit. |
| 125 | Multi-model PR | `score,outcome,model` | Compare precision-recall under imbalance. |
| 126 | Confusion matrix | `true_class,predicted_class,count` | Counts by true and predicted class. |
| 127 | Normalized confusion matrix | `true_class,predicted_class,count` | Within-true-class recall fractions. |
| 128 | Cumulative gains | `score,outcome` | Cumulative captured positives by population fraction. |
| 129 | Lift curve | `score,outcome` | Response ratio versus random baseline by fraction. |
| 130 | Calibration + score histogram | `score,outcome` | Reliability and prediction-score support together. |
| 131 | Learning curve | `n,train_score,validation_score` | Training and validation score versus sample size. |
| 132 | Validation curve | `parameter,train_score,validation_score` | Model complexity and bias-variance trade-off. |
| 133 | Risk-score distribution | `score,outcome` | Score separation by outcome with threshold. |
| 134 | Threshold metric trade-off | `threshold,sensitivity,specificity,precision` | Sensitivity, specificity, precision and F1 versus threshold. |
| 135 | SHAP summary beeswarm | `feature,shap_value,feature_value` | Feature effects and direction for model explanations. |

## 09. Survival, oncology & clinical trajectories / 生存、肿瘤与临床轨迹 (10)

Kaplan–Meier, cumulative incidence, risk tables, Cox forest, swimmer, spider and waterfall.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 018 | Kaplan-Meier | `time,event,group` | Time-to-event probability and censoring. |
| 040 | Swimmer plot | `id,start,end,event_time` | Patient follow-up bars and event markers. |
| 042 | Waterfall plot | `id,change` | Per-subject change sorted by magnitude. |
| 136 | Kaplan-Meier + risk table | `time,event,group` | Survival curves and number at risk over time. |
| 137 | Faceted Kaplan-Meier | `time,event,group,stratum` | Stratified survival panels on shared axes. |
| 138 | Cumulative incidence | `time,event,group` | Event probability with competing-risk distinction. |
| 139 | Cox hazard forest | `label,estimate,low,high` | Hazard ratios on log scale with CI and reference 1. |
| 140 | Swimmer with multiple events | `id,start,end,event_time,event_type` | Treatment bars, response and several event types. |
| 141 | Spider trajectories | `id,time,change` | Longitudinal tumor change per patient. |
| 142 | Clinical waterfall + response | `id,change,response` | Sorted change with response categories and thresholds. |

## 10. Sets, intersections & flows / 集合、交集与流向 (11)

Venn/Euler/UpSet, membership matrices, Sankey/alluvial, parallel sets and chord diagrams.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 019 | Three-set Venn | `set,member` | Intersections among two or three sets. |
| 020 | UpSet | `set,member or sets,count` | Intersection size, set size and membership matrix. |
| 021 | Sankey / alluvial | `source,target,value` | Quantity-conserving flows between stages. |
| 143 | Response transition Sankey | `source,target,value` | Patient category flows between time points. |
| 144 | Alluvial cohort transitions | `source,target,value` | Stratum-preserving flows across stages. |
| 145 | Parallel sets | `stage1,stage2,stage3,count` | Categorical membership combinations and counts. |
| 146 | Chord relationship diagram | `source,target,value` | Directed/bidirectional aggregate flows among groups. |
| 148 | Set membership matrix | `item,set,present` | Items by set with compact presence/absence marks. |
| 149 | Two-set Venn | `set,member` | Exact overlap of two sets. |
| 150 | Three-set Euler approximation | `set,member` | Proportional-ish overlap only when geometry is feasible. |
| 151 | Set similarity heatmap | `set,member` | Jaccard/overlap coefficients between sets. |

## 11. Omics, single-cell & genomics / 组学、单细胞与基因组 (22)

Embeddings, oncoprint, CNV/coverage/ideogram/synteny, WGCNA, deconvolution and qPCR.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 024 | Genomic tracks | `position,value,sample` | Shared genomic coordinates and annotation tracks. |
| 035 | Marker dot plot | `gene,group,expression,percent` | Mean expression and percent expressing cells. |
| 036 | OncoPrint | `gene,sample,event` | Mutation types across samples and genes. |
| 043 | UMAP embedding | `UMAP1,UMAP2,group` | Low-dimensional cell neighborhoods. |
| 101 | t-SNE embedding | `tSNE1,tSNE2,group` | Local neighborhood embedding and settings. |
| 102 | UMAP facets by condition | `UMAP1,UMAP2,group,condition` | Separate condition panels on shared coordinates. |
| 147 | Circular genomic links | `source,target,value` | Links and tracks in a circular coordinate layout. |
| 164 | WGCNA clustering dendrogram | `gene,distance,module` | Gene modules from hierarchical clustering. |
| 165 | Module-trait heatmap | `module,trait,correlation,pvalue` | Module-trait correlations and P values. |
| 166 | Module eigengene trajectories | `sample,condition,eigengene` | First module profile across samples or conditions. |
| 167 | OncoPrint + clinical tracks | `gene,sample,event,response,stage` | Mutation matrix with sample annotations and frequencies. |
| 168 | Mutation lollipop | `position,count,variant,domain` | Variant positions along a protein/domain axis. |
| 169 | CNV segment tracks | `chrom,start,end,log2_ratio,sample` | Copy-number segments across genomic bins/samples. |
| 170 | Coverage + annotation | `position,coverage,sample` | Aligned coverage tracks and gene model. |
| 171 | Circular tree + heatmap tracks | `tree edges and track values` | Circular hierarchy with several concentric metadata tracks. |
| 173 | Genomic ideogram | `chrom,start,end,band` | Chromosome lengths, centromeres and selected loci. |
| 174 | Synteny / genomic arcs | `source_chrom,source_start,target_chrom,target_start` | Corresponding intervals connected between two genomes. |
| 177 | Sample correlation + clustering | `wide: features x samples` | Sample similarity matrix and hierarchical ordering. |
| 179 | Cell-type composition bars | `sample,cell_type,fraction` | Estimated cell fractions per sample; uncertainty stated. |
| 180 | Cell communication heatmap | `sender,receiver,score` | Aggregated ligand-receptor scores between sender/receiver groups. |
| 189 | qPCR amplification curves | `cycle,fluorescence,sample` | Fluorescence cycles and threshold line. |
| 190 | qPCR melt curves | `temperature,derivative,sample` | Derivative melt peaks and specificity check. |

## 12. Differential signals & enrichment / 差异信号与富集分析 (19)

Volcano/MA/Manhattan/GWAS Q–Q, CRISPR screen, GSEA, enrichment dots/bars/networks/maps.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 033 | Volcano | `log2FC,pvalue` | Effect size and significance with thresholds. |
| 034 | Manhattan plot | `chrom,position,pvalue` | Association signals along genomic coordinates. |
| 044 | Dual-condition effect comparison | `effect_A,effect_B` | Agreement and condition-specific effects. |
| 045 | Grouped enrichment bubble | `pathway,group,FDR,count` | Significance, effect and gene count across pathways. |
| 152 | Faceted volcano | `log2FC,pvalue,condition` | Effect/significance across conditions on shared scales. |
| 153 | MA plot | `mean_expression,log2FC,pvalue` | Effect size versus mean abundance with zero line. |
| 154 | Volcano with priority labels | `log2FC,pvalue,feature` | Top annotated features with collision-aware labels. |
| 155 | Volcano + enrichment composite | `log2FC,pvalue,feature plus enrichment table in DataFrame.attrs or adapter` | Global differential view and selected pathway roles. |
| 156 | Manhattan with lead labels | `chrom,position,pvalue,feature` | Lead loci and genomic thresholds. |
| 157 | GWAS Q-Q plot | `pvalue` | Observed versus expected association P values and inflation note. |
| 158 | Enrichment dot plot | `pathway,FDR,count` | Pathway significance and gene count. |
| 159 | Enrichment bar + gene count | `pathway,FDR,count` | Ranked significance with count annotation. |
| 160 | GSEA running enrichment | `rank,running_score,metric,hit` | Running score, hit positions and ranking metric. |
| 161 | Enrichment gene network | `source,target,weight` | Pathway nodes connected by shared genes. |
| 162 | Gene-concept network | `gene,pathway,log2FC` | Genes linked to the pathways they support. |
| 163 | Enrichment similarity map | `source,target,weight` | Pathways grouped by gene-set overlap. |
| 175 | CRISPR screen rank | `gene,score,pvalue` | Gene-level effect ranking and selected hits. |
| 176 | DEG expression heatmap | `wide: features x samples` | Selected genes across samples with condition annotation. |
| 178 | Pathway enrichment ridge | `pathway,rank` | Distribution of ranked genes across pathways. |

## 13. Time series, events & signals / 时间序列、事件与信号 (14)

Trajectories, autocorrelation, calendar/Gantt/event sequences, spectra, chromatograms and spectrograms.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 022 | Time series + CI | `time,mean,low,high` | Mean trajectory and confidence band. |
| 023 | Offset spectra | `x,value,group` | Aligned traces with explicit offsets and scale. |
| 060 | Lag plot | `time,value` | Dependence between consecutive observations. |
| 061 | Autocorrelation function | `time,value` | Serial correlation by lag with confidence bounds. |
| 062 | Partial autocorrelation | `time,value` | Lag dependence after intermediate lags. |
| 075 | Area chart | `x,y` | Magnitude over a continuous axis with zero baseline. |
| 077 | Event raster | `id,time` | Discrete event times across units. |
| 181 | Multi-series time plot | `time,value,group` | Several measured series with direct labels and legend. |
| 182 | Calendar heatmap | `date,value` | Daily values across weeks and months. |
| 183 | Circadian phase profiles | `time,value,group` | Repeated 24 h profiles and phase reference. |
| 184 | Gantt / task intervals | `id,start,end,group` | Start/end intervals for tasks or samples. |
| 185 | Event sequence plot | `id,time,event_type` | Ordered event types along each row. |
| 187 | Spectrogram | `time,frequency,power` | Frequency power over time with sequential colour scale. |
| 188 | Chromatogram | `retention_time,intensity` | Signal intensity versus retention time. |

## 14. Spatial data, maps & images / 空间数据、地图与图像 (10)

Coordinates, grids, vector fields, schematic maps, multichannel images, ROI and colocalization.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 025 | Choropleth schematic | `region,rate` | Normalized regional rates on abstract polygons. |
| 028 | Image + scale bar | `image array and scale_um` | Image with physical scale reference. |
| 029 | Spatial expression | `x,y,value` | Continuous values at spatial coordinates. |
| 192 | Spatial point map | `x,y,group` | Coordinates, group labels and scale bar. |
| 193 | Spatial grid / raster | `x,y,value` | Gridded continuous field with physical coordinates. |
| 194 | Vector field / trajectories | `x,y,u,v` | Direction and magnitude at spatial positions. |
| 195 | Regional bubble map schematic | `region,x,y,value,rate` | Counts/rates at abstract region centroids. |
| 204 | Multichannel image + scale | `x,y` | Separated channels and merged view with scale. |
| 205 | Image + ROI quantification | `image,roi,value` | Regions of interest paired with measured values. |
| 206 | Colocalization scatter | `channel1,channel2` | Two channel intensities and correlation threshold. |

## 15. Networks, dendrograms & trees / 网络、树状图与系统发育 (10)

Modules, bipartite/directed networks, degree/centrality, dendrograms, phylogenies and circular trees.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 026 | Network node-link | `source,target,weight` | Nodes, edges and group encoding. |
| 027 | Tree / phylogeny | `parent,child,length` | Hierarchical topology and scale bar. |
| 196 | Module network | `source,target,weight,group` | Dense communities summarized by colour and layout. |
| 197 | Bipartite network | `source,target,weight` | Two node classes on opposing layouts. |
| 198 | Directed network | `source,target,weight` | Directional edges with arrow encoding. |
| 199 | Degree distribution | `degree` | Node degree frequency and tail shape. |
| 200 | Centrality ranking | `node,centrality` | Ranked node centrality with direct labels. |
| 201 | Hierarchical dendrogram | `leaf,height,parent` | Agglomerative hierarchy and leaf labels. |
| 202 | Phylogenetic tree + scale | `parent,child,length` | Branch lengths, topology and scale bar. |
| 203 | Circular tree | `parent,child,length` | Radial hierarchy with readable leaf labels. |

## 16. Workflows, study design & concepts / 流程、研究设计与概念图 (6)

Decision trees, timelines, study design, mechanism schematics and data provenance.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 031 | Conceptual workflow | `stages and arrows` | Input, analysis and validation stages. |
| 186 | Milestone timeline | `date,label,stage` | Chronological stages and decision points. |
| 207 | Decision tree | `x,y` | Branching decisions and terminal outcomes. |
| 208 | Study design schematic | `x,y` | Cohorts, assays, time points and analysis units. |
| 209 | Mechanism schematic skeleton | `x,y` | Compartments, molecular nodes and supported/unknown links. |
| 215 | Data provenance flow | `x,y` | Raw input, filters, derived data and outputs. |

## 17. Multipanel figures & data quality / 多面板图与数据质量 (6)

Main/supplementary layouts, hero/inset and QC composites plus missingness patterns.

| # | Chart | Data contract | Use |
|---|---|---|---|
| 032 | Multipanel figure | `panel-specific tables` | Panels with distinct inferential roles. |
| 210 | Main-figure multipanel | `panel-specific tables` | Hero result plus quantification and model summary. |
| 211 | Supplementary multipanel | `x,y` | QC, sensitivity and replication panels. |
| 212 | Hero + inset composite | `x,y` | Main relationship with magnified subset and marginal summary. |
| 213 | Data QC multipanel | `x,y` | Library complexity, missingness and sample correlation roles. |
| 214 | Missingness pattern heatmap | `sample,variable,missing` | Missing/observed indicators by sample and variable. |
