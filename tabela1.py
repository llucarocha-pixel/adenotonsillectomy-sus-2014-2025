import html,pandas as pd,numpy as np
D='dados/'
def rd(f):
    L=[html.unescape(l) for l in open(D+f).read().splitlines() if l.startswith('"')]
    h=[x.strip('"') for x in L[0].split(';')]; out={}
    for l in L[1:]:
        c=l.split(';'); out[c[0].strip('"')]={h[i]:(0.0 if c[i] in('-','') else float(c[i].replace(',','.'))) for i in range(1,len(c))}
    return out
aih=rd('proc_AIH_aprovadas.txt'); val=rd('proc_Valor_total.txt'); dias=rd('proc_Dias_permanência.txt'); ob=rd('proc_Óbitos.txt')
def anual(f):
    L=[html.unescape(l) for l in open(D+f).read().splitlines() if l.startswith('"')][1:]
    return {int(l.split(';')[0].strip('"')):float(l.split(';')[1].replace(',','.')) for l in L if l.split(';')[0].strip('"').isdigit()}
fh=anual('ano_compl_federal_hosp.txt'); fp=anual('ano_compl_federal_prof.txt')
ip=pd.read_csv(D+'IPCA_numero_indice_mensal_2014_2025.csv'); dez=ip[(ip.ano==2025)&(ip.mes==12)].indice.item(); fat=dez/ip.groupby('ano').indice.mean()
popb={int(l.split(';')[0].strip('"')):float(l.split(';')[-1]) for l in open(D+'pop_regiao.txt').read().splitlines()[1:] if l.split(';')[0].strip('"').isdigit()}
R=[]
for y in range(2014,2026):
    s=str(y); n=aih['Total'][s]; v=val['Total'][s]; f=fh.get(y,0)+fp.get(y,0)
    R.append(dict(ano=y,internacoes=int(n),taxa=n/popb[y]*1e5,valor_nominal=v/n,valor_dez2025=v/n*fat[y],perm=dias['Total'][s]/n,obitos=int(ob['Total'].get(s,0)),
      pct_AA=aih['0404010032 AMIGDALECTOMIA COM ADENOIDECTOMIA'][s]/n*100,pct_ad=aih['0404010016 ADENOIDECTOMIA'][s]/n*100,pct_am=aih['0404010024 AMIGDALECTOMIA'][s]/n*100,
      pct_compl=f/v*100,sem_compl_nom=(v-f)/n,sem_compl_dez2025=(v-f)/n*fat[y],fator=fat[y]))
T=pd.DataFrame(R); T.to_csv('tabela1.csv',index=False); pd.set_option('display.width',250); print(T.round(2).to_string())
print('total',T.internacoes.sum(),'obitos',T.obitos.sum())
for a,b,l in [(2014,2019,'pre'),(2020,2021,'pan'),(2022,2025,'rec'),(2022,2024,'rec24')]:
    g=T[(T.ano>=a)&(T.ano<=b)]; print(l,'media ponderada dez25 %.0f'%((g.valor_dez2025*g.internacoes).sum()/g.internacoes.sum()))
