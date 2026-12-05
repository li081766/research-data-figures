"""Additional chart types adapted from the BioFigure visual catalog.

Synthetic DEMO data for visual grammar only. Each chart is standalone and uses
the shared typography/palette/export contract.
"""
from __future__ import annotations

import inspect
import os
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, FancyBboxPatch
import numpy as np
import pandas as pd
from scipy import stats

SKILL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL / 'scripts'))
NATURE_FIGURE_SCRIPTS = os.environ.get('NATURE_FIGURE_SCRIPTS')
if NATURE_FIGURE_SCRIPTS:
    sys.path.insert(0, NATURE_FIGURE_SCRIPTS)
from nature_style import PALETTE, SizeSpec, new_axes, style_axis, save_figure, MM
from palettes import group_color, cmap

OUT = Path(os.environ.get('GALLERY_OUT', SKILL / 'gallery'))
RNG = np.random.default_rng(20261205)
RECORDS=[]


def demo(ax):
    ax.text(.01, 1.02, 'DEMO · synthetic data', transform=ax.transAxes, fontsize=8,
            color=PALETTE['grey'], va='bottom')


def finish(num, name, fig, df, kind, required=(), code_module=None, code_function=None):
    from chart_catalog import get_chart
    from chart_common import generate_reproduction_script
    style_axis(fig.axes[0], kind=kind) if fig.axes else None
    w, h = fig.get_figwidth()*25.4, fig.get_figheight()*25.4
    size = SizeSpec(round(w,2), round(h,2), 'gallery')
    chart_spec = get_chart(int(num))
    from nature_style import refine_figure_aspect
    size = refine_figure_aspect(fig, chart_spec)
    code_path = OUT / f'{num}_{name}.py'
    function_name = code_function or inspect.currentframe().f_back.f_code.co_name
    generate_reproduction_script(code_path, chart_spec,
        legacy_callable=(code_module or 'generate_chart_gallery_extensions', function_name))
    m=save_figure(fig, OUT/f'{num}_{name}', size, source_data=df,
                  filters={'purpose':'SYNTHETIC DEMO ONLY','reference':'BioFigure visual catalog'},
                  required_text=required, code=code_path, chart_id=chart_spec.chart_id,
                  caption=f'{chart_spec.title}. {chart_spec.description}',
                  statistics={'demo': True}, input_is_plotted_source=True)
    RECORDS.append({'num':num,'name':name,'size':[w,h],'pass':m['pdf_audit']['pass']})
    print('OK',num,name,flush=True)


def single(h=72):
    width = 89 if os.environ.get('FIGURE_VENUE', 'standard') == 'nature' else 105
    return new_axes(SizeSpec(width,h,'single'))
def double(h=85): return new_axes(SizeSpec(183,h,'double'))


def volcano():
    n=1400
    lfc=RNG.normal(0,1.2,n); p=10**(-RNG.uniform(0,5,n))
    p[:90]=10**(-RNG.uniform(3,9,90)); lfc[:90]+=RNG.choice([-1,1],90)*RNG.uniform(.8,2.2,90)
    neglog=-np.log10(p); sig=(p<.05)&(np.abs(lfc)>1)
    direction=np.where(sig&(lfc>0),'Up',np.where(sig&(lfc<0),'Down','NS'))
    fig,ax=single(82)
    fig.set_layout_engine(None); fig.subplots_adjust(top=.76,bottom=.20,left=.17,right=.97)
    for label,color in [('NS','#C9D1DA'),('Down',group_color(1)),('Up',group_color(0))]:
        m=direction==label
        ax.scatter(lfc[m],neglog[m],s=8 if label=='NS' else 12,c=color,alpha=.55 if label=='NS' else .8,
                   edgecolors='none',label=label,rasterized=True)
    ax.axhline(-np.log10(.05),ls='--',lw=.6,color=PALETTE['grey'])
    ax.axvline(-1,ls='--',lw=.6,color=PALETTE['grey']); ax.axvline(1,ls='--',lw=.6,color=PALETTE['grey'])
    ax.set(xlabel='log2 fold change',ylabel='-log10(P)')
    fig.legend(title='Direction',ncol=3,loc='upper center',bbox_to_anchor=(.5,.93),frameon=False)
    fig.text(.16,.975,'DEMO · synthetic data',fontsize=8,color=PALETTE['grey'],va='top')
    finish('33','differential_volcano',fig,pd.DataFrame({'log2FC':lfc,'pvalue':p,'direction':direction}),
           'volcano',('log2 fold change',))


def manhattan():
    n_per=420; rows=[]
    for chrom in range(1,9):
        x=np.arange(n_per)+(chrom-1)*n_per
        p=10**(-RNG.uniform(0,4.5,n_per))
        if chrom in [2,6]: p[:12]=10**(-RNG.uniform(5,8,12))
        rows.append(pd.DataFrame({'chrom':chrom,'position':x,'pvalue':p,'x':x}))
    df=pd.concat(rows,ignore_index=True); df['neglog']=-np.log10(df.pvalue)
    fig,ax=double(68)
    for c in range(1,9):
        d=df[df.chrom==c]
        ax.scatter(d.x,d.neglog,s=5,c=group_color((c-1)%2),edgecolors='none',rasterized=True)
    ax.axhline(-np.log10(5e-8),ls='--',lw=.7,color=group_color(0))
    centers=df.groupby('chrom').x.mean()
    ax.set_xticks(centers,centers.index.astype(int)); ax.set_xlabel('Chromosome'); ax.set_ylabel('-log10(P)')
    demo(ax)
    finish('34','differential_manhattan',fig,df,'scatter',('Chromosome',))


def dotplot():
    genes=[f'Gene {i+1}' for i in range(10)]; groups=[f'C{i+1}' for i in range(5)]
    expr=RNG.uniform(0,2.5,(10,5)); pct=RNG.uniform(.15,.95,(10,5))
    fig,ax=single(92)
    for i in range(10):
        for j in range(5):
            ax.scatter(j,i,s=12+95*pct[i,j],c=expr[i,j],cmap=cmap('viridis'),vmin=0,vmax=2.5,
                       edgecolors='white',linewidths=.35)
    ax.set_xticks(range(5),groups); ax.set_yticks(range(10),genes); ax.invert_yaxis()
    ax.set_xlabel('Cell group'); ax.set_ylabel('Marker gene')
    sm=plt.cm.ScalarMappable(norm=plt.Normalize(0,2.5),cmap=cmap('viridis')); sm.set_array([])
    cb=fig.colorbar(sm,ax=ax,fraction=.04,pad=.03); cb.set_label('Mean expression',fontsize=10); cb.ax.tick_params(labelsize=8)
    ax.legend([plt.scatter([],[],s=20,color=PALETTE['grey']),plt.scatter([],[],s=55,color=PALETTE['grey']),
               plt.scatter([],[],s=95,color=PALETTE['grey'])],['25%','55%','85%'],
              title='Percent expressed',loc='upper center',bbox_to_anchor=(.45,1.24),ncol=3,fontsize=8,title_fontsize=10)
    demo(ax)
    finish('35','singlecell_marker_dotplot',fig,pd.DataFrame({'gene':np.repeat(genes,5),'group':groups*10,
           'mean_expression':expr.ravel(),'percent_expressed':pct.ravel()}),'heatmap',('Marker gene',))


def oncoprint():
    genes=[f'G{i+1}' for i in range(10)]; samples=[f'S{i+1}' for i in range(36)]
    events=RNG.choice(['none','missense','truncating','amplification'],size=(10,36),p=[.76,.12,.07,.05])
    fig=plt.figure(figsize=(183*MM,92*MM),constrained_layout=True)
    gs=fig.add_gridspec(2,2,width_ratios=[4.2,1.0],height_ratios=[1,5],wspace=.03,hspace=.04)
    ax=fig.add_subplot(gs[1,0]); axf=fig.add_subplot(gs[1,1],sharey=ax)
    colors={'missense':group_color(1),'truncating':PALETTE['ink'],'amplification':group_color(0),'none':'#F1F3F5'}
    for i,g in enumerate(genes):
        for j,s in enumerate(samples):
            e=events[i,j]
            ax.add_patch(Rectangle((j,i),.88,.82,facecolor=colors[e],edgecolor='white',lw=.35))
    ax.set_xlim(0,len(samples)); ax.set_ylim(len(genes),0); ax.set_yticks(np.arange(10)+.4,[g for g in genes])
    ax.set_xticks([]); ax.set_xlabel('Samples (n = 36)')
    apply_none(ax)
    freq=(events!='none').mean(axis=1)*100
    axf.barh(np.arange(10)+.4,freq,height=.55,color=PALETTE['blue'])
    axf.set_xlim(0,100); axf.set_xlabel('Altered (%)'); axf.tick_params(axis='y',labelleft=False,length=0)
    style_axis(axf,kind='bar')
    fig.text(.06,.98,'OncoPrint · DEMO synthetic alterations',fontsize=12,va='top',color=PALETTE['ink'])
    source=pd.DataFrame(events,index=genes,columns=samples).reset_index(names='gene')
    for spine in ax.spines.values():
        spine.set_visible(False)
    finish('36','genomics_oncoprint',fig,source,'none',('Samples',))


def apply_none(ax):
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(length=0)


def ternary():
    fig,ax=single(78)
    verts=np.array([[0,0],[1,0],[.5,np.sqrt(3)/2]])
    tri=Polygon(verts,fill=False,edgecolor=PALETTE['ink'],lw=.8)
    ax.add_patch(tri)
    for t in [.25,.5,.75]:
        # Barycentric grid: each segment joins two triangle edges exactly.
        h = np.sqrt(3) / 2
        ax.plot([t/2, 1-t/2], [t*h, t*h], color='#E2E6EA', lw=.5)
        ax.plot([t, t+(1-t)/2], [0, (1-t)*h], color='#E2E6EA', lw=.5)
        ax.plot([1-t, 1-t-(1-t)/2], [0, (1-t)*h], color='#E2E6EA', lw=.5)
    groups=RNG.choice(['A','B','C'],45)
    for i,g in enumerate(['A','B','C']):
        n=15; a=RNG.dirichlet([2,2,2],n)
        xy=a@verts
        ax.scatter(xy[:,0],xy[:,1],s=18,color=group_color(i),label=g,edgecolor='white',linewidth=.35)
    ax.text(.5,-.12,'Component 1',ha='center',fontsize=10)
    ax.text(-.16,.40,'Component 2',rotation=60,ha='center',fontsize=10)
    ax.text(1.16,.40,'Component 3',rotation=-60,ha='center',fontsize=10)
    ax.set_xlim(-.18,1.18); ax.set_ylim(-.16,.98); ax.set_aspect('equal'); ax.axis('off')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,1.12),ncol=3)
    fig.text(.12,.035,'DEMO · synthetic compositions',fontsize=8,color=PALETTE['grey'])
    finish('37','composition_ternary',fig,pd.DataFrame({'group':groups}),'none',('Component 1',))


def radar():
    labels=['M1 Accuracy','M2 Precision','M3 Recall','M4 Specificity','M5 F1','M6 Calibration']
    short=['M1','M2','M3','M4','M5','M6']
    angles=np.linspace(0,2*np.pi,len(labels),endpoint=False).tolist(); angles+=angles[:1]
    fig=plt.figure(figsize=(89*MM,96*MM)); ax=fig.add_subplot(111,polar=True)
    fig.subplots_adjust(top=.68, bottom=.24, left=.16, right=.84)
    for i,name in enumerate(['Model A','Model B']):
        vals=RNG.uniform(.55,.9,len(labels)).tolist(); vals+=vals[:1]
        ax.plot(angles,vals,lw=1.2,color=group_color(i),label=name)
        ax.fill(angles,vals,alpha=.12,color=group_color(i))
    ax.set_xticks(angles[:-1],short,fontsize=8); ax.tick_params(axis='x',pad=8)
    ax.set_ylim(0,1); ax.set_yticks([.25,.5,.75,1]); ax.set_yticklabels([])
    ax.tick_params(labelsize=8); ax.grid(color='#E1E5EA',lw=.5)
    # Two centered key lines avoid overlapping per-metric text boxes at 8 pt.
    fig.text(.5,.112,'M1 Accuracy    M2 Precision    M3 Recall',
             fontsize=8,color=PALETTE['grey'],ha='center',va='center')
    fig.text(.5,.050,'M4 Specificity    M5 F1    M6 Calibration',
             fontsize=8,color=PALETTE['grey'],ha='center',va='center')
    ax.spines['polar'].set_color('#33383F'); ax.spines['polar'].set_linewidth(.6)
    ax.legend(title='Model',loc='lower center',bbox_to_anchor=(.5,1.13),ncol=2)
    fig.text(.12,.965,'DEMO · synthetic metrics',fontsize=8,color=PALETTE['grey'],va='top')
    finish('38','multivariate_radar',fig,pd.DataFrame({'metric':labels}),'none',('M1 Accuracy',))


def dumbbell():
    labels=[f'Pathway {i+1}' for i in range(8)]; before=RNG.uniform(2,6,8); after=before+RNG.uniform(-1.5,2,8)
    order=np.argsort(after-before); labels=[labels[i] for i in order]; before=before[order]; after=after[order]
    fig,ax=single(82); y=np.arange(8)
    for yi,a,b in zip(y,before,after): ax.plot([a,b],[yi,yi],color=PALETTE['light_grey'],lw=1.4,zorder=1)
    ax.scatter(before,y,s=28,color=group_color(1),label='Before',zorder=3)
    ax.scatter(after,y,s=28,color=group_color(1 if False else 0),label='After',zorder=3)
    ax.set_yticks(y,labels); ax.set_xlabel('Enrichment score'); ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,1.15))
    demo(ax)
    finish('39','comparison_dumbbell',fig,pd.DataFrame({'pathway':labels,'before':before,'after':after}),'lollipop',('Enrichment score',))


def swimmer():
    patients=[f'P{i+1}' for i in range(12)]; starts=np.zeros(12); ends=RNG.uniform(8,24,12)
    # Event markers must occur within each observed follow-up interval.
    progression=np.array([RNG.uniform(2, max(2.1, end-.5)) for end in ends])
    response=RNG.choice(['CR','PR','SD','PD'],12)
    fig,ax=single(96); y=np.arange(12)
    for yi,end in zip(y,ends): ax.barh(yi,end,height=.42,color=PALETTE['light_blue'],edgecolor='none')
    ax.scatter(progression,y,s=20,marker='D',color=group_color(0),label='Progression',zorder=3)
    ax.set_yticks(y,patients); ax.invert_yaxis(); ax.set_xlabel('Time from treatment start (months)')
    ax.legend(loc='lower right',bbox_to_anchor=(1.0,1.01))
    demo(ax)
    finish('40','clinical_swimmer',fig,pd.DataFrame({'patient':patients,'end':ends,'progression':progression,'response':response}),
           'time_series',('Time from treatment',))


def decision_curve():
    pt=np.linspace(.01,.99,100)
    prevalence=.3
    model=np.clip(.32-.22*pt + .08*np.exp(-((pt-.35)/.2)**2),0,prevalence)
    all_net=prevalence-(1-prevalence)*pt/(1-pt); none=np.zeros_like(pt)
    # Keep the full source table; only shorten the displayed reference path
    # where it leaves the selected y-axis range.
    all_net_full=all_net.copy()
    visible=all_net >= -.05
    pt_all=pt[visible]; all_net_display=all_net[visible]
    fig,ax=single(78)
    fig.set_layout_engine(None); fig.subplots_adjust(top=.76,bottom=.21,left=.17,right=.97)
    ax.plot(pt,model,color=group_color(1),lw=1.2,label='Model')
    ax.plot(pt_all,all_net_display,color=PALETTE['grey'],lw=.9,ls='--',label='Treat all',clip_on=True)
    ax.plot(pt,none,color=PALETTE['ink'],lw=.8,label='Treat none')
    ax.set(xlabel='',ylabel='Net benefit',ylim=(-.05,.42))
    fig.text(.56,.055,'Threshold probability',fontsize=10,ha='center',color=PALETTE['ink'])
    fig.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,.93),frameon=False)
    fig.text(.16,.975,'DEMO · synthetic data',fontsize=8,color=PALETTE['grey'],va='top')
    finish('41','clinical_decision_curve',fig,pd.DataFrame({'threshold':pt,'model':model,'treat_all':all_net_full,'treat_none':none}),
           'line',('Net benefit',))


def waterfall():
    values=np.sort(RNG.normal(0,30,24)); names=[f'P{i+1}' for i in range(24)]
    fig,ax=double(66)
    colors=[group_color(1) if v>0 else group_color(1) for v in values]
    ax.bar(np.arange(24),values,width=.72,color=[group_color(0) if v>0 else group_color(1) for v in values])
    ax.axhline(0,color=PALETTE['ink'],lw=.6)
    ax.axhline(20,ls='--',lw=.6,color=PALETTE['grey']); ax.axhline(-30,ls='--',lw=.6,color=PALETTE['grey'])
    ax.set_xticks(np.arange(24),names,rotation=60,ha='right'); ax.set_ylabel('Change from baseline (%)')
    demo(ax)
    finish('42','clinical_waterfall',fig,pd.DataFrame({'patient':names,'change_percent':values}),'bar',('Change from baseline',))


def main():
    import os
    only = {x.strip() for x in os.environ.get('ONLY', '').split(',') if x.strip()}
    funcs = [volcano,manhattan,dotplot,oncoprint,ternary,radar,dumbbell,swimmer,decision_curve,waterfall]
    for number, fn in zip(range(33, 43), funcs):
        if only and fn.__name__ not in only and str(number) not in only and f'{number:03d}' not in only:
            continue
        fn()
    import json
    (OUT/'extension_manifest.json').write_text(json.dumps(RECORDS,indent=2))
    print('DONE',len(RECORDS))

if __name__=='__main__': main()
