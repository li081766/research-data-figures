# -*- coding: utf-8 -*-
"""Build registry-driven gallery index, contact sheets and reference table."""
from __future__ import annotations

import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from chart_catalog import GROUP_LABELS, TOTAL_CHARTS, by_group, charts

SKILL = Path(__file__).resolve().parent.parent
BASE = Path(os.environ.get("GALLERY_OUT", SKILL / "gallery"))
ITEMS = charts()

GROUP_EN = {
    "distribution": "Distributions & comparisons",
    "relationship": "Trends & relationships",
    "multivariate": "Multivariate & matrices",
    "composition": "Composition, ranking & polar",
    "prediction": "Uncertainty, prediction & model diagnostics",
    "clinical": "Clinical & survival",
    "sets_flow": "Sets & flow",
    "omics": "Differential, single-cell, genomics & enrichment",
    "time_signal": "Time & signals",
    "spatial_network": "Spatial, network & trees",
    "concept": "Concepts, workflows & multipanel figures",
}
GROUP_SLUG = {
    "distribution": "distributions_comparisons",
    "relationship": "trends_relationships",
    "multivariate": "multivariate_matrices",
    "composition": "composition_ranking",
    "prediction": "uncertainty_prediction",
    "clinical": "clinical_survival",
    "sets_flow": "sets_flow",
    "omics": "omics_enrichment",
    "time_signal": "time_signals",
    "spatial_network": "spatial_networks",
    "concept": "concept_multipanel",
}


def sheet_font(size):
    requested = os.environ.get("FIGURE_FONT")
    if requested:
        return ImageFont.truetype(requested, size)
    from matplotlib.font_manager import FontProperties, findfont
    path = findfont(FontProperties(family=["Arial", "Helvetica", "DejaVu Sans"]))
    return ImageFont.truetype(path, size)


font = sheet_font(22)
small = sheet_font(15)
items = []
for spec in ITEMS:
    prefix = f"{spec.number:02d}" if spec.number <= 45 else spec.chart_id
    matches = list(BASE.glob(f"{prefix}_*.png"))
    if len(matches) != 1:
        raise RuntimeError(f"{spec.chart_id}: expected one PNG, found {matches}")
    stem = matches[0].stem
    audit_candidates = [BASE / "qa" / "collision_final" / f"{stem}.json",
                        BASE / "qa" / "extensions" / f"{stem}.json",
                        BASE / "qa" / "collision" / f"{stem}.json"]
    audit_file = next((p for p in audit_candidates if p.exists()), None)
    verdict = "not run"
    if audit_file:
        audit = json.loads(audit_file.read_text())
        verdict = audit.get("verdict", "unknown")
        if verdict == "PASS" and audit.get("summary", {}).get("fail", 0):
            verdict = "FAIL"
    items.append(dict(num=spec.chart_id, name=stem, group=spec.group,
                      group_label=GROUP_LABELS[spec.group], title=spec.title,
                      desc=spec.description, contract=spec.contract,
                      family=spec.family, variant=spec.variant,
                      png=f"{stem}.png", pdf=f"{stem}.pdf", svg=f"{stem}.svg",
                      xlsx=f"{stem}.xlsx", code=f"{stem}.py", verdict=verdict))

for group, specs in by_group().items():
    subset = [x for x in items if x["group"] == group]
    tw, ch, cols = 520, 400, 3
    rows = (len(subset) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 20) + 20, rows * ch + 60), "#E9EDF2")
    draw = ImageDraw.Draw(sheet)
    draw.text((20, 16), f"{GROUP_EN[group]} · {len(subset)} DEMO examples",
              font=font, fill="#20242A")
    for i, item in enumerate(subset):
        image = Image.open(BASE / item["png"]).convert("RGB")
        image.thumbnail((tw - 20, 300))
        xx, yy = 20 + (i % cols) * (tw + 20), 60 + (i // cols) * ch
        draw.text((xx, yy), f"{item['num']}  {item['title']}", font=small, fill="#20242A")
        sheet.paste(image, (xx + (tw - image.width) // 2,
                            yy + 28 + (300 - image.height) // 2))
    out = BASE / f"group_{GROUP_SLUG[group]}.jpg"
    sheet.save(out, quality=92)
    for item in subset:
        item["group_image"] = out.name

cols, cw, ch = 4, 360, 350
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw + 40, rows * ch + 82), "#E9EDF2")
draw = ImageDraw.Draw(sheet)
draw.text((20, 16), f"Scientific chart gallery · {TOTAL_CHARTS} DEMO examples",
          font=font, fill="#20242A")
draw.text((20, 44), "Synthetic data for chart grammar and layout · editable PDF/SVG · 600 dpi PNG · XLSX",
          font=small, fill="#556170")
for i, item in enumerate(items):
    xx, yy = 20 + (i % cols) * cw, 82 + (i // cols) * ch
    draw.rectangle((xx, yy, xx + cw - 16, yy + ch - 16), fill="white", outline="#D8DEE5")
    draw.text((xx + 12, yy + 10), f"{item['num']}  {item['title']}", font=small, fill="#20242A")
    image = Image.open(BASE / item["png"]).convert("RGB")
    image.thumbnail((cw - 40, 270))
    sheet.paste(image, (xx + 12 + (cw - 28 - image.width) // 2,
                        yy + 42 + (270 - image.height) // 2))
sheet.save(BASE / "gallery_contact_sheet.jpg", quality=90)

cards = []
for item in items:
    cards.append(f'''<figure data-group="{item['group']}" data-search="{item['num']} {item['title']} {item['desc']}">
<a href="{item['png']}"><img src="{item['png']}" alt="{item['title']}" loading="lazy"></a>
<figcaption><b>{item['num']} · {item['title']}</b><span>{item['desc']}</span>
<small>{item['group_label']} · {item['contract']} · QA {item['verdict']}</small>
<span class="links"><a href="{item['pdf']}">PDF</a><a href="{item['png']}">PNG</a>
<a href="{item['svg']}">SVG</a><a href="{item['xlsx']}">Excel</a>
<a href="{item['code']}">Python</a><a href="{item['name']}.source.tsv">TSV</a></span>
</figcaption></figure>''')

group_options = "".join(f'<option value="{key}">{GROUP_LABELS[key]}</option>' for key in GROUP_EN)
html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scientific chart gallery · {TOTAL_CHARTS} DEMO</title><style>
body{{margin:0;background:#f4f6f8;color:#20242a;font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC",Arial,sans-serif}}
header{{padding:34px 5vw 20px;background:#333e50;color:white}}header h1{{margin:0 0 8px;font-size:26px}}
header p{{margin:4px 0;color:#d5dde7;max-width:1000px}}main{{padding:24px 4vw 50px}}
.note{{background:#fff3df;border-left:4px solid #d97925;padding:12px 16px;margin-bottom:18px}}
.controls{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}input,select{{font:inherit;padding:8px 10px;border:1px solid #ccd4dc;border-radius:4px;background:white}}
input{{min-width:280px}}.count{{align-self:center;color:#556170}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:20px}}
figure{{margin:0;background:white;border:1px solid #dde3e9;border-radius:6px;overflow:hidden}}
figure>a{{display:block;background:white;padding:10px;text-align:center}}figure img{{max-width:100%;height:250px;object-fit:contain}}
figcaption{{padding:0 14px 14px}}figcaption b{{display:block;font-size:14px}}figcaption span{{display:block;color:#566170;margin-top:4px}}
figcaption small{{display:block;color:#7a8491;margin-top:8px;word-break:break-word}}
.links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:8px}}.links a{{color:#3b6fb6;text-decoration:none;font-weight:600}}
</style></head><body><header><h1>Scientific chart gallery</h1>
<p>{TOTAL_CHARTS} chart examples · standard 120/183 mm or Nature 89/183 mm · editable PDF/SVG · 600 dpi PNG · Excel + Python + plotted TSV</p>
<p>All examples use deterministic synthetic data solely to demonstrate chart grammar and layout.</p></header><main>
<div class="note"><b>DEMO only.</b> 数值、分组、地图区域、图像与流程均为示意，不是真实实验结果。真实任务请提供自己的数据并先完成数据审计。</div>
<p><a href="gallery_contact_sheet.jpg"><img src="gallery_contact_sheet.jpg" alt="All chart contact sheet" style="width:100%;height:auto;border:1px solid #dde3e9;background:white"></a></p>
<div class="controls"><input id="q" type="search" placeholder="Search number, chart or use case" aria-label="Search charts">
<select id="group" aria-label="Filter group"><option value="">All groups</option>{group_options}</select>
<span class="count" id="count">{len(items)} charts</span></div>
<div class="grid" id="grid">{''.join(cards)}</div></main>
<script>
const q=document.getElementById('q'), group=document.getElementById('group');
function filter(){{const term=q.value.toLowerCase();let n=0;document.querySelectorAll('figure').forEach(f=>{{
const show=(!group.value||f.dataset.group===group.value)&&(!term||f.dataset.search.toLowerCase().includes(term));
f.hidden=!show;if(show)n++;}});document.getElementById('count').textContent=n+' charts';}}
q.addEventListener('input',filter);group.addEventListener('change',filter);
</script></body></html>'''
(BASE / "index.html").write_text(html, encoding="utf-8")
(BASE / "gallery_index.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
aggregate = [{"name": x["name"], "group": x["group"], "title": x["title"],
              "size_mm": [round((BASE / f"{x['name']}.pdf").exists() and
                                json.loads((BASE / f"{x['name']}.manifest.json").read_text())["size"]["width_mm"], 2),
                          round(json.loads((BASE / f"{x['name']}.manifest.json").read_text())["size"]["height_mm"], 2)],
              "pdf_pass": json.loads((BASE / f"{x['name']}.manifest.json").read_text())["pdf_audit"]["pass"]}
             for x in items if (BASE / f"{x['name']}.manifest.json").exists()]
(BASE / "gallery_manifest.json").write_text(json.dumps(aggregate, ensure_ascii=False, indent=2), encoding="utf-8")

ref = ["# Chart Example Gallery", "",
       "Open `gallery/index.html` from a source checkout. Set `GALLERY_OUT` to use another output directory.",
       f"The gallery contains **{TOTAL_CHARTS} examples**. Each has PNG, PDF, SVG, XLSX, Python, source TSV and manifest. All are labelled DEMO where generated from gallery data and use deterministic synthetic data for encoding/layout only.",
       "Regenerate from the repository root:", "", "```bash",
       "python -m pip install -r requirements.txt",
       "python scripts/generate_chart_gallery.py",
       "python scripts/generate_chart_gallery_extensions.py",
       "python scripts/generate_chart_gallery_more.py",
       "python scripts/generate_charts_extra.py",
       "python scripts/build_gallery_index.py", "```", "",
       "Use `ONLY=function_name` for legacy generators or `START=046 END=090` for the registry generator. Never use gallery values as scientific results.", "",
       "| # | Group | Chart | Data contract | Use |", "|---|---|---|---|---|"]
for spec in ITEMS:
    ref.append(f"| {spec.chart_id} | {GROUP_LABELS[spec.group]} | {spec.title} | `{spec.contract}` | {spec.description} |")
(SKILL / "references" / "chart-gallery.md").write_text("\n".join(ref) + "\n", encoding="utf-8")
print("INDEX_OK", len(items))
