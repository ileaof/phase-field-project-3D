# -*- coding: utf-8 -*-
"""2D casoE 1200x800: com balanco global de energia x temperatura imposta, mesmos tempos.
Uso: python fig_d2.py <pasta_energia> <png>"""
import sys, glob, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
base, png = sys.argv[1], sys.argv[2]
def ler(f):
    A = np.loadtxt(f, skiprows=4)
    x, y = np.unique(A[:, 0]), np.unique(A[:, 1])
    if A[1, 0] != A[0, 0]:   # x varia mais rapido
        sh = (len(y), len(x)); M = lambda c: A[:, c].reshape(sh)
    else:
        sh = (len(x), len(y)); M = lambda c: A[:, c].reshape(sh).T
    return x, y, M(2), M(3), M(4)
casos = [("d2_sem", "temperatura imposta (sem energia)"), ("d2_en", "balanço global de energia (Fourier)")]
fs = [sorted(glob.glob(os.path.join(base, c, "saida_*.dat")), key=lambda s: float(s.split("_t")[-1][:-4])) for c, _ in casos]
nt = len(fs[0])
fig, ax = plt.subplots(2, nt, figsize=(2.9*nt, 5.4), constrained_layout=True)
res = []
for i, (c, tit) in enumerate(casos):
    for j, f in enumerate(fs[i]):
        x, y, p, T, C = ler(f); t = float(f.split("_t")[-1][:-4])*1e3
        im = ax[i, j].imshow(C, origin="lower", extent=[x[0]*1e6, x[-1]*1e6, y[0]*1e6, y[-1]*1e6], cmap="viridis", vmin=0.01, vmax=0.08)
        ax[i, j].contour(x*1e6, y*1e6, p, [0.5], colors="w", linewidths=0.5)
        ax[i, j].set_title(f"{t:.0f} ms, T = {T.mean():.2f} K", fontsize=8)
        ax[i, j].tick_params(labelsize=6)
        res.append((c, t, T.mean(), p.mean(), (p > 0.5).any(axis=1).nonzero()[0].max() if p.shape[0] == len(y) else 0))
    ax[i, 0].set_ylabel(tit + "\ny (µm)", fontsize=8)
fig.colorbar(im, ax=ax, shrink=0.8, label="Cu (fração mássica)")
fig.suptitle("Al-4,5Cu 2D (1200×800), 19,84 K/s: mesmo ruído de partida não garantido (semente aleatória)", fontsize=9)
fig.savefig(png, dpi=140)
for r in res: print(r)
