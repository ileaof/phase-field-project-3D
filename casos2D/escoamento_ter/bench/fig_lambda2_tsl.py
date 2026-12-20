# -*- coding: utf-8 -*-
r"""lambda_2 x tempo local de solidificacao: simulacao 2D Al-6Cu-xSi (serie eutetica, espacamentos.py) contra o
experimento Al-6Cu-4Si-0,11Fe (Costa et al., 2015; vertical ascendente e horizontal) e os modelos RB e MRB dos
scripts de SDAS do autor (scriptsdasmodelAl6Cu4Si011Fe_zoom_upward_R3.py).
t_SL da simulacao: (T_L(x0) - T da frente eutetica)/T_R, T_R = G V = 1000 K/s. Como lambda_2 e medido de 10 a 40 um
abaixo da ponta (10-40 ms apos a passagem da ponta), a barra horizontal vai da idade media dos bracos (25 ms) ate t_SL; os regimes de escoamento sao deslocados
+-10 % em t para nao se sobreporem.
Uso: python fig_lambda2_tsl.py <espacamentos_115ms.csv> <png> [en]"""
import sys, csv, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
en = len(sys.argv) > 3 and sys.argv[3] == "en"
TL = {1: 911.101, 2: 904.412, 3: 897.622}            # T_L(x0) do modelo (K)
TF = {1: 804.0, 2: 823.2, 3: 830.4}                  # frente eutetica media aos 115 ms (K), tabela_eut.py
TR = 1000.0
COR = {1: "#2166ac", 2: "#7b3294", 3: "#b2182b"}     # azul -> roxo -> vermelho com o Si
MRK = {"sem": "o", "nat": "s", "tampa": "^"}
NOME = {"sem": ("sem escoamento", "no flow"), "nat": ("convecção natural", "natural convection"),
        "tampa": ("tampa 3 mm/s", "lid 3 mm/s")}
# Experimento (scripts de SDAS do autor; Costa et al., 2015): t_SL (s), SDAS (um), barras -/+
up = dict(t=[0.97, 3.6, 5.6, 14.68, 43.3, 61.36], l=[5.923, 7.827, 8.426, 8.734, 10.593, 11.475],
          lo=[3.094, 1.850, 4.4, 3.340, 3.497, 4.355], hi=[2.160, 2.470, 3.540, 3.274, 4.270, 4.108])
ho = dict(t=[48.8, 85.4, 128, 208, 269, 328], l=[31.72, 33.65, 36.53, 42.91, 50.39, 54.3],
          lo=[4.651, 1.897, 1.770, 2.612, 8.880, 4.92], hi=[5.919, 2.942, 1.969, 2.928, 7.379, 7.04])

rows = list(csv.DictReader(open(sys.argv[1])))
fig, ax = plt.subplots(figsize=(7.2, 5.0), constrained_layout=True)
t = np.logspace(-2, 2.7, 100)
ax.plot(t, 18.866*t**0.333, color="#999999", lw=1.5, label="RB (Rappaz e Boettinger, 1999)" if not en else "RB (Rappaz and Boettinger, 1999)")
ax.plot(t, 3.693*t**0.392, "k--", lw=1.5, label="MRB, Γ 1ª ordem: 3,69 t$_{SL}^{0,392}$" if not en else "MRB, 1st-order Γ: 3.69 t$_{SL}^{0.392}$")
ax.plot(t, 4.479*t**0.393, "k-.", lw=1.5, label="MRB, Γ 2ª ordem: 4,48 t$_{SL}^{0,393}$" if not en else "MRB, 2nd-order Γ: 4.48 t$_{SL}^{0.393}$")
ax.errorbar(up["t"], up["l"], yerr=[up["lo"], up["hi"]], fmt="s", color="k", ms=7, capsize=3,
            label=("Exp. Al-6Cu-4Si-0,11Fe vertical" if not en else "Exp. Al-6Cu-4Si-0.11Fe upward"))
ax.errorbar(ho["t"], ho["l"], yerr=[ho["lo"], ho["hi"]], fmt="s", mfc="white", mec="k", ecolor="k", ms=7, capsize=3,
            label=("Exp. Al-6Cu-4Si-0,11Fe horizontal" if not en else "Exp. Al-6Cu-4Si-0.11Fe horizontal"))
for r in rows:
    si = int(r["run"][2]); reg = r["run"].split("_")[1]
    tsl = (TL[si] - TF[si])/TR; l2 = float(r["lambda2_um"])
    ax.plot([0.025, tsl], [l2, l2], color=COR[si], lw=1, alpha=0.5)
    ax.plot(tsl*{"sem": 0.9, "nat": 1.0, "tampa": 1.1}[reg], l2, MRK[reg], color=COR[si], ms=8, mec="white", mew=1.5)
for si in (1, 2, 3):
    ax.plot([], [], "o", color=COR[si], ms=8, label=(f"Sim. 2D Al-6Cu-{si}Si"))
for reg in ("sem", "nat", "tampa"):
    ax.plot([], [], MRK[reg], color="#555555", ms=8, mfc="none", label=NOME[reg][en])
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.01, 500); ax.set_ylim(0.5, 200)
ax.set_xlabel("Tempo local de solidificação, t$_{SL}$ (s)" if not en else "Local solidification time, t$_{SL}$ (s)")
ax.set_ylabel("λ$_2$ (µm)")
ax.grid(True, which="major", color="#e5e5e5", lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(fontsize=7.5, ncol=2, loc="upper left", frameon=False)
fig.savefig(sys.argv[2], dpi=200); print(sys.argv[2])
