# Triagem da literatura: bloco A (24/11)

> Pergunta de cada linha: o trabalho prevê **durante** a Sprint e compara modelos aprendidos com **o burndown como régua**? Se sim, seria equivalente ao nosso.
> Resultado: **nenhum equivalente** até aqui.

## Trabalhos trazidos pelo autor

| Trabalho | O que faz | Dados | Régua de comparação | Equivalente? | Onde entra |
|---|---|---|---|---|---|
| Pérez Castillo, Orantes Jiménez & Letelier Torres (2024), *Information* 15(11):726 | Classifica o desempenho da Sprint em 4 classes (Excelente, Bom, Regular, Ruim), rotuladas por um especialista que lê o burndown. As variáveis incluem o "% de trabalho concluído **ao fim** da Sprint", ou seja, é uma avaliação depois da Sprint, não uma previsão. 7 modelos (KNN, SVM, MLP, RF, NB, LR, AdaBoost); acurácia ≈ 0,88 com validação cruzada | 551 Sprints de projetos de alunos (ferramenta Worki), não públicos | entre os próprios modelos; nenhuma regra | Não. Usa o burndown como **entrada** e o especialista como rótulo; não prevê durante a Sprint | Related Work (o mais próximo no uso do burndown). Os modelos aprendem a reproduzir a leitura do burndown feita por um especialista, o que é coerente com a nossa tese |
| Sunder & Deepalakshmi (2026), *Archives for Technical Sciences* 36(2):142–156 | Propõe regras com limiares que disparam ações corretivas durante a Sprint (abordagem "agêntica" baseada em regras) | **Simulação** (200 Sprints sintéticas de 10 dias) | Sprint sem a intervenção | Não. Não prevê e usa dados sintéticos | Motivação: exemplo de que regras leves são defendidas como alternativa a ML, mas sem dados reais. O nosso trabalho testa essa ideia com dados reais |
| Fatima et al. (2026), *Journal of Big Data* 13:77 | Estimativa de esforço de histórias de usuário com *ensemble* empilhado (Extra Trees, XGBoost, RF + regressão linear) | 160 histórias de 36 projetos profissionais | modelos isolados | Não (estimativa antes da Sprint) | Discussão: erro de estimativa como causa possível do baixo cumprimento |
| Baysal, Yel & Sarucan (2026), *Symmetry* 18:1506 | Estimativa de story points combinando especialistas (AHP, números Z neutrosóficos, média de Bonferroni) com XGBoost | 1.500 itens de backlog de uma equipe (produto de GRC) | AHP fuzzy | Não (estimativa antes da Sprint) | Discussão: idem; mostra que estimar story points continua difícil (acurácia exata de 41%) |
| Kamath et al. (2026), IntelliSys 2026, LNNS 2077:153–168 | LLM com RAG para atribuição de tarefas e mitigação de risco em fluxos ágeis | dados não estruturados (notas de reunião, histórias); tamanho não informado no resumo | modelos sem RAG | Não | Motivação: a onda de "IA generativa para gestão ágil" (tema dos agentes) |
| Sardana & Sekti (2026), capítulo IGI Global (cap. 406841), em *Agile AI-Powered Project Management for Modern Delivery Organizations* | Arcabouço para previsão de entrega com modelos probabilísticos (Monte Carlo, bayesiano), métricas de fluxo e governança humana | aparentemente conceitual (sem dados no resumo) | nenhuma informada | Não | Opcional: apoio ao uso de Monte Carlo como prática; é capítulo conceitual, peso baixo |
| IEEE Xplore, documento 11717151 | **Não identificado** (o link exige acesso CAPES) | — | — | ? | O autor deve enviar o título ou o PDF |

## Trabalhos levantados antes (para a mesma tabela)

| Trabalho | O que faz | Equivalente? |
|---|---|---|
| Choetkiertikul et al. (2018), IEEE TSE | Prevê a entrega da iteração em 0/30/50/80% do tempo; 3.834 iterações de 5 projetos *open source*; régua = aleatória, média, mediana | Não (sem burndown como régua) |
| Choetkiertikul et al. (2025), Sprint2Vec | Representação profunda (LSTM) da Sprint para prever produtividade e qualidade | Não |
| Alvandar, Mishra & Abhi (2025), Sprint2Vec+, ICSSSM 2025 (DOI 10.2991/978-94-6463-950-6_32) | Troca a LSTM do Sprint2Vec por *transformer*; > 5.000 Sprints de 5 repositórios *open source*; régua = Sprint2Vec | Não |
| Helwerda (2024), tese, Leiden (cap. 4) | Prevê **no início** da Sprint se ela termina sem pendências; rede profunda; 3.177 Sprints de 2 organizações, dados privados; régua = pendências da Sprint anterior | Não |
| Kortum et al. (2019), SEKE | Previsão de desempenho de Sprints em equipes acadêmicas | Não |
| Dissertação de Stockholm University (DiVA), *Machine Learning for Sprint Commitment Forecasting* | Ainda não lida | **Checar** |

## Observações do autor e encaminhamento

1. **"Vários propõem uma solução; nós apenas checamos."** Concordo. O artigo é uma **avaliação empírica comparativa**: não propõe ferramenta, mede se o que é proposto supera a régua que já existe. A *Empirical Software Engineering* publica exatamente esse tipo de estudo. Essa distinção deve aparecer na introdução e na lista de contribuições.
2. **Erros de estimativa e o baixo cumprimento (10,8%).** Vale citar, com cuidado: a nossa base não mede erro de estimativa, então ele entra como **uma explicação possível**, ao lado de outras que a base mostra diretamente:
   - **Supercompromisso:** na mediana, o compromisso é 2,3 vezes a velocidade recente da equipe (dado nosso).
   - **Reestimativa durante a Sprint:** Pasuksmit et al. (2022b) mostram, nos mesmos projetos do TAWOS, que story points mudam depois do início da Sprint.
   - **Dificuldade de estimar:** Fatima et al. (2026), Baysal et al. (2026), Tawosi et al. (2023).
   - **Viés de planejamento** (*planning fallacy*): Kahneman & Tversky (1979); Buehler, Griffin & Ross (1994). Explica por que equipes comprometem mais do que entregam.
   - **Uso da Sprint em projetos *open source*:** a Sprint funciona mais como lista de candidatos do que como compromisso (ameaça à validade externa).
   Lugar no artigo: seção de dados (descrever a taxa), Discussão (explicações possíveis) e ameaças à validade (construto e externa).

---

# Triagem da literatura: bloco B (24/11)

> Pergunta de cada linha: o trabalho mostra (ou contesta) que modelos complexos superam réguas simples?

| Trabalho | O que faz | Relevância para a tese | Onde entra |
|---|---|---|---|
| Yalçıner, Dinçer, Karaçor & Efe (2024), *Applied Sciences* 14(16):7305 | Estima story points com SBERT (texto) + Gradient Boosting; 31.960 issues de 26 projetos **do TAWOS**; afirma ganho de 12% sobre a régua | Contraponto e apoio ao mesmo tempo: (1) usa a mesma base que nós; (2) na própria Tabela 4, a **mediana** (régua ingênua) fica muito perto do Deep-SE em vários projetos; (3) divide treino e teste **ao acaso (80/20)**, misturando o mesmo projeto e período, o que tende a inflar o desempenho | Related Work (bloco B) e Discussão (protocolo de avaliação) |
| Zhang, Yang & Wang (2013), ENASE 2011, CCIS 275:1–15 | Previsão de esforço de projetos (ISBSG, CSBSG) com agrupamento e classificadores; rede com retropropagação é a melhor | Fraca: não compara com réguas simples e não é ágil | Opcional; pode ficar de fora |
| IEEE Xplore 7424489, 9850592, 9732669, 9984979 | **Não identificados** (as páginas do IEEE exigem navegador) | — | Autor envia título e BibTeX |

Núcleo do bloco B (já levantado): Whigham, Owen & MacDonell (2015, TOSEM); Fu & Menzies (2017, ESEC/FSE); Tawosi, Moussa & Sarro (2023, IEEE TSE). Yalçıner et al. (2024) relata que, na replicação de Tawosi et al., o Deep-SE só superou a régua da mediana.

## Desequilíbrio da literatura (sugestão do autor)

Há muito mais trabalhos sobre **estimar story points antes da Sprint** do que sobre **acompanhar a Sprint enquanto ela acontece**. Isso pode ser dito no artigo com evidência: anotar o número de resultados de cada busca no Scopus, com a data, e citar a comparação na introdução. Exemplo: "a busca X retorna N trabalhos; a busca Y, M (Scopus, novembro de 2026)".
