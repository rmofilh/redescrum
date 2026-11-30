# Guia de busca no LeapSpace

> Objetivo: montar a revisão bibliográfica do artigo (Empirical Software Engineering, Springer) e substituir os livros-texto por literatura primária.
> O LeapSpace busca no Scopus. Use a busca por palavras-chave para achar trabalhos e o Claim Radar para testar afirmações.

## 1. O que procurar (três blocos)

| Bloco | Para que serve no artigo | Seção |
|---|---|---|
| A. Previsão do resultado de Sprints e iterações | Estado da arte e lacuna | Related Work |
| B. Modelos simples contra complexos na Engenharia de Software | Sustenta a tese | Related Work e Discussion |
| C. Referências de método | Justificar cada modelo e métrica pela fonte primária | Method |

## 2. Buscas (sintaxe do Scopus; cole na busca avançada)

### Bloco A: previsão do resultado de Sprints

```
TITLE-ABS-KEY ( ( sprint OR iteration ) AND ( predict* OR forecast* ) AND ( agile OR scrum ) AND ( "machine learning" OR "neural network" OR "deep learning" ) )
```

```
TITLE-ABS-KEY ( burndown AND ( predict* OR forecast* OR monitor* ) )
```

```
TITLE-ABS-KEY ( ( "delivery capability" OR "sprint success" OR "iteration planning" OR "sprint planning" ) AND ( predict* OR "machine learning" ) )
```

```
TITLE-ABS-KEY ( ( jira OR "issue tracking" ) AND ( sprint OR iteration ) AND ( "empirical study" OR dataset ) )
```

### Bloco B: simples contra complexo

```
TITLE-ABS-KEY ( ( baseline OR "simple model" OR "naive" ) AND ( "deep learning" OR "machine learning" ) AND "software engineering" AND ( effort OR estimation OR prediction ) )
```

```
TITLE-ABS-KEY ( ( "story point*" ) AND ( "deep learning" OR "neural network" ) AND ( replication OR baseline ) )
```

### Bloco C: método

Para estes, a referência clássica já é conhecida. Basta localizar e exportar.

| Assunto | Referência a localizar |
|---|---|
| Regressão logística | Cox (1958), *The regression analysis of binary sequences*, J. R. Stat. Soc. B |
| MLP e retropropagação | Rumelhart, Hinton & Williams (1986), *Learning representations by back-propagating errors*, Nature |
| Gradient Boosting | Friedman (2001), *Greedy function approximation: a gradient boosting machine*, Annals of Statistics |
| Bootstrap | Efron (1979), *Bootstrap methods: another look at the jackknife*, Annals of Statistics |
| Brier score | Brier (1950), *Verification of forecasts expressed in terms of probability*, Monthly Weather Review |
| PR-AUC com classes desbalanceadas | Saito & Rehmsmeier (2015), PLoS ONE; Davis & Goadrich (2006), ICML |
| Calibração de probabilidades | Niculescu-Mizil & Caruana (2005), ICML |
| Avaliação entre projetos | Zimmermann et al. (2009), *Cross-project defect prediction*, ESEC/FSE |
| Ameaças à validade | Wohlin et al. (2012), *Experimentation in Software Engineering*, Springer |
| Monte Carlo (origem do método) | Metropolis & Ulam (1949), J. Am. Stat. Assoc. |
| Limitações do burndown | Miranda & Bourque (2010), *Agile monitoring using the line of balance*, J. Syst. Softw. |

Busca extra para Monte Carlo aplicado a projetos ágeis (a literatura primária é escassa; o que existir ajuda):

```
TITLE-ABS-KEY ( "monte carlo" AND ( agile OR scrum OR kanban ) AND ( forecast* OR throughput ) )
```

## 3. Claim Radar: afirmações para testar

Cada uma, se confirmada ou não contestada pela literatura, vira uma frase do texto com referência.

1. "Machine learning models can predict, during a sprint, whether the team will deliver its commitment."
2. "Burndown charts are used to monitor sprint progress and anticipate delivery problems."
3. "Complex learning models frequently fail to outperform simple baselines in software effort estimation."
4. "Prediction models in software engineering are usually evaluated within the same projects used for training."
5. "Monte Carlo simulation of historical throughput is used to forecast delivery in agile teams."

A afirmação 2 é a mais importante: a lacuna depende de **não** haver trabalho que compare modelos com o burndown. Se o Claim Radar trouxer algum, me avise antes de escrever.

## 4. O que exportar

- **BibTeX** de tudo que for usado (o modelo LaTeX da Springer usa BibTeX).
- Para cada trabalho do bloco A, anote em uma linha: o que previu, com quais dados, contra qual régua comparou e como dividiu treino e teste. Essas quatro colunas formam a tabela comparativa do Related Work.

## 5. Referências já citadas que precisam de confirmação

| Referência | O que confirmar |
|---|---|
| Choetkiertikul et al. (2025), Sprint2Vec | autores, periódico e ano (apareceu na trilha *journal-first* do ASE 2025) |
| Kortum et al. (2019), SEKE | autores e páginas |
| Pérez Castillo et al. (2024), Information 15(11):726 | iniciais dos autores |
| Pasuksmit et al. (2022b), Empirical Software Engineering | volume e número do artigo |
| Choetkiertikul et al. (2018), IEEE TSE 44(6) | páginas (551–573) |

## 6. Saem do artigo

Livros-texto e material da disciplina: Silva, Spatti & Flauzino (2016); Géron (2020). As referências do bloco C os substituem.
