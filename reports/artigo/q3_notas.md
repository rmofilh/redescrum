# Pergunta 3: variáveis além do burndown

> Gerado por `src/artigo/relatorio_q3.py` a partir dos CSVs de `reports/artigo/` e `data/`; os números vêm dos CSVs, exceto as contagens de consultas feitas diretamente no MySQL (seção 3), registradas à mão.
> Especificação: `docs/historico/especificacao_q3_claude_code.md`. Decisões: `docs/historico/base_decisoes_artigo.md` (A8, A9).
> Reprodução: `scripts/rodar_q3.sh` (a partir dos CSVs versionados) ou `SKIP_SQL=0 scripts/rodar_q3.sh` (com o dump no MySQL).

## 1. Resumo

- Lista fechada de 4 variáveis, todas construídas. Nenhuma foi acrescentada nem redefinida depois de ver resultados.
- **Aprovadas na triagem** (p < 0,05 com erros agrupados por projeto em ≥ 2 dos 3 valores de k): `historico_cumprimento`.
- **Reprovadas:** `comentarios_recentes_rel`, `trocas_responsavel_rel`, `dependencias_abertas_rel`.
- A reavaliação (seção 6) compara cada modelo aprendido com e sem as variáveis aprovadas, contra o burndown calibrado e diretamente (pareado).

## 2. O que foi extraído

Dump TAWOS v1.1 baixado de novo do Figshare (`TAWOS.sql.zip`, MD5 `e9c5ecc7649d55f0cf2fb4efb5664494`, igual ao do README) e importado no MySQL 8.0.22 local (`scripts/mysql_local.sh`). As consultas filtram as issues de `data/interim/itens_sprint.csv` por meio da tabela auxiliar `q3_issues` (2027 Sprints da base; 46.080 issues), criada por `src/artigo/extrair_q3.py`, que exporta os CSVs com `src/data/db.py`.

| Consulta | Conteúdo | Linhas | Issues |
|---|---|---|---|
| `sql/12_comentarios.sql` | datas dos comentários | 187.302 | 35.737 |
| `sql/13_changelog_assignee.sql` | mudanças de assignee | 54.314 | 28.095 |
| `sql/14_issue_links.sql` | ligações (estado final, sem data) | 32.651 | 16.981 |
| `sql/15_changelog_links.sql` | Change_Log com Field = 'Link' (adição/remoção datada) | 50.155 | 21.729 |
| `sql/16_issues_alvo.sql` | issues alvo de ligações de bloqueio | 4.329 | 4.329 |
| `sql/17_changelog_status_alvo.sql` | transições de status das issues alvo | 26.430 | 4.137 |

As consultas 16 e 17 não estavam na especificação. Elas foram necessárias para cumprir a definição de `dependencias_abertas_rel`: a maioria das issues alvo de bloqueio fica fora das Sprints e não está em `08_issues_sprint.csv`/`09_changelog_status.csv`. Sem elas, `LinhaDoTempo` não saberia se o alvo estava concluído em t_k. Têm o mesmo formato de 08 e 09, e `LinhaDoTempo` é reaproveitada sem mudança.

## 3. Decisão sobre as dependências

Verificação pedida (`SELECT Field, COUNT(*) FROM Change_Log WHERE Field LIKE '%ink%' GROUP BY Field`): o `Change_Log` registra ligações em `Field = 'Link'` (448.089 linhas na base toda). Na adição, `To_Value` traz a chave da issue alvo e `To_String` o texto ("This issue is blocked by MESOS-10162"); na remoção, `From_Value` traz a chave. **Decisão: a variável foi construída**, datando cada ligação pelo `Change_Log`.

- Ligações que partem das issues da base: 32.651; de bloqueio: 6.282 (nomes no Jira: Blocks 3.872, Blockers 1.433, Blocker 737, Block 240).
- Com data no `Change_Log` da issue de origem: 6.200 (98,7%). As 82 sem registro não são datáveis e **não contam** (contá-las exigiria supor uma data).
- Tipo de bloqueio identificado pela descrição (`blocks` / `is blocked by`), porque o nome varia entre projetos (Blocks, Blockers, Blocker, Block). Ficam fora o tipo `Blocked`/`Blocked` (20 linhas na base toda, sem direção) e tipos de dependência que não são bloqueio (`Depends`, `Dependency`, Gantt).
- A ligação conta em t_k se o último evento do `Change_Log` para aquela chave com data ≤ t_k for uma adição (cobre ligações removidas e recriadas). Partimos do estado final de `Issue_Link`, como pede a especificação; ligações criadas e removidas antes do fim não aparecem em `Issue_Link` e não são consideradas.

## 4. Definições operacionais

Todas com eventos de data ≤ t_k, t_k = início + k·(fim − início). Itens já concluídos no início ficam fora (como em `construir_base.py`); o denominador é o nº de itens comprometidos.

| Variável | Como foi calculada |
|---|---|
| `comentarios_recentes_rel` | comentários com data em (t_k − 2 dias, t_k] em itens da Sprint abertos em t_k: comprometidos não removidos e adicionados até t_k não removidos, ainda não concluídos em t_k |
| `trocas_responsavel_rel` | linhas do `Change_Log` com `Field = 'assignee'` e data em (início, t_k] nos itens comprometidos (inclui a primeira atribuição, de vazio para alguém) |
| `dependencias_abertas_rel` | itens comprometidos não removidos e não concluídos em t_k com ≥ 1 ligação de bloqueio, existente em t_k, com issue que não estava na Sprint em t_k e cujo status em t_k não era de conclusão (`LinhaDoTempo.concluido_em`) |
| `historico_cumprimento` | fração das até 3 Sprints anteriores do mesmo projeto, encerradas até o início (mesma janela do Monte Carlo, `derivados.historico_anterior`), com fração concluída ≥ 0,8 (`frac_sp` na unidade SP, `frac_itens` na unidade itens). Sprints da janela sem fração definida (sem SP comprometidos) ficam fora do denominador; sem nenhuma, a variável fica ausente |

Na unidade SP (k = 0,5), nº de Sprints anteriores com fração definida: 0 → 22, 1 → 88, 2 → 307, 3 → 742.

Conferência manual (Sprint 438, MESOS, k = 0,5): mudanças de responsável e ligações de bloqueio conferidas contra consultas diretas no MySQL; das 16 ligações de bloqueio dos itens comprometidos, só uma atende a todas as condições (existe em t_k, alvo fora da Sprint e aberto), e a variável vale 1/34.

### Descritivas (`data/processed/variaveis_q3.csv`)

| Unidade | k | Variável | Média | Mediana | % > 0 | Ausentes |
|---|---|---|---|---|---|---|
| itens | 0.3 | `comentarios_recentes_rel` | 0.185 | 0.020 | 51% | 0 |
| itens | 0.3 | `trocas_responsavel_rel` | 0.243 | 0.053 | 55% | 0 |
| itens | 0.3 | `dependencias_abertas_rel` | 0.023 | 0.000 | 22% | 0 |
| itens | 0.3 | `historico_cumprimento` | 0.111 | 0.000 | 22% | 53 |
| itens | 0.5 | `comentarios_recentes_rel` | 0.157 | 0.000 | 46% | 0 |
| itens | 0.5 | `trocas_responsavel_rel` | 0.304 | 0.087 | 61% | 0 |
| itens | 0.5 | `dependencias_abertas_rel` | 0.022 | 0.000 | 21% | 0 |
| itens | 0.5 | `historico_cumprimento` | 0.111 | 0.000 | 22% | 53 |
| itens | 0.7 | `comentarios_recentes_rel` | 0.152 | 0.000 | 47% | 0 |
| itens | 0.7 | `trocas_responsavel_rel` | 0.373 | 0.125 | 65% | 0 |
| itens | 0.7 | `dependencias_abertas_rel` | 0.021 | 0.000 | 21% | 0 |
| itens | 0.7 | `historico_cumprimento` | 0.111 | 0.000 | 22% | 53 |
| sp | 0.3 | `comentarios_recentes_rel` | 0.186 | 0.034 | 54% | 0 |
| sp | 0.3 | `trocas_responsavel_rel` | 0.161 | 0.000 | 50% | 0 |
| sp | 0.3 | `dependencias_abertas_rel` | 0.028 | 0.000 | 27% | 0 |
| sp | 0.3 | `historico_cumprimento` | 0.111 | 0.000 | 23% | 22 |
| sp | 0.5 | `comentarios_recentes_rel` | 0.158 | 0.000 | 48% | 0 |
| sp | 0.5 | `trocas_responsavel_rel` | 0.206 | 0.045 | 56% | 0 |
| sp | 0.5 | `dependencias_abertas_rel` | 0.028 | 0.000 | 27% | 0 |
| sp | 0.5 | `historico_cumprimento` | 0.111 | 0.000 | 23% | 22 |
| sp | 0.7 | `comentarios_recentes_rel` | 0.165 | 0.019 | 51% | 0 |
| sp | 0.7 | `trocas_responsavel_rel` | 0.245 | 0.071 | 61% | 0 |
| sp | 0.7 | `dependencias_abertas_rel` | 0.025 | 0.000 | 26% | 0 |
| sp | 0.7 | `historico_cumprimento` | 0.111 | 0.000 | 23% | 22 |

## 5. Triagem (teste incremental)

Cenário principal (SP, L = 0,8), 1.159 Sprints, 33 projetos, separadamente em cada k. M0: `y ~ pct_concluido`; M1: `y ~ pct_concluido + variável` (regressão logística, variável na escala original). p (LR): razão de verossimilhança, 1 g.l., supõe Sprints independentes. p (Wald agrupado): coeficiente da variável em M1 com erros agrupados por projeto (`statsmodels`, `cov_type="cluster"`). Para `historico_cumprimento`, M0 e M1 usam as mesmas Sprints (casos completos: 1.137). AUC na amostra (sem validação), só como referência de tamanho de efeito. Critério declarado: passa se p (Wald agrupado) < 0,05 em ≥ 2 dos 3 k. Arquivo: `reports/artigo/q3_triagem.csv`.

| Variável | k | n | coef. | EP agrupado | p (LR) | p (Wald agrupado) | AUC sem → com | Passa |
|---|---|---|---|---|---|---|---|---|
| `comentarios_recentes_rel` | 0.3 | 1159 | +0.367 | 0.286 | 0.198 | 0.199 | 0.773 → 0.775 | não |
| `comentarios_recentes_rel` | 0.5 | 1159 | +0.079 | 0.139 | 0.765 | 0.570 | 0.855 → 0.855 | não |
| `comentarios_recentes_rel` | 0.7 | 1159 | +0.490 | 0.253 | 0.189 | 0.053 | 0.907 → 0.909 | não |
| `trocas_responsavel_rel` | 0.3 | 1159 | +0.546 | 0.330 | 0.012 | 0.098 | 0.773 → 0.789 | não |
| `trocas_responsavel_rel` | 0.5 | 1159 | +0.441 | 0.240 | 0.034 | 0.066 | 0.855 → 0.861 | não |
| `trocas_responsavel_rel` | 0.7 | 1159 | +0.192 | 0.278 | 0.299 | 0.490 | 0.907 → 0.909 | não |
| `dependencias_abertas_rel` | 0.3 | 1159 | -11.685 | 4.747 | 0.001 | 0.014 | 0.773 → 0.792 | não |
| `dependencias_abertas_rel` | 0.5 | 1159 | -8.295 | 4.627 | 0.031 | 0.073 | 0.855 → 0.860 | não |
| `dependencias_abertas_rel` | 0.7 | 1159 | -1.551 | 3.029 | 0.694 | 0.608 | 0.907 → 0.907 | não |
| `historico_cumprimento` | 0.3 | 1137 | +1.978 | 0.370 | 2.28e-06 | 8.86e-08 | 0.773 → 0.813 | sim |
| `historico_cumprimento` | 0.5 | 1137 | +1.447 | 0.364 | 0.001 | 6.92e-05 | 0.852 → 0.870 | sim |
| `historico_cumprimento` | 0.7 | 1137 | +1.139 | 0.435 | 0.019 | 0.009 | 0.905 → 0.908 | sim |

Leitura: `dependencias_abertas_rel` (k = 0,5); `trocas_responsavel_rel` (k = 0,3, 0,5) têm p < 0,05 no teste ingênuo, mas não com erros agrupados por projeto: o efeito aparente vem de diferenças entre projetos, não de informação nova sobre a Sprint.

## 6. Reavaliação com as variáveis aprovadas

Conjunto novo = `TABULAR` + `historico_cumprimento` (`avaliacao.tabular_q3`; `TABULAR` não mudou). Mesmos modelos aprendidos, grades, sementes, cortes de decisão e divisões da rodada principal; sem rebalanceamento. As ausências (Sprints sem anteriores) são tratadas pelo mesmo pré-processamento (mediana + indicador). Arquivos: `predicoes_q3.csv`, `parametros_por_dobra_q3.csv`, `metricas_q3.csv`, `diferencas_q3.csv`, `diferencas_q3_pareadas.csv`.

Os modelos sem as variáveis novas foram rodados de novo no mesmo arquivo, para que a comparação use as mesmas Sprints e os mesmos sorteios. Conferência: 31.302 predições coincidem com `reports/artigo/predicoes.csv` (maior diferença absoluta no escore: 0.0e+00).

▲/▼: intervalo de 95% (reamostragem de projetos, 2.000 sorteios) acima/abaixo de zero.

### Equipe nova (StratifiedGroupKFold por projeto)

**Diferença de ROC-AUC para o burndown calibrado**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | +0.008 [-0.021; +0.028] | +0.009 [-0.023; +0.031] | -0.008 [-0.029; +0.008] |
| Regressão logística + Q3 | +0.041 [-0.002; +0.070] | +0.026 [-0.015; +0.059] | -0.003 [-0.023; +0.010] |
| MLP | -0.002 [-0.039; +0.036] | -0.022 [-0.052; +0.002] | -0.016 [-0.037; -0.001] ▼ |
| MLP + Q3 | +0.011 [-0.055; +0.060] | +0.000 [-0.062; +0.044] | -0.026 [-0.068; -0.003] ▼ |
| Gradient Boosting | -0.011 [-0.042; +0.025] | -0.021 [-0.057; +0.004] | -0.020 [-0.045; -0.002] ▼ |
| Gradient Boosting + Q3 | +0.011 [-0.023; +0.055] | -0.014 [-0.057; +0.015] | -0.021 [-0.055; +0.001] |
| MLP + curva | +0.008 [-0.023; +0.031] | -0.011 [-0.067; +0.022] | -0.021 [-0.067; +0.010] |
| MLP + curva + Q3 | +0.014 [-0.055; +0.067] | -0.007 [-0.093; +0.046] | -0.028 [-0.100; +0.010] |

**Diferença de PR-AUC para o burndown calibrado**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | -0.009 [-0.040; +0.029] | -0.028 [-0.053; -0.003] ▼ | -0.017 [-0.040; +0.005] |
| Regressão logística + Q3 | +0.018 [-0.025; +0.057] | -0.015 [-0.055; +0.013] | -0.015 [-0.053; +0.014] |
| MLP | -0.030 [-0.059; +0.016] | -0.030 [-0.068; -0.000] ▼ | -0.013 [-0.030; +0.003] |
| MLP + Q3 | -0.050 [-0.085; -0.010] ▼ | -0.046 [-0.112; -0.006] ▼ | -0.050 [-0.126; -0.010] ▼ |
| Gradient Boosting | -0.028 [-0.045; +0.006] | -0.027 [-0.053; +0.004] | -0.031 [-0.056; -0.010] ▼ |
| Gradient Boosting + Q3 | -0.007 [-0.028; +0.024] | -0.029 [-0.059; -0.003] ▼ | -0.033 [-0.073; -0.004] ▼ |
| MLP + curva | -0.036 [-0.060; -0.011] ▼ | -0.045 [-0.097; +0.004] | -0.057 [-0.105; -0.018] ▼ |
| MLP + curva + Q3 | -0.014 [-0.078; +0.029] | -0.032 [-0.100; +0.010] | -0.056 [-0.094; -0.025] ▼ |

**Efeito direto das variáveis novas: mesmo modelo, sem → com (ROC-AUC); diferença [IC 95%]**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | 0.753 → 0.785; +0.032 [-0.001; +0.058] | 0.846 → 0.863; +0.016 [-0.001; +0.034] | 0.893 → 0.898; +0.005 [-0.007; +0.012] |
| MLP | 0.742 → 0.756; +0.013 [-0.058; +0.057] | 0.816 → 0.837; +0.022 [-0.029; +0.067] | 0.885 → 0.875; -0.010 [-0.042; +0.005] |
| Gradient Boosting | 0.733 → 0.755; +0.023 [-0.004; +0.047] | 0.816 → 0.823; +0.007 [-0.013; +0.022] | 0.881 → 0.880; -0.001 [-0.017; +0.008] |
| MLP + curva | 0.753 → 0.758; +0.005 [-0.043; +0.047] | 0.826 → 0.830; +0.005 [-0.033; +0.037] | 0.880 → 0.874; -0.006 [-0.036; +0.012] |

**Idem, PR-AUC**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | 0.386 → 0.413; +0.027 [-0.013; +0.052] | 0.490 → 0.504; +0.014 [-0.031; +0.035] | 0.619 → 0.621; +0.002 [-0.046; +0.030] |
| MLP | 0.365 → 0.345; -0.021 [-0.068; +0.015] | 0.489 → 0.473; -0.016 [-0.071; +0.015] | 0.623 → 0.586; -0.037 [-0.110; -0.002] ▼ |
| Gradient Boosting | 0.367 → 0.388; +0.021 [+0.000; +0.037] ▲ | 0.492 → 0.490; -0.002 [-0.021; +0.012] | 0.605 → 0.603; -0.002 [-0.025; +0.016] |
| MLP + curva | 0.359 → 0.381; +0.022 [-0.032; +0.059] | 0.474 → 0.486; +0.012 [-0.037; +0.044] | 0.579 → 0.580; +0.001 [-0.040; +0.029] |

### Equipe com histórico (5 cortes no tempo)

**Diferença de ROC-AUC para o burndown calibrado**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | +0.061 [-0.003; +0.184] | +0.016 [-0.010; +0.045] | +0.008 [-0.004; +0.031] |
| Regressão logística + Q3 | +0.102 [+0.025; +0.244] ▲ | +0.052 [-0.008; +0.132] | +0.002 [-0.013; +0.017] |
| MLP | +0.066 [-0.025; +0.214] | -0.018 [-0.092; +0.020] | -0.010 [-0.060; +0.007] |
| MLP + Q3 | +0.090 [-0.004; +0.252] | +0.016 [-0.082; +0.106] | -0.029 [-0.099; -0.005] ▼ |
| Gradient Boosting | +0.064 [-0.024; +0.205] | -0.005 [-0.062; +0.036] | -0.034 [-0.100; +0.003] |
| Gradient Boosting + Q3 | +0.087 [-0.004; +0.249] | +0.036 [-0.053; +0.125] | -0.037 [-0.107; +0.000] |
| MLP + curva | +0.032 [-0.041; +0.125] | -0.027 [-0.082; +0.001] | -0.025 [-0.056; -0.004] ▼ |
| MLP + curva + Q3 | +0.082 [-0.008; +0.241] | +0.012 [-0.078; +0.106] | -0.033 [-0.061; -0.018] ▼ |

**Diferença de PR-AUC para o burndown calibrado**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | +0.036 [-0.012; +0.059] | +0.015 [-0.013; +0.030] | +0.003 [-0.045; +0.073] |
| Regressão logística + Q3 | +0.047 [-0.015; +0.079] | +0.014 [-0.012; +0.038] | +0.016 [-0.027; +0.110] |
| MLP | +0.017 [-0.011; +0.044] | -0.020 [-0.046; +0.012] | +0.008 [-0.029; +0.092] |
| MLP + Q3 | -0.001 [-0.031; +0.038] | -0.034 [-0.074; +0.003] | -0.060 [-0.163; +0.002] |
| Gradient Boosting | +0.018 [-0.028; +0.048] | -0.036 [-0.081; +0.069] | -0.034 [-0.087; +0.067] |
| Gradient Boosting + Q3 | +0.015 [-0.026; +0.035] | -0.040 [-0.086; +0.068] | -0.047 [-0.093; +0.058] |
| MLP + curva | -0.054 [-0.110; +0.026] | -0.072 [-0.115; -0.026] ▼ | -0.137 [-0.218; +0.005] |
| MLP + curva + Q3 | +0.025 [-0.029; +0.055] | -0.012 [-0.077; +0.023] | -0.146 [-0.240; +0.010] |

**Efeito direto das variáveis novas: mesmo modelo, sem → com (ROC-AUC); diferença [IC 95%]**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | 0.711 → 0.752; +0.041 [-0.024; +0.110] | 0.812 → 0.848; +0.036 [-0.013; +0.105] | 0.913 → 0.906; -0.006 [-0.018; +0.001] |
| MLP | 0.716 → 0.740; +0.024 [-0.092; +0.141] | 0.779 → 0.813; +0.034 [-0.032; +0.129] | 0.894 → 0.875; -0.019 [-0.053; -0.001] ▼ |
| Gradient Boosting | 0.714 → 0.738; +0.024 [-0.027; +0.110] | 0.791 → 0.832; +0.041 [-0.005; +0.114] | 0.871 → 0.868; -0.003 [-0.029; +0.018] |
| MLP + curva | 0.682 → 0.732; +0.050 [-0.004; +0.156] | 0.770 → 0.809; +0.039 [-0.015; +0.139] | 0.879 → 0.871; -0.008 [-0.037; +0.012] |

**Idem, PR-AUC**

| Modelo | k = 0,3 | k = 0,5 | k = 0,7 |
|---|---|---|---|
| Regressão logística | 0.300 → 0.311; +0.011 [-0.008; +0.031] | 0.347 → 0.345; -0.001 [-0.020; +0.035] | 0.591 → 0.604; +0.013 [-0.028; +0.078] |
| MLP | 0.281 → 0.263; -0.017 [-0.044; +0.024] | 0.312 → 0.298; -0.014 [-0.050; +0.019] | 0.596 → 0.529; -0.068 [-0.194; -0.009] ▼ |
| Gradient Boosting | 0.282 → 0.279; -0.003 [-0.021; +0.015] | 0.296 → 0.292; -0.004 [-0.019; +0.012] | 0.554 → 0.541; -0.013 [-0.035; +0.040] |
| MLP + curva | 0.211 → 0.289; +0.078 [-0.025; +0.126] | 0.259 → 0.320; +0.060 [-0.010; +0.113] | 0.452 → 0.442; -0.010 [-0.081; +0.063] |

### Parâmetros escolhidos no treino (com as variáveis novas)

| Divisão | Modelo | Escolhas nas 5 dobras |
|---|---|---|
| equipe_com_historico | gradient_boosting_q3 | {'m__learning_rate': 0.05, 'm__max_depth': 2, 'm__max_iter': 100} ×5 |
| equipe_com_historico | mlp_curva_q3 | {'m__alpha': 0.1, 'm__hidden_layer_sizes': (5,)} ×4; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (10,)} ×1 |
| equipe_com_historico | mlp_q3 | {'m__alpha': 0.1, 'm__hidden_layer_sizes': (5,)} ×2; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (10,)} ×2; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (15,)} ×1 |
| equipe_com_historico | reg_logistica_q3 | {'m__C': 0.1} ×5 |
| equipe_nova | gradient_boosting_q3 | {'m__learning_rate': 0.05, 'm__max_depth': 2, 'm__max_iter': 100} ×29; {'m__learning_rate': 0.05, 'm__max_depth': 3, 'm__max_iter': 100} ×3; {'m__learning_rate': 0.1, 'm__max_depth': 2, 'm__max_iter': 100} ×1 |
| equipe_nova | mlp_curva_q3 | {'m__alpha': 0.1, 'm__hidden_layer_sizes': (5,)} ×24; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (10,)} ×6; {'m__alpha': 0.01, 'm__hidden_layer_sizes': (5,)} ×2; {'m__alpha': 0.001, 'm__hidden_layer_sizes': (5,)} ×1 |
| equipe_nova | mlp_q3 | {'m__alpha': 0.1, 'm__hidden_layer_sizes': (10,)} ×21; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (15,)} ×7; {'m__alpha': 0.001, 'm__hidden_layer_sizes': (10,)} ×2; {'m__alpha': 0.01, 'm__hidden_layer_sizes': (5,)} ×1; {'m__alpha': 0.1, 'm__hidden_layer_sizes': (5,)} ×1; {'m__alpha': 0.01, 'm__hidden_layer_sizes': (10,)} ×1 |
| equipe_nova | reg_logistica_q3 | {'m__C': 0.1} ×26; {'m__C': 0.01} ×3; {'m__C': 1.0} ×2; {'m__C': 10.0} ×2 |

## 7. Limitações

- `Issue_Link` guarda só o estado final; 1,3% das ligações de bloqueio não têm registro no `Change_Log` e não contam. Ligações criadas e removidas antes do fim da coleta não entram.
- `trocas_responsavel_rel` conta toda linha de `assignee` do `Change_Log`, inclusive a primeira atribuição e trocas de ida e volta; não distingue reatribuição de atribuição inicial.
- `historico_cumprimento` usa a mesma janela do Monte Carlo e da velocidade (até 3 Sprints anteriores, inclusive as que saem da base pelos filtros), e por isso compartilha informação com `compromisso_vs_velocidade`.
- Os valores-p da triagem não foram corrigidos para múltiplas comparações (4 variáveis × 3 k); o critério de dois k com erros agrupados foi declarado antes de rodar e é a proteção adotada.
