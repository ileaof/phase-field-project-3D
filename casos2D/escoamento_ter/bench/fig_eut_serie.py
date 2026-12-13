# -*- coding: utf-8 -*-
r"""Comparacao da serie eutetica grande (serie_eut_gpu.sh) num mesmo instante: uma linha por grupo de rodadas.
phi em azul (liquido) -> vermelho (alfa), eutetico (1-h) psi em amarelo, isoterma do inicio do eutetico
binario (Scheil) da liga. Uso (dentro de ~/pf_eut/grande):
  python fig_eut_serie.py <png> <t_ms> "Si3_sem,Si3_nat,Si3_tampa" ["Si1_sem,Si2_sem,Si3_sem" ...]"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = 0.075
TE2 = {"Si1": (798.5, "α+θ"), "Si2": (814.0, "α+Si"), "Si3": (823.0, "α+Si")}     # Scheil, pycalphad
REG = {"sem": "sem escoamento", "nat": "convecção natural", "tampa": "tampa 3 mm/s"}
png, tq = sys.argv[1], float(sys.argv[2]); linhas = [g.split(",") for g in sys.argv[3:]]
amarelo = ListedColormap([(0.99, 0.75, 0.2, a) for a in np.linspace(0, 1, 256)])
nl, nc = len(linhas), max(len(g) for g in linhas)
fig, axs = plt.subplots(nl, nc, figsize=(3.2*nc + 0.6, 4.9*nl), constrained_layout=True, squeeze=False)
for li, g in enumerate(linhas):
    for ci in range(nc):
        ax = axs[li, ci]
        if ci >= len(g): ax.axis("off"); continue
        run = g[ci]; liga, reg = run.split("_")
        S = ft.arquivos(run); t = min(S, key=lambda v: abs(v - tq)); C = ft.ler(S[t]); p = C["p"]; ny, nx = p.shape
        e = (1 - p**3*(10 - 15*p + 6*p*p))*C["eut"]; ext = [0, nx*DX, 0, ny*DX]; Tcol = C["T"][:, 0]
        ax.imshow(p, origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=ext)
        ax.imshow(e, origin="lower", cmap=amarelo, vmin=0, vmax=0.6, extent=ext)
        Te2, par = TE2[liga]
        if Tcol.min() <= Te2 <= Tcol.max():
            y = np.interp(Te2, Tcol, np.arange(ny)*DX); ax.axhline(y, color="k", ls="--", lw=1)
            ax.text(0.5, y + 0.8, f"{par} (Scheil) {Te2:.0f} K", fontsize=6.5)
        tip = np.where((p > 0.5).any(axis=1))[0].max()*DX
        lin = np.where((e > 0.3).mean(axis=1) > 0.02)[0]
        j1 = lin.max() - int(5/DX) if len(lin) else 0
        fe = e[int(10/DX):j1].mean() if j1 - int(10/DX) >= int(5/DX) else float("nan")
        frente = f"frente {Tcol[lin.max()]:.0f} K" if len(lin) else "sem eutético"
        ax.set_title(f"{liga[2]} % Si, {REG[reg]}\nponta {tip:.1f} µm · {frente} · eut. {fe:.2f}".replace(".", ",").replace("nan", "—"),
                     fontsize=8)
        ax.tick_params(labelsize=6.5)
        print(f"{run} t={t:.1f} ponta {tip:.1f} {frente} fe(convertida) {fe:.3f}", flush=True)
fig.suptitle(f"Al-6Cu-xSi com eutético (90 × 135 µm, GPU), t = {tq:.0f} ms: α (vermelho), líquido (azul), "
             f"eutético (amarelo)", fontsize=10)
fig.savefig(png, dpi=130); print(png)
