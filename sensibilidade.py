import pandas as pd,numpy as np,statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox
df=pd.read_csv('serie_mensal_regiao.csv'); SE=['s1','c1','s2','c2']; T0=74; T1=96
REGS=['Norte','Nordeste','Sudeste','Sul','Centro-Oeste','Brasil']; rows=[]; diag=[]
for r in REGS:
    d=df[df.regiao==r]
    for spec in ['principal','binomial_negativa','sem_tendencia','referencia_2015']:
        pre=d[(d.t<T0)&((d.ano>=2015) if spec=='referencia_2015' else True)]
        cols=SE if spec=='sem_tendencia' else ['t']+SE
        if spec=='binomial_negativa':
            nb=sm.NegativeBinomial(pre.n,sm.add_constant(pre[cols]),offset=np.log(pre['pop'])).fit(disp=0); alpha=nb.params['alpha']
            fam=sm.families.NegativeBinomial(alpha=alpha)
        else: fam=sm.families.Poisson()
        m=sm.GLM(pre.n,sm.add_constant(pre[cols]),family=fam,offset=np.log(pre['pop'])).fit(cov_type='HAC',cov_kwds={'maxlags':12})
        X=sm.add_constant(d[cols]).values; off=np.log(d['pop'].values); e=np.exp(X@m.params.values+off)
        mu=np.exp(X@np.random.default_rng(2024).multivariate_normal(m.params,m.cov_params(),5000).T+off[:,None])
        rec={'regiao':r,'especificacao':spec}
        for f,mask in [('pandemia',(d.t>=T0)&(d.t<T1)),('recuperacao',d.t>=T1),('total',d.t>=T0),('total_ate_2024',(d.t>=T0)&(d.ano<=2024))]:
            k=mask.values; o=d.n.values[k].sum(); rr=o/mu[k].sum(0); rec[f]=o/e[k].sum(); rec[f+'_lo']=np.percentile(rr,2.5); rec[f+'_hi']=np.percentile(rr,97.5)
        rows.append(rec)
        if spec=='principal':
            res=m.resid_pearson; lb=acorr_ljungbox(res,lags=[12],return_df=True)
            ms=sm.GLM(d.n,sm.add_constant(d[['t','P','tPn','R','tR']+SE]),family=sm.families.Poisson(),offset=np.log(d['pop'])).fit()
            lb2=acorr_ljungbox(ms.resid_pearson,lags=[12],return_df=True)
            diag.append(dict(regiao=r,disp_pre=(res**2).sum()/m.df_resid,lb_pre_p=lb.lb_pvalue.iloc[0],acf1_pre=pd.Series(res).autocorr(1),disp_seg=ms.pearson_chi2/ms.df_resid,lb_seg_p=lb2.lb_pvalue.iloc[0],acf1_seg=pd.Series(ms.resid_pearson.values).autocorr(1)))
S=pd.DataFrame(rows); S.to_csv('sensibilidade.csv',index=False); D=pd.DataFrame(diag); D.to_csv('diagnostico_residuos.csv',index=False)
pd.set_option('display.width',250); print(S.round(2).to_string()); print(D.round(3).to_string())
