import re,html,pandas as pd,numpy as np,statsmodels.api as sm
MESES=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro']
SE=['s1','c1','s2','c2']; T0=74; T1=96
base=pd.read_csv('serie_mensal_regiao.csv'); b=base[base.regiao=='Brasil'][['ano','mes','t','pop']+SE].reset_index(drop=True)
def serie(f):
    L=[html.unescape(l) for l in open('dados/'+f).read().splitlines() if l.startswith('"')]; out={}
    for l in L[1:]:
        c=l.split(';'); m=re.match(r'(\w+)/(\d{4})$',c[0].strip('"').lstrip('. '))
        if m: out[(int(m.group(2)),MESES.index(m.group(1))+1)]=float(c[-1])
    return out
series={'Adenoamigdalectomias':dict(zip(zip(base[base.regiao=='Brasil'].ano,base[base.regiao=='Brasil'].mes),base[base.regiao=='Brasil'].n)),
        'Colecistectomia':serie('ctrl_colecistectomia.txt'),'Hernioplastia inguinal':serie('ctrl_hernia_inguinal.txt')}
rng=np.random.default_rng(2024); rows=[]; sims={}
for nome,s in series.items():
    d=b.copy(); d['n']=[s.get((a,m),0) for a,m in zip(d.ano,d.mes)]
    pre=d[d.t<T0]; m=sm.GLM(pre.n,sm.add_constant(pre[['t']+SE]),family=sm.families.Poisson(),offset=np.log(pre['pop'])).fit(cov_type='HAC',cov_kwds={'maxlags':12})
    X=sm.add_constant(d[['t']+SE]).values; off=np.log(d['pop'].values); e=np.exp(X@m.params.values+off); mu=np.exp(X@rng.multivariate_normal(m.params,m.cov_params(),5000).T+off[:,None])
    rec={'serie':nome,'n_2019':d[d.ano==2019].n.sum(),'n_2025':d[d.ano==2025].n.sum()}
    for f,mask in [('pandemia',(d.t>=T0)&(d.t<T1)),('recuperacao',d.t>=T1),('total',d.t>=T0)]:
        k=mask.values; o=d.n.values[k].sum(); rr=o/mu[k].sum(0); rec[f]=o/e[k].sum(); rec[f+'_lo'],rec[f+'_hi']=np.percentile(rr,[2.5,97.5]); sims[(nome,f)]=rr
    rows.append(rec)
C=pd.DataFrame(rows)
for f in ['pandemia','recuperacao','total']:
    for c in ['Colecistectomia','Hernioplastia inguinal']:
        rr=sims[('Adenoamigdalectomias',f)]/sims[(c,f)]
        C.loc[C.serie==c,f+'_rel']=np.median(rr); C.loc[C.serie==c,f+'_rel_lo'],C.loc[C.serie==c,f+'_rel_hi']=np.percentile(rr,[2.5,97.5])
C.to_csv('controles.csv',index=False); pd.set_option('display.width',250); print(C.round(2).T.to_string())
