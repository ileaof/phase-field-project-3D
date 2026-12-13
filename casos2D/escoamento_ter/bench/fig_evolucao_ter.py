# -*- coding: utf-8 -*-
r"""Evolucao temporal do ternario 2D com escoamento: altura da ponta, fracao solida e Cu/Nb medio no solido.
Uso: python fig_evolucao_ter.py <png> <tmax_ms> <run1> [run2 ...] [--en]"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft

EN = "--en" in sys.argv; args = [a for a in sys.argv[1:] if a != "--en"]
png, tmax, runs = args[0], float(args[1]), args[2:]
COR = ["#257de0", "#f47230", "#00b894"]          # slots categoricos 1-3 (fixos por run)
TX = ("#191919", "#666666")
ROT_EN = {"sem escoamento": "no flow", "convecção natural": "natural convection"}

dados = {}
for r in runs:
    A = ft.arquivos(r); ts = sorted(t for t in A if t <= tmax + 1e-6); L = []
    for t in ts:
        C = ft.ler(A[t]); p = C["p"]; s = p > 0.9
        ponta = np.where((p > 0.5).any(axis=1))[0].max()*ft.DX
        L.append((t, ponta, (p > 0.5).mean(), C["cu"][s].mean()*100, C["nb"][s].mean()*100))
    dados[r] = np.array(L); print(r, len(L), "saidas")

def nome(r):
    n = ft.rot(r)
    return (ROT_EN.get(n, n.replace("U topo", "lid U"))) if EN else n

tit = (["Tip height (µm)", "Solid fraction (φ > 0.5)", "Mean Cu in solid (mol %)", "Mean Nb in solid (mol %)"] if EN else
       ["Altura da ponta (µm)", "Fração sólida (φ > 0,5)", "Cu médio no sólido (%mol)", "Nb médio no sólido (%mol)"])
fig, axs = plt.subplots(2, 2, figsize=(10, 6.6), constrained_layout=True, sharex=True)
H = 60.0
for k, ax in enumerate(axs.flat):
    for i, r in enumerate(runs):
        D = dados[r]
        nat = r.endswith("_nat")      # coincide com o sem escoamento: tracejado por cima para os dois aparecerem
        ax.plot(D[:, 0], D[:, k + 1], color=COR[i], lw=1.6 if nat else 2.4, ls=(0, (4, 3)) if nat else "-",
                marker=None if nat else "o", ms=3.5, label=nome(r), zorder=3 if nat else 2)
    ax.set_title(tit[k], fontsize=10, color=TX[0], loc="left")
    ax.grid(color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color("#bbbbbb")
    ax.tick_params(colors=TX[1], labelsize=8)
    if k >= 2: ax.set_xlabel("t (ms)", color=TX[1], fontsize=9)
    ax.axvspan(195, tmax + 8, color="#f0f0f0", zorder=0, lw=0)
    ax.set_xlim(0, tmax + 8)
axs[0, 1].text(198, 0.08, "domínio cheio\n(sem escoamento)" if not EN else "domain full\n(no flow)",
               color=TX[1], fontsize=8, va="bottom")
ax0 = axs[0, 0]
ax0.axhline(H, color=TX[1], lw=0.8, ls="--")
ax0.text(5, H - 4, "topo do domínio" if not EN else "domain top", color=TX[1], fontsize=8)
# rotulos diretos: sem escoamento e conveccao natural coincidem -> um rotulo so
Ds, Dl = dados[runs[0]], dados[runs[-1]]
ax0.annotate(nome(runs[-1]), (Dl[8, 0], Dl[8, 1]), xytext=(-8, 0), textcoords="offset points", ha="right", va="center", fontsize=8, color=TX[0])
ax0.annotate(nome(runs[0]) + ("\n≈ " + nome(runs[1]) if len(runs) > 2 else ""), (Ds[11, 0], Ds[11, 1]), xytext=(8, 0),
             textcoords="offset points", ha="left", va="center", fontsize=8, color=TX[0])
axs[0, 1].legend(frameon=False, fontsize=8, labelcolor=TX[0], loc="upper left")
fig.suptitle("Al-3Cu-5Nb (2D), 600×400 (90×60 µm), 19,84 K/s" if not EN else
             "Al-3Cu-5Nb (2D), 600×400 (90×60 µm), 19.84 K/s", fontsize=11, color=TX[0])
fig.savefig(png, dpi=200, facecolor="white"); print(png)
