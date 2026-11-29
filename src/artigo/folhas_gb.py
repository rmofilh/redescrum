"""Análise suplementar: tamanho mínimo das folhas no Gradient Boosting.

Pergunta (revisão): a queda do Gradient Boosting diante do burndown calibrado vem de folhas pequenas demais,
que memorizariam ruído de projetos individuais? O modelo usado é o HistGradientBoostingClassifier, cujo
padrão já é min_samples_leaf = 20. Aqui repetimos a rodada principal (cenário principal, duas divisões,
mesma grade declarada, mesmas sementes e dobras) fixando min_samples_leaf em 20, 50, 100 e 200.

Saídas: reports/artigo/predicoes_folhas_gb.csv, parametros_por_dobra_folhas_gb.csv,
metricas_folhas_gb.csv e diferencas_folhas_gb.csv.
"""
import pandas as pd

from src.artigo import avaliacao, metricas
from src.data import carregar

FOLHAS = [20, 50, 100, 200]


def main():
    base = pd.read_csv(carregar.PROCESSED / "base_modelagem.csv", parse_dates=["start_date", "end_date"])
    mc = pd.read_csv(carregar.PROCESSED / "monte_carlo.csv")
    curvas = pd.read_csv(carregar.PROCESSED / "curvas.csv")
    preds, params = [], []
    for div in ("equipe_nova", "equipe_com_historico"):
        p, q = avaliacao.rodar(base, mc, curvas, "principal", div, modelos=["burndown_calibrado"])
        preds.append(p); params.append(q)
        for f in FOLHAS:
            grades = {"gradient_boosting": {**avaliacao.GRADES["gradient_boosting"], "m__min_samples_leaf": [f]}}
            p, q = avaliacao.rodar(base, mc, curvas, "principal", div, grades=grades, modelos=["gradient_boosting"])
            p["modelo"] = f"gb_folha{f}"; q["modelo"] = f"gb_folha{f}"
            preds.append(p); params.append(q)
    pd.concat(preds).to_csv(avaliacao.SAIDA / "predicoes_folhas_gb.csv", index=False)
    pd.concat(params).to_csv(avaliacao.SAIDA / "parametros_por_dobra_folhas_gb.csv", index=False)
    metricas.main("_folhas_gb")


if __name__ == "__main__":
    main()
