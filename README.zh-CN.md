# research-data-figures

**先做好数据准备，再做可复现的科研图。**

`research-data-figures` 是一个可移植的 agent skill + Python 工具集，用于表格数据审查、基础质控，以及可编辑的 PDF/SVG/PNG 科研绘图。它不绑定某个项目或组学方向，适用于生物、医学、化学、环境、物理和多变量数据分析。

> **示例声明：** `gallery/` 中 45 张图全部使用确定性合成数据，只展示图型与排版语法，不代表任何真实实验结果。

## 包含内容

- **数据准备流程**：原始文件校验、分析单位、数据字典、缺失值、重复键、单位与 ID、排除记录、预测划分泄漏检查。
- **`prep_data.py`**：默认只读审计；输出逐列画像、规则问题、受影响数据行和数据字典骨架；清洗操作必须显式指定。
- **45 种图型**：分布、组间比较、回归、多元、组成、排名、预测、生存、集合、流向、时间序列、信号、空间、网络、图像、火山图、Manhattan、OncoPrint、三元图、雷达图、Swimmer、决策曲线、UMAP 和富集图等。
- **统一视觉规范**：刻度 8 pt、轴标题/图例标题 10 pt、图题 12 pt；语义配色；按图型自动选择完整/开放/无坐标轴边框。
- **可编辑导出**：PDF/SVG 文本保留，字体嵌入，PNG 600 dpi，配套绘图源表和 manifest。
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

每张图包含 PDF、SVG、600 dpi PNG、实际绘图源表和 manifest。部分图还附带独立几何碰撞检查结果。

完整复现：

```bash
python scripts/generate_chart_gallery.py
python scripts/generate_chart_gallery_extensions.py
python scripts/generate_chart_gallery_more.py
python scripts/build_gallery_index.py
```

可用 `GALLERY_OUT=/path/to/output` 修改输出目录；基础生成器支持 `ONLY=chart_histogram` 单独重绘某一函数。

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
