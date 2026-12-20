# -*- coding: utf-8 -*-
r"""Animacao do campo de fase (phi) do ternario 2D com escoamento, runs lado a lado.
Uso: python anim_fase_ter.py <gif> <tmax_ms> <run1> [run2 ...]
Linhas de corrente pretas; phi em azul (liquido) -> vermelho (solido) nos runs com escoamento. Quadros = saidas comuns a todos os runs ate tmax."""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft

gif, tmax, runs = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
A = [ft.arquivos(r) for r in runs]
ts = sorted(t for t in set.intersection(*[set(a) for a in A]) if t <= tmax + 1e-6)
DX = ft.DX
fig, axs = plt.subplots(1, len(runs), figsize=(4.6*len(runs) + 1.2, 3.6), constrained_layout=True, squeeze=False)
axs = axs[0]
w = PillowWriter(fps=3)
with w.saving(fig, gif, dpi=110):
    for k, t in enumerate(ts):
        for ax, r, a in zip(axs, runs, A):
            C = ft.ler(a[t]); ax.clear()
            ny, nx = C["p"].shape; x = np.arange(nx)*DX; y = np.arange(ny)*DX
            im = ax.imshow(C["p"], origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=[0, nx*DX, 0, ny*DX])
            if "u" in C and np.abs(C["u"]).max() > 1e-9:
                q = np.hypot(C["u"], C["v"]).max()
                ax.streamplot(x, y, C["u"], C["v"], color="k", density=[1.4, 0.9], linewidth=0.4, arrowsize=0.5)
                ax.set_xlim(0, nx*DX); ax.set_ylim(0, ny*DX)
            ax.set_title(f"{ft.rot(r)}", fontsize=10)
            ax.set_xlabel("x (µm)", fontsize=8); ax.tick_params(labelsize=7)
            ax.annotate("g", xy=(0.03, 0.9), xytext=(0.12, 0.9), xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="->", color="k"), color="k")
        axs[0].set_ylabel("y (µm)", fontsize=8)
        fig.suptitle(f"{os.environ.get('LIGA', 'Al-3Cu-5Nb')} (2D), campo de fase φ — t = {t:.0f} ms", fontsize=11)
        if k == 0: fig.colorbar(im, ax=list(axs), shrink=0.85, label="φ (1 = sólido)")
        w.grab_frame()
    for _ in range(6): w.grab_frame()
print(gif, len(ts), "quadros")
