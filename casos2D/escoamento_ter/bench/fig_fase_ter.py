# -*- coding: utf-8 -*-
r"""Campo de fase (phi) do ternario 2D com escoamento: linhas = runs, colunas = instantes.
Uso: python fig_fase_ter.py <png> <t1_ms,t2_ms,...> <run1> [run2 ...]
Linhas de corrente pretas; phi em azul (liquido) -> vermelho (solido) nos runs com escoamento."""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
png, ts, runs = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], sys.argv[3:]
DX = ft.DX
fig, axs = plt.subplots(len(runs), len(ts), figsize=(3.6*len(ts) + 1, 2.6*len(runs) + 0.5),
                        constrained_layout=True, squeeze=False)
for i, r in enumerate(runs):
    A = ft.arquivos(r)
    for j, tq in enumerate(ts):
        t = min(A, key=lambda v: abs(v - tq)); C = ft.ler(A[t]); ax = axs[i, j]
        ny, nx = C["p"].shape; x = np.arange(nx)*DX; y = np.arange(ny)*DX
        im = ax.imshow(C["p"], origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=[0, nx*DX, 0, ny*DX])
        if "u" in C and np.abs(C["u"]).max() > 1e-9:
            ax.streamplot(x, y, C["u"], C["v"], color="k", density=[1.4, 0.9], linewidth=0.4, arrowsize=0.5)
            ax.set_xlim(0, nx*DX); ax.set_ylim(0, ny*DX)
        ax.set_title(f"{ft.rot(r)} — {t:.0f} ms", fontsize=9); ax.tick_params(labelsize=7)
        if j == 0: ax.set_ylabel("y (µm)", fontsize=8)
        if i == len(runs) - 1: ax.set_xlabel("x (µm)", fontsize=8)
fig.colorbar(im, ax=axs, shrink=0.6, label="φ (1 = sólido)")
fig.savefig(png, dpi=150); print(png)
