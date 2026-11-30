"""Análises complementares do artigo, todas a partir das predições e da base já gravadas.

1. Sprints já decididas em k (concluído >= L no momento da previsão; positivas por construção):
   contagem e métricas sem elas -> metricas_sem_decididas.csv, diferencas_sem_decididas.csv.
2. Cortes do burndown calibrado em folga, por dobra e momento (p = prevalência do treino)
   -> cortes_calibrado.csv.
3. Taxa de cumprimento no tempo (por ano) e preval. de treino/teste nos cortes temporais -> prevalencia_tempo.csv.
4. Positivas por projeto -> positivas_por_projeto.csv.
"""
import re

import numpy as np
import pandas as pd

from src.artigo import avaliacao, metricas
from src.data import carregar

SAIDA = avaliacao.SAIDA
L = 0.8


def base_principal():
    b = pd.read_csv(carregar.PROCESSED / "base_modelagem.csv", parse_dates=["start_date", "end_date"])
    b = b[b.usa_sp].copy()
    b["y"] = (b.frac_sp_final >= L - 1e-9).astype(int)
    return b


def sem_decididas(b):
    dec = b[b.pct_pontos_concluidos >= L - 1e-9][["sprint_id", "k"]].assign(decidida=True)
    cont = b.assign(decidida=b.pct_pontos_concluidos >= L - 1e-9).groupby("k").agg(
        sprints=("sprint_id", "size"), positivas=("y", "sum"), decididas=("decidida", "sum"))
    print("Sprints já decididas em k:\n", cont.to_string())
    p = pd.read_csv(SAIDA / "predicoes.csv")
    p = p[p.cenario == "principal"].merge(dec, on=["sprint_id", "k"], how="left")
    p = p[p.decidida.isna()].drop(columns="decidida")
    rng = np.random.default_rng(metricas.SEMENTE)
    mets, difs = [], []
    for (div, k), g in p.groupby(["divisao", "k"], sort=False):
        m, d = metricas.avaliar_grupo(g, rng)
        for t in (m, d):
            t.insert(0, "k", k); t.insert(0, "divisao", div); t.insert(0, "cenario", "principal_sem_decididas")
        mets.append(m); difs.append(d)
    pd.concat(mets).to_csv(SAIDA / "metricas_sem_decididas.csv", index=False)
    pd.concat(difs).to_csv(SAIDA / "diferencas_sem_decididas.csv", index=False)
    cont.reset_index().to_csv(SAIDA / "decididas.csv", index=False)


def cortes_calibrado():
    par = pd.read_csv(SAIDA / "parametros_por_dobra.csv")
    par = par[(par.cenario == "principal") & (par.modelo == "burndown_calibrado")]
    p = pd.read_csv(SAIDA / "predicoes.csv")
    prev = (p[(p.cenario == "principal") & (p.modelo == "burndown_calibrado")]
            .groupby(["divisao", "dobra"]).corte.first())
    linhas = []
    for _, r in par.iterrows():
        pi = prev[(r.divisao, r.dobra)]
        for k, w, b in re.findall(r"k=([\d.]+): w=([-\d.]+); b=([-\d.]+)", r.parametros):
            k, w, b = float(k), float(w), float(b)
            folga = (np.log(pi / (1 - pi)) - b) / w
            linhas.append({"divisao": r.divisao, "dobra": r.dobra, "k": k, "w": w, "b": b, "prev_treino": pi,
                           "corte_folga": folga, "corte_concluido": k + folga,
                           "corte_razao_linha_ideal": (k + folga) / k})
    c = pd.DataFrame(linhas)
    c.to_csv(SAIDA / "cortes_calibrado.csv", index=False)
    print(c.groupby(["divisao", "k"])[["corte_folga", "corte_concluido", "corte_razao_linha_ideal"]]
          .agg(["min", "median", "max"]).round(3).to_string())


def prevalencia_tempo(b):
    s = b.drop_duplicates("sprint_id")
    ano = s.groupby(s.start_date.dt.year).y.agg(["size", "sum", "mean"]).reset_index()
    ano.columns = ["ano", "sprints", "positivas", "taxa"]
    ano.insert(0, "tipo", "ano")
    d = s.assign(k=0.5)
    linhas = []
    for i, tr, te in avaliacao.divisao_equipe_com_historico(d):
        linhas.append({"tipo": "corte_temporal", "ano": i, "sprints": len(te), "positivas": int(d.y.iloc[te].sum()),
                       "taxa": d.y.iloc[te].mean(), "sprints_treino": len(tr), "taxa_treino": d.y.iloc[tr].mean()})
    out = pd.concat([ano, pd.DataFrame(linhas)], ignore_index=True)
    out.to_csv(SAIDA / "prevalencia_tempo.csv", index=False)
    print(out.round(3).to_string(index=False))


def positivas_por_projeto(b):
    s = b.drop_duplicates("sprint_id").groupby("projeto").agg(sprints=("y", "size"), positivas=("y", "sum"))
    s.reset_index().to_csv(SAIDA / "positivas_por_projeto.csv", index=False)
    print("projetos:", len(s), "| sem positivas:", (s.positivas == 0).sum(), "| até 2:", (s.positivas <= 2).sum(),
          "| 10 ou mais:", (s.positivas >= 10).sum())


def main():
    b = base_principal()
    sem_decididas(b)
    cortes_calibrado()
    prevalencia_tempo(b)
    positivas_por_projeto(b)


if __name__ == "__main__":
    main()
