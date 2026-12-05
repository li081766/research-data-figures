# research-data-figures

**先做好数据准备，再做可复现的科研图。**

`research-data-figures` 是一个可移植的 agent skill + Python 工具集，用于表格数据审查、基础质控，以及可编辑的 PDF/SVG/PNG 科研绘图。它不绑定某个项目或组学方向，适用于生物、医学、化学、环境、物理和多变量数据分析。

> **示例声明：** `gallery/` 中 **216 张图**全部使用确定性合成数据，只展示图型、数据契约与排版语法，不代表任何真实实验结果。

## 包含内容

- **数据准备流程**：原始文件校验、分析单位、数据字典、缺失值、重复键、单位与 ID、排除记录、预测划分泄漏检查。
- **`prep_data.py`**：默认只读审计；输出逐列画像、规则问题、受影响数据行和数据字典骨架；清洗操作必须显式指定。
- **216 个可复现图表示例**：分布、组间比较、回归、多元、热图、降维、组成、排名、预测、临床生存、集合、流向、时间序列、信号、空间、网络、图像、组学、富集、环状复合图和多面板图等；包含有明确用途的分面、方向与统计变体，不用纯换色凑数。
- **统一视觉规范**：刻度 8 pt、轴标题/图例标题 10 pt、图题 12 pt；语义配色；按图型自动选择完整/开放/无坐标轴边框。
- **合理尺寸**：普通报告/图册单栏按图义取 82–105 mm、双栏/多面板 183 mm；Nature 模式为 89/183 mm；高度按行数、分面、标签、颜色条和图例自适应。同轴同量纲图（滞后、空间坐标、ROC/PR、效应对比）自动等比例，相关/距离/混淆矩阵保持方形单元格；PC1/PC2、UMAP1/2 等不同潜变量不强行等比。
- **完整交付**：处理后 **Excel**（`plotted_data`、必要时的 `input_data`、`data_dictionary`、`figure_metadata`）、可复跑 **Python**、PDF/SVG、600 dpi PNG、实际绘图 TSV 和 manifest。
- **注册表与命令行**：按编号或名称检索图表，显式映射用户列名；缺列时报错，不静默删行。
- **标准 UpSet**：交集柱、集合大小柱和成员矩阵，支持 Python API 与命令行。
- **可选 RNA-seq 绘图配方**：PCA、DEG、上下调数量、富集、GSEA 和 Venn；不依赖旧项目路径。

## 快速开始

建议 Python 3.10+，并使用虚拟环境：

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
```

先审计数据：

```bash
python scripts/prep_data.py audit examples/measurements.tsv \
  --output-dir qc --config examples/qc_rules.json
```

检查数据字典和问题行之后，再决定是否执行显式清洗：

```bash
python scripts/prep_data.py clean examples/measurements.tsv \
  --output-dir qc --strip-whitespace --normalize-missing
```

工具**不会**自动填补缺失值、删除离群值、截断范围或删除违反业务规则的样本；完全重复行也只有在指定 `--drop-exact-duplicates` 时才会删除。

## 图册

浏览器打开 [`gallery/index.html`](gallery/index.html)，或查看[总预览图](gallery/gallery_contact_sheet.jpg)。

每张图包含 PDF、SVG、600 dpi PNG、Excel、独立 Python 入口、实际绘图源表和 manifest。部分图还附带独立几何碰撞检查结果。

完整复现：

```bash
python scripts/generate_chart_gallery.py            # 001-032
python scripts/generate_chart_gallery_extensions.py # 033-042
python scripts/generate_chart_gallery_more.py       # 043-045
python scripts/generate_charts_extra.py             # 046-216
python scripts/build_gallery_index.py
python scripts/validate_gallery.py
```

可用 `GALLERY_OUT=/path/to/output` 修改输出目录；旧图生成器支持 `ONLY=chart_histogram` 或 `ONLY=01`，新图支持 `--start 46 --end 90`、`--only 046,051`。使用 `FIGURE_VENUE=nature` 可让旧图回到 89 mm Nature 单栏宽度。

## 用自己的数据出图

先运行 `prep_data.py` 完成数据审计和数据字典，再从 `python scripts/plot_chart.py --list` 选择图型。例如将 `treatment/response` 映射到分组箱线/均值图所需的 `group/value`：

```bash
python scripts/plot_chart.py --chart 053 --data my_data.xlsx \
  --mapping-json '{"group":"treatment","value":"response"}' \
  --output-dir figures/group_mean_ci
```

输出前缀包含同名 `.xlsx`、`.py`、`.pdf`、`.svg`、`.png`、`.source.tsv` 和 `.manifest.json`；需要保留绘图前输入时还会生成 `.input.tsv`。`figure_metadata` 记录输入文件、映射、尺寸、统计说明和 DEMO 状态。**046–216 可直接通过该 CLI 接收映射后的真实表格；001–045 是最初的 DEMO 画廊生成器**，用于真实数据时需要围绕其绘图函数编写任务适配器，或改用同类型的新编号（例如用 049 替代 003 的散点/箱线需求）。树、图像、地图、复杂 composite 等特殊输入也应按 `references/chart-gallery.md` 的数据契约编写小型适配器，不要强行塞入两列长表。

交付的 `.py` 优先读取同目录 `.input.tsv`；若只有聚合后的 `.source.tsv`，则进入明确标注的“预计算绘图数据”重放模式。gallery 的 DEMO 入口会重建确定性示例数据；在 skill 仓库内可直接运行，也可通过 `RESEARCH_DATA_FIGURES_SCRIPTS=/path/to/scripts` 指定运行库。

## 作为 Agent Skill 使用

仓库根目录的 [`SKILL.md`](SKILL.md) 可被支持 skill 的 agent 读取。TRAE CN 用户级安装示例：

```bash
mkdir -p ~/.trae-cn/skills
cp -R /path/to/research-data-figures ~/.trae-cn/skills/research-data-figures
```

处理新数据时，agent 应先读取 `references/data-preparation.md`；选择图型前读取 `references/chart-selection.md`。

## UpSet 命令行

支持基因 × 集合表、`set,gene` 长表，以及不相交的 `sets,count` 计数表：

```bash
python scripts/plot_upset.py examples/upset_counts.tsv output/upset \
  --max-intersections 12 --height 105
```

注意计数表语义：`A&B` 必须明确是“仅属于 A 与 B”的精确区域，还是“包含其他集合成员的 A∩B”。当前绘图函数将输入计数行视为互不重叠的精确组合。

## 可选碰撞与对齐审计

`save_figure()` 自带 PDF 文本和字体检查。独立的文字碰撞、面板对齐检查需要另外安装 `nature-figure`：

```bash
export NATURE_FIGURE_SCRIPTS=/path/to/nature-figure/scripts
```

未配置时，对齐检查会在 manifest 中记为 skipped，而不是假装通过。发布图册保留了此前使用外部审计脚本得到的结果。

## 测试

```bash
python -m pytest -q
```

测试只使用小型合成表和临时目录，不访问网络，也不读取真实研究数据。

## 数据与隐私

- `prep_data.py` 不上传数据。
- 列样例值默认关闭，需要 `--include-examples` 才写入画像。
- 不要提交人类/患者原始数据、密钥、未公开序列或私有项目标识。
- 所有合成图例必须保留 `DEMO` 标记。
- 范围、类别和唯一性阈值应由具体研究设计决定；示例 JSON 不是通用验收标准。
- 图本身不能证明因果、临床有效性或外部泛化能力。

## 许可

MIT © 2026 research-data-figures contributors。联系邮箱：**li081766@gmail.com**。

配色包含 ColorBrewer 色板数据，详见 [`NOTICE.md`](NOTICE.md)；第三方 Python 依赖保留各自许可证。
