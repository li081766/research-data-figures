"""Generate a general chart-type example gallery.

All values are deterministic synthetic demonstrations of encoding/layout only.
They are not scientific results and must remain labelled DEMO.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, FancyBboxPatch
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.metrics import roc_curve, precision_recall_curve, auc, brier_score_loss
import networkx as nx

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / 'scripts'))
NATURE_FIGURE_SCRIPTS = os.environ.get('NATURE_FIGURE_SCRIPTS')
if NATURE_FIGURE_SCRIPTS:
    sys.path.insert(0, NATURE_FIGURE_SCRIPTS)
from nature_style import (PALETTE, GROUP_COLORS, SizeSpec, new_axes, style_axis,
                          save_figure, MM)
from palettes import cmap as data_cmap, group_color
from plot_upset import draw_upset, intersections_from_sets

OUT = Path(os.environ.get('GALLERY_OUT', SKILL / 'gallery'))
OUT.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(20261204)
MANIFESTS = []

mpl.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none',
    'pdf.use14corefonts': False, 'text.usetex': False,
})


def demo(ax, text='DEMO · synthetic data'):
    ax.text(0.01, 1.015, text, transform=ax.transAxes, fontsize=6,
            color=PALETTE['grey'], va='bottom', ha='left')


KIND_BY_PREFIX = {
    '01_': 'histogram', '02_': 'ecdf', '03_': 'jitter', '04_': 'paired',
    '05_': 'dose_response', '06_': 'regression', '07_': 'heatmap',
    '08_': 'pca', '09_': 'heatmap', '10_': 'heatmap', '11_': 'stacked_bar',
    '12_': 'proportion', '13_': 'lollipop', '14_': 'forest',
    '15_': 'calibration', '16_': 'roc', '17_': 'pr', '18_': 'survival',
    '19_': 'venn', '20_': 'upset_matrix', '21_': 'sankey',
    '22_': 'time_series', '23_': 'spectra', '24_': 'genomic_track',
    '25_': 'map', '26_': 'network', '27_': 'tree', '28_': 'image',
    '29_': 'spatial_scatter', '30_': 'contour', '31_': 'workflow',
    '32_': 'scatter',
}


def finish(name, fig, source, *, inputs=(), filters=None, required=(), height=None,
           align=False, kind=None):
    from chart_catalog import get_chart
    from chart_common import generate_reproduction_script
    chart_spec = get_chart(int(name[:2]))
    code_path = OUT / f'{name}.py'
    import inspect
    caller = inspect.currentframe().f_back
    function_name = caller.f_code.co_name
    generate_reproduction_script(code_path, chart_spec,
        legacy_callable=('generate_chart_gallery', function_name))
    kind = kind or KIND_BY_PREFIX.get(name[:3])
    if kind:
        main_axes = [a for a in fig.axes if hasattr(a, 'get_xlim') and a.get_position().width > .12]
        for axis_index, axes in enumerate(main_axes):
            # UpSet: bar panel uses open statistical axes; matrix has no frame.
            axis_kind = 'bar' if kind == 'upset_matrix' and axis_index == 0 else kind
            style_axis(axes, kind=axis_kind, grid=None)
    w = fig.get_figwidth() * 25.4
    h = fig.get_figheight() * 25.4
    spec = SizeSpec(round(w, 2), round(h, 2), 'gallery')
    from nature_style import refine_figure_aspect
    spec = refine_figure_aspect(fig, chart_spec)
    prefix = OUT / name
    manifest = save_figure(fig, prefix, spec, source_data=source, inputs=inputs,
                           filters={'purpose': 'SYNTHETIC DEMO ONLY; not a scientific result',
                                    **(filters or {})},
                           required_text=required, align_panels=align,
                           code=code_path, chart_id=chart_spec.chart_id,
                           caption=f'{chart_spec.title}. {chart_spec.description}',
                           statistics={'demo': True, 'purpose': 'Synthetic gallery data'},
                           input_is_plotted_source=True)
    MANIFESTS.append({'name': name, 'size_mm': [spec.width_mm, spec.height_mm],
                      'pdf_pass': manifest['pdf_audit']['pass']})
    print('OK', name, f'{w:.1f}x{h:.1f}', flush=True)


def single(height=62, ncols=1):
    venue = os.environ.get('FIGURE_VENUE', 'standard')
    width = 89 if venue == 'nature' else 105
    return new_axes(SizeSpec(width, height, 'single'), ncols=ncols)


def double(height=90, ncols=1):
    return new_axes(SizeSpec(183, height, 'double'), ncols=ncols)


# 01 histogram + KDE + rug
def chart_histogram():
    x = RNG.gamma(2.2, 1.4, 180)
    fig, ax = single(64)
    ax.hist(x, bins=18, density=True, color=PALETTE['light_blue'], edgecolor='white', lw=.4)
    xs = np.linspace(0, x.max(), 300)
    kde = stats.gaussian_kde(x)
    ax.plot(xs, kde(xs), color=PALETTE['blue'], lw=1.1)
    ax.plot(x, np.full_like(x, -0.008), '|', ms=3, color=PALETTE['grey'], alpha=.55)
    ax.set(xlabel='Measured value (unit)', ylabel='Density', ylim=(-.015, None))
    style_axis(ax, grid='y'); demo(ax)
    finish('01_distribution_histogram', fig, pd.DataFrame({'value': x}), required=['Measured value'])


# 02 ECDF groups
def chart_ecdf():
    a = RNG.normal(4.8, 1.1, 90); b = RNG.normal(5.7, 1.4, 90)
    fig, ax = single(62)
    for vals, label, color in [(a, 'Control', PALETTE['blue']), (b, 'Treatment', PALETTE['orange'])]:
        xs = np.sort(vals); ys = np.arange(1, len(xs)+1)/len(xs)
        ax.step(xs, ys, where='post', lw=1.1, label=label, color=color)
    ax.set(xlabel='Response (unit)', ylabel='Cumulative probability', ylim=(0,1.02))
    style_axis(ax, grid='y'); ax.legend(); demo(ax)
    finish('02_distribution_ecdf', fig, pd.concat([
        pd.DataFrame({'group':'Control','value':a}), pd.DataFrame({'group':'Treatment','value':b})]),
        required=['Cumulative probability'])


# 03 jitter + box
def chart_grouped_distribution():
    groups = ['Control', 'Low dose', 'High dose']
    data = [RNG.normal(4.2, .8, 36), RNG.normal(4.9, .9, 36), RNG.normal(5.7, 1.1, 36)]
    fig, ax = single(68)
    pos = np.arange(3)
    ax.boxplot(data, positions=pos, widths=.34, showfliers=False, patch_artist=True,
               boxprops={'facecolor':'white','edgecolor':PALETTE['ink'],'linewidth':.6},
               medianprops={'color':PALETTE['ink'],'lw':.9},
               whiskerprops={'lw':.55}, capprops={'lw':.55})
    for i, vals in enumerate(data):
        xx = i + RNG.uniform(-.15,.15,len(vals))
        ax.scatter(xx, vals, s=7, alpha=.45, color=group_color(i, 'nature'), edgecolors='none')
    ax.set_xticks(pos, groups); ax.set_ylabel('Response (unit)')
    style_axis(ax, grid='y'); demo(ax)
    finish('03_comparison_jitter_box', fig, pd.DataFrame([
        {'group':g,'value':v} for g, vals in zip(groups,data) for v in vals]), required=['Response'])


# 04 paired slope
def chart_paired():
    before = RNG.normal(5, .7, 16); after = before + RNG.normal(.65, .55, 16)
    fig, ax = single(62)
    for i,(a,b) in enumerate(zip(before,after)):
        ax.plot([0,1],[a,b], color=PALETTE['light_grey'], lw=.65, zorder=1)
    ax.scatter(np.zeros(len(before)), before, s=16, color=PALETTE['blue'], zorder=3, label='Before')
    ax.scatter(np.ones(len(after)), after, s=16, color=PALETTE['orange'], zorder=3, label='After')
    ax.set_xticks([0,1],['Before','After']); ax.set_ylabel('Paired measurement (unit)')
    ax.set_xlim(-.35,1.35); style_axis(ax, grid='y'); demo(ax)
    finish('04_comparison_paired_slope', fig, pd.DataFrame({'sample':range(16),'before':before,'after':after}), required=['Paired measurement'])


# 05 mean CI dose response
def chart_dose_response():
    dose = np.array([0,.25,.5,1,2,4]); means = np.array([2.0,2.4,3.1,4.0,4.7,5.0]); sd = np.array([.25,.28,.3,.35,.38,.4])
    fig, ax = single(64)
    ax.errorbar(dose, means, yerr=sd, marker='o', ms=4, lw=1.0, capsize=2.5,
                color=PALETTE['blue'], ecolor=PALETTE['light_blue'])
    ax.set(xlabel='Dose (unit)', ylabel='Response (mean ± SD)', xlim=(-.25,4.35))
    style_axis(ax, grid='y'); demo(ax)
    finish('05_trend_dose_response', fig, pd.DataFrame({'dose':dose,'mean':means,'sd':sd}), required=['Dose'])


# 06 scatter regression CI
def chart_scatter_regression():
    x = RNG.uniform(0,10,90); y = 2.1 + .62*x + RNG.normal(0,1.15,90)
    fig, ax = single(64)
    ax.scatter(x,y,s=13,alpha=.55,color=PALETTE['blue'],edgecolor='white',linewidth=.25)
    res = stats.linregress(x,y); xs=np.linspace(0,10,200)
    ys=res.intercept+res.slope*xs
    # approximate mean-response 95% CI
    n=len(x); se=res.stderr; tcrit=stats.t.ppf(.975,n-2)
    ci=tcrit*se*np.sqrt((xs-x.mean())**2 + ((y-(res.intercept+res.slope*x))**2).sum()/(n-2)/n*0 + 1/n)
    # Use standard regression formula with residual variance.
    s_err=np.sqrt(np.sum((y-(res.intercept+res.slope*x))**2)/(n-2))
    ci=tcrit*s_err*np.sqrt(1/n+(xs-x.mean())**2/np.sum((x-x.mean())**2))
    ax.fill_between(xs,ys-ci,ys+ci,color=PALETTE['light_blue'],alpha=.25,lw=0)
    ax.plot(xs,ys,color=PALETTE['blue'],lw=1.0)
    ax.text(.96,.06,f'Pearson r = {np.corrcoef(x,y)[0,1]:.2f}',transform=ax.transAxes,va='bottom',ha='right',fontsize=6.5)
    ax.set(xlabel='Predictor X (unit)', ylabel='Outcome Y (unit)')
    style_axis(ax, grid='y'); demo(ax)
    finish('06_correlation_scatter_regression', fig, pd.DataFrame({'x':x,'y':y}), required=['Predictor X'])


# 07 correlation heatmap
def chart_correlation_heatmap():
    rng=np.random.default_rng(7)
    x=rng.normal(size=120)
    df=pd.DataFrame({'A':x+rng.normal(0,.35,120),'B':x+rng.normal(0,.5,120),
                     'C':rng.normal(size=120),'D':-x+rng.normal(0,.45,120),'E':rng.normal(size=120)})
    corr=df.corr(method='spearman')
    fig, ax = single(76)
    im=ax.imshow(corr,vmin=-1,vmax=1,cmap='RdBu_r')
    ax.set_xticks(range(5),corr.columns); ax.set_yticks(range(5),corr.index)
    for i in range(5):
        for j in range(5):
            ax.text(j,i,f'{corr.iloc[i,j]:.2f}',ha='center',va='center',fontsize=5.5,
                    color='white' if abs(corr.iloc[i,j])>.55 else PALETTE['ink'])
    cb=fig.colorbar(im,ax=ax,fraction=.035,pad=.03); cb.set_label('Spearman ρ',fontsize=6.5)
    ax.tick_params(length=0); demo(ax)
    finish('07_multivariate_correlation_heatmap', fig, corr.reset_index(names='variable'), required=['Spearman'])


# 08 PCA
def chart_pca():
    rng=np.random.default_rng(11)
    A=rng.normal([-2,-.5],[.7,.8],(24,2)); B=rng.normal([1.8,.4],[.8,.6],(24,2)); C=rng.normal([.2,2],[.6,.7],(24,2))
    coords=np.vstack([A,B,C]); labels=['A']*24+['B']*24+['C']*24
    fig, ax = single(66)
    for g,c in zip(['A','B','C'],[group_color(i) for i in range(3)]):
        ii=np.array([x==g for x in labels]); ax.scatter(coords[ii,0],coords[ii,1],s=17,color=c,
                                                        edgecolor='white',linewidth=.3,label=g)
    ax.axhline(0,color=PALETTE['light_grey'],lw=.5); ax.axvline(0,color=PALETTE['light_grey'],lw=.5)
    ax.set(xlabel='PC1 (48.2% variance)',ylabel='PC2 (21.7% variance)')
    style_axis(ax); ax.legend(ncol=3); demo(ax)
    finish('08_multivariate_pca', fig, pd.DataFrame({'PC1':coords[:,0],'PC2':coords[:,1],'group':labels}), required=['PC1'])


# 09 generic clustered heatmap
def chart_heatmap():
    rng=np.random.default_rng(12)
    mat=np.vstack([rng.normal(1.8,.35,(6,5)),rng.normal(.2,.3,(6,5)),rng.normal(-1.3,.4,(6,5))])
    fig, ax = single(88)
    im=ax.imshow(mat,aspect='auto',cmap='RdBu_r',vmin=-2.5,vmax=2.5)
    ax.set_xticks(range(5),[f'S{i+1}' for i in range(5)])
    ax.set_yticks(range(18),[f'Feature {i+1}' for i in range(18)],fontsize=5.3)
    ax.tick_params(length=0)
    cb=fig.colorbar(im,ax=ax,fraction=.035,pad=.03); cb.set_label('Z score',fontsize=6.5)
    demo(ax)
    finish('09_multivariate_heatmap', fig, pd.DataFrame(mat,columns=[f'S{i+1}' for i in range(5)]), required=['Z score'])


# 10 pair plot
def chart_pairs():
    df=pd.DataFrame({'A':RNG.normal(size=70),'B':RNG.normal(size=70),'C':RNG.normal(size=70)})
    df['B'] += .55*df['A']; df['C'] -= .35*df['A']
    fig, axes = plt.subplots(3,3,figsize=(89*MM,89*MM),constrained_layout=True)
    for i in range(3):
        for j in range(3):
            ax=axes[i,j]
            if i==j:
                ax.hist(df.iloc[:,i],bins=12,color=PALETTE['light_blue'],edgecolor='white',lw=.3)
            else:
                ax.scatter(df.iloc[:,j],df.iloc[:,i],s=5,alpha=.45,color=PALETTE['blue'],edgecolors='none')
            if i==2: ax.set_xlabel(df.columns[j],fontsize=6.5)
            if j==0: ax.set_ylabel(df.columns[i],fontsize=6.5)
            ax.tick_params(labelsize=5.5)
            style_axis(ax)
    demo(axes[0,0])
    finish('10_multivariate_pairplot', fig, df, required=['A'])


# 11 stacked proportion
def chart_stacked():
    groups=['A','B','C','D']; vals=np.array([[.55,.25,.15,.05],[.42,.30,.18,.10],[.30,.28,.25,.17],[.22,.26,.29,.23]])
    fig, ax = single(62)
    bottom=np.zeros(4)
    for k,c in enumerate([PALETTE['blue'],PALETTE['light_blue'],PALETTE['orange'],PALETTE['grey']]):
        ax.bar(groups,vals[:,k],bottom=bottom,width=.62,color=c,edgecolor='white',lw=.4,label=f'Type {k+1}')
        bottom += vals[:,k]
    ax.set_ylabel('Proportion'); ax.set_ylim(0,1)
    style_axis(ax,grid='y'); ax.legend(ncol=4,fontsize=5.8,loc='upper center',bbox_to_anchor=(.5,1.16))
    demo(ax)
    finish('11_composition_stacked_proportion', fig, pd.DataFrame(vals,index=groups,columns=[f'Type {i+1}' for i in range(4)]).reset_index(names='group'), required=['Proportion'])


# 12 waffle using 100 squares
def chart_waffle():
    fractions=[.46,.27,.18,.09]; colors=[group_color(1),group_color(0),group_color(8),group_color(4)]
    counts=[round(f*100) for f in fractions]; counts[-1]+=100-sum(counts)
    fig, ax = single(66)
    idx=0
    for count,c in zip(counts,colors):
        for _ in range(count):
            row,col=divmod(idx,10)
            ax.add_patch(Rectangle((col,9-row),.86,.86,facecolor=c,edgecolor='white',lw=.5))
            idx+=1
    ax.set_xlim(-.3,10.3); ax.set_ylim(-.3,10.3); ax.set_aspect('equal'); ax.axis('off')
    ax.legend([Rectangle((0,0),1,1,color=c) for c in colors],[f'Type {i+1} · {n}%' for i,n in enumerate(counts)],
              loc='upper center',bbox_to_anchor=(.5,1.14),ncol=2,fontsize=8,frameon=False,
              columnspacing=1.6,handlelength=1.0,handletextpad=.5)
    ax.text(0,-.12,'DEMO · synthetic data',transform=ax.transAxes,fontsize=5.3,color=PALETTE['grey'],va='top')
    finish('12_composition_waffle', fig, pd.DataFrame({'type':[f'Type {i+1}' for i in range(4)],'percent':counts}), required=['DEMO'])


# 13 ranking lollipop
def chart_ranking():
    labels=[f'Item {i+1}' for i in range(10)]; values=np.array([8.2,7.4,6.9,6.1,5.4,4.8,4.1,3.5,2.8,2.1])
    fig, ax = single(82)
    y=np.arange(10)
    ax.hlines(y,0,values,color=PALETTE['light_blue'],lw=1.0)
    ax.scatter(values,y,s=22,color=PALETTE['blue'],zorder=3)
    for yi,v in zip(y,values): ax.text(v+.15,yi,f'{v:.1f}',va='center',fontsize=5.8)
    ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlabel('Score (unit)'); ax.set_xlim(0,9.3)
    style_axis(ax,grid='x'); demo(ax)
    finish('13_ranking_lollipop', fig, pd.DataFrame({'item':labels,'score':values}), required=['Score'])


# 15 forest CI
def chart_forest():
    labels=[f'Group {i+1}' for i in range(7)]
    effect=np.array([.2,.35,.15,.55,.7,.42,.62]); lo=effect-np.array([.12,.18,.1,.2,.22,.16,.19]); hi=effect+np.array([.15,.2,.13,.24,.28,.19,.23])
    fig, ax = single(76); y=np.arange(7)
    ax.hlines(y,lo,hi,color=PALETTE['light_blue'],lw=1.2)
    ax.scatter(effect,y,s=24,color=PALETTE['blue'],zorder=3)
    ax.axvline(0,color=PALETTE['grey'],lw=.6,ls='--')
    ax.set_yticks(y,labels); ax.set_xlabel('Effect size (95% CI)')
    style_axis(ax,grid='x'); demo(ax)
    finish('14_uncertainty_forest_plot', fig, pd.DataFrame({'group':labels,'effect':effect,'low':lo,'high':hi}), required=['95% CI'])


# 16 calibration
def chart_calibration():
    rng=np.random.default_rng(21); p=rng.uniform(.01,.99,500); y=rng.binomial(1,p*.85+.08)
    bins=np.linspace(0,1,11); centers=[]; obs=[]
    for i in range(10):
        m=(p>=bins[i])&(p<bins[i+1]);
        if m.sum(): centers.append(p[m].mean()); obs.append(y[m].mean())
    fig, ax = single(64)
    ax.plot([0,1],[0,1],ls='--',lw=.7,color=PALETTE['grey'])
    ax.plot(centers,obs,marker='o',ms=4,lw=1,color=PALETTE['blue'])
    ax.text(.05,.91,'Dashed line: perfect calibration',transform=ax.transAxes,fontsize=5.6,color=PALETTE['grey'])
    ax.text(.95,.08,'Points: model',transform=ax.transAxes,fontsize=5.6,color=PALETTE['blue'],ha='right')
    ax.set(xlabel='Predicted probability',ylabel='Observed fraction',xlim=(0,1),ylim=(0,1))
    style_axis(ax,grid=None); demo(ax)
    finish('15_prediction_calibration', fig, pd.DataFrame({'predicted':p,'observed':y}), required=['Predicted probability'])


# 17 ROC and PR as two separate files
def chart_roc_pr():
    rng=np.random.default_rng(22); score=np.r_[rng.normal(.32,.16,700),rng.normal(.68,.18,300)]
    y=np.r_[np.zeros(700,dtype=int),np.ones(300,dtype=int)]
    fpr,tpr,_=roc_curve(y,score); roc_auc=auc(fpr,tpr)
    fig, ax=single(64)
    ax.plot([0,1],[0,1],ls='--',lw=.7,color=PALETTE['grey'])
    ax.plot(fpr,tpr,lw=1.2,color=PALETTE['blue'])
    ax.text(.96,.16,f'AUC = {roc_auc:.3f}',transform=ax.transAxes,ha='right',fontsize=6.5)
    ax.set(xlabel='False positive rate',ylabel='True positive rate',xlim=(0,1),ylim=(0,1.01))
    style_axis(ax,grid=None); demo(ax)
    finish('16_prediction_roc', fig, pd.DataFrame({'fpr':fpr,'tpr':tpr}), required=['False positive rate'])
    prec,rec,_=precision_recall_curve(y,score); ap=auc(rec,prec)
    fig, ax=single(64)
    ax.axhline(y.mean(),ls='--',lw=.7,color=PALETTE['grey'])
    ax.plot(rec,prec,lw=1.2,color=PALETTE['orange'])
    ax.text(.96,.95,f'PR AUC = {ap:.3f}\nPrevalence = {y.mean():.2f}',transform=ax.transAxes,fontsize=6.3,va='top',ha='right')
    ax.set(xlabel='Recall',ylabel='Precision',xlim=(0,1),ylim=(0,1.02))
    style_axis(ax,grid=None); demo(ax)
    finish('17_prediction_pr', fig, pd.DataFrame({'recall':rec,'precision':prec}), required=['Recall'])


# 18 survival KM
def chart_survival():
    t=np.linspace(0,60,100)
    s1=np.exp(-t/38); s2=np.exp(-t/62)
    fig, ax=single(64)
    ax.step(t,s1,where='post',lw=1.1,color=PALETTE['blue'],label='Group A')
    ax.step(t,s2,where='post',lw=1.1,color=PALETTE['orange'],label='Group B')
    for tt in [14,29,44]:
        ax.plot(tt,np.exp(-tt/38),'|',color=PALETTE['blue'],ms=5)
        ax.plot(tt+5,np.exp(-(tt+5)/62),'|',color=PALETTE['orange'],ms=5)
    ax.set(xlabel='Time (months)',ylabel='Overall survival probability',ylim=(0,1.02))
    style_axis(ax,grid='y'); ax.legend(); demo(ax)
    finish('18_survival_kaplan_meier', fig, pd.DataFrame({'time':t,'survival_A':s1,'survival_B':s2}), required=['Overall survival'])


# 19 Venn
def chart_venn():
    from matplotlib_venn import venn3
    fig, ax=single(68)
    v=venn3(subsets=(120,80,35,60,25,18,12),set_labels=['Set A','Set B','Set C'],ax=ax,
            set_colors=[group_color(1),group_color(0),group_color(8)],alpha=.55)
    for text in list(v.set_labels or [])+list(v.subset_labels or []):
        if text: text.set_fontsize(8)
    # Small positional corrections keep count boxes inside their intersection
    # regions and the B set label clear of the circle edge at 8 pt.
    v.get_label_by_id('110').set_x(0.005)
    v.get_label_by_id('111').set_x(0.005)
    v.set_labels[1].set_y(0.54)
    demo(ax)
    finish('19_sets_venn', fig, pd.DataFrame({'region':['A only','B only','C only','AB','AC','BC','ABC'],
                                               'count':[120,80,60,35,25,18,12]}), required=['Set A'])


# 20 Standard UpSet: disjoint observed intersections and true set sizes
def chart_upset():
    names=['Immune','Metabolic','Neuronal','Stromal','Epithelial']
    sizes=[412,326,248,213,197]
    sets={name:set() for name in names}
    next_id=0
    # Exact membership regions. Each gene is assigned once, so set sizes and
    # intersection counts reconcile rather than being independent decoration.
    plan=[(('Immune',),171),(('Metabolic',),125),(('Neuronal',),84),
          (('Stromal',),84),(('Epithelial',),70),
          (('Immune','Metabolic'),60),(('Immune','Neuronal'),38),
          (('Immune','Stromal'),28),(('Metabolic','Neuronal'),26),
          (('Immune','Epithelial'),25),(('Metabolic','Epithelial'),20),
          (('Metabolic','Stromal'),19),(('Neuronal','Stromal'),15),
          (('Immune','Neuronal','Stromal'),12),
          (('Metabolic','Neuronal','Epithelial'),9),
          (('Immune','Metabolic','Neuronal','Stromal','Epithelial'),6)]
    for members,count in plan:
        for _ in range(count):
            gene=f'G{next_id:04d}'; next_id+=1
            for name in members:
                sets[name].add(gene)
    for name,target in zip(names,sizes):
        remaining=target-len(sets[name])
        # Unique genes in each set-only bucket; these fill the stated set sizes
        # without creating additional multi-set intersections.
        for _ in range(remaining):
            gene=f'G{next_id:04d}'; next_id+=1
            sets[name].add(gene)
    intersections,set_sizes=intersections_from_sets(sets,min_count=1)
    assert set_sizes=={name:len(sets[name]) for name in names}
    assert sum(row['count'] for row in intersections)==len(set().union(*sets.values()))
    fig,source,filters=draw_upset(intersections,{n:len(s) for n,s in sets.items()},
                                  max_intersections=12,width_mm=183,height_mm=105,demo=True)
    from chart_catalog import get_chart
    from chart_common import generate_reproduction_script
    chart_spec = get_chart(20)
    code_path = OUT / '20_sets_upset.py'
    generate_reproduction_script(code_path, chart_spec,
        legacy_callable=('generate_chart_gallery', 'chart_upset'))
    manifest=save_figure(fig,OUT/'20_sets_upset',SizeSpec(183,105,'double'),
                         source_data=source,filters={'synthetic':'DEMO only',**filters},
                         required_text=['Intersection size','Set size'],
                         code=code_path, chart_id='020',
                         caption=f'{chart_spec.title}. {chart_spec.description}',
                         statistics={'demo': True, **filters},
                         input_is_plotted_source=True)
    MANIFESTS.append({'name':'20_sets_upset','size_mm':[183,105],
                      'pdf_pass':manifest['pdf_audit']['pass']})
    print('OK 20_sets_upset 183.0x105.0',flush=True)


# 21 Sankey-like alluvial using matplotlib polygons
def chart_sankey():
    fig, ax=single(70)
    # Three flows, conserved totals; widths proportional to values.
    flows=[(0,0,1,0,30,PALETTE['blue']),(0,30,1,35,20,PALETTE['light_blue']),
           (0,50,1,55,50,PALETTE['orange'])]
    for y0,y1,_,y2,v,c in flows:
        # y positions in arbitrary count units, scaled by 0.07
        yy0=y0*.012+.1; yy1=(y0+v)*.012+.1; ya=y2*.012+.1; yb=(y2+v)*.012+.1
        xs=np.linspace(.15,.85,80); t=(xs-.15)/.7; smooth=3*t**2-2*t**3
        top=(1-smooth)*yy1+smooth*yb; bot=(1-smooth)*yy0+smooth*ya
        ax.fill_between(xs,bot,top,color=c,alpha=.55,lw=0)
    ax.text(.1,1.00,'Source',fontsize=7,ha='center'); ax.text(.9,1.00,'Target',fontsize=7,ha='center')
    ax.set_xlim(0,1); ax.set_ylim(0,1.08); ax.axis('off')
    ax.text(.01,1.06,'DEMO · synthetic flows',fontsize=5.3,color=PALETTE['grey'])
    finish('21_flow_sankey', fig, pd.DataFrame([{'source_y':a,'target_y':d,'value':e} for a,b,c,d,e,f in flows]), required=['DEMO'])


# 22 time series CI
def chart_timeseries():
    t=np.arange(0,25); mean=4+1.2*np.sin(t/4)+.08*t; ci=.25+.03*t
    fig, ax=single(66)
    ax.fill_between(t,mean-ci,mean+ci,color=PALETTE['light_blue'],alpha=.28,lw=0)
    ax.plot(t,mean,marker='o',ms=2.8,lw=1,color=PALETTE['blue'])
    ax.text(.04,.95,'Line: mean · band: 95% CI',transform=ax.transAxes,fontsize=5.8,va='top')
    ax.set(xlabel='Time (h)',ylabel='Signal (unit)')
    style_axis(ax,grid=None); demo(ax)
    finish('22_time_series_ci', fig, pd.DataFrame({'time':t,'mean':mean,'ci':ci}), required=['Time'])


# 23 spectra
def chart_spectra():
    x=np.linspace(400,1800,800)
    def gauss(mu,sig,a): return a*np.exp(-.5*((x-mu)/sig)**2)
    traces=[gauss(650,20,.8)+gauss(1120,35,1.2)+gauss(1550,25,.6),
            gauss(720,25,.6)+gauss(1250,30,.9)+gauss(1600,22,.7),
            gauss(600,18,.5)+gauss(1000,40,.7)+gauss(1450,30,1.0)]
    fig, ax=single(68)
    for i,(tr,c) in enumerate(zip(traces,[PALETTE['blue'],PALETTE['orange'],PALETTE['green']])):
        ax.plot(x,tr+i*1.6,lw=.8,color=c,label=f'Sample {i+1}')
    ax.set(xlabel='Raman shift (cm^-1)',ylabel='Intensity + offset (a.u.)',yticks=[])
    style_axis(ax); ax.legend(fontsize=5.8); demo(ax)
    finish('23_signal_spectra', fig, pd.DataFrame({'wavenumber':x,**{f'sample_{i+1}':tr for i,tr in enumerate(traces)}}), required=['Raman shift'])


# 24 genomic tracks
def chart_genomic_tracks():
    x=np.arange(0,1000)
    signal=stats.norm.pdf(x,330,55)*80+stats.norm.pdf(x,710,80)*50+RNG.normal(0,.4,len(x))
    fig=plt.figure(figsize=(89*MM,72*MM),constrained_layout=True)
    gs=fig.add_gridspec(2,1,height_ratios=[2,1])
    ax=fig.add_subplot(gs[0]); ax2=fig.add_subplot(gs[1],sharex=ax)
    ax.fill_between(x,0,signal,color=PALETTE['light_blue'],lw=0); ax.plot(x,signal,lw=.5,color=PALETTE['blue'])
    ax.set_ylabel('Coverage'); style_axis(ax,grid='y'); ax.tick_params(axis='x',labelbottom=False)
    for start,end,name in [(120,280,'Gene A'),(390,560,'Gene B'),(650,840,'Gene C')]:
        ax2.add_patch(FancyBboxPatch((start,.35),end-start,.3,boxstyle='round,pad=0.02',facecolor=PALETTE['blue'],edgecolor='none'))
        ax2.text((start+end)/2,.8,name,ha='center',fontsize=5.8)
    ax2.set_ylim(0,1.2); ax2.set_yticks([]); ax2.set_xlabel('Genomic coordinate (kb)')
    style_axis(ax2); demo(ax)
    finish('24_signal_genomic_tracks', fig, pd.DataFrame({'coordinate':x,'coverage':signal}), required=['Genomic coordinate'], align=True)


# 25 spatial map / choropleth schematic
def chart_map():
    rng=np.random.default_rng(31); vals=rng.uniform(.2,1,12)
    fig, ax=single(72)
    # Synthetic irregular regions, explicitly not geography.
    for i,v in enumerate(vals):
        row,col=divmod(i,4)
        color=data_cmap('blues')(v)
        poly=Rectangle((col+ .08*(row%2),row),.92,.92,facecolor=color,edgecolor='white',lw=1)
        ax.add_patch(poly)
        ax.text(col+.46+.08*(row%2),row+.46,f'{v:.2f}',ha='center',va='center',fontsize=5.5,
                color='white' if v>.65 else PALETTE['ink'])
    ax.set_xlim(-.1,4.1); ax.set_ylim(-.2,3.2); ax.set_aspect('equal'); ax.axis('off')
    sm=plt.cm.ScalarMappable(norm=mpl.colors.Normalize(.2,1),cmap=data_cmap('blues')); sm.set_array([])
    cb=fig.colorbar(sm,ax=ax,fraction=.035,pad=.02); cb.set_label('Rate (per 10,000)',fontsize=6.3)
    ax.text(0,3.18,'DEMO · synthetic regions, not a map',fontsize=5.3,color=PALETTE['grey'])
    finish('25_spatial_choropleth_schematic', fig, pd.DataFrame({'region':[f'R{i+1}' for i in range(12)],'rate':vals}), required=['DEMO'])


# 26 network
def chart_network():
    rng=np.random.default_rng(41)
    G=nx.barabasi_albert_graph(22,2,seed=41)
    pos=nx.spring_layout(G,seed=41,k=.55)
    degrees=dict(G.degree())
    fig, ax=single(78)
    nx.draw_networkx_edges(G,pos,ax=ax,edge_color=PALETTE['light_grey'],width=.65)
    nx.draw_networkx_nodes(G,pos,ax=ax,node_size=[18+10*degrees[n] for n in G],
                           node_color=[degrees[n] for n in G],cmap=data_cmap('viridis'),vmin=0,vmax=max(degrees.values()),
                           edgecolors='white',linewidths=.35)
    ax.set_axis_off(); demo(ax)
    finish('26_network_node_link', fig, pd.DataFrame([{'node':n,'degree':d,'x':pos[n][0],'y':pos[n][1]} for n,d in degrees.items()]), required=['DEMO'])


# 27 tree
def chart_tree():
    fig, ax=single(70)
    # Rectangular phylogeny-like topology, deliberately schematic.
    tips=['A','B','C','D','E']; ypos=np.arange(5)[::-1]
    edges=[(0,2.2,4,4),(2.2,3.1,3,3),(0,1.6,2,2),(1.6,2.5,1,1),(0,1.0,0,0)]
    # simpler explicit tree
    lines=[((0,2),(1.4,2)),((1.4,2),(1.4,3.5)),((1.4,3.5),(2.4,3.5)),((1.4,2),(1.4,.5)),
           ((1.4,.5),(2.4,.5)),((2.4,3.5),(2.4,4)),((2.4,3.5),(2.4,3)),((2.4,.5),(2.4,1)),((2.4,.5),(2.4,0))]
    for a,b in lines: ax.plot([a[0],b[0]],[a[1],b[1]],color=PALETTE['ink'],lw=.8)
    for y,label in zip([4,3,1,0],['A','B','C','D']): ax.text(2.55,y,label,va='center',fontsize=7)
    ax.plot([0,.8],[-.55,-.55],lw=.8,color=PALETTE['ink']); ax.text(.4,-.85,'0.1 substitutions/site',ha='center',fontsize=5.8)
    ax.set_xlim(-.2,4); ax.set_ylim(-1,4.5); ax.axis('off'); demo(ax)
    finish('27_network_tree', fig, pd.DataFrame({'tip':['A','B','C','D'],'y':[4,3,1,0]}), required=['substitutions/site'])


# 28 microscopy-like synthetic image
def chart_image_scalebar():
    rng=np.random.default_rng(51)
    img=np.zeros((240,320))
    yy,xx=np.mgrid[0:240,0:320]
    for _ in range(28):
        cx,cy=rng.uniform(20,300),rng.uniform(20,220); r=rng.uniform(5,16)
        img += rng.uniform(.3,.9)*np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r**2))
    fig, ax=single(70)
    ax.imshow(img,cmap='gray',vmin=0,vmax=1.6)
    ax.plot([240,300],[215,215],color='white',lw=3)
    ax.text(270,202,'50 µm',color='white',ha='center',fontsize=6)
    ax.set_axis_off(); ax.text(4,10,'DEMO · synthetic image',color='white',fontsize=5.5)
    finish('28_image_scale_bar', fig, pd.DataFrame({'note':['synthetic raster; image array not tabulated']}), required=['DEMO'])


# 29 spatial omics-like points
def chart_spatial_points():
    rng=np.random.default_rng(61); x=rng.uniform(0,100,500); y=rng.uniform(0,80,500)
    expr=np.exp(-((x-65)**2+(y-45)**2)/700)+RNG.normal(0,.08,500)
    fig, ax=single(68)
    sc=ax.scatter(x,y,c=expr,s=12,cmap=data_cmap('magma'),edgecolors='none')
    ax.set_aspect('equal'); ax.set_xlabel('X position (µm)'); ax.set_ylabel('Y position (µm)')
    cb=fig.colorbar(sc,ax=ax,fraction=.035,pad=.03); cb.set_label('Expression (a.u.)',fontsize=6.3)
    style_axis(ax); demo(ax)
    finish('29_spatial_expression', fig, pd.DataFrame({'x':x,'y':y,'expression':expr}), required=['Expression'])


# 30 response surface / contour (preferred over 3D for print)
def chart_surface():
    x=np.linspace(-3,3,80); y=np.linspace(-3,3,80); X,Y=np.meshgrid(x,y)
    Z=np.exp(-(X**2+Y**2)/4)*np.cos(X/1.5)*np.cos(Y/1.5)
    fig, ax=single(68)
    cf=ax.contourf(X,Y,Z,levels=12,cmap=data_cmap('div_RdBu_r'))
    ax.contour(X,Y,Z,levels=[0,.4,.8],colors='white',linewidths=.4,alpha=.8)
    # Values are read from the colorbar; no on-path contour labels.
    ax.set_xlabel('X coordinate'); ax.set_ylabel('Y coordinate')
    cb=fig.colorbar(cf,ax=ax,fraction=.035,pad=.03); cb.set_label('Response',fontsize=10)
    cb.ax.tick_params(labelsize=8)
    demo(ax)
    finish('30_response_surface_contour', fig, pd.DataFrame({'x':X.ravel(),'y':Y.ravel(),'z':Z.ravel()}), required=['Response'])


# 31 mechanism / workflow
def chart_workflow():
    fig, ax=double(66)
    boxes=[(.04,.35,.22,.28,'Input data'),( .39,.35,.22,.28,'Analysis'),(.74,.35,.22,.28,'Validation')]
    for x,y,w,h,label in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.015,rounding_size=0.02',
                                    facecolor='#F3F6F9',edgecolor=PALETTE['blue'],lw=.9))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=8,color=PALETTE['ink'])
    for idx,(x1,x2) in enumerate([(.26,.39),(.61,.74)]):
        ax.add_patch(FancyArrowPatch((x1,.49),(x2,.49),arrowstyle='-|>',mutation_scale=10,lw=1.0,
                                     linestyle='--' if idx == 1 else '-',
                                     edgecolor=PALETTE['grey'],facecolor=PALETTE['grey']))
    ax.text(.5,.18,'Dashed arrow = optional or hypothetical validation step',ha='center',fontsize=6.3,color=PALETTE['grey'])
    ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis('off')
    ax.text(.01,.94,'DEMO · conceptual workflow',transform=ax.transAxes,fontsize=5.5,color=PALETTE['grey'])
    finish('31_conceptual_workflow', fig, pd.DataFrame({'step':['Input data','Analysis','Validation']}), required=['Input data'])


# 32 multi-panel figure example
def chart_multipanel():
    fig, axes=plt.subplots(1,2,figsize=(183*MM,66*MM),constrained_layout=True)
    x=RNG.normal(size=60); y=x+RNG.normal(0,.5,60)
    axes[0].scatter(x,y,s=12,color=PALETTE['blue'],alpha=.65,edgecolor='white',linewidth=.25)
    axes[0].set(xlabel='X (unit)',ylabel='Y (unit)'); style_axis(axes[0]); axes[0].text(-.18,1.04,'a',transform=axes[0].transAxes,fontsize=9,fontweight='bold')
    groups=['A','B','C']; vals=[RNG.normal(i,0.8,30) for i in range(3)]
    axes[1].boxplot(vals,labels=groups,widths=.4,showfliers=False,patch_artist=True,
                    boxprops={'facecolor':'white'},medianprops={'color':PALETTE['ink']})
    axes[1].set_ylabel('Response (unit)'); style_axis(axes[1],grid='y'); axes[1].text(-.12,1.04,'b',transform=axes[1].transAxes,fontsize=9,fontweight='bold')
    demo(axes[0])
    finish('32_multipanel_example', fig, pd.concat([pd.DataFrame({'panel':'a','x':x,'y':y}),
                                                     pd.DataFrame({'panel':'b','group':np.repeat(groups,30),'value':np.concatenate(vals)})]),
           required=['X (unit)'], align=True)


def main():
    funcs=[chart_histogram,chart_ecdf,chart_grouped_distribution,chart_paired,chart_dose_response,
           chart_scatter_regression,chart_correlation_heatmap,chart_pca,chart_heatmap,chart_pairs,
           chart_stacked,chart_waffle,chart_ranking,chart_forest,chart_calibration,chart_roc_pr,
           chart_survival,chart_venn,chart_upset,chart_sankey,chart_timeseries,chart_spectra,
           chart_genomic_tracks,chart_map,chart_network,chart_tree,chart_image_scalebar,
           chart_spatial_points,chart_surface,chart_workflow,chart_multipanel]
    import os
    only = set(os.environ.get('ONLY', '').split(',')) if os.environ.get('ONLY') else None
    for fn in funcs:
        chart_number = funcs.index(fn) + 1
        if only and fn.__name__ not in only and f'{chart_number:02d}' not in only and f'{chart_number:03d}' not in only:
            continue
        try:
            fn()
        except Exception as exc:
            print('FAIL',fn.__name__,type(exc).__name__,exc,flush=True)
            raise
    # Rebuild the aggregate from on-disk artifacts so an ONLY=... partial run
    # cannot erase the other gallery entries from gallery_manifest.json.
    aggregate=[]
    for path in sorted(OUT.glob('[0-9][0-9]_*.manifest.json')):
        data=json.loads(path.read_text())
        aggregate.append({
            'name':path.stem.removesuffix('.manifest'),
            'size_mm':[data['size']['width_mm'],data['size']['height_mm']],
            'pdf_pass':data['pdf_audit']['pass'],
        })
    (OUT/'gallery_manifest.json').write_text(json.dumps(aggregate,ensure_ascii=False,indent=2))
    print('DONE',len(MANIFESTS),'aggregate',len(aggregate))


if __name__=='__main__':
    main()
