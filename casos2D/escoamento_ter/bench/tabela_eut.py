# -*- coding: utf-8 -*-
r"""Tabela (PNG) da serie eutetica grande (serie_eut_gpu.sh): ponta aos 80 ms, temperatura da frente eutetica e
fracao de eutetico na faixa ja convertida (10 um ate 5 um abaixo da frente) aos 115 ms, contra o Scheil (binario + ternario).
Rodadas ainda nao terminadas aparecem como "em execução" ou "na fila".
Uso: python tabela_eut.py <png>      (roda dentro de ~/pf_eut/grande)"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = 0.075
SCHEIL = {1: 0.140, 2: 0.215, 3: 0.297}          # eutetico binario + ternario (pycalphad, Hallstedt 2015)
REG = [("sem", "sem"), ("nat", "natural"), ("tampa", "tampa 3 mm/s")]
v = lambda x, f: f.format(x).replace(".", ",")

def medidas(run):
    if not (os.path.exists(f"{run}/tempo.txt") and "TEMPO" in open(f"{run}/tempo.txt").read()):
        return "em execução" if os.path.isdir(run) else "na fila"
    S = ft.arquivos(run); r = {}
    C = ft.ler(S[min(S, key=lambda t: abs(t - 80))]); p = C["p"]
    r["tip"] = np.where((p > 0.5).any(axis=1))[0].max()*DX
    C = ft.ler(S[max(S)]); p = C["p"]; e = (1 - p**3*(10 - 15*p + 6*p*p))*C["eut"]
    lin = np.where((e > 0.3).mean(axis=1) > 0.02)[0]; r["Tf"] = C["T"][lin.max(), 0]
    j1 = lin.max() - int(5/DX)                     # faixa ja convertida: de 10 um ate 5 um abaixo da frente
    r["fe"] = e[int(10/DX):j1].mean() if j1 - int(10/DX) >= int(5/DX) else None
    print(run, r, flush=True); return r

M = {(si, k): medidas(f"Si{si}_{k}") for si in (1, 2, 3) for k, _ in REG}
cab = ["", "Escoamento", "1 % Si", "2 % Si", "3 % Si"]
grupos = [("Ponta aos 80 ms (µm)", "tip", "{:.1f}"), ("Frente eutética (K)", "Tf", "{:.0f}"),
          ("Fração de eutético", "fe", "{:.2f}")]
linhas = []
for nome, chave, fmt in grupos:
    for i, (k, rot) in enumerate(REG):
        linhas.append([nome if i == 1 else "", rot] +
                      [((v(M[(si, k)][chave], fmt) if M[(si, k)][chave] is not None else "—")
                        if isinstance(M[(si, k)], dict) else M[(si, k)]) for si in (1, 2, 3)])
linhas.append(["Fração de eutético", "Scheil"] + [v(SCHEIL[si], "{:.2f}") for si in (1, 2, 3)])

fig, ax = plt.subplots(figsize=(8.8, 5.6)); ax.axis("off")
t = ax.table(cellText=linhas, colLabels=cab, loc="center", cellLoc="center", colWidths=[0.27, 0.21, 0.16, 0.16, 0.16])
t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 1.75)
n = len(linhas)
for (r, c), cel in t.get_celld().items():
    cel.set_edgecolor("#d0d0d0")
    if r == 0:
        cel.set_facecolor("#1f3b5c"); cel.get_text().set_color("white"); cel.get_text().set_fontweight("bold")
        continue
    g = (r - 1)//3
    if c == 0:
        cel.set_facecolor("white"); cel.get_text().set_fontweight("bold")
        if r < n:
            cel.visible_edges = "LR" + ("T" if (r - 1) % 3 == 0 else "") + ("B" if (r - 1) % 3 == 2 else "")
    elif r == n:
        cel.set_facecolor("#fff4d6")
    elif g == 1:
        cel.set_facecolor("#fafafa")
    if cel.get_text().get_text() in ("em execução", "na fila"):
        cel.get_text().set_color("#999999"); cel.get_text().set_fontstyle("italic")
ax.set_title("Al-6Cu-xSi com fechamento eutético (phase-field 2D, 90 × 135 µm, GPU)", fontsize=12, fontweight="bold", pad=4)
fig.text(0.5, 0.0,
         "Δx = 0,075 µm · G = 10⁶ K/m · V = 1 mm/s · eutético homogeneizado (μ = 1,21·10⁻⁴ m/(s K²), ΔTn = 2 K)\n"
         "Frente eutética: linha mais alta com > 2 % das células com (1−h)ψ > 0,3, aos 115 ms\n"
         "Fração de eutético: média de (1−h)ψ de y = 10 µm até 5 µm abaixo da frente, aos 115 ms (— : faixa convertida < 5 µm)\n"
         "Scheil (pycalphad, Hallstedt 2015): eutético binário + ternário; α+Si começa a 823 K (3 % Si)",
         ha="center", fontsize=8, color="#444444")
fig.savefig(sys.argv[1], dpi=200, bbox_inches="tight"); print(sys.argv[1])
