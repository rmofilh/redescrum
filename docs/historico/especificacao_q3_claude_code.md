# Especificação para o Claude Code: variáveis da pergunta 3

> Executar **no computador do autor**, dentro de `scrum-alerta-sprint/`, depois da entrega parcial de 25/11.
> Decisões de referência: `artigo/base_decisoes_artigo.md` (itens A8 e A9). Não altere o protocolo de avaliação nem as grades de parâmetros de `src/artigo/avaliacao.py`.

## Objetivo

Testar se informação além do burndown muda a conclusão do artigo. As quatro variáveis abaixo estão **fechadas**: não acrescente outras e não troque definições depois de ver resultados.

| Variável | Definição (sempre com eventos de data ≤ t_k) | Fonte |
|---|---|---|
| `comentarios_recentes_rel` | comentários feitos nos 2 dias antes de t_k em itens da Sprint ainda abertos em t_k, dividido pelo nº de itens comprometidos | `Comment.Creation_Date` |
| `trocas_responsavel_rel` | mudanças do campo `assignee` em itens comprometidos entre o início e t_k, dividido pelo nº de itens comprometidos | `Change_Log` (`Field = 'assignee'`) |
| `dependencias_abertas_rel` | itens comprometidos abertos em t_k que têm ligação do tipo bloqueio ("blocks"/"is blocked by") com issue de fora da Sprint ainda não concluída em t_k, dividido pelo nº de itens comprometidos | `Issue_Link` + datas de conclusão |
| `historico_cumprimento` | fração das até 3 Sprints anteriores do mesmo projeto (encerradas antes do início) que atingiram L do compromisso | `data/interim/sprints_resumo.csv` (não precisa do dump) |

## Cuidado com as dependências

A tabela `Issue_Link` **não tem data de criação**. Usar o estado final das ligações em t_k seria vazamento: a ligação pode ter sido criada depois.

1. Verifique se o `Change_Log` registra ligações (`Field` igual a `Link` ou parecido): `SELECT Field, COUNT(*) FROM Change_Log WHERE Field LIKE '%ink%' GROUP BY Field;`
2. Se registrar, use a data da mudança como data de criação da ligação e só conte ligações criadas até t_k.
3. Se não registrar, **não use a variável**. Registre isso em `reports/artigo/q3_notas.md` como limitação, e siga com as outras três.

## Passos

1. **Dump e MySQL.** Baixe de novo o dump do TAWOS v1.1 (Figshare, DOI 10.5522/04/21308124) para `data/raw/dump/` e suba o banco com `scripts/mysql_local.sh`, como descrito no README.
2. **Consultas novas** em `sql/`, exportadas para `data/raw/csv/` pelo mesmo mecanismo de `src/data/db.py`. Filtre só as issues que aparecem em `data/interim/itens_sprint.csv`, para os CSVs ficarem pequenos.
   - `12_comentarios.sql`: `Issue_ID`, `Creation_Date`.
   - `13_changelog_assignee.sql`: `Issue_ID`, `Creation_Date`, `From_Value`, `To_Value` de `Field = 'assignee'`.
   - `14_issue_links.sql`: `Issue_ID`, `Target_Issue_ID`, `Name`, `Direction`; mais a consulta de datas de ligação do passo anterior, se existir.
3. **Construção das variáveis.** Crie `src/artigo/variaveis_q3.py` que gera `data/processed/variaveis_q3.csv` (uma linha por `sprint_id` × `k`, para as unidades SP e itens). Reaproveite `LinhaDoTempo` de `src/data/reconstrucao.py` para saber se uma issue estava concluída em t_k.
4. **Teste incremental (triagem).** Para cada variável, no cenário principal (SP, L = 0,8) e em cada k: regressão logística `y ~ pct_concluido` contra `y ~ pct_concluido + variável`, teste da razão de verossimilhança. Reporte também a versão com erros agrupados por projeto (`statsmodels`, `cov_type="cluster"`), porque Sprints do mesmo projeto não são independentes. Saída: `reports/artigo/q3_triagem.csv`.
   - Critério declarado: a variável **passa** se p < 0,05 na versão agrupada em pelo menos dois dos três valores de k.
5. **Reavaliação.** Acrescente as variáveis aprovadas a `TABULAR` como um novo conjunto (não substitua o atual) e rode os modelos aprendidos (`reg_logistica`, `mlp`, `gradient_boosting`, `mlp_curva`) nos dois cenários de divisão do cenário principal. Depois rode `src/artigo/metricas.py`. Saída com sufixo `_q3`.
6. **Relatório.** `reports/artigo/q3_notas.md`: o que foi extraído, contagens, a decisão sobre dependências, a tabela de triagem e a comparação com e sem as variáveis novas (diferença de AUC e PR-AUC contra o `burndown_calibrado`, com intervalos).

## Regras

- Nada de rebalancear classes nem mudar cortes, grades ou sementes.
- Toda variável usa só eventos com data ≤ t_k.
- Se uma consulta ou definição não puder ser cumprida como escrita, pare e registre o motivo em `q3_notas.md` em vez de improvisar uma alternativa.
