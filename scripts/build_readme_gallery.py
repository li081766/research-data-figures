#!/usr/bin/env python3
"""Generate the task-browse README sections and offline Plotly data explorer.

Called by ``build_gallery_index.py``.  The static SVG/PNG/PDF gallery remains
the publication-quality reference; Plotly is an interactive inspector for the
same plotted source tables, not a replacement for the curated chart rendering.
"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path

import pandas as pd

HELP_ZH = {
    "distributions": "直方图、ECDF、山脊图、Q–Q/P–P 与对数坐标分布。",
    "group_comparisons": "箱线/小提琴/雨云图、原始点、均值置信区间、配对变化与哑铃图。",
    "correlation_regression": "散点拟合、局部/分段/稳健回归、残差诊断、密度图与 Bland–Altman。",
    "dose_response": "剂量汇总、四参数曲线与剂量矩阵响应面。",
    "multivariate_ordination": "热图、聚类、PCA/PCoA/NMDS/LDA、载荷、雷达图与平行坐标。",
    "composition_ranking": "堆叠比例、树图/旭日图、Likert、棒棒糖、斜率、瀑布与 Pareto。",
    "uncertainty_estimates": "森林图、置信/预测带、误差棒、子弹图及森林-热图复合图。",
    "prediction_models": "ROC/PR、校准、混淆矩阵、增益/提升、学习曲线、阈值与 SHAP。",
    "survival_clinical": "KM、累积发生率、风险表、Cox 森林、Swimmer、Spider 与瀑布图。",
    "sets_flows": "Venn/Euler/UpSet、集合矩阵、Sankey/Alluvial、平行集合与弦图。",
    "omics_genomics": "单细胞嵌入、OncoPrint、CNV/覆盖度/染色体图、WGCNA、反卷积与 qPCR。",
    "differential_enrichment": "Volcano/MA/Manhattan、CRISPR 筛选、GSEA、富集点/柱/网络/地图。",
    "time_signals": "时间轨迹、自相关、日历/Gantt/事件序列、光谱、色谱与频谱图。",
    "spatial_images": "空间坐标、网格、向量场、示意地图、多通道图像、ROI 与共定位。",
    "networks_trees": "模块网络、二分/有向网络、度与中心性、树状图、系统发育与环状树。",
    "workflows_concepts": "决策树、时间线、研究设计、机制示意与数据溯源。",
    "multipanel_quality": "主图/补充图、局部放大、QC 多面板与缺失值模式。",
}


def attach_collections(items: list[dict], collections: dict) -> None:
    lookup = {}
    for key, config in collections.items():
        for number in config["ids"]:
            lookup[f"{number:03d}"] = key
    for item in items:
        key = lookup[item["num"]]
        item["collection"] = key
        item["collection_en"] = collections[key]["en"]
        item["collection_zh"] = collections[key]["zh"]


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _chart_links(item: dict, *, prefix: str = "") -> str:
    name = item["name"]
    return (
        f'<a href="{prefix}{_esc(item["pdf"])}">PDF</a> · '
        f'<a href="{prefix}{_esc(item["svg"])}">SVG</a> · '
        f'<a href="{prefix}{_esc(item["png"])}">PNG</a> · '
        f'<a href="{prefix}{_esc(item["xlsx"])}">Excel</a> · '
        f'<a href="{prefix}{_esc(item["code"])}">Python</a> · '
        f'<a href="{prefix}{_esc(name)}.source.tsv">TSV</a>'
    )


def _readme_section(items: list[dict], collections: dict, lang: str) -> str:
    zh = lang == "zh"
    title = "图册 · 按科研任务浏览 216 张图" if zh else "Gallery · 216 charts by scientific task"
    intro = (
        "可先按下方科研任务分类浏览，也可打开交互式图廊搜索全部 216 张图并放大查看。"
        "在 README 中展开 **全部图型** 可逐图预览并下载 PDF/SVG/PNG、Excel、Python 和实际绘图 TSV。"
        "`plotly.html` 可离线使用，支持缩放、悬停和导出 SVG/PNG；它是实际绘图数据的通用探索视图，"
        "不会重新拟合统计模型，也不是树、图像、地图和复合图的精确重绘。重新生成该页需要可选的 `plotly`，仅查看不需要。"
        if zh else
        "Choose a task category below, or open the interactive gallery to search all 216 charts and enlarge any figure. "
        "In the README, expand **All chart types** to browse every preview and download PDF/SVG/PNG, Excel, Python and the plotted TSV. "
        "`plotly.html` works offline: it inspects actual plotted source values with zoom/hover and SVG/PNG export, "
        "but is a generic data view rather than a statistical re-fit or an exact redraw of trees, images, maps and composites. "
        "Rebuilding that page requires optional `plotly`; viewing it does not."
    )
    explorer = "Plotly 数据探索" if zh else "Plotly data explorer"
    contact = "全部图表总预览" if zh else "All-chart contact sheet"
    package_note = (
        "每张图均含四工作表 Excel（`plotted_data`、可用时的 `input_data`、`data_dictionary`、`figure_metadata`）、"
        "可复跑 Python、可编辑 PDF/SVG、600 dpi PNG、源数据表和尺寸/字体审计 manifest。"
        if zh else
        "Every entry includes a four-sheet Excel workbook, runnable Python, editable PDF/SVG, "
        "600 dpi PNG, plotted source TSV and a size/font-audit manifest."
    )
    lines = [
        f"## {title}", "",
        f"[{'交互式图廊（搜索/筛选/大图）' if zh else 'Interactive gallery (search/filter/lightbox)'}]"
        f"(gallery/index.html) · [{explorer}](gallery/plotly.html) · [{contact}](gallery/gallery_contact_sheet.jpg)",
        "", intro, "",
        "> DEMO：所有数值、地图、图像和流程均为合成示意，不代表真实实验结果。"
        if zh else
        "> DEMO: all values, maps, images and workflows are synthetic for chart-grammar demonstration only.",
        "", "### " + ("分类总览" if zh else "Browse by category"), "",
        "<table>", "<tr>",
    ]
    keys = list(collections)
    for index, key in enumerate(keys):
        config = collections[key]
        subset = [x for x in items if x["collection"] == key]
        if index and index % 2 == 0:
            lines += ["</tr>", "<tr>"]
        cover = subset[0]
        name = config["zh"] if zh else config["en"]
        help_text = HELP_ZH[key] if zh else config["help"]
        lines += [
            '<td width="50%" valign="top" style="padding:10px">',
            f'<a href="gallery/index.html?collection={key}"><img src="gallery/{_esc(cover["png"])}" '
            f'alt="{_esc(name)}" width="330" loading="lazy"></a><br>',
            f'<b>{index + 1:02d} · {_esc(name)}</b> '
            f'<span style="color:#5b6672">({len(subset)})</span><br>',
            f'<sub>{_esc(help_text)}</sub><br>',
            f'<a href="gallery/index.html?collection={key}">'
            f'{"查看该分类 →" if zh else "Browse category →"}</a>',
            "</td>",
        ]
    if len(keys) % 2:
        lines.append('<td width="50%"></td>')
    lines += ["</tr>", "</table>", "", "### " + ("全部图型" if zh else "All chart types"), ""]

    for index, key in enumerate(keys):
        config = collections[key]
        subset = [x for x in items if x["collection"] == key]
        name = config["zh"] if zh else config["en"]
        help_text = HELP_ZH[key] if zh else config["help"]
        summary = (f"{index + 1:02d} · {name} — {len(subset)} 张图。{help_text}"
                   if zh else f"{index + 1:02d} · {name} — {len(subset)} charts. {help_text}")
        lines += [
            "<details>",
            f"<summary><b>{_esc(summary)}</b></summary>",
            "",
            "<table>",
        ]
        for start in range(0, len(subset), 3):
            lines.append("<tr>")
            for item in subset[start:start + 3]:
                lines += [
                    '<td width="33%" valign="top" style="padding:8px">',
                    f'<a href="gallery/{_esc(item["png"])}">'
                    f'<img src="gallery/{_esc(item["png"])}" alt="{_esc(item["title"])}" '
                    f'width="250" loading="lazy"></a><br>',
                    f'<b>{_esc(item["num"])} · {_esc(item["title"])}</b><br>',
                    f'<sub>{_esc(item["desc"])}</sub><br>',
                    f'<sub>{_chart_links(item)}</sub>',
                    "</td>",
                ]
            for _ in range(3 - len(subset[start:start + 3])):
                lines.append('<td width="33%"></td>')
            lines.append("</tr>")
        lines += ["</table>", "", "</details>", ""]

    lines += [
        package_note, "",
        ("完整复现：" if zh else "Reproduce the complete gallery:"), "",
        "```bash",
        "python scripts/generate_chart_gallery.py            # 001-032",
        "python scripts/generate_chart_gallery_extensions.py # 033-042",
        "python scripts/generate_chart_gallery_more.py       # 043-045",
        "python scripts/generate_charts_extra.py             # 046-216",
        "python scripts/build_gallery_index.py",
        "python scripts/validate_gallery.py",
        "```", "",
        ("使用 `GALLERY_OUT=/path/to/output` 修改输出目录；`FIGURE_VENUE=nature` 使用 Nature 单栏宽度。"
         if zh else
         "Set `GALLERY_OUT` to write elsewhere and `FIGURE_VENUE=nature` for Nature-column widths."),
        "",
    ]
    return "\n".join(lines)


def update_readme(path: Path, items: list[dict], collections: dict, lang: str) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    heading = "## 图册" if lang == "zh" else "## Gallery"
    start = text.find(heading)
    if start < 0:
        return
    next_heading = text.find("\n## ", start + len(heading))
    if next_heading < 0:
        next_heading = len(text)
    section = _readme_section(items, collections, lang)
    text = text[:start] + text[next_heading + 1:]
    # Put the visual gallery immediately after the introduction/DEMO notice,
    # before the feature list and quick-start instructions.
    anchor = "## What is included" if lang == "en" else "## 包含内容"
    insert_at = text.find(anchor)
    if insert_at < 0:
        insert_at = text.find("\n## ", text.find(heading) + 1)
        insert_at = insert_at + 1 if insert_at >= 0 else len(text)
    text = text[:insert_at] + section + "\n" + text[insert_at:]
    # Correct a stale width table entry while this file is being regenerated.
    text = text.replace("| Standard single / double width | 120 / 183 mm |",
                        "| Standard single / double width | 82–105 / 183 mm |")
    path.write_text(text, encoding="utf-8")


def build_reference(path: Path, items: list[dict], collections: dict) -> None:
    lines = [
        "# Chart Example Gallery", "",
        "Open `index.html` for searchable previews or `plotly.html` to inspect plotted source data interactively.",
        "Set `GALLERY_OUT` to use another output directory. The gallery contains **216 examples**; "
        "each has PNG, PDF, SVG, XLSX, Python, source TSV and manifest.", "",
        "The 17 task collections below are browsing categories; stable chart IDs and generator "
        "groups are unchanged. All values are deterministic synthetic DEMO data.", "",
    ]
    for index, (key, config) in enumerate(collections.items(), 1):
        subset = [x for x in items if x["collection"] == key]
        lines += [f"## {index:02d}. {config['en']} / {config['zh']} ({len(subset)})", "",
                  config["help"], "",
                  "| # | Chart | Data contract | Use |", "|---|---|---|---|"]
        for item in subset:
            lines.append(f"| {item['num']} | {item['title']} | `{item['contract']}` | {item['desc']} |")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def build_main_gallery(base: Path, items: list[dict], collections: dict) -> None:
    options = "".join(
        f'<option value="{key}">{_esc(config["zh"])} · {_esc(config["en"])} '
        f'({len(config["ids"])})</option>'
        for key, config in collections.items())
    sections = []
    for index, (key, config) in enumerate(collections.items(), 1):
        subset = [x for x in items if x["collection"] == key]
        cards = []
        for item in subset:
            search = " ".join(str(item.get(k, "")) for k in
                              ("num", "title", "desc", "contract", "collection_en", "collection_zh"))
            cards.append(f'''<figure data-id="{_esc(item["num"])}" data-collection="{key}" data-search="{_esc(search.lower())}">
<button class="preview" type="button" data-full="{_esc(item["png"])}" data-title="{_esc(item["num"] + " · " + item["title"])}" data-desc="{_esc(item["desc"])}" data-links="{_esc(_chart_links(item))}">
<img src="{_esc(item["png"])}" alt="{_esc(item["title"])}" loading="lazy"></button>
<figcaption><b>{_esc(item["num"])} · {_esc(item["title"])}</b>
<span>{_esc(item["desc"])}</span>
<small>{_esc(item["contract"])}</small>
<span class="links">{_chart_links(item)} · <a href="plotly.html?chart={_esc(item["num"])}">Plotly 数据</a></span>
</figcaption></figure>''')
        sections.append(f'''<section class="collection" id="collection-{key}" data-collection="{key}">
<div class="section-head"><h2>{index:02d} · {_esc(config["zh"])} <span>/ {_esc(config["en"])}</span></h2>
<p>{_esc(config["help"])}</p></div><div class="grid">{''.join(cards)}</div></section>''')

    page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Research data figures · 216 chart gallery</title><style>
:root{{--ink:#20242a;--muted:#5b6672;--line:#dce2e8;--blue:#3b6fb6;--bg:#f4f6f8}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",Arial,sans-serif}}
header{{padding:30px 4vw 18px;background:#333e50;color:white}}header h1{{margin:0 0 8px;font-size:26px}}
header p{{margin:4px 0;color:#d8e0e9;max-width:1050px}}header a{{color:#b9d6ff}}
main{{padding:18px 3vw 50px;max-width:1700px;margin:auto}}.note{{background:#fff3df;border-left:4px solid #d97925;padding:10px 15px;margin:12px 0}}
.controls{{position:sticky;top:0;z-index:5;background:rgba(244,246,248,.97);padding:12px 0;border-bottom:1px solid var(--line);display:flex;gap:10px;flex-wrap:wrap;align-items:center}}
input,select{{font:inherit;padding:9px 11px;border:1px solid #c8d1da;border-radius:5px;background:white;color:var(--ink)}}
input{{min-width:300px;flex:1;max-width:520px}}.count{{color:var(--muted);white-space:nowrap}}
.chips{{display:flex;gap:7px;overflow-x:auto;padding:10px 0 4px}}.chips button{{white-space:nowrap;border:1px solid var(--line);background:white;border-radius:16px;padding:5px 11px;cursor:pointer;color:var(--muted)}}
.chips button.active{{background:#333e50;color:white;border-color:#333e50}}
.collection{{margin-top:28px}}.collection[hidden]{{display:none}}.section-head{{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap;margin-bottom:12px}}
.section-head h2{{font-size:19px;margin:0}}.section-head h2 span{{color:var(--muted);font-size:14px;font-weight:500}}.section-head p{{margin:0;color:var(--muted);flex-basis:100%}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(285px,1fr));gap:16px}}
figure{{margin:0;background:white;border:1px solid var(--line);border-radius:7px;overflow:hidden}}figure[hidden]{{display:none}}
.preview{{display:block;width:100%;border:0;background:white;padding:9px;cursor:zoom-in}}.preview img{{width:100%;height:230px;object-fit:contain}}
figcaption{{padding:0 13px 13px}}figcaption b{{display:block;font-size:13px}}figcaption span{{display:block;color:var(--muted);margin-top:4px}}
figcaption small{{display:block;color:#7b8591;margin-top:7px;word-break:break-word}}
.links{{display:flex;gap:7px;flex-wrap:wrap;margin-top:8px;font-size:12px}}.links a{{color:var(--blue);text-decoration:none;font-weight:600}}
dialog{{width:min(96vw,1400px);max-height:94vh;border:0;border-radius:8px;padding:16px;background:white}}dialog::backdrop{{background:rgba(20,27,35,.72)}}
#lightbox-img{{max-width:100%;max-height:72vh;display:block;margin:auto}}#lightbox-title{{font-weight:700;margin:8px 0 4px}}#lightbox-desc{{color:var(--muted)}}#lightbox-links{{margin-top:8px}}
.close{{float:right;border:0;background:#eef1f4;border-radius:4px;padding:5px 10px;cursor:pointer}}
footer{{color:var(--muted);padding:20px 4vw}}@media(max-width:650px){{input{{min-width:180px}}.preview img{{height:200px}}}}
</style></head><body>
<header><h1>Scientific chart gallery · 216 examples</h1>
<p>17 task-based categories · balanced publication proportions · editable PDF/SVG · 600 dpi PNG · Excel + Python + plotted TSV</p>
<p><a href="plotly.html">Open Plotly data explorer</a> · <a href="gallery_contact_sheet.jpg">All-chart contact sheet</a> · <a href="../references/chart-gallery.md">Data contracts</a></p></header>
<main><div class="note"><b>DEMO only.</b> 所有数值、地图、图像与流程均为合成示意，不是真实实验结果。Plotly 页面用于查看实际绘图数据，不替代发表级静态图。</div>
<div class="controls"><input id="q" type="search" placeholder="搜索编号、图型、用途或数据列 / search ID, chart, use case" aria-label="Search charts">
<select id="group" aria-label="Category"><option value="">全部分类 · All categories</option>{options}</select>
<span class="count" id="count">216 / 216</span></div>
<div class="chips" id="chips"><button data-collection="" class="active">All</button>{''.join(f'<button data-collection="{key}">{_esc(config["zh"])}</button>' for key, config in collections.items())}</div>
<div id="sections">{''.join(sections)}</div></main>
<dialog id="lightbox"><button class="close" type="button" id="close">Close / Esc</button>
<div id="lightbox-title"></div><img id="lightbox-img" alt=""><div id="lightbox-desc"></div><div id="lightbox-links" class="links"></div></dialog>
<footer>Chart IDs are stable. Browsing categories are task-oriented and each chart appears exactly once.</footer>
<script>
const q=document.getElementById('q'), group=document.getElementById('group'), count=document.getElementById('count');
const cards=[...document.querySelectorAll('figure[data-id]')];
const sections=[...document.querySelectorAll('.collection')];
function apply(){{const term=q.value.trim().toLowerCase();let visible=0;
cards.forEach(c=>{{const show=(!group.value||c.dataset.collection===group.value)&&(!term||c.dataset.search.includes(term));c.hidden=!show;if(show)visible++;}});
sections.forEach(s=>{{const any=[...s.querySelectorAll('figure')].some(c=>!c.hidden);s.hidden=!any;}});
count.textContent=visible+' / '+cards.length;
document.querySelectorAll('#chips button').forEach(b=>b.classList.toggle('active',b.dataset.collection===group.value));
const url=new URL(location.href);if(group.value)url.searchParams.set('collection',group.value);else url.searchParams.delete('collection');history.replaceState(null,'',url);}}
q.addEventListener('input',apply);group.addEventListener('change',apply);
document.querySelectorAll('#chips button').forEach(b=>b.addEventListener('click',()=>{{group.value=b.dataset.collection;apply();document.getElementById('sections').scrollIntoView({{behavior:'smooth'}});}}));
const params=new URLSearchParams(location.search);if(params.get('collection'))group.value=params.get('collection');if(params.get('q'))q.value=params.get('q');apply();
const dialog=document.getElementById('lightbox'),img=document.getElementById('lightbox-img');
document.querySelectorAll('.preview').forEach(b=>b.addEventListener('click',()=>{{img.src=b.dataset.full;document.getElementById('lightbox-title').textContent=b.dataset.title;
document.getElementById('lightbox-desc').textContent=b.dataset.desc;document.getElementById('lightbox-links').innerHTML=b.dataset.links;dialog.showModal();}}));
document.getElementById('close').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{{if(e.target===dialog)dialog.close();}});
</script></body></html>'''
    (base / "index.html").write_text(page, encoding="utf-8")


def _json_for_script(value) -> str:
    text = json.dumps(value, ensure_ascii=False, allow_nan=False)
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026") \
               .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build_plotly_explorer(base: Path, items: list[dict], collections: dict) -> None:
    payload = {}
    for item in items:
        source = base / f"{item['name']}.source.tsv"
        if not source.exists():
            continue
        try:
            frame = pd.read_csv(source, sep="\t")
        except Exception:
            continue
        numeric = [c for c in frame.columns if pd.api.types.is_numeric_dtype(frame[c])]
        # JSON round-trip converts NumPy scalars/NaN/dates to JSON-native values.
        rows = json.loads(frame.to_json(orient="values", date_format="iso"))
        payload[item["num"]] = {
            "title": item["title"], "name": item["name"],
            "collection": item["collection"], "contract": item["contract"],
            "family": item.get("family", ""), "variant": item.get("variant", ""),
            "columns": [str(c) for c in frame.columns],
            "rows": rows, "numeric": numeric,
        }
    vendor = base / "vendor"
    vendor.mkdir(exist_ok=True)
    plotly_file = vendor / "plotly.min.js"
    try:
        import plotly
        library = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"
        if library.exists():
            shutil.copy2(library, plotly_file)
        for license_name in ("LICENSE", "LICENSE.txt", "LICENSE.md"):
            license_file = Path(plotly.__file__).parent / "package_data" / license_name
            if license_file.exists():
                shutil.copy2(license_file, vendor / "plotly-LICENSE.txt")
                break
    except ImportError:
        pass

    options = []
    for key, config in collections.items():
        options.append(f'<optgroup label="{_esc(config["en"])} / {_esc(config["zh"])}">')
        for item in items:
            if item["collection"] == key:
                options.append(f'<option value="{_esc(item["num"])}">{_esc(item["num"])} · {_esc(item["title"])}</option>')
        options.append("</optgroup>")

    page = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Plotly source-data explorer · 216 charts</title>
<style>
body{{margin:0;background:#f4f6f8;color:#20242a;font:14px/1.45 -apple-system,BlinkMacSystemFont,"PingFang SC",Arial,sans-serif}}
header{{padding:22px 3vw 14px;background:#333e50;color:white}}header h1{{margin:0 0 6px;font-size:23px}}header p{{margin:3px 0;color:#d8e0e9}}header a{{color:#b9d6ff}}
main{{padding:16px 3vw;max-width:1600px;margin:auto}}.note{{background:#fff3df;border-left:4px solid #d97925;padding:9px 14px;margin-bottom:12px}}
.controls{{display:flex;gap:10px;flex-wrap:wrap;align-items:end;background:white;border:1px solid #dce2e8;border-radius:7px;padding:12px;margin-bottom:12px}}
label{{display:flex;flex-direction:column;gap:4px;font-size:12px;color:#5b6672}}select{{font:inherit;padding:7px 9px;border:1px solid #c8d1da;border-radius:4px;min-width:130px}}
#chart-select{{min-width:330px;max-width:520px}}#plot{{background:white;border:1px solid #dce2e8;border-radius:7px;min-height:560px}}
.meta{{display:flex;gap:12px;flex-wrap:wrap;margin:10px 0}}.meta a{{color:#3b6fb6;font-weight:600}}
table{{border-collapse:collapse;width:100%;background:white;font-size:12px}}th,td{{border-bottom:1px solid #e6eaee;padding:5px 8px;text-align:left;white-space:nowrap;max-width:320px;overflow:hidden;text-overflow:ellipsis}}
th{{position:sticky;top:0;background:#eef1f4}}.table-wrap{{max-height:330px;overflow:auto;border:1px solid #dce2e8;border-radius:7px;margin-top:14px}}
code{{background:#e9edf2;padding:1px 4px}}@media(max-width:700px){{#chart-select{{min-width:220px}}#plot{{min-height:420px}}}}
</style></head><body><header><h1>Plotly · plotted-data explorer</h1>
<p>缩放、悬停、框选并导出 SVG/PNG；这里读取每张图实际绘制的 <code>.source.tsv</code>。</p>
<p><a href="index.html">← 静态图廊</a> · 发表级 PDF/SVG/PNG 与 Excel/Python 请使用下方下载链接</p></header>
<main><div class="note"><b>说明：</b>这是通用数据探索视图，不是对原始统计模型、聚类树、图像、地图或复合图的精确 Plotly 重绘；也不会重新计算生存、GSEA、PCA 等统计量。</div>
<div class="controls">
<label style="flex:1">图表 / chart<select id="chart-select">{''.join(options)}</select></label>
<label>类型<select id="kind"><option value="scatter">Scatter</option><option value="line">Line</option><option value="bar">Bar</option><option value="box">Box</option><option value="histogram">Histogram</option><option value="heatmap">Heatmap matrix</option></select></label>
<label>X / column<select id="x"></select></label><label>Y / value<select id="y"></select></label>
<label>Color / group<select id="color"><option value="">(none)</option></select></label></div>
<div class="meta" id="meta"></div><div id="plot"></div>
<h3> plotted data preview <span id="rows"></span></h3><div class="table-wrap"><table id="table"></table></div>
</main>
<script src="vendor/plotly.min.js"></script>
<script>window.RDF_DATA={_json_for_script(payload)};</script>
<script>
const DATA=window.RDF_DATA||{{}}, chartSelect=document.getElementById('chart-select');
const xSel=document.getElementById('x'),ySel=document.getElementById('y'),cSel=document.getElementById('color'),kind=document.getElementById('kind');
let current=null;
function fill(sel,columns,selected){{sel.innerHTML=columns.map(c=>`<option value="${{c}}" ${{c===selected?'selected':''}}>${{c}}</option>`).join('');}}
function choose(columns,numeric,candidates,fallback){{return candidates.find(c=>columns.includes(c))||numeric.find(c=>c!==fallback)||columns[0]||'';}}
function load(id){{current=DATA[id];if(!current)return;const cols=current.columns,nums=current.numeric;
const x=choose(cols,nums,['x','time','dose','position','threshold','false_positive_rate','recall','theoretical_quantile','mean_methods','mean','bin_center','population_fraction','component1','PC1','UMAP1','log2FC','estimate','label','gene','sample'],null);
let y=choose(cols,nums,['y','value','true_positive_rate','precision','observed_rate','observed','difference','estimate','count','frequency','cumulative_capture','cumulative_lift','coefficient','shap_value','expression'],x);
if(y===x)y=nums.find(c=>c!==x)||cols.find(c=>c!==x)||y;
fill(xSel,cols,x);fill(ySel,cols,y);fill(cSel,['',...cols],cols.includes('group')?'group':'');
const matrixCoords=(['row','column'].every(c=>cols.includes(c))||['feature','sample'].every(c=>cols.includes(c))||['true_class','predicted_class'].every(c=>cols.includes(c)));
const wideMatrix=!matrixCoords&&nums.length>=2&&['matrix','cluster_matrix','correlation','confusion'].includes(current.family);
const metric=nums.find(c=>['value','distance','correlation','count','expression','estimate','score'].includes(c))||nums[nums.length-1];
const hasMatrix=(matrixCoords&&!!metric)||wideMatrix;
const ratePlot=['roc','pr','calibration','gains','lift','threshold','decision'].includes(current.family)||['roc','pr'].includes(current.family);
const timePlot=['time','timeseries','acf','dose','spectra','spectral','gantt','events'].includes(current.family);
kind.value=hasMatrix?'heatmap':(cols.includes('group')&&nums.includes('value')&&!timePlot?'box':(ratePlot||timePlot?'line':'scatter'));
if(matrixCoords){{const rowCol=cols.includes('row')?'row':cols.includes('feature')?'feature':'true_class';
const colCol=cols.includes('column')?'column':cols.includes('sample')?'sample':'predicted_class';
fill(xSel,cols,colCol);fill(ySel,cols,rowCol);fill(cSel,nums,metric);}}
else if(wideMatrix){{const labelCol=cols.find(c=>!nums.includes(c))||cols[0];fill(ySel,cols,labelCol);fill(xSel,cols,nums[0]);fill(cSel,nums,nums[0]);}}
document.getElementById('rows').textContent=`(${{current.rows.length}} rows; first 100 shown)`;
const meta=document.getElementById('meta');const prefix=current.name;
meta.innerHTML=`<b>${{id}} · ${{current.title}}</b><span>${{current.contract}}</span><a href="${{prefix}}.pdf">PDF</a><a href="${{prefix}}.svg">SVG</a><a href="${{prefix}}.png">PNG</a><a href="${{prefix}}.xlsx">Excel</a><a href="${{prefix}}.py">Python</a><a href="${{prefix}}.source.tsv">TSV</a>`;
renderTable();render();}}
function renderTable(){{const cols=current.columns,rows=current.rows.slice(0,100);
document.getElementById('table').innerHTML='<thead><tr>'+cols.map(c=>`<th>${{c}}</th>`).join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>`<td title="${{v??''}}">${{v??''}}</td>`).join('')+'</tr>').join('')+'</tbody>';}}
function column(name){{const i=current.columns.indexOf(name);return i<0?[]:current.rows.map(r=>r[i]);}}
function grouped(x,y,c){{const rows=current.rows,ci=current.columns.indexOf(c),xi=current.columns.indexOf(x),yi=current.columns.indexOf(y);
const groups=new Map();rows.forEach(r=>{{const key=ci>=0?String(r[ci]??'All'):'All';if(!groups.has(key))groups.set(key,[]);groups.get(key).push([xi>=0?r[xi]:null,yi>=0?r[yi]:null]);}});return groups;}}
function render(){{if(!current||typeof Plotly==='undefined'){{document.getElementById('plot').textContent='Plotly library unavailable. Install plotly and rerun build_gallery_index.py.';return;}}
const x=xSel.value,y=ySel.value,c=cSel.value,type=kind.value;let traces=[];
if(type==='heatmap'){{
const longCoords=['row','column'].every(c=>current.columns.includes(c))||['feature','sample'].every(c=>current.columns.includes(c))||['true_class','predicted_class'].every(c=>current.columns.includes(c));
if(!longCoords&&current.numeric.length>=2){{
 const numeric=current.numeric,yi=current.columns.indexOf(y);const z=current.rows.map(r=>numeric.map(n=>{{const v=r[current.columns.indexOf(n)];return v===null||!Number.isFinite(+v)?null:+v;}}));
 traces=[{{x:numeric,y:current.rows.map(r=>r[yi]),z,type:'heatmap',colorscale:'Viridis'}}];
}}else{{
 const xv=column(x),yv=column(y);const zcol=c||current.columns.find(k=>['value','distance','correlation','count'].includes(k))||current.numeric[current.numeric.length-1];
 const zi=current.columns.indexOf(zcol);
 const xs=[...new Set(xv)],ys=[...new Set(yv)];const z=ys.map(yy=>xs.map(xx=>{{const vals=[];current.rows.forEach(r=>{{if(r[current.columns.indexOf(x)]===xx&&r[current.columns.indexOf(y)]===yy){{const v=r[zi];if(v!==null&&Number.isFinite(+v))vals.push(+v);}}}});return vals.length?vals.reduce((a,b)=>a+b,0)/vals.length:null;}}));
 traces=[{{x:xs,y:ys,z,type:'heatmap',colorscale:'Viridis'}}];}}}}
else if(type==='histogram'){{traces=[{{x:column(x||y),type:'histogram',opacity:.75,marker:{{color:'#4477BB'}}}}];}}
else{{const groups=grouped(x,y,c);let n=0;for(const [name,pairs] of groups){{if(n>=12)break;const xx=pairs.map(p=>p[0]),yy=pairs.map(p=>p[1]);
if(type==='box')traces.push({{x:xx,y:yy,name,type:'box',boxpoints:'outliers'}});
else if(type==='bar')traces.push({{x:xx,y:yy,name,type:'bar'}});
else traces.push({{x:xx,y:yy,name,type:type==='line'?'scatter':'scatter',mode:type==='line'?'lines+markers':'markers',marker:{{size:6,opacity:.68}}}});n++;}}}}
const layout={{margin:{{l:75,r:25,t:30,b:65}},paper_bgcolor:'white',plot_bgcolor:'white',font:{{family:'Arial, PingFang SC, sans-serif',size:12}},
xaxis:{{title:x||'column',gridcolor:'#e8ecef'}},yaxis:{{title:y||'value',gridcolor:'#e8ecef'}},legend:{{orientation:'h'}},hovermode:'closest'}};
Plotly.react('plot',traces,layout,{{responsive:true,displaylogo:false,scrollZoom:true,toImageButtonOptions:{{format:'svg',filename:current.name}}}});}}
chartSelect.addEventListener('change',()=>{{history.replaceState(null,'',`?chart=${{chartSelect.value}}`);load(chartSelect.value);}});
[xSel,ySel,cSel,kind].forEach(el=>el.addEventListener('change',render));
const initial=new URLSearchParams(location.search).get('chart');chartSelect.value=initial&&DATA[initial]?initial:Object.keys(DATA)[0];load(chartSelect.value);
</script></body></html>'''
    (base / "plotly.html").write_text(page, encoding="utf-8")


def build_browse_outputs(items: list[dict], collections: dict, base: Path, skill: Path) -> None:
    attach_collections(items, collections)
    build_main_gallery(base, items, collections)
    build_plotly_explorer(base, items, collections)
    build_reference(skill / "references" / "chart-gallery.md", items, collections)
    update_readme(skill / "README.md", items, collections, "en")
    update_readme(skill / "README.zh-CN.md", items, collections, "zh")
    (base / "collections.json").write_text(
        json.dumps(collections, ensure_ascii=False, indent=2), encoding="utf-8")
