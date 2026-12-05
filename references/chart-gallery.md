# Chart Example Gallery

Open `gallery/index.html` from a source checkout. Set `GALLERY_OUT` to use another output directory.
The gallery contains 45 chart examples. Each has PNG, PDF, SVG, source TSV and manifest. All are explicitly labelled DEMO and use deterministic synthetic data for encoding/layout only.
Regenerate from the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/generate_chart_gallery.py
python scripts/generate_chart_gallery_extensions.py
python scripts/generate_chart_gallery_more.py
python scripts/build_gallery_index.py
```

Set `ONLY=function_name` for the base generator or `GALLERY_OUT=/path/to/gallery` for another output directory. Never use gallery values as scientific results.

| # | Chart | Use |
|---|---|---|
| 01 | Histogram + KDE + rug | 查看单变量分布、偏态和离群值。 |
| 02 | ECDF 累积分布 | 比较两组完整分布，不依赖直方图分箱。 |
| 03 | Jitter + boxplot | 同时展示原始点、中位数、IQR 与离群趋势。 |
| 04 | Paired slope | 展示同一对象干预前后的配对变化。 |
| 05 | Dose response | 剂量或有序梯度上的均值与 SD。 |
| 06 | Scatter + regression CI | 连续变量关系、线性拟合与均值置信区间。 |
| 07 | Correlation heatmap | 多变量 Spearman 相关矩阵与数值。 |
| 08 | PCA scatter | 样本降维、分组与方差解释。 |
| 09 | Feature heatmap | 特征 × 样本矩阵、Z-score 与色条。 |
| 10 | Pair plot | 多变量两两关系及单变量分布。 |
| 11 | Stacked proportion | 各组的构成比例，总和固定为 1。 |
| 12 | Waffle chart | 100 格比例图，适合少量类别。 |
| 13 | Ranking lollipop | 有序条目的得分排名，避免厚重柱体。 |
| 14 | Forest + CI | 多个效应值及 95% 置信区间。 |
| 15 | Calibration curve | 预测概率与实际发生比例的一致性。 |
| 16 | ROC curve | 分类器排序能力；需同时报告样本与验证方案。 |
| 17 | Precision–recall curve | 不平衡数据的精确率—召回率与患病率基线。 |
| 18 | Kaplan–Meier | 生存概率、时间轴与删失标记。 |
| 19 | Three-set Venn | 2–3 个集合的交集计数。 |
| 20 | UpSet | 多集合交集矩阵与交集大小。 |
| 21 | Sankey / alluvial | 数量守恒的流向；本示例为结构示意。 |
| 22 | Time series + CI | 连续时间点的均值和置信带。 |
| 23 | Offset spectra | 多条光谱或信号轨迹及偏移。 |
| 24 | Genomic tracks | 共享坐标的覆盖度与区域注释。 |
| 25 | Choropleth schematic | 按区域归一化的率；示例区域不是真实地图。 |
| 26 | Network node-link | 节点大小、颜色与连接关系。 |
| 27 | Tree / phylogeny | 拓扑、标签与比例尺。 |
| 28 | Image + scale bar | 图像与真实尺度；示例为合成图像。 |
| 29 | Spatial expression | 保留空间坐标的连续值散点。 |
| 30 | Response surface contour | 用二维等高线表达三维响应，印刷可读性优于 3D。 |
| 31 | Conceptual workflow | 输入—分析—验证流程及可选步骤。 |
| 32 | Multipanel figure | a/b 面板、统一视觉系统与不同证据角色。 |
| 33 | Volcano | 同时展示效应量与显著性；阈值和多重检验需在图注说明。 |
| 34 | Manhattan plot | 按基因组坐标展示位点关联信号；示例不代表真实染色体。 |
| 35 | Marker dot plot | 颜色表示平均表达，点大小表示表达细胞比例。 |
| 36 | OncoPrint | 样本 × 基因的变异类型矩阵及变异频率。 |
| 37 | Ternary plot | 三个组分的比例总和固定；适用于三元组成数据。 |
| 38 | Radar chart | 少量指标的多模型轮廓；指标量纲必须一致或已明确归一化。 |
| 39 | Dumbbell chart | 同一对象两个时间点或条件之间的变化。 |
| 40 | Swimmer plot | 逐位患者的治疗/随访时间线与事件。 |
| 41 | Decision curve | 不同阈值概率下的临床净获益；需真实验证数据支持。 |
| 42 | Waterfall plot | 逐对象变化百分比及缓解阈值；按变化排序。 |
| 43 | UMAP embedding | 低维邻域结构与细胞状态；需记录邻居数、距离和随机种子。 |
| 44 | Dual-condition log2FC | 比较两个条件的效应一致性，区分共享与条件特异变化。 |
| 45 | Grouped enrichment bubble | 多组通路富集的显著性、效应或基因数比较。 |
