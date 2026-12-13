# -*- coding: utf-8 -*-
r"""Animacao de uma rodada com eutetico (escoamento_ter, eutetico = 1): phi em azul (liquido) -> vermelho (alfa),
eutetico (1-h) psi em amarelo, isoterma do eutetico binario (Scheil) e frente eutetica do modelo.
Uso: python anim_eut.py <gif> <T_e2 Scheil (K)> <run> [tmax_ms]     (TIT e DX por variavel de ambiente)"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
from matplotlib.colors import ListedColormap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = float(os.environ.get("DX", "0.075"))

gif, Te2, run = sys.argv[1], float(sys.argv[2]), sys.argv[3]
tmax = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
S = ft.arquivos(run)
ts = sorted(t for t in S if 0 < t <= tmax + 0.5)
amarelo = ListedColormap([(0.99, 0.75, 0.2, a) for a in np.linspace(0, 1, 256)])
fig, ax = plt.subplots(figsize=(5.0, 7.0), constrained_layout=True)
w = PillowWriter(fps=3)
with w.saving(fig, gif, dpi=100):
    for t in ts:
        C = ft.ler(S[t]); p = C["p"]; ny, nx = p.shape
        h = p**3*(10 - 15*p + 6*p*p); e = (1 - h)*C.get("eut", np.zeros_like(p))
        ext = [0, nx*DX, 0, ny*DX]; Tcol = C["T"][:, 0]
        ax.clear()
        ax.imshow(p, origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=ext)
        ax.imshow(e, origin="lower", cmap=amarelo, vmin=0, vmax=0.6, extent=ext)
        if Tcol.min() <= Te2 <= Tcol.max():
            y = np.interp(Te2, Tcol, np.arange(ny)*DX); ax.axhline(y, color="k", ls="--", lw=1)
            ax.text(0.5, y + 0.8, f"α+Si (Scheil) {Te2:.0f} K", fontsize=7)
        fe = e[1:-1, 1:-1].mean()
        lin = np.where((e > 0.3).mean(axis=1) > 0.02)[0]
        sol = np.where((p > 0.5).mean(axis=1) > 0)[0]
        tip = sol.max()*DX if len(sol) else 0
        txt = f"t = {t:.0f} ms   ponta {tip:.1f} µm   eutético {fe:.3f}"
        if len(lin): txt += f"\nfrente eutética {lin.max()*DX:.1f} µm ({Tcol[lin.max()]:.0f} K)"
        ax.set_title(txt.replace(".", ","), fontsize=9)
        ax.set_xlabel("x (µm)", fontsize=8); ax.set_ylabel("y (µm)", fontsize=8); ax.tick_params(labelsize=7)
        fig.suptitle(os.environ.get("TIT", "Al-6Cu-3Si com eutético"), fontsize=9)
        w.grab_frame(); print(f"{t:.1f} ms", flush=True)
print(gif)
