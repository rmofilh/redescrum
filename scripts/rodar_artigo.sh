#!/usr/bin/env bash
# Reproduz todos os resultados do artigo a partir dos CSVs exportados do TAWOS (data/raw/csv/), sem MySQL.
# Para gerar data/raw/csv/ a partir do dump, ver README. Tempo total: cerca de 2 h em 2 núcleos.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
export PY
$PY -m src.data.sprints_reconstruidas   # compromisso, escopo e entrega por Sprint -> data/interim/
$PY -m src.features.construir_base      # variáveis em k = 0,3/0,5/0,7 -> data/processed/base_modelagem.csv
$PY -m src.artigo.derivados             # Monte Carlo e curva do burndown -> data/processed/
$PY -m src.artigo.descritivos           # números das Seções 3.2-3.3 -> reports/artigo/descritivos.csv
$PY -m src.artigo.avaliacao             # 7 modelos x 7 execuções -> reports/artigo/predicoes.csv
$PY -m src.artigo.metricas              # métricas e IC por reamostragem de projetos
$PY -m src.artigo.analises_extras       # Sprints já decididas, cortes do calibrado, prevalência no tempo
$PY -m src.artigo.avaliacao --grade-estendida   # análise suplementar (Tabela A6)
$PY -m src.artigo.metricas --grade-estendida
$PY -m src.artigo.folhas_gb             # análise suplementar (Tabela A5)
scripts/rodar_q3.sh                     # RQ3, a partir dos CSVs versionados (SKIP_SQL=1 por padrão)
$PY -m src.artigo.figuras               # reports/artigo/figuras/ (inglês)
$PY -m src.artigo.figuras_pt            # versões em português (sufixo _pt)
