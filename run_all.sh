#!/usr/bin/env bash
# Reproduces every table, figure and number in the manuscript.
# Run from the repository root: bash run_all.sh
set -e
python analise_artigo1_2025.py   # monthly series, ITS, segmented regression, Prais-Winsten, age rates
python tabela1.py                # Table 1 (admissions, rates, cost, length of stay)
python sensibilidade.py          # Supplementary Table S1 + residual diagnostics
python controles.py              # Supplementary Table S2 (control procedures)
python textos.py                 # formatted tables used in the text
python figuras_iaorl_en.py       # Figures 1-3 (PNG and TIFF, 300 dpi)
