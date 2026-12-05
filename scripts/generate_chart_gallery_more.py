import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_chart_gallery_extensions as g
from nature_style import PALETTE

OUT=g.OUT; RNG=np.random.default_rng(71)


def umap():
    groups=['Naive','Memory','Effector','Exhausted']
    centers=[(-4,-2),(-1,2),(3,1),(1,-3)]
    frames=[]
    fig,ax=g.single(76)
    for i,(name,(cx,cy)) in enumerate(zip(groups,centers)):
        xy=RNG.normal((cx,cy),(.65,.55),(120,2))
        frames.append(pd.DataFrame({'UMAP1':xy[:,0],'UMAP2':xy[:,1],'group':name}))
        ax.scatter(xy[:,0],xy[:,1],s=8,alpha=.7,c=g.group_color(i),edgecolors='none',label=name,rasterized=True)
    ax.set(xlabel='UMAP 1',ylabel='UMAP 2'); ax.legend(ncol=2,title='Cell state',loc='lower center',bbox_to_anchor=(.5,1.02))
    g.demo(ax)
    g.finish('43','singlecell_umap',fig,pd.concat(frames),'scatter',('UMAP 1',),
             code_module='generate_chart_gallery_more', code_function='umap')


def dual_logfc():
    a=RNG.normal(0,1.1,350); b=.65*a+RNG.normal(0,.8,350)
    category=np.where((np.abs(a)>1)&(np.abs(b)>1),'Shared',np.where(np.abs(a)>1,'Condition A','Condition B'))
    fig,ax=g.single(72)
    for i,cat in enumerate(['Shared','Condition A','Condition B']):
        m=category==cat
        ax.scatter(a[m],b[m],s=10,alpha=.55,c=g.group_color(i),edgecolors='none',label=cat,rasterized=True)
    lim=4.2; ax.plot([-lim,lim],[-lim,lim],ls='--',lw=.6,color=PALETTE['grey'])
    ax.set(xlim=(-lim,lim),ylim=(-lim,lim),xlabel='log2FC · Condition A',ylabel='log2FC · Condition B')
    ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.18))
    g.demo(ax)
    g.finish('44','differential_effect_comparison',fig,pd.DataFrame({'log2FC_A':a,'log2FC_B':b,'category':category}),
             'scatter',('Condition A',), code_module='generate_chart_gallery_more', code_function='dual_logfc')


def grouped_bubble():
    pathways=[f'Pathway {i+1}' for i in range(8)]; groups=[f'G{i+1}' for i in range(4)]
    x=np.repeat(np.arange(4),8); y=np.tile(np.arange(8),4)
    score=RNG.uniform(0,3,32); count=RNG.uniform(3,30,32)
    fig,ax=g.single(86)
    sc=ax.scatter(x,y,s=10+count*3,c=score,cmap=g.cmap('viridis'),edgecolors='white',linewidths=.4)
    ax.set_xticks(range(4),groups); ax.set_yticks(range(8),pathways); ax.invert_yaxis()
    ax.set_xlabel('Group'); ax.set_ylabel('Pathway')
    cb=fig.colorbar(sc,ax=ax,fraction=.04,pad=.03); cb.set_label('-log10(FDR)',fontsize=10); cb.ax.tick_params(labelsize=8)
    g.demo(ax)
    g.finish('45','enrichment_grouped_bubble',fig,pd.DataFrame({'group':np.array(groups)[x],'pathway':np.array(pathways)[y],
           'neglog10FDR':score,'count':count}),'heatmap',('Pathway',),
           code_module='generate_chart_gallery_more', code_function='grouped_bubble')


if __name__=='__main__':
    for fn in [umap,dual_logfc,grouped_bubble]:fn()
