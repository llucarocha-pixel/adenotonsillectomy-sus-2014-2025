# Adenotonsillectomy in the Brazilian Unified Health System, 2014–2025

Data and code for the manuscript *"Adenotonsillectomy in the Brazilian Unified Health System, 2014–2025: regional trends, COVID-19 pandemic impact, recovery, cost, and length of stay"*.

Running the scripts in this repository reproduces every table, figure and number in the manuscript and its supplementary material from the downloaded public data.

## Data sources

All data are public, aggregated and anonymous. They were downloaded in December 2026 and are stored unchanged in `dados/`, in the format TabNet exports.

| File | Source | Content |
|---|---|---|
| `mensal_uf.txt` | DATASUS TabNet, SIH/SUS, procedures by place of residence (`sih/cnv/qrbr.def`) | Approved hospital admissions (AIH) by month of care and state of residence, 2013–2025, for procedures 04.04.01.001-6 (adenoidectomy), 04.04.01.002-4 (tonsillectomy) and 04.04.01.003-2 (tonsillectomy with adenoidectomy) |
| `proc_AIH_aprovadas.txt`, `proc_Valor_total.txt`, `proc_Dias_permanência.txt`, `proc_Óbitos.txt` | Same as above | Admissions, total amount paid, days of stay and deaths by procedure and year of care |
| `ano_compl_federal_hosp.txt`, `ano_compl_federal_prof.txt`, `ano_compl_gestor_hosp.txt` | Same as above | Federal and local-manager complements to the SUS table value, by year of care |
| `j35_idade.txt` | DATASUS TabNet, SIH/SUS, morbidity by place of residence (`sih/cnv/nrbr.def`) | Admissions with ICD-10 J35 (chronic diseases of tonsils and adenoids) by age group and year |
| `ctrl_colecistectomia.txt`, `ctrl_hernia_inguinal.txt` | Same as `mensal_uf.txt` | Control series: cholecystectomy (04.07.03.002-6, 04.07.03.003-4) and inguinal hernioplasty (04.07.04.009-9, 04.07.04.010-2), by month and state |
| `pop_regiao.txt`, `pop_idade.txt` | DATASUS TabNet, population estimates (`ibge/cnv/popsvs2024br.def`) | Resident population by region and by age group |
| `IPCA_numero_indice_mensal_2014_2025.csv` | IBGE, IPCA historical series | Monthly consumer price index used to express values in December 2025 reais |

`tabnet_query.py` is the helper used to send the queries to TabNet and save the exported tables.

## How to run

Requires Python 3.11 or later.

```bash
pip install -r requirements.txt
bash run_all.sh
```

All scripts run from the repository root and write their results to the root folder and to `figures/`.

## What each script produces

| Script | Output | Manuscript item |
|---|---|---|
| `analise_artigo1_2025.py` | `serie_mensal_regiao.csv`, `taxas_anuais_regiao.csv`, `tabela3_obs_esp.csv`, `segmentada.csv`, `taxas_J35_idade.csv`, `fig1_dados.csv`, `resultados.json` | Annual trends (Prais-Winsten), interrupted time series (observed/expected), segmented regression, period comparisons, J35 rates by age |
| `tabela1.py` | `tabela1.csv` | Table 1 (admissions, rates, inflation-adjusted cost, length of stay) |
| `sensibilidade.py` | `sensibilidade.csv`, `diagnostico_residuos.csv` | Supplementary Table S1 and residual diagnostics |
| `controles.py` | `controles.csv` | Supplementary Table S2 (control procedures) |
| `textos.py` | `tabelas_md.txt` | Formatted tables used in the text |
| `figuras_iaorl_en.py` | `figures/Figure1–3.png` (and `.tif`) | Figures 1–3 |

## Methods in brief

- **Annual trends:** Prais-Winsten regression on log10 rates; annual percent change = (10^b − 1) × 100.
- **Pandemic impact:** interrupted time series. A Poisson model with a linear trend, two pairs of Fourier terms for seasonality and a log-population offset is fitted to January 2014–February 2020 and projected forward. Confidence intervals use Newey-West standard errors (12 lags) and 5,000 multivariate normal simulations.
- **Sensitivity analyses:** negative binomial model, no trend, reference period starting in 2015, and alternative population denominators.
- **Control series:** the same model applied to cholecystectomy and inguinal hernioplasty.

Random seeds are fixed, so repeated runs give identical results.

## Ethics

The study used only public, aggregated and anonymous data. Under Brazilian National Health Council Resolution 510/2016 it did not require ethics committee review.

## License

Code: MIT License (see `LICENSE`). Data: public data from DATASUS and IBGE, redistributed unchanged.
