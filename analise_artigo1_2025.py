# Adenoamigdalectomias no SUS, 2014-2025. Refaz todas as análises a partir dos arquivos em ./dados (TabNet/IBGE).
import re, html, json, numpy as np, pandas as pd, statsmodels.api as sm, statsmodels.formula.api as smf
from scipy import stats
D='dados/'; ANO_FIM=2025; T0=(2020-2014)*12+2; T1=(2022-2014)*12; SE=['s1','c1','s2','c2']
MESES=['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro']
REG={'1':'Norte','2':'Nordeste','3':'Sudeste','4':'Sul','5':'Centro-Oeste'}; REGS=['Norte','Nordeste','Sudeste','Sul','Centro-Oeste','Brasil']
def linhas(f): return [html.unescape(l) for l in open(D+f,encoding='utf8').read().splitlines() if l.startswith('"')]
def num(v):
    v=v.strip().strip('"'); return 0.0 if v in('-','') else float(v.replace('.','').replace(',','.')) if ',' in v else float(v)
# ---- série mensal por região
L=linhas('mensal_uf.txt'); hdr=[h.strip('"') for h in L[0].split(';')]; rows=[]
for l in L[1:]:
    c=l.split(';'); m=re.match(r'(\w+)/(\d{4})$',c[0].strip('"').lstrip('. '))
    if not m: continue
    for h,v in zip(hdr[1:-1],c[1:-1]): rows.append((int(m.group(2)),MESES.index(m.group(1))+1,REG[h[0]],num(v)))
df=pd.DataFrame(rows,columns=['ano','mes','regiao','n']); df=df[(df.ano>=2014)&(df.ano<=ANO_FIM)].groupby(['ano','mes','regiao'],as_index=False).n.sum()
b=df.groupby(['ano','mes'],as_index=False).n.sum(); b['regiao']='Brasil'; df=pd.concat([df,b])
# ---- população (RIPSA 2000-2025); 2026 extrapolada linearmente só para interpolar jul-dez/2025
L=linhas('pop_regiao.txt'); ph=[h.strip('"') for h in L[0].split(';')]; pop={}
for l in L[1:]:
    c=l.split(';'); a=int(c[0].strip('"'))
    for h,v in zip(ph[1:],c[1:]): pop[(a,'Brasil' if h=='Total' else h.split('Região ')[1])]=num(v)
for r in REGS: pop[(2026,r)]=2*pop[(2025,r)]-pop[(2024,r)]
def popm(a,m,r):
    t=a+(m-0.5)/12-0.5; y0=int(np.floor(t)); f=t-y0; return pop[(y0,r)]*(1-f)+pop[(y0+1,r)]*f
df['pop']=[popm(a,m,r) for a,m,r in zip(df.ano,df.mes,df.regiao)]
df=df.sort_values(['regiao','ano','mes']).reset_index(drop=True); df['t']=(df.ano-2014)*12+df.mes-1
for k in (1,2): df[f's{k}']=np.sin(2*np.pi*k*df.mes/12); df[f'c{k}']=np.cos(2*np.pi*k*df.mes/12)
df['P']=((df.t>=T0)&(df.t<T1)).astype(int); df['R']=(df.t>=T1).astype(int)
df['tPn']=np.where(df.P==1,df.t-T0,0); df['tR']=np.where(df.R==1,df.t-T1,0)
df.to_csv('serie_mensal_regiao.csv',index=False)
# ---- taxas anuais
an=df.groupby(['regiao','ano'],as_index=False).n.sum(); an['pop']=[pop[(a,r)] for a,r in zip(an.ano,an.regiao)]; an['taxa']=an.n/an['pop']*1e5
an.to_csv('taxas_anuais_regiao.csv',index=False)
def per(a): return np.where(a<=2019,'a_pre',np.where(a<=2021,'b_pan','c_rec'))
def pw(rate):
    y=np.log10(np.asarray(rate,float)); t=np.arange(len(y),dtype=float); X=sm.add_constant(t); rho=0
    for _ in range(500):
        s=np.sqrt(1-rho**2); ys=np.r_[s*y[0],y[1:]-rho*y[:-1]]; Xs=np.vstack([s*X[0],X[1:]-rho*X[:-1]]); r=sm.OLS(ys,Xs).fit()
        e=y-X@r.params; new=np.sum(e[1:]*e[:-1])/np.sum(e[:-1]**2)
        if abs(new-rho)<1e-10: break
        rho=new
    b,se,tc=r.params[1],r.bse[1],stats.t.ppf(.975,r.df_resid); f=lambda v:(10**v-1)*100
    return dict(APC=f(b),lo=f(b-tc*se),hi=f(b+tc*se),p=r.pvalues[1],rho=rho)
def qp(g):
    g=g.copy(); g['per']=per(g.ano); m=smf.glm('n~per',g,family=sm.families.Poisson(),offset=np.log(g['pop'])).fit(scale='X2')
    ci=np.exp(m.conf_int()); out={}
    for k,lab in [('per[T.b_pan]','pan'),('per[T.c_rec]','rec')]: out[lab]=(np.exp(m.params[k]),ci.loc[k,0],ci.loc[k,1])
    out['taxa']={p:g[g.per==p].taxa.mean() for p in ['a_pre','b_pan','c_rec']}; return out
T2={}; APC={}
for r in REGS:
    g=an[an.regiao==r]; T2[r]=qp(g); APC[r]=pw(g[g.ano<=2019].taxa)
# ---- ITS observado/esperado (Poisson, Newey-West 12, 5000 simulações)
rng=np.random.default_rng(2024); OE=[]; SEG=[]
for r in REGS:
    d=df[df.regiao==r]; pre=d[d.t<T0]
    m=sm.GLM(pre.n,sm.add_constant(pre[['t']+SE]),family=sm.families.Poisson(),offset=np.log(pre['pop'])).fit(cov_type='HAC',cov_kwds={'maxlags':12})
    X=sm.add_constant(d[['t']+SE]).values; off=np.log(d['pop'].values); esp=np.exp(X@m.params.values+off)
    mu=np.exp(X@rng.multivariate_normal(m.params,m.cov_params(),5000).T+off[:,None])
    for f,mask in [('pandemia',(d.t>=T0)&(d.t<T1)),('recuperacao',d.t>=T1),('total',d.t>=T0)]:
        k=mask.values; o=d.n.values[k].sum(); e=esp[k].sum(); es=mu[k].sum(0); rr=o/es
        OE.append(dict(regiao=r,fase=f,obs=o,esp=e,deficit=e-o,def_lo=np.percentile(es-o,2.5),def_hi=np.percentile(es-o,97.5),razao=o/e,lo=np.percentile(rr,2.5),hi=np.percentile(rr,97.5)))
    if r=='Brasil':
        dd=d.copy(); dd['esp']=esp; dd['esp_lo']=np.percentile(mu,2.5,1); dd['esp_hi']=np.percentile(mu,97.5,1); dd.to_csv('fig1_dados.csv',index=False)
    ms=sm.GLM(d.n,sm.add_constant(d[['t','P','tPn','R','tR']+SE]),family=sm.families.Poisson(),offset=np.log(d['pop'])).fit(cov_type='HAC',cov_kwds={'maxlags':12})
    ci=np.exp(ms.conf_int())
    for k in ['t','P','tPn','R','tR']: SEG.append(dict(regiao=r,termo=k,RR=np.exp(ms.params[k]),lo=ci.loc[k,0],hi=ci.loc[k,1],p=ms.pvalues[k]))
OE=pd.DataFrame(OE); SEG=pd.DataFrame(SEG); OE.to_csv('tabela3_obs_esp.csv',index=False); SEG.to_csv('segmentada.csv',index=False)
# ---- faixa etária J35
def tab(f):
    L=linhas(f); h=[x.strip('"') for x in L[0].split(';')]; R=[]
    for l in L[1:]:
        c=l.split(';')
        if c[0].strip('"').isdigit(): R.append([int(c[0].strip('"'))]+[num(v) for v in c[1:]])
    return pd.DataFrame(R,columns=['ano']+h[1:]).set_index('ano').loc[2014:ANO_FIM]
j=tab('j35_idade.txt'); p=tab('pop_idade.txt') if ANO_FIM<=2024 else None
p=tab('pop_idade.txt')
FX=['0 a 4 anos','5 a 9 anos','10 a 14 anos','15 a 19 anos','20 anos ou mais']
J=pd.DataFrame({FX[0]:j['Menor 1 ano']+j['1 a 4 anos'],FX[1]:j['5 a 9 anos'],FX[2]:j['10 a 14 anos'],FX[3]:j['15 a 19 anos'],
  FX[4]:j.drop(columns=['Menor 1 ano','1 a 4 anos','5 a 9 anos','10 a 14 anos','15 a 19 anos','Total']).sum(axis=1)})
P=pd.DataFrame({FX[0]:p['0 a 4 anos'],FX[1]:p['5 a 9 anos'],FX[2]:p['10 a 14 anos'],FX[3]:p['15 a 19 anos'],FX[4]:p.drop(columns=FX[:4]+['Total']).sum(axis=1)})
J['0 a 14 anos']=J[FX[:3]].sum(axis=1); P['0 a 14 anos']=P[FX[:3]].sum(axis=1)
TX=J/P*1e5; TX.to_csv('taxas_J35_idade.csv'); share=(J['0 a 14 anos']/j['Total'])
T4={}; APCi={}
for c in TX.columns:
    g=pd.DataFrame({'ano':TX.index,'n':J[c].values,'pop':P[c].values,'taxa':TX[c].values}); T4[c]=qp(g); APCi[c]=pw(g[g.ano<=2019].taxa)
json.dump(dict(APC=APC,APCi=APCi,T2=T2,T4=T4,share=share.round(3).to_dict()),open('resultados.json','w'),indent=1,default=float)
print('ok')
