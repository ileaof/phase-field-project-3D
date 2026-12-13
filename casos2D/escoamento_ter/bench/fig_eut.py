# -*- coding: utf-8 -*-
r"""Eutetico no ternario Al-Cu-Si (escoamento_ter, eutetico = 1): phi em azul (liquido) -> vermelho (alfa) e
eutetico (1-h) psi sobreposto em amarelo; isotermas do inicio do eutetico binario (Scheil) e do ternario.
Uso: python fig_eut.py <png> <T_e2 Scheil (K)> <run> <t1,t2,... (ms do trecho)>"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = float(os.environ.get("DX", "0.075"))
TE3 = 797.0

png, Te2, run, ts = sys.argv[1], float(sys.argv[2]), sys.argv[3], [float(v) for v in sys.argv[4].split(",")]
S = ft.arquivos(run)
amarelo = ListedColormap([(0.99, 0.75, 0.2, a) for a in np.linspace(0, 1, 256)])
fig, axs = plt.subplots(1, len(ts), figsize=(3.3*len(ts) + 1.0, 6.0), constrained_layout=True, squeeze=False)
for ax, tq in zip(axs[0], ts):
    t = min(S, key=lambda v: abs(v - tq)); C = ft.ler(S[t]); p = C["p"]; ny, nx = p.shape
    h = p**3*(10 - 15*p + 6*p*p); e = (1 - h)*C.get("eut", np.zeros_like(p))
    ext = [0, nx*DX, 0, ny*DX]
    ax.imshow(p, origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=ext)
    ax.imshow(e, origin="lower", cmap=amarelo, vmin=0, vmax=0.6, extent=ext)
    Tcol = C["T"][:, 0]
    for Tl, cor, nome in ((Te2, "k", f"α+Si (Scheil) {Te2:.0f} K"), (TE3, "#555555", f"ternário {TE3:.0f} K")):
        if Tcol.min() <= Tl <= Tcol.max():
            y = np.interp(Tl, Tcol, np.arange(ny)*DX); ax.axhline(y, color=cor, ls="--", lw=1)
            ax.text(0.5, y + 0.6, nome, fontsize=7, color=cor)
    fe = e[1:-1, 1:-1].mean()
    lin = np.where((e > 0.3).mean(axis=1) > 0.02)[0]     # linhas com >= 2 % das celulas eutetica de fato
    jf = lin.max() if len(lin) else 0; yf = jf*DX; Tf = Tcol[jf]
    ax.set_title(f"t = {t:.1f} ms, eutético {fe:.3f}\nfrente eutética y = {yf:.1f} µm, T = {Tf:.1f} K".replace(".", ","), fontsize=8.5)
    ax.set_xlabel("x (µm)", fontsize=8); ax.tick_params(labelsize=7)
    print(f"t={t:.2f} ms  fracao eutetica {fe:.4f}  frente y={yf:.2f} um  T_frente={Tf:.2f} K  T base {Tcol[0]:.2f} K")
axs[0, 0].set_ylabel("y (µm)", fontsize=8)
fig.suptitle(os.environ.get("TIT", "Al-6Cu-3Si com fechamento eutético: α (vermelho), líquido (azul), eutético (amarelo)"), fontsize=10)
fig.savefig(png, dpi=150); print(png)
