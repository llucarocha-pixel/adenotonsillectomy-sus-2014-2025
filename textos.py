import json,pandas as pd,numpy as np
R=json.load(open('resultados.json')); T1=pd.read_csv('tabela1.csv'); O=pd.read_csv('tabela3_obs_esp.csv'); S=pd.read_csv('segmentada.csv')
f=lambda x,d=2: f'{x:.{d}f}'.replace('.',',')
def mil(x): return f'{x:,.0f}'.replace(',','.')
REGS=['Norte','Nordeste','Sudeste','Sul','Centro-Oeste','Brasil']
out=[]
out.append('| Ano | Internações | Taxa por 100 mil | Valor médio, nominal (R$) | Valor médio, dez/2025 (R$) | Permanência média (dias) |\n| --- | --- | --- | --- | --- | --- |')
for _,r in T1.iterrows(): out.append(f'| {int(r.ano)} | {mil(r.internacoes)} | {f(r.taxa,1)} | {f(r.valor_nominal)} | {f(r.valor_dez2025)} | {f(r.perm,1)} |')
out.append('\n| Região | 2014–2019 | 2020–2021, RR (IC95%) | 2022–2025, RR (IC95%) |\n| --- | --- | --- | --- |')
for r in REGS:
    v=R['T2'][r]; t=list(v['taxa'].values()); out.append(f"| {r} | {f(t[0],1)} | {f(t[1],1)}; {f(v['pan'][0])} ({f(v['pan'][1])}–{f(v['pan'][2])}) | {f(t[2],1)}; {f(v['rec'][0])} ({f(v['rec'][1])}–{f(v['rec'][2])}) |")
out.append('\n| Região | Pandemia (mar/2020–dez/2021) | Recuperação (2022–2025) | Total (mar/2020–dez/2025) |\n| --- | --- | --- | --- |')
for r in REGS:
    c=[]
    for fa in ['pandemia','recuperacao','total']:
        o=O[(O.regiao==r)&(O.fase==fa)].iloc[0]; c.append(f'{f(o.razao)} ({f(o.lo)}–{f(o.hi)})')
    out.append(f'| {r} | '+' | '.join(c)+' |')
out.append('\n| Faixa etária | 2014–2019 | 2020–2021, RR (IC95%) | 2022–2025, RR (IC95%) |\n| --- | --- | --- | --- |')
for r,v in R['T4'].items():
    t=list(v['taxa'].values()); out.append(f"| {r} | {f(t[0],1)} | {f(t[1],1)}; {f(v['pan'][0])} ({f(v['pan'][1])}–{f(v['pan'][2])}) | {f(t[2],1)}; {f(v['rec'][0])} ({f(v['rec'][1])}–{f(v['rec'][2])}) |")
open('tabelas_md.txt','w').write('\n'.join(out)); print('\n'.join(out))
print(O[O.regiao=='Brasil'].round(2).to_string())
s=S.set_index(['regiao','termo'])
for r in REGS:
    Rv=s.loc[(r,'R'),'RR']; tr=s.loc[(r,'tR'),'RR']; print(r,'R %.3f (%.3f-%.3f) tR %.4f (%.4f-%.4f) P %.3f tPn %.3f cruza %s'%(Rv,s.loc[(r,'R'),'lo'],s.loc[(r,'R'),'hi'],tr,s.loc[(r,'tR'),'lo'],s.loc[(r,'tR'),'hi'],s.loc[(r,'P'),'RR'],s.loc[(r,'tPn'),'RR'], round(np.log(1/Rv)/np.log(tr),1) if Rv<1 else '-'))
