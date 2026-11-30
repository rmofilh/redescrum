"""Números descritivos das Seções 3.2 e 3.3 do artigo, calculados dos dados versionados.

1. Tamanho da cópia do TAWOS (issues, projetos, repositórios, Sprints, registros de mudança).
2. Issue.Sprint_ID entre as issues que passaram por mais de uma Sprint: vazio, primeira, última, intermediária.
3. Correção dos story points sem histórico estimados depois do início da Sprint (itens, Sprints, efeito na base).
4. Efeito da regra de entrega: itens fechados sem entrega (resolução) e itens removidos antes de concluídos.

Entradas: data/raw/csv/, data/interim/ (gerado por src.data.sprints_reconstruidas) e
data/processed/base_modelagem.csv. Saída: reports/artigo/descritivos.csv (indicador, valor).
"""
import numpy as np
import pandas as pd

from src.data import carregar
from src.data.carregar import parse_lista
from src.data.reconstrucao import SP_MAX, SP_MIN

SAIDA = carregar.ROOT / "reports" / "artigo"
L = 0.8
COBERTURA_MIN = 0.7


def tamanho_tawos():
    p = pd.read_csv(carregar.CSV / "01_projetos.csv")
    cl = pd.read_csv(carregar.CSV / "03_changelog_campos.csv")
    return {"tawos_issues": int(p.n_issues.sum()), "tawos_projetos": int(p.projeto.nunique()),
            "tawos_repositorios": int(p.repositorio.nunique()), "tawos_sprints": int(p.n_sprints.sum()),
            "tawos_registros_mudanca": int(cl.n.sum())}


def sprint_id_estatico():
    """Para cada issue com ao menos duas Sprints (mapeadas) no histórico do campo Sprint, compara
    Issue.Sprint_ID com a primeira e a última Sprint, em ordem de data de início."""
    issues, cl, sprints = carregar.issues(), carregar.changelog_sprint(), carregar.sprints()
    proj = issues.set_index("issue_id").project_id
    visitas = set()
    for iid, g in cl.groupby("issue_id", sort=False):
        for v in list(g.from_value.iloc[:1]) + list(g.to_value):
            for j in parse_lista(v):
                visitas.add((iid, j))
    v = pd.DataFrame(sorted(visitas), columns=["issue_id", "sprint_jira_id"])
    v["project_id"] = v.issue_id.map(proj)
    v = v.merge(sprints[["project_id", "sprint_jira_id", "sprint_id", "start_date"]],
                on=["project_id", "sprint_jira_id"]).dropna(subset=["sprint_id", "start_date"])
    v = v.sort_values(["issue_id", "start_date", "sprint_id"])
    n = v.groupby("issue_id").sprint_id.nunique()
    v = v[v.issue_id.isin(n[n >= 2].index)]
    primeira = v.groupby("issue_id").sprint_id.first()
    ultima = v.groupby("issue_id").sprint_id.last()
    est = issues.set_index("issue_id").sprint_id_final.reindex(primeira.index)
    vazio = est.isna()
    nn = (~vazio).sum()
    return {"sprint_id_issues_multiplas": int(len(primeira)),
            "sprint_id_vazio_pct": 100 * vazio.mean(),
            "sprint_id_primeira_pct_preenchidos": 100 * (est == primeira)[~vazio].sum() / nn,
            "sprint_id_ultima_pct_preenchidos": 100 * (est == ultima)[~vazio].sum() / nn,
            "sprint_id_outra_pct_preenchidos": 100 * ((est != primeira) & (est != ultima))[~vazio].sum() / nn}


def _rotulo(c, sp_col, entregue_col):
    c = c.assign(spv=c[sp_col])
    feito = c[entregue_col] <= c.fim
    g = c.groupby("sprint_id")
    sp_comp = g.spv.apply(lambda x: x.fillna(0).sum())
    sp_feito = c[feito].groupby("sprint_id").spv.apply(lambda x: x.fillna(0).sum()).reindex(sp_comp.index).fillna(0)
    cobertura = g.spv.apply(lambda x: x.notna().mean())
    frac = (sp_feito / sp_comp.replace(0, np.nan))
    return pd.DataFrame({"cobertura": cobertura, "frac": frac, "y": frac >= L - 1e-9})


def correcao_story_points(c, base):
    """Itens comprometidos sem histórico de story points cuja estimativa é posterior ao início."""
    iss = carregar.issues().set_index("issue_id")
    hist = set(carregar.changelog_story_points().query("field == 'Story Points'").issue_id)
    sp_final = pd.to_numeric(c.issue_id.map(iss.story_point), errors="coerce")
    est = c.issue_id.map(iss.estimation_date)
    afetado = (~c.issue_id.isin(hist)) & sp_final.between(SP_MIN, SP_MAX) & (est > c.inicio)
    c = c.assign(sp_sem_correcao=c.sp.where(~afetado, sp_final))
    com = _rotulo(c, "sp", "entregue_em")
    sem = _rotulo(c, "sp_sem_correcao", "entregue_em")
    principal = set(base[base.usa_sp].sprint_id)
    # Sprints que estariam na base sem a correção, mas saem por cobertura de story points
    candidatas = set(base.sprint_id)  # passam pelos demais filtros (duração, nº de itens)
    sairam = [s for s in candidatas if s not in principal and sem.cobertura.get(s, 0) >= COBERTURA_MIN
              and (sem.frac.get(s, np.nan) == sem.frac.get(s, np.nan))]
    mantidas = sorted(principal)
    muda = (com.y.reindex(mantidas) != sem.y.reindex(mantidas)).sum()
    # base principal como seria sem a correção: as mantidas mais as que saíram
    sem_corr = principal | set(sairam)
    base_afet = c[afetado & c.sprint_id.isin(sem_corr)]
    com_sp = c[c.sprint_id.isin(sem_corr) & c.sp_sem_correcao.notna()]
    return {"sp_correcao_base_sem_correcao": len(sem_corr), "sp_correcao_itens": int(len(base_afet)), "sp_correcao_sprints": int(base_afet.sprint_id.nunique()),
            "sp_correcao_pct_itens_com_sp": 100 * len(base_afet) / len(com_sp),
            "sp_correcao_sprints_que_sairam": len(sairam),
            "sp_correcao_positivas_que_sairam": int(sum(bool(sem.y.get(s, False)) for s in sairam)),
            "sp_correcao_rotulos_alterados_mantidas": int(muda)}


def regra_entrega(c, base):
    """Quantos itens deixam de contar como entrega e quantos rótulos mudam com a regra de entrega."""
    principal = sorted(set(base[base.usa_sp].sprint_id))
    cp = c[c.sprint_id.isin(principal)]
    fechado = cp.concluido_em <= cp.fim
    entregue = cp.entregue_em <= cp.fim
    novo = _rotulo(cp, "sp", "entregue_em")
    antigo = _rotulo(cp, "sp", "concluido_em")
    return {"entrega_itens_comprometidos": int(len(cp)), "entrega_itens_fechados_ate_fim": int(fechado.sum()),
            "entrega_itens_fechados_sem_entrega": int((fechado & ~entregue).sum()),
            "entrega_positivas_com_regra": int(novo.y.sum()),
            "entrega_positivas_sem_regra": int(antigo.y.sum()),
            "entrega_rotulos_alterados": int((novo.y != antigo.y).sum())}


def main():
    it = pd.read_csv(carregar.INTERIM / "itens_sprint.csv",
                     parse_dates=["t_in", "t_out", "inicio", "fim", "removido_em", "concluido_em", "entregue_em"])
    c = it[(it.papel == "comprometido") & ~it.concluido_antes_inicio]
    base = pd.read_csv(carregar.PROCESSED / "base_modelagem.csv").drop_duplicates("sprint_id")
    out = {**tamanho_tawos(), **sprint_id_estatico(), **correcao_story_points(c, base), **regra_entrega(c, base)}
    df = pd.DataFrame({"indicador": list(out), "valor": list(out.values())})
    df.to_csv(SAIDA / "descritivos.csv", index=False)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
