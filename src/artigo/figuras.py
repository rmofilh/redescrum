"""Figuras do artigo (PNG, 600 dpi, no tamanho final da Springer) a partir de reports/artigo/*.csv.

fig_diferencas.png  diferença de ROC-AUC e PR-AUC de cada modelo para o burndown calibrado, com IC 95%,
                    nos cenários "equipe nova" e "equipe com histórico" (cenário principal: SP, L = 0,8).
fig_calibracao.png  diagrama de confiabilidade em k = 0,5 (equipe nova).
Uso: python -m src.artigo.figuras (inglês) ou python -m src.artigo.figuras_pt (português, sufixo _pt).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from src.data import carregar  # noqa: E402

SAIDA = carregar.ROOT / "reports" / "artigo"
FIG = SAIDA / "figuras"
MM = 1 / 25.4  # polegadas por milímetro; Springer: 84 mm (uma coluna) e 174 mm (largura total)
TINTA, TINTA_2, GRADE = "#0b0b0b", "#52514e", "#e4e3df"
# cores com claridade bem diferente (legíveis em cinza) e marcadores cheios/vazados por momento
ESTILO_K = {0.3: dict(cor="#1d4f91", marca="o", cheio=True),
            0.5: dict(cor="#d9622b", marca="s", cheio=False),
            0.7: dict(cor="#7fc8a9", marca="D", cheio=True)}
ORDEM = ["burndown_ideal", "monte_carlo", "reg_logistica", "mlp", "gradient_boosting", "mlp_curva"]

TEXTO = {
    "en": {
        "nomes": {"burndown_ideal": "Ideal burndown", "monte_carlo": "Monte Carlo",
                  "reg_logistica": "Logistic regression", "mlp": "MLP", "gradient_boosting": "Gradient boosting",
                  "mlp_curva": "MLP + curve", "burndown_calibrado": "Calibrated burndown"},
        "divisoes": {"equipe_nova": "Unseen projects (new team)",
                     "equipe_com_historico": "Temporal cuts (team with history)"},
        "metricas": {"auc": "Δ ROC-AUC", "pr_auc": "Δ PR-AUC"},
        "eixo_x": "{} vs. calibrated burndown", "perfeita": "Perfect calibration",
        "prob": "Mean predicted probability (decile)", "freq": "Observed fulfilment rate", "sufixo": "",
        "num": lambda v: f"{v:g}".replace("-", "−"),
    },
    "pt": {
        "nomes": {"burndown_ideal": "Burndown ideal", "monte_carlo": "Monte Carlo",
                  "reg_logistica": "Regressão logística", "mlp": "MLP", "gradient_boosting": "Gradient Boosting",
                  "mlp_curva": "MLP sobre a curva", "burndown_calibrado": "Burndown calibrado"},
        "divisoes": {"equipe_nova": "Projetos não vistos (equipe nova)",
                     "equipe_com_historico": "Cortes no tempo (equipe com histórico)"},
        "metricas": {"auc": "Δ ROC-AUC", "pr_auc": "Δ PR-AUC"},
        "eixo_x": "{} em relação ao burndown calibrado", "perfeita": "Calibração perfeita",
        "prob": "Probabilidade média prevista em cada decil", "freq": "Frequência observada de cumprimento",
        "sufixo": "_pt",
        "num": lambda v: f"{v:g}".replace(".", ",").replace("-", "−"),
    },
}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.formatter.use_locale": False,
                     "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA, "xtick.color": TINTA_2,
                     "ytick.color": TINTA_2, "axes.spines.top": False, "axes.spines.right": False})


def _rot_k(k, t):
    return "k = " + t["num"](k)


def fig_diferencas(t):
    d = pd.read_csv(SAIDA / "diferencas.csv")
    d = d[d.cenario == "principal"]
    fmt = FuncFormatter(lambda v, _: t["num"](round(v, 3)))
    fig, eixos = plt.subplots(2, 2, figsize=(174 * MM, 140 * MM), sharey=True)
    letras = iter("abcd")
    for i, (div, titulo) in enumerate(t["divisoes"].items()):
        for j, (met, rotulo) in enumerate(t["metricas"].items()):
            ax = eixos[i, j]
            ax.axvline(0, color=TINTA_2, lw=1)
            for n, mod in enumerate(ORDEM):
                for o, k in enumerate((0.3, 0.5, 0.7)):
                    r = d[(d.divisao == div) & (d.modelo == mod) & (d.metrica == met) & (d.k == k)]
                    if r.empty:
                        continue
                    r, e = r.iloc[0], ESTILO_K[k]
                    y = n + (o - 1) * 0.24
                    ax.plot([r.ic_inf, r.ic_sup], [y, y], color=e["cor"], lw=1.6, solid_capstyle="round")
                    ax.plot(r.diferenca, y, e["marca"], ms=5.5, color=e["cor"],
                            markerfacecolor=e["cor"] if e["cheio"] else "white", markeredgewidth=1.2,
                            label=_rot_k(k, t) if (n == 0 and i == 0 and j == 0) else None)
            ax.set_yticks(range(len(ORDEM)))
            ax.set_yticklabels([t["nomes"][m] for m in ORDEM])
            ax.grid(axis="x", color=GRADE, lw=0.6)
            ax.set_axisbelow(True)
            ax.set_xlabel(t["eixo_x"].format(rotulo))
            ax.xaxis.set_major_formatter(fmt)
            ax.set_title(f"({next(letras)}) {titulo}", loc="left", fontsize=8.5, color=TINTA)
    eixos[0, 0].invert_yaxis()  # eixo y compartilhado: inverter uma vez (primeiro modelo no topo, k = 0,3 acima)
    alcas, rotulos = eixos[0, 0].get_legend_handles_labels()
    fig.legend(alcas, rotulos, loc="upper center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(FIG / f"fig_diferencas{t['sufixo']}.png", dpi=600)
    plt.close(fig)


def fig_calibracao(t, k=0.5):
    c = pd.read_csv(SAIDA / "calibracao.csv")
    c = c[c.k == k]
    mods = [("burndown_calibrado", "#1d4f91", "o", "-"), ("monte_carlo", "#d9622b", "s", "--"),
            ("reg_logistica", "#7fc8a9", "D", "-."), ("mlp", "#6b6b6b", "^", ":")]
    fmt = FuncFormatter(lambda v, _: t["num"](round(v, 2)))
    fig, ax = plt.subplots(figsize=(84 * MM, 92 * MM))
    ax.plot([0, 1], [0, 1], color=GRADE, lw=1.2, label=t["perfeita"])
    for mod, cor, marca, estilo in mods:
        g = c[c.modelo == mod].sort_values("prob_media")
        ax.plot(g.prob_media, g.frequencia_observada, color=cor, lw=1.4, ls=estilo, marker=marca, ms=5,
                markeredgecolor=TINTA_2, markeredgewidth=0.5, label=t["nomes"][mod])
    ax.set_xlim(0, 0.8); ax.set_ylim(0, 0.8)
    ax.set_xlabel(t["prob"]); ax.set_ylabel(t["freq"])
    ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
    ax.grid(color=GRADE, lw=0.6); ax.set_axisbelow(True)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / f"fig_calibracao{t['sufixo']}.png", dpi=600)
    plt.close(fig)


def main(idioma="en"):
    FIG.mkdir(parents=True, exist_ok=True)
    t = TEXTO[idioma]
    fig_diferencas(t)
    fig_calibracao(t)


if __name__ == "__main__":
    main()
