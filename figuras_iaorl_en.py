import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':5.6,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9c9c9c','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#555','axes.linewidth':0.6,'xtick.major.width':0.6,'ytick.major.width':0.6})
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac']; MK=['o','s','^','D','v']
REG={'Sul':'South','Sudeste':'Southeast','Centro-Oeste':'Central-West','Nordeste':'Northeast','Norte':'North','Brasil':'Brazil'}
def fmt(v): return f'{v:.1f}'
d=pd.read_csv('fig1_dados.csv'); x=pd.to_datetime(dict(year=d.ano,month=d.mes,day=15)); post=d.t>=74
fig,ax=plt.subplots(figsize=(3.33,2.15),dpi=300)
for a,b,lab,c in [('2020-03-01','2022-01-01','Pandemic','#ededed'),('2022-01-01','2026-01-01','Recovery','#f6f6f6')]:
    ax.axvspan(pd.Timestamp(a),pd.Timestamp(b),color=c,zorder=0); ax.text(pd.Timestamp(a)+pd.Timedelta(days=25),7950,lab,fontsize=5,color='#555')
ax.fill_between(x[post],d.esp_lo[post],d.esp_hi[post],color='#84b9f3',alpha=.45,lw=0,label='95% CI of expected')
ax.plot(x,d.esp,color='#1757ac',lw=0.9,ls='--',label='Expected (2014–Feb 2020 trend)')
ax.plot(x,d.n,color='#222',lw=0.9,label='Observed')
ax.set_ylabel('Admissions per month'); ax.set_ylim(0,8500); ax.set_xlim(pd.Timestamp('2014-01-01'),pd.Timestamp('2026-01-01'))
ax.grid(axis='y',color='#e5e5e5',lw=.5); ax.legend(frameon=False,loc='lower left',fontsize=5,ncol=2,bbox_to_anchor=(0,1.0),handlelength=1.6,columnspacing=1.0)
fig.tight_layout(); fig.savefig('figures/Figure1.png'); fig.savefig('figures/Figure1.tif'); plt.close()
a=pd.read_csv('taxas_anuais_regiao.csv')
fig,ax=plt.subplots(figsize=(3.33,2.2),dpi=300)
for i,r in enumerate(['Sul','Sudeste','Centro-Oeste','Nordeste','Norte','Brasil']):
    g=a[a.regiao==r]
    if r=='Brasil': ax.plot(g.ano,g.taxa,color='#333',lw=0.9,ls='--')
    else: ax.plot(g.ano,g.taxa,color=C[i],lw=1.1,marker=MK[i],ms=2.6,mec='white',mew=.4)
    off={'Sudeste':3.2,'Brasil':0,'Centro-Oeste':-3.2}.get(r,0)
    ax.text(2025.3,g.taxa.iloc[-1]+off,f'{REG[r]} ({fmt(g.taxa.iloc[-1])})',va='center',fontsize=5,color='#333')
ax.axvspan(2019.5,2021.5,color='#ededed',zorder=0); ax.text(2019.6,81,'Pandemic',fontsize=5,color='#555')
ax.set_xlim(2013.6,2028.2); ax.set_xticks(range(2014,2026,2)); ax.set_ylabel('Rate per 100,000 inhabitants'); ax.set_ylim(0,85)
ax.grid(axis='y',color='#e5e5e5',lw=.5); fig.tight_layout(); fig.savefig('figures/Figure2.png'); fig.savefig('figures/Figure2.tif'); plt.close()
R=pd.read_csv('taxas_J35_idade.csv',index_col=0).drop(columns=['0 a 14 anos'])
AG={'0 a 4 anos':'0–4 years','5 a 9 anos':'5–9 years','10 a 14 anos':'10–14 years','15 a 19 anos':'15–19 years','20 anos ou mais':'≥20 years'}
fig,ax=plt.subplots(figsize=(3.33,2.2),dpi=300)
for i,c in enumerate(R.columns):
    ax.plot(R.index,R[c],color=C[i],lw=1.1,marker=MK[i],ms=2.6,mec='white',mew=.4)
    ax.text(2025.3,R[c].iloc[-1]+{'0 a 4 anos':6,'10 a 14 anos':-6,'15 a 19 anos':12,'20 anos ou mais':0}.get(c,0),f'{AG[c]} ({fmt(R[c].iloc[-1])})',va='center',fontsize=5,color='#333')
ax.axvspan(2019.5,2021.5,color='#ededed',zorder=0); ax.text(2019.6,340,'Pandemic',fontsize=5,color='#555')
ax.set_xlim(2013.6,2028.2); ax.set_xticks(range(2014,2026,2)); ax.set_ylim(-4,355); ax.set_ylabel('J35 admissions per 100,000 inhabitants')
ax.grid(axis='y',color='#e5e5e5',lw=.5); fig.tight_layout(); fig.savefig('figures/Figure3.png'); fig.savefig('figures/Figure3.tif')
