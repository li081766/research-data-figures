# -*- coding: utf-8 -*-
import json, os, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL = Path(__file__).resolve().parent.parent
BASE = Path(os.environ.get('GALLERY_OUT', SKILL / 'gallery'))

META = [
 ('01','分布与比较','Histogram + KDE + rug','查看单变量分布、偏态和离群值。'),
 ('02','分布与比较','ECDF 累积分布','比较两组完整分布，不依赖直方图分箱。'),
 ('03','分布与比较','Jitter + boxplot','同时展示原始点、中位数、IQR 与离群趋势。'),
 ('04','分布与比较','Paired slope','展示同一对象干预前后的配对变化。'),
 ('05','趋势与关系','Dose response','剂量或有序梯度上的均值与 SD。'),
 ('06','趋势与关系','Scatter + regression CI','连续变量关系、线性拟合与均值置信区间。'),
 ('07','多元与矩阵','Correlation heatmap','多变量 Spearman 相关矩阵与数值。'),
 ('08','多元与矩阵','PCA scatter','样本降维、分组与方差解释。'),
 ('09','多元与矩阵','Feature heatmap','特征 × 样本矩阵、Z-score 与色条。'),
 ('10','多元与矩阵','Pair plot','多变量两两关系及单变量分布。'),
 ('11','组成与排名','Stacked proportion','各组的构成比例，总和固定为 1。'),
 ('12','组成与排名','Waffle chart','100 格比例图，适合少量类别。'),
 ('13','组成与排名','Ranking lollipop','有序条目的得分排名，避免厚重柱体。'),
 ('14','不确定性与预测','Forest + CI','多个效应值及 95% 置信区间。'),
 ('15','不确定性与预测','Calibration curve','预测概率与实际发生比例的一致性。'),
 ('16','不确定性与预测','ROC curve','分类器排序能力；需同时报告样本与验证方案。'),
 ('17','不确定性与预测','Precision–recall curve','不平衡数据的精确率—召回率与患病率基线。'),
 ('18','不确定性与预测','Kaplan–Meier','生存概率、时间轴与删失标记。'),
 ('19','集合与流向','Three-set Venn','2–3 个集合的交集计数。'),
 ('20','集合与流向','UpSet','多集合交集矩阵与交集大小。'),
 ('21','集合与流向','Sankey / alluvial','数量守恒的流向；本示例为结构示意。'),
 ('22','时间、信号与空间','Time series + CI','连续时间点的均值和置信带。'),
 ('23','时间、信号与空间','Offset spectra','多条光谱或信号轨迹及偏移。'),
 ('24','时间、信号与空间','Genomic tracks','共享坐标的覆盖度与区域注释。'),
 ('25','时间、信号与空间','Choropleth schematic','按区域归一化的率；示例区域不是真实地图。'),
 ('26','时间、信号与空间','Network node-link','节点大小、颜色与连接关系。'),
 ('27','时间、信号与空间','Tree / phylogeny','拓扑、标签与比例尺。'),
 ('28','时间、信号与空间','Image + scale bar','图像与真实尺度；示例为合成图像。'),
 ('29','时间、信号与空间','Spatial expression','保留空间坐标的连续值散点。'),
 ('30','三维与概念','Response surface contour','用二维等高线表达三维响应，印刷可读性优于 3D。'),
 ('31','三维与概念','Conceptual workflow','输入—分析—验证流程及可选步骤。'),
 ('32','三维与概念','Multipanel figure','a/b 面板、统一视觉系统与不同证据角色。'),
 ('33','差异、单细胞与基因组','Volcano','同时展示效应量与显著性；阈值和多重检验需在图注说明。'),
 ('34','差异、单细胞与基因组','Manhattan plot','按基因组坐标展示位点关联信号；示例不代表真实染色体。'),
 ('35','差异、单细胞与基因组','Marker dot plot','颜色表示平均表达，点大小表示表达细胞比例。'),
 ('36','差异、单细胞与基因组','OncoPrint','样本 × 基因的变异类型矩阵及变异频率。'),
 ('37','组成、临床与比较','Ternary plot','三个组分的比例总和固定；适用于三元组成数据。'),
 ('38','组成、临床与比较','Radar chart','少量指标的多模型轮廓；指标量纲必须一致或已明确归一化。'),
 ('39','组成、临床与比较','Dumbbell chart','同一对象两个时间点或条件之间的变化。'),
 ('40','组成、临床与比较','Swimmer plot','逐位患者的治疗/随访时间线与事件。'),
 ('41','组成、临床与比较','Decision curve','不同阈值概率下的临床净获益；需真实验证数据支持。'),
 ('42','组成、临床与比较','Waterfall plot','逐对象变化百分比及缓解阈值；按变化排序。'),
 ('43','差异、单细胞与基因组','UMAP embedding','低维邻域结构与细胞状态；需记录邻居数、距离和随机种子。'),
 ('44','差异、单细胞与基因组','Dual-condition log2FC','比较两个条件的效应一致性，区分共享与条件特异变化。'),
 ('45','富集、模型与补充','Grouped enrichment bubble','多组通路富集的显著性、效应或基因数比较。'),
]

items=[]
for num,group,title,desc in META:
    matches=list(BASE.glob(f'{num}_*.png'))
    assert len(matches)==1,(num,matches)
    f=matches[0]
    audit_candidates=[BASE/'qa'/'collision_final'/f'{f.stem}.json',
                      BASE/'qa'/'extensions'/f'{f.stem}.json']
    audit_file=next((p for p in audit_candidates if p.exists()),None)
    verdict='not run'
    if audit_file:
        audit=json.loads(audit_file.read_text())
        verdict=audit.get('verdict','unknown')
        if verdict=='PASS' and audit.get('summary',{}).get('fail',0):
            verdict='FAIL'
    items.append(dict(num=num,name=f.stem,group=group,title=title,desc=desc,
                      png=f.name,pdf=f.with_suffix('.pdf').name,verdict=verdict))

from matplotlib.font_manager import findfont, FontProperties

def sheet_font(size):
    requested = os.environ.get('FIGURE_FONT')
    if requested:
        return ImageFont.truetype(requested, size)
    path = findfont(FontProperties(family=['Arial', 'Helvetica', 'DejaVu Sans']))
    return ImageFont.truetype(path, size)

font=sheet_font(22)
small=sheet_font(16)
tw=520; ch=400; cols=3
for group in dict.fromkeys(x['group'] for x in items):
    subset=[x for x in items if x['group']==group]
    rows=(len(subset)+cols-1)//cols
    sheet=Image.new('RGB',(cols*(tw+20)+20,rows*ch+60),'#E9EDF2'); d=ImageDraw.Draw(sheet)
    group_en={'分布与比较':'Distributions & comparisons','趋势与关系':'Trends & relationships',
              '多元与矩阵':'Multivariate & matrices','组成与排名':'Composition & ranking',
              '不确定性与预测':'Uncertainty & prediction','集合与流向':'Sets & flow',
              '时间、信号与空间':'Time, signal & spatial','三维与概念':'Surface, workflow & multipanel',
              '差异、单细胞与基因组':'Differential, single-cell & genomics',
              '组成、临床与比较':'Composition, clinical & comparison',
              '富集、模型与补充':'Enrichment & supplementary'}[group]
    d.text((20,16),group_en+' · synthetic DEMO data',font=font,fill='#20242A')
    for i,x in enumerate(subset):
        im=Image.open(BASE/x['png']).convert('RGB'); im.thumbnail((tw-20,300))
        xx=20+(i%cols)*(tw+20); yy=60+(i//cols)*ch
        d.text((xx,yy),f"{x['num']}  {x['title']}",font=small,fill='#20242A')
        sheet.paste(im,(xx+(tw-im.width)//2,yy+28+(300-im.height)//2))
    safe={'分布与比较':'distributions_comparisons','趋势与关系':'trends_relationships',
          '多元与矩阵':'multivariate_matrices','组成与排名':'composition_ranking',
          '不确定性与预测':'uncertainty_prediction','集合与流向':'sets_flow',
          '时间、信号与空间':'time_signal_spatial','三维与概念':'3d_conceptual',
          '差异、单细胞与基因组':'differential_singlecell_genomics',
          '组成、临床与比较':'composition_clinical_comparison',
          '富集、模型与补充':'enrichment_supplementary'}[group]
    out=BASE/f'group_{safe}.jpg'; sheet.save(out,quality=92); x['group_image']=out.name

# One all-chart contact sheet for quick visual scanning.
cols=4; cw=360; ch=350
rows=(len(items)+cols-1)//cols
sheet=Image.new('RGB',(cols*cw+40,rows*ch+82),'#E9EDF2'); d=ImageDraw.Draw(sheet)
d.text((20,16),'Scientific chart gallery · 45 DEMO examples',font=font,fill='#20242A')
d.text((20,44),'Synthetic data for chart grammar and layout only · PDF/SVG text remains editable',font=small,fill='#556170')
for i,x in enumerate(items):
    xx=20+(i%cols)*cw; yy=82+(i//cols)*ch
    d.rectangle((xx,yy,xx+cw-16,yy+ch-16),fill='white',outline='#D8DEE5')
    d.text((xx+12,yy+10),f"{x['num']}  {x['title']}",font=small,fill='#20242A')
    im=Image.open(BASE/x['png']).convert('RGB'); im.thumbnail((cw-40,270))
    sheet.paste(im,(xx+12+(cw-28-im.width)//2,yy+42+(270-im.height)//2))
sheet.save(BASE/'gallery_contact_sheet.jpg',quality=90)

cards=[]
for x in items:
    cards.append(f'''<figure><a href="{x['png']}"><img src="{x['png']}" alt="{x['title']}" loading="lazy"></a>
<figcaption><b>{x['num']} · {x['title']}</b><span>{x['desc']}</span>
<small>{x['name']} · QA {x['verdict']}</small>
<span class="links"><a href="{x['pdf']}">PDF</a><a href="{x['png']}">PNG</a><a href="{x['name']}.svg">SVG</a><a href="{x['name']}.source.tsv">data</a></span></figcaption></figure>''')
html='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Scientific chart gallery · DEMO</title><style>
body{margin:0;background:#f4f6f8;color:#20242a;font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC",Arial,sans-serif}
header{padding:34px 5vw 20px;background:#333e50;color:white}header h1{margin:0 0 8px;font-size:26px}header p{margin:4px 0;color:#d5dde7;max-width:980px}
main{padding:24px 4vw 50px}.note{background:#fff3df;border-left:4px solid #d97925;padding:12px 16px;margin-bottom:22px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:20px}figure{margin:0;background:white;border:1px solid #dde3e9;border-radius:6px;overflow:hidden}
figure>a{display:block;background:white;padding:10px;text-align:center}figure img{max-width:100%;height:250px;object-fit:contain}
figcaption{padding:0 14px 14px}figcaption b{display:block;font-size:14px}figcaption span{display:block;color:#566170;margin-top:4px}figcaption small{display:block;color:#7a8491;margin-top:8px;word-break:break-all}
.links{display:flex;gap:12px;margin-top:8px}.links a{color:#3b6fb6;text-decoration:none;font-weight:600}
</style></head><body><header><h1>Scientific chart gallery</h1><p>45 chart examples · Nature single/double-column sizes · editable PDF/SVG · 600 dpi PNG · source data</p>
<p>All examples use deterministic synthetic data solely to demonstrate chart grammar and layout.</p></header><main>
<div class="note"><b>DEMO only.</b> 数值、分组、地图区域、图像与流程均为示意，不是真实实验结果。点击图片查看原图；PDF 文本保留为可编辑对象。</div>
<p><a href="gallery_contact_sheet.jpg"><img src="gallery_contact_sheet.jpg" alt="All chart contact sheet" style="width:100%;height:auto;border:1px solid #dde3e9;background:white"></a></p>
<div class="grid">'''+''.join(cards)+'''</div></main></body></html>'''
(BASE/'index.html').write_text(html,encoding='utf-8')
(BASE/'gallery_index.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
aggregate=[]
for x in items:
    manifest=json.loads((BASE/f"{x['name']}.manifest.json").read_text())
    aggregate.append({'name':x['name'],
                      'size_mm':[manifest['size']['width_mm'],manifest['size']['height_mm']],
                      'pdf_pass':manifest['pdf_audit']['pass']})
(BASE/'gallery_manifest.json').write_text(json.dumps(aggregate,ensure_ascii=False,indent=2),encoding='utf-8')

ref=['# Chart Example Gallery','',
     'Open `gallery/index.html` from a source checkout. Set `GALLERY_OUT` to use another output directory.',
     'The gallery contains 45 chart examples. Each has PNG, PDF, SVG, source TSV and manifest. All are explicitly labelled DEMO and use deterministic synthetic data for encoding/layout only.',
     'Regenerate from the repository root:','',
     '```bash',
     'python -m pip install -r requirements.txt',
     'python scripts/generate_chart_gallery.py',
     'python scripts/generate_chart_gallery_extensions.py',
     'python scripts/generate_chart_gallery_more.py',
     'python scripts/build_gallery_index.py',
     '```','',
     'Set `ONLY=function_name` for the base generator or `GALLERY_OUT=/path/to/gallery` for another output directory. Never use gallery values as scientific results.','',
     '| # | Chart | Use |','|---|---|---|']
for x in items: ref.append(f"| {x['num']} | {x['title']} | {x['desc']} |")
(SKILL/'references'/'chart-gallery.md').write_text('\n'.join(ref)+'\n',encoding='utf-8')

# Link gallery from main SKILL.md if absent.
sk=SKILL/'SKILL.md'; text=sk.read_text()
line='- `references/chart-gallery.md` for 45 visual examples with PNG/PDF/SVG and source data.\n'
if 'references/chart-gallery.md' not in text:
    text=text.replace('- `references/export-illustrator.md` for PDF/SVG editability and export troubleshooting.\n',
                      '- `references/export-illustrator.md` for PDF/SVG editability and export troubleshooting.\n'+line)
    sk.write_text(text)
print('INDEX_OK',len(items))
