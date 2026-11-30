# Base e decisões do artigo

> Artigo final da disciplina de Inteligência Artificial I (CEFET-MG Varginha, BSI, 2º semestre de 2026).
> Ponto de partida: o projeto `scrum-alerta-sprint` (viabilidade e redes neurais), já apresentado e avaliado.
> Este arquivo registra o que foi decidido em 09/11/2026, antes do roteiro. Decisões anteriores do projeto continuam em `reports/decisoes.md`.

## 1. Prazos

| Entrega | Data |
|---|---|
| Roteiro do tema (resumo, revisão bibliográfica, conjunto de dados) | quinta-feira, 12/11/2026 |
| Artigo final | 2 a 3 semanas depois do roteiro (apresentações da disciplina em 02/12 e 04/12) |

O roteiro não depende de experimentos novos: os resultados esperados entram como hipóteses. Correções e experimentos ficam para depois do roteiro.

## 2. Base do artigo

| Item | Definição |
|---|---|
| Título provisório | Simples ou complexo? Redes neurais contra regras do burndown na previsão antecipada do cumprimento de Sprints |
| Tese | Na previsão antecipada do cumprimento da Sprint, os modelos complexos acrescentam pouco ao que o burndown já informa |
| Pergunta 1 | Até onde chegam as regras simples: burndown ideal, burndown com corte calibrado e Monte Carlo? |
| Pergunta 2 | Adaline, PMC e Gradient Boosting superam essas regras? Avaliado em dois cenários: equipe nova (projeto nunca visto) e equipe com histórico (passado do próprio projeto) |
| Pergunta 3 | Variáveis além do burndown, triadas pelo teste incremental, mudam esse quadro? |
| Dados | TAWOS v1.1 (dados reais do Jira, não sintéticos): 1.166 Sprints de 33 projetos em story points; contagem de itens (2.027 Sprints, 35 projetos) como checagem de robustez |
| Modelos (6) | burndown ideal, burndown com corte calibrado, Monte Carlo, Adaline, PMC, Gradient Boosting |
| Métricas | AUC, acurácia balanceada e F1, com intervalos de confiança por reamostragem de projetos |
| IA e agentes ("morte do Scrum") | só na motivação e na discussão; fora do título e das perguntas de pesquisa |
| Língua | português |
| Revisão bibliográfica | LeapSpace (Elsevier, sobre o Scopus), com acesso institucional |

## 3. Lacuna (como foi definida)

- A pergunta "dá para prever o resultado da Sprint no meio dela?" **já foi respondida**: Choetkiertikul et al. (IEEE TSE, 2018) previram em 0%, 30%, 50% e 80% da iteração, com 3.834 iterações de 5 projetos *open source* e AUC média de 0,86. O mesmo grupo publicou o Sprint2Vec (2025).
- O debate "simples contra complexo" já existe na Engenharia de Software empírica (Fu & Menzies, FSE 2017; Whigham et al., TOSEM 2015; Tawosi, Moussa & Sarro, TSE 2023).
- **Lacuna adotada:** ninguém fez essa comparação na previsão do cumprimento da Sprint usando como régua o próprio burndown, que é o que o Scrum Master já usa. Choetkiertikul et al. compararam só com previsões aleatórias, pela média e pela mediana.
- Complementos que reforçam a contribuição: avaliação em projetos nunca vistos (eles dividiram por ordem de data, misturando projetos) e base pública com reconstrução documentada do compromisso.
- A pergunta 3 faz parte da mesma tese: o "simples vence" só é crível se o modelo complexo teve chance justa, com variáveis além do burndown.

## 4. Modelos: o que entrou, o que saiu e por quê

| Modelo | Situação | Motivo |
|---|---|---|
| Burndown ideal | entra | é a régua que o Scrum Master usa |
| Burndown com corte calibrado | entra | mesma folga, com o corte aprendido no treino: é a comparação justa |
| Monte Carlo | entra | método de previsão mais usado na prática ágil; devolve uma probabilidade |
| Adaline | entra | rede linear; melhor rede no trabalho apresentado |
| PMC | entra | rede não linear; modelo central do livro (Silva, Spatti & Flauzino) |
| Gradient Boosting | entra | referência fora das redes; melhor modelo em Choetkiertikul et al. (2018); coberto pela aula de 13/11 e pelo Géron (bibliografia da disciplina). **Confirmar com o professor** |
| Perceptron | sai do corpo do texto | não converge (classes sobrepostas) e não acrescenta à comparação |
| RBF | sai | compará-la ao PMC exigiria implementá-la só para descartar |
| Sistema fuzzy | sai | o papel de "conhecimento do especialista" já é cumprido pelo burndown ideal; traria escolhas arbitrárias (funções de pertinência) |
| Extrapolação do ritmo atual | sai | dentro de um mesmo k, ordena as Sprints igual ao burndown ideal (mesma AUC); só muda o corte |
| Projeção com a velocidade histórica | sai | corte para não alongar o artigo |
| Hopfield, SOM, LVQ, ART | fora | não respondem a esta pergunta |

## 5. Decisões de método

| # | Tema | Decisão | Evidência ou motivo |
|---|---|---|---|
| A1 | Incerteza dos resultados | Intervalo de 95% por reamostragem de projetos (*bootstrap* por projeto, 2.000 sorteios) para a métrica de cada modelo e para a **diferença** de AUC em relação ao burndown com corte calibrado. Faixa que inclui o zero = empate | Sprints do mesmo projeto se parecem, por isso o sorteio é de projetos, não de Sprints. Ver seção 6.1 |
| A2 | Rótulo | Principal: **L = 0,8** (mantém D1). A comparação central é repetida para L = 0,6 e 0,7. L = 0,9 e 1,0 ficam fora | Positivos: 25,2% (0,6), 16,0% (0,7), 10,9% (0,8), 5,9% (0,9; 69 Sprints), 3,3% (1,0; 38 Sprints). Acima de 0,8 a AUC fica instável |
| A3 | Divisão por projeto | `StratifiedGroupKFold` (5 dobras) no lugar do `GroupKFold`: cada projeto continua inteiro de um lado, e os grupos ficam com proporção parecida de positivos. O DM continua na base. Tabela por projeto para os projetos com ≥ 10 Sprints positivas. Cenário sem DM mantido como robustez | Hoje uma dobra fica só com o DM (237 Sprints, 20% da base, 2 positivas) |
| A4 | Ajuste de parâmetros | Toda busca de parâmetros acontece dentro do treino de cada dobra, com grades declaradas antes de rodar: neurônios e regularização do PMC; poucos valores para o Gradient Boosting; taxa de aprendizado do Adaline. O ponto de corte de **todos** os modelos também é escolhido no treino | O PMC foi ajustado uma vez depois de ver o resultado (registrado em `guia_figuras.md`); com corte aprendido para todos, a acurácia balanceada vira comparação justa |
| A5 | Vazamento nos story points | Itens comprometidos sem histórico de SP e com `Estimation_Date` posterior ao início da Sprint passam a contar como sem SP | Medido: 38 itens (0,2% dos itens com SP), em 27 Sprints, com mediana de 5% dos SP dessas Sprints. Não muda os resultados, mas fecha a crítica |
| A6 | Monte Carlo | Sorteia o ritmo diário de entrega das 3 últimas Sprints da própria equipe e simula os dias restantes; probabilidade de cumprir = fração das simulações que chega a 80% do compromisso. Sem 3 Sprints anteriores, cai para o burndown ideal (declarado no artigo) | 48 Sprints (4%) não têm 3 Sprints anteriores. Usar o histórico da própria equipe é válido no cenário "equipe nova": o modelo não aprende nada do projeto de teste |
| A7 | Cenário "equipe com histórico" | 5 cortes no tempo: o treino usa só Sprints encerradas antes de cada corte; o teste, as Sprints que começam depois. Substitui a divisão única 70/30 | Responde à pergunta 2 no caso do projeto já visto; aproxima do protocolo de Choetkiertikul et al.; nunca usa o futuro |
| A8 | Variáveis da pergunta 3 | Lista fechada antes de rodar: (1) comentários recentes nos itens abertos nos 2 dias antes de k; (2) mudanças de responsável desde o início; (3) dependências abertas com itens de fora da Sprint; (4) histórico de cumprimento nas 3 Sprints anteriores. Cada uma passa pelo teste incremental; só as aprovadas entram nos modelos. `Flagged` sai | Evita testar variáveis até alguma "funcionar". `Flagged` tem só 463 mudanças em toda a base. Exige baixar o dump de novo (608 MB) e 3 ou 4 consultas SQL novas |
| A9 | Triagem de variáveis | Teste incremental (razão de verossimilhança entre modelos logísticos com e sem a variável, dado o % concluído), e não correlação simples | Ver seção 6.2: correlação significativa não implica informação nova |
| A10 | Apresentação dos resultados | Resultados organizados pela escada de complexidade (regras → rede linear → redes e modelos não lineares); cada modelo descrito por nº de parâmetros, necessidade de treino e legibilidade da decisão | Atende ao comentário dos professores (texto enxuto) sem perder a comparação que sustenta a tese |

## 6. Evidências preliminares (código atual, antes das correções)

### 6.1 Diferença de AUC com intervalo de 95% (reamostragem de projetos, 2.000 sorteios)

Cenário principal (SP, L = 0,8, `GroupKFold` atual). "Burndown" = folga `pct_concluido − pct_tempo`. Fonte: `reports/resultados/exp4_predicoes.csv`.

| k | Adaline − burndown | PMC − burndown | Adaline − PMC |
|---|---|---|---|
| 0,3 | +0,019 [−0,006; +0,042] | −0,086 [−0,126; −0,038] | +0,105 [+0,045; +0,162] |
| 0,5 | +0,006 [−0,011; +0,020] | −0,070 [−0,113; −0,035] | +0,075 [+0,035; +0,119] |
| 0,7 | +0,001 [−0,014; +0,012] | −0,047 [−0,095; −0,017] | +0,048 [+0,012; +0,099] |

Leitura: o Adaline empata com o burndown nos três momentos; o PMC fica abaixo do burndown nos três.

### 6.2 Correlação simples × teste incremental (SP, L = 0,8)

| Variável | Spearman com "cumpriu" (k = 0,5) | Acrescenta algo além do % concluído? p (k = 0,3 / 0,5) |
|---|---|---|
| itens em andamento | −0,16 (p < 10⁻⁷) | não (0,77 / 0,43) |
| compromisso ÷ velocidade | −0,17 (p < 10⁻⁷) | sim em k = 0,3 (0,001 / 0,07) |
| SP adicionados | +0,05 (p = 0,07) | não (0,39 / 0,72) |

Valores-p aproximados: não descontam a semelhança entre Sprints do mesmo projeto.

## 7. Dados sintéticos: o que não é

A exigência do professor é que a base não seja sintética. Nenhum passo do trabalho cria Sprints, valores ou variáveis:

- **Reamostragem por projeto (A1):** recalcula a métrica sobre subconjuntos dos mesmos projetos reais, depois das predições; não entra no treino.
- **Monte Carlo (A6):** é um método de previsão que sorteia entregas diárias reais da própria equipe; o que ele simula não alimenta nenhum outro modelo.
- **Sobreamostragem do PMC:** repete Sprints reais positivas no treino; não cria exemplos novos (ao contrário do SMOTE).

## 8. Referências-chave levantadas até aqui

- Choetkiertikul, M. et al. Predicting delivery capability in iterative software development. *IEEE TSE*, 2018.
- Choetkiertikul, M. et al. Sprint2Vec: a deep characterization of sprints in iterative software development. ASE 2025 (*journal-first*).
- Pasuksmit, J.; Thongtanunam, P.; Karunasekera, S. Towards reliable agile iterative planning via predicting documentation changes of work items. MSR 2022.
- Pasuksmit, J.; Thongtanunam, P.; Karunasekera, S. Story points changes in agile iterative development. *Empirical Software Engineering*, 2022.
- Pérez Castillo, Y. J. et al. Sprint management in agile approach: progress and velocity evaluation applying machine learning. *Information* (MDPI), 2024.
- Kortum, F. et al. Sprint performance forecasts in agile software development. SEKE 2019.
- Fu, W.; Menzies, T. Easy over hard: a case study on deep learning. FSE 2017.
- Whigham, P. A.; Owen, C. A.; Macdonell, S. G. A baseline model for software effort estimation. *ACM TOSEM*, 2015.
- Tawosi, V.; Moussa, R.; Sarro, F. Agile effort estimation: have we solved the problem yet? *IEEE TSE*, 2023.
- Tawosi, V. et al. A versatile dataset of agile open source software projects. MSR 2022.
- Silva, I. N.; Spatti, D. H.; Flauzino, R. A. *Redes Neurais Artificiais para Engenharia e Ciências Aplicadas*. 2. ed. Artliber, 2016.
- Géron, A. *Mãos à obra: aprendizado de máquina com Scikit-Learn, Keras & TensorFlow*. 2. ed. Alta Books, 2020.

## 9. Pendências

- Confirmar com o professor que o Gradient Boosting é aceito.
- Revisão bibliográfica no LeapSpace (buscas a montar no roteiro).
- Baixar o dump do TAWOS de novo para a pergunta 3 (depois do roteiro).

---

## 10. Atualização de 23/11/2026 (retorno do professor)

### Mudanças de rumo

| Tema | Antes | Agora |
|---|---|---|
| Alvo | artigo da disciplina | só a revista *Empirical Software Engineering* (Springer); escrita em inglês, LaTeX, modelo da Springer. SBC descartado |
| Contexto acadêmico | citava a disciplina e livros-texto | removido; cada modelo é justificado por suas propriedades e por literatura primária (ver `artigo/guia_leapspace.md`) |
| Escrita | — | o texto e a análise são do autor; IA para tradução, revisão e código. A declaração de uso de IA precisa mencionar também a geração de código (Claude Code) |
| Prazo | — | parcial para o professor até 25/11/2026 |

### Decisões de método novas ou alteradas

| # | Decisão | Motivo |
|---|---|---|
| A11 | Adaline substituído por **regressão logística** (fronteira linear com probabilidade calibrada) | Revista exige justificativa matemática; a logística é o modelo linear padrão e dá probabilidades para o Brier |
| A12 | **Sem rebalanceamento de classes** (sem pesos, sem sobreamostragem) em todos os modelos | Rebalancear distorce as probabilidades e o Brier mediria essa distorção |
| A13 | Corte de decisão = **proporção de positivos no treino** para todo modelo probabilístico; burndown ideal usa folga ≥ 0 | Para um modelo calibrado, maximiza a acurácia balanceada sem ajustar o corte nos próprios dados de treino |
| A14 | Métricas: ROC-AUC, **PR-AUC**, **Brier** e **Brier skill score**, acurácia balanceada e F1, com IC por reamostragem de projetos | Exigência do professor (desbalanceamento de 10,8%) |
| A15 | Burndown calibrado = regressão logística sobre a folga (2 parâmetros) | Dá probabilidade à regra sem mudar a ordenação |
| A16 | Monte Carlo: até 3 Sprints anteriores do projeto; sem nenhuma anterior, usa o ritmo da própria Sprint até t_k (9 Sprints na base SP em k = 0,5) | Substitui o "cai para o burndown ideal" de A6, que misturaria escalas de escore |
| A17 | Modelo sequencial: **MLP sobre a curva** (variáveis tabulares + 9 pontos da curva do burndown até k). Recorrentes (GRU/LSTM) e texto das issues ficam como fronteira na discussão. **Aguardando confirmação do autor** | Nenhuma rede da disciplina é sequencial; o professor aceita "incluir ou discutir" |
| A18 | Grade estendida (mais regularização) como **análise suplementar**, declarada como decidida depois da 1ª rodada | Na grade declarada, MLP e Gradient Boosting escolheram o limite mais regularizado |
| A19 | Pacote de replicação: repositório público `rmofilh/redescrum` + DOI pelo Zenodo; README sem referência à disciplina | Exigência do professor |
| A20 | Pergunta 3 depois da parcial, executada pelo Claude Code no computador do autor (`artigo/especificacao_q3_claude_code.md`) | Exige o dump e o MySQL. Achado: `Issue_Link` não tem data, então a variável de dependências só entra se o `Change_Log` datar as ligações |

### Base após a correção A5

1.159 Sprints com story points (antes 1.166), 33 projetos, 125 positivas (10,8%). Sete Sprints saíram por cobertura de SP < 70%; nenhum rótulo mudou. Resultados em `reports/artigo/resumo_resultados.md`.
