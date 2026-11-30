# Do Learned Models Beat the Burndown? — replication package

Code and data to reproduce every number, table and figure of the paper *Do Learned Models Beat the Burndown? An Empirical Comparison of Early Sprint-Outcome Prediction on Open-Source Agile Projects*.

**Question.** When 30%, 50% or 70% of a Sprint's time has elapsed, can we predict whether the team will deliver at least 80% of the story points it committed to at the start? And do learned models (logistic regression, MLP, gradient boosting, an MLP over the burndown curve) predict this better than the burndown itself?

**Data.** TAWOS v1.1 (Tawosi et al., MSR 2022; DOI [10.5522/04/21308124](https://doi.org/10.5522/04/21308124)), Apache License 2.0. The SQL query results the analysis needs are versioned in `data/raw/csv/` (≈ 57 MB), so the full analysis runs without the 4.3 GB dump or a database server.

## Environment

The results in `reports/artigo/` were produced with Python 3.13 and the versions pinned in `requirements.txt` (pandas 2.3.3, NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2, matplotlib 3.10.9, statsmodels 0.15.0).

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
# or: uv venv .venv --python 3.13 && uv pip install -p .venv -r requirements.txt
```

Every step uses fixed random seeds. Exact reproduction requires the pinned versions: other scikit-learn versions can split the inner cross-validation folds differently and change the chosen hyperparameters.

## Reproducing the paper (from the versioned CSVs)

Run everything from the repository root:

```bash
scripts/rodar_artigo.sh        # about 2 h on 2 cores
```

The script runs, in order:

| Step | Module | Output |
|---|---|---|
| Sprint reconstruction (commitment, scope changes, delivery) | `src.data.sprints_reconstruidas` | `data/interim/` (not versioned) |
| Features at k = 0.3 / 0.5 / 0.7 and labels | `src.features.construir_base` | `data/processed/base_modelagem.csv`, `base_filtros.csv` |
| Monte Carlo simulation and burndown curves | `src.artigo.derivados` | `data/processed/monte_carlo.csv`, `curvas.csv` |
| Descriptive numbers of Sections 3.2–3.3 (TAWOS size, `Sprint_ID` field, story-point correction, delivery rule) | `src.artigo.descritivos` | `reports/artigo/descritivos.csv` |
| 7 models × 2 evaluation splits × sensitivity scenarios | `src.artigo.avaliacao` | `reports/artigo/predicoes.csv`, `parametros_por_dobra.csv` |
| Metrics and project-cluster bootstrap intervals | `src.artigo.metricas` | `reports/artigo/metricas.csv`, `diferencas.csv`, `por_projeto.csv`, `calibracao.csv` |
| Sprints already decided at k, calibrated-burndown cutoffs, fulfilment rate over time, positives per project | `src.artigo.analises_extras` | `reports/artigo/*_sem_decididas.csv`, `decididas.csv`, `cortes_calibrado.csv`, `prevalencia_tempo.csv`, `positivas_por_projeto.csv` |
| Supplementary: extended hyperparameter grid | `src.artigo.avaliacao --grade-estendida`, `src.artigo.metricas --grade-estendida` | `reports/artigo/*_grade_estendida.csv` |
| Supplementary: minimum leaf size in gradient boosting | `src.artigo.folhas_gb` | `reports/artigo/*_folhas_gb.csv` |
| RQ3 (variables beyond the burndown) | `scripts/rodar_q3.sh` | see below |
| Figures | `src.artigo.figuras` (`src.artigo.figuras_pt` for the Portuguese draft) | `reports/artigo/figuras/fig_diferencas.png`, `fig_calibracao.png` (`*_pt.png`) |

`python -m src.artigo.resumo` prints the main result tables in Markdown.

### Variables beyond the burndown (RQ3)

`scripts/rodar_q3.sh` (called by `rodar_artigo.sh`) starts from the versioned `data/raw/csv/12–17` and runs: variable construction (`src.artigo.variaveis_q3` → `data/processed/variaveis_q3.csv`), the incremental screening (`src.artigo.triagem_q3` → `reports/artigo/q3_triagem.csv`), the re-evaluation of the learned models with the approved variables (`src.artigo.avaliacao --q3`, `src.artigo.metricas --q3` → `reports/artigo/*_q3.csv`) and the report (`src.artigo.relatorio_q3` → `reports/artigo/q3_notas.md`, `diferencas_q3_pareadas.csv`). With `SKIP_SQL=0`, it first re-exports queries 12–17 from the TAWOS database (`src.artigo.extrair_q3`).

### Where each result comes from

| In the paper | File | Filter |
|---|---|---|
| Sections 3.2–3.3 (data description) | `reports/artigo/descritivos.csv`, `data/processed/base_filtros.csv` | — |
| Performance tables (new-team and team-with-history splits) | `reports/artigo/metricas.csv` | `cenario == "principal"`, by `divisao` and `k` |
| Differences to the calibrated burndown (Figure 1) | `reports/artigo/diferencas.csv` | `cenario == "principal"`, `metrica` in `auc`, `pr_auc` |
| Within-project ROC-AUC | `reports/artigo/metricas.csv`, `diferencas.csv` | column / `metrica` `auc_dentro` |
| Sensitivity analyses (L = 0.7, L = 0.6, item counts, item counts on the same Sprints, without project DM) | `reports/artigo/diferencas.csv` | `cenario` in `L70`, `L60`, `itens`, `itens_mesmas`, `sem_DM`; models other than `burndown_ideal` |
| Learned cutoffs of the calibrated burndown | `reports/artigo/cortes_calibrado.csv` | — |
| Sprints already decided at k | `reports/artigo/decididas.csv`, `*_sem_decididas.csv` | — |
| Extended grid | `reports/artigo/diferencas_grade_estendida.csv` | — |
| Minimum leaf size in gradient boosting | `reports/artigo/diferencas_folhas_gb.csv` | models `gb_folha20`…`gb_folha200` |
| Per-project results | `reports/artigo/por_projeto.csv` | — |
| Reliability diagram (Figure 2) | `reports/artigo/calibracao.csv` | `k == 0.5` |
| Chosen hyperparameters per fold | `reports/artigo/parametros_por_dobra*.csv` | — |
| RQ3 screening | `reports/artigo/q3_triagem.csv` | `p_wald_agrupado`, `passa` |
| RQ3 re-evaluation: vs. calibrated burndown / with vs. without the new variable | `reports/artigo/diferencas_q3.csv` / `diferencas_q3_pareadas.csv` | models with suffix `_q3` |

## Full reproduction (from the TAWOS dump)

Only needed to regenerate `data/raw/csv/` from the original database.

1. Download the dump (file `TAWOS.sql.zip`, 637,550,449 bytes, MD5 `e9c5ecc7649d55f0cf2fb4efb5664494`):

   ```bash
   mkdir -p data/raw/dump
   curl -L -o data/raw/dump/TAWOS.sql.zip https://ndownloader.figshare.com/files/37806375
   unzip data/raw/dump/TAWOS.sql.zip -d data/raw/dump/      # TAWOS.sql, 4.3 GB
   ```

2. Start MySQL 8 and import the dump. Either way the server listens on `127.0.0.1:3307`, user/password `tawos`/`tawos`, database `TAWOS` (override with `TAWOS_DB_URL`, default `mysql+pymysql://tawos:tawos@127.0.0.1:3307/TAWOS`). Install the extra packages first: `.venv/bin/pip install -r requirements-sql.txt`.

   **Option A — Docker.**

   ```bash
   docker compose up -d
   docker exec -i tawos-mysql mysql -utawos -ptawos TAWOS < data/raw/dump/TAWOS.sql
   ```

   **Option B — without root.** Installs the official MySQL 8.0.22 (the dump's version) under `~/.local/opt`.

   ```bash
   scripts/mysql_local.sh install && scripts/mysql_local.sh init && scripts/mysql_local.sh start
   scripts/mysql_local.sh client --max_allowed_packet=1G TAWOS < data/raw/dump/TAWOS.sql
   ```

3. Export the query results and run the paper pipeline:

   ```bash
   .venv/bin/python -m src.data.db     # runs sql/01–11 -> data/raw/csv/
   scripts/rodar_artigo.sh             # whole paper, including RQ3 from the versioned CSVs
   SKIP_SQL=0 scripts/rodar_q3.sh      # optional: re-exports sql/12–17 (needs an auxiliary table the script creates)
   scripts/mysql_local.sh stop         # option B only
   ```

## Repository layout

```
sql/                  versioned queries (00 = official TAWOS schema; 01–11 = extraction; 12–17 = RQ3)
data/raw/csv/         query results (versioned; the starting point of the analysis)
data/processed/       derived tables (modelling base, Monte Carlo, curves, RQ3 variables)
src/data/             db.py (query export), carregar.py, reconstrucao.py (Sprint membership from the
                      changelog, status, resolutions and story points over time), sprints_reconstruidas.py
src/features/         construir_base.py (features per Sprint × k, labels, filters)
src/artigo/           derivados.py, descritivos.py, avaliacao.py, metricas.py, analises_extras.py,
                      folhas_gb.py, figuras.py, figuras_pt.py, resumo.py;
                      RQ3: extrair_q3.py, variaveis_q3.py, triagem_q3.py, relatorio_q3.py
scripts/              rodar_artigo.sh (whole paper), rodar_q3.sh (RQ3), mysql_local.sh
reports/artigo/       all results of the paper (CSVs, figures)
artigo/referencias.bib  references of the paper
docs/historico/       working documents of the earlier phases (decision logs, data-viability study, RQ3
                      specification). Kept as a record; some numbers in them predate the final analysis.
docker-compose.yml    MySQL 8.0.22 container (option A)
```

Identifiers and comments in the code are in Portuguese. Key terms: *Sprint comprometida* = committed scope at Sprint start; *concluído* = closed; *entregue* = delivered (closed with a delivery resolution while still in the Sprint); *folga* = slack (% delivered − % elapsed); *equipe nova* = new-team split (leave one project out); *equipe com histórico* = team-with-history split (temporal); *cenário* = scenario; *dobra* = fold.

Decision logs in `docs/historico/` record which processing choices were proposed by the AI assistant (Claude, Anthropic) used during the study and adopted by the authors.

## Citation

Authors: Ricardo Moreira Filho, Marcelo Corrêa Mussel, Lázaro Eduardo da Silva.

Paper: *to be added after acceptance.* Replication package: Zenodo, https://doi.org/10.5281/zenodo.24665523 (v1.0.1; later versions are listed on the same Zenodo page).

If you use the data, please also cite TAWOS:

> Tawosi, V., Al-Subaihin, A., Moussa, R., Sarro, F. (2022). A Versatile Dataset of Agile Open Source Software Projects. In *Proceedings of the 19th International Conference on Mining Software Repositories (MSR)*, pp. 707–711. ACM. https://doi.org/10.1145/3524842.3528029

## License

The code is released under the MIT License (see `LICENSE`). The files in `data/` are query extracts and derived tables of TAWOS v1.1 (Tawosi et al., 2022), modified by the authors; they remain under the Apache License 2.0 (see `data/LICENSE`).
