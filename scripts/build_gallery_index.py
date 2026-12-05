# -*- coding: utf-8 -*-
"""Build registry-driven gallery index, contact sheets, README and Plotly explorer."""
from __future__ import annotations

import html
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from chart_catalog import GROUP_LABELS, TOTAL_CHARTS, by_group, charts
from build_readme_gallery import attach_collections, build_browse_outputs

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

# Browse-oriented taxonomy. It deliberately differs from the original 11-group
# generator taxonomy: SHAP belongs with models, Sankey with flows, qPCR with
# genomics, etc. IDs remain stable and every chart occurs exactly once.
COLLECTIONS = {
    "distributions": {
        "en": "Distributions & densities", "zh": "分布与密度",
        "help": "Histogram, ECDF, ridgeline, Q–Q/P–P and log-scale distributions.",
        "ids": [1, 2, 51, 58, 59, 81, 83, 84, 85, 107]},
    "group_comparisons": {
        "en": "Group comparisons & paired changes", "zh": "组间比较与配对变化",
        "help": "Box/violin/raincloud, raw points, means, deltas, dumbbells and repeated measures.",
        "ids": [3, 4, 39, 46, 47, 48, 49, 50, 52, 53, 54, 55, 56, 80, 82, 121]},
    "correlation_regression": {
        "en": "Correlation, regression & agreement", "zh": "相关、回归与一致性",
        "help": "Scatter fits, smooths, residual diagnostics, density, bubble and Bland–Altman.",
        "ids": [6, 30, 57, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 86, 87, 88, 89]},
    "dose_response": {
        "en": "Dose–response & synergy", "zh": "剂量反应与协同",
        "help": "Dose summaries, four-parameter curves and dose-matrix response surfaces.",
        "ids": [5, 90, 191]},
    "multivariate_ordination": {
        "en": "Multivariate, matrices & ordination", "zh": "多元分析、矩阵与排序",
        "help": "Heatmaps, clustering, PCA/PCoA/NMDS/LDA, loadings, radar and parallel coordinates.",
        "ids": [7, 8, 9, 10, 38, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 103, 104, 105]},
    "composition_ranking": {
        "en": "Composition, ranking & polar", "zh": "组成、排名与极坐标",
        "help": "Stacked proportions, treemap/sunburst, Likert, lollipop, slope, waterfall and Pareto.",
        "ids": [11, 12, 13, 37, 73, 74, 76, 106, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 119, 120, 172]},
    "uncertainty_estimates": {
        "en": "Effect estimates & uncertainty", "zh": "效应量与不确定性",
        "help": "Forest plots, confidence/prediction bands, error bars, bullets and forest–heatmap composites.",
        "ids": [14, 78, 79, 118, 122, 123, 216]},
    "prediction_models": {
        "en": "Prediction, diagnostics & explainability", "zh": "预测、模型诊断与可解释性",
        "help": "ROC/PR, calibration, confusion, gains/lift, learning curves, thresholds and SHAP.",
        "ids": [15, 16, 17, 41, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135]},
    "survival_clinical": {
        "en": "Survival, oncology & clinical trajectories", "zh": "生存、肿瘤与临床轨迹",
        "help": "Kaplan–Meier, cumulative incidence, risk tables, Cox forest, swimmer, spider and waterfall.",
        "ids": [18, 40, 42, 136, 137, 138, 139, 140, 141, 142]},
    "sets_flows": {
        "en": "Sets, intersections & flows", "zh": "集合、交集与流向",
        "help": "Venn/Euler/UpSet, membership matrices, Sankey/alluvial, parallel sets and chord diagrams.",
        "ids": [19, 20, 21, 143, 144, 145, 146, 148, 149, 150, 151]},
    "omics_genomics": {
        "en": "Omics, single-cell & genomics", "zh": "组学、单细胞与基因组",
        "help": "Embeddings, oncoprint, CNV/coverage/ideogram/synteny, WGCNA, deconvolution and qPCR.",
        "ids": [24, 35, 36, 43, 101, 102, 147, 164, 165, 166, 167, 168, 169, 170, 171, 173, 174, 177, 179, 180, 189, 190]},
    "differential_enrichment": {
        "en": "Differential signals & enrichment", "zh": "差异信号与富集分析",
        "help": "Volcano/MA/Manhattan/GWAS Q–Q, CRISPR screen, GSEA, enrichment dots/bars/networks/maps.",
        "ids": [33, 34, 44, 45, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 175, 176, 178]},
    "time_signals": {
        "en": "Time series, events & signals", "zh": "时间序列、事件与信号",
        "help": "Trajectories, autocorrelation, calendar/Gantt/event sequences, spectra, chromatograms and spectrograms.",
        "ids": [22, 23, 60, 61, 62, 75, 77, 181, 182, 183, 184, 185, 187, 188]},
    "spatial_images": {
        "en": "Spatial data, maps & images", "zh": "空间数据、地图与图像",
        "help": "Coordinates, grids, vector fields, schematic maps, multichannel images, ROI and colocalization.",
        "ids": [25, 28, 29, 192, 193, 194, 195, 204, 205, 206]},
    "networks_trees": {
        "en": "Networks, dendrograms & trees", "zh": "网络、树状图与系统发育",
        "help": "Modules, bipartite/directed networks, degree/centrality, dendrograms, phylogenies and circular trees.",
        "ids": [26, 27, 196, 197, 198, 199, 200, 201, 202, 203]},
    "workflows_concepts": {
        "en": "Workflows, study design & concepts", "zh": "流程、研究设计与概念图",
        "help": "Decision trees, timelines, study design, mechanism schematics and data provenance.",
        "ids": [31, 186, 207, 208, 209, 215]},
    "multipanel_quality": {
        "en": "Multipanel figures & data quality", "zh": "多面板图与数据质量",
        "help": "Main/supplementary layouts, hero/inset and QC composites plus missingness patterns.",
        "ids": [32, 210, 211, 212, 213, 214]},
}

assert sorted(i for c in COLLECTIONS.values() for i in c["ids"]) == list(range(1, 217)), \
    "Browse taxonomy must cover every chart exactly once"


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

# Task-browse taxonomy, README sections, searchable HTML and Plotly explorer.
build_browse_outputs(items, COLLECTIONS, BASE, SKILL)
(BASE / "gallery_index.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
aggregate = [{"name": x["name"], "group": x["group"], "title": x["title"],
              "size_mm": [round((BASE / f"{x['name']}.pdf").exists() and
                                json.loads((BASE / f"{x['name']}.manifest.json").read_text())["size"]["width_mm"], 2),
                          round(json.loads((BASE / f"{x['name']}.manifest.json").read_text())["size"]["height_mm"], 2)],
              "pdf_pass": json.loads((BASE / f"{x['name']}.manifest.json").read_text())["pdf_audit"]["pass"]}
             for x in items if (BASE / f"{x['name']}.manifest.json").exists()]
(BASE / "gallery_manifest.json").write_text(json.dumps(aggregate, ensure_ascii=False, indent=2), encoding="utf-8")

print("INDEX_OK", len(items))
