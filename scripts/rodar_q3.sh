#!/usr/bin/env bash
# Pergunta 3 do artigo (docs/historico/especificacao_q3_claude_code.md). Por padrão parte dos CSVs versionados
# data/raw/csv/12–17; com SKIP_SQL=0 reexporta essas consultas do TAWOS no MySQL (ver README).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
SKIP_SQL=${SKIP_SQL:-1}; [ "$SKIP_SQL" = 1 ] || $PY -m src.artigo.extrair_q3   # sql/12–17 -> data/raw/csv/
[ -f data/interim/itens_sprint.csv ] || $PY -m src.data.sprints_reconstruidas   # data/interim/ não é versionado
$PY -m src.artigo.variaveis_q3          # data/processed/variaveis_q3.csv
$PY -m src.artigo.triagem_q3            # reports/artigo/q3_triagem.csv
$PY -m src.artigo.avaliacao --q3        # reports/artigo/predicoes_q3.csv (~25 min)
$PY -m src.artigo.metricas --q3         # metricas_q3.csv, diferencas_q3.csv
$PY -m src.artigo.relatorio_q3          # diferencas_q3_pareadas.csv, q3_notas.md
