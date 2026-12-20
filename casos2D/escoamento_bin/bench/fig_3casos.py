# -*- coding: utf-8 -*-
r"""Figura para artigo/slide: Cu dos runs longos lado a lado, mesmo instante, mesma escala de cor,
mesma faixa de y ABSOLUTO (sobreposicao das janelas do referencial movel).
Uso: python fig_3casos.py <png> <t_ms> <run1> <run2> ... [--en]"""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

en = "--en" in sys.argv
args = [a for a in sys.argv[1:] if a != "--en"]
png, tq, runs = args[0], float(args[1]), args[2:]
NX, DX = 1200, 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))*1e3
itf = lambda f: int(re.search(r"saida_\s*(\d+)_", f).group(1))

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    A = np.loadtxt(io.StringIO(s)); ny = A.shape[0]//NX
    return [A[:, k].reshape(ny, NX) for k in range(A.shape[1])]

def j0(r, it):           # linhas deslocadas pelo referencial movel ate a iteracao it
    s = 0
    for l in open(os.path.join(r, "log.txt"), errors="ignore"):
        m = re.search(r"referencial movel: it\s+(\d+)\s+desloca\s+(\d+)", l)
        if m and int(m.group(1)) <= it: s += int(m.group(2))
    return s

def rot(r):
    m = re.search(r"_(\d[0-9e.-]*)$", os.path.basename(r.rstrip("/")))
    if not m: return "no flow" if en else "sem escoamento"
    return ("lid U = %.0f mm/s" if en else "U topo = %.0f mm/s") % (float(m.group(1))*1e3)

D = []
for r in runs:
    F = {tempo(f): f for f in glob.glob(os.path.join(r, "output", "*saida_*"))}
    t = min(F, key=lambda x: abs(x - tq)); f = F[t]
    C = ler(f); D.append((r, t, C, j0(r, itf(f))))
ny = D[0][2][2].shape[0]
ya = min(d[3] for d in D); yb = max(d[3] for d in D) + ny          # uniao das janelas (linhas absolutas)
x = np.arange(NX)*DX
fig, axs = plt.subplots(1, len(D), figsize=(4.2*len(D) + 1.0, 4.2), sharey=True, constrained_layout=True)
for k, (ax, (r, t, C, j)) in enumerate(zip(np.atleast_1d(axs), D)):
    y = (np.arange(ny) + j)*DX                     # janela propria do run, eixo y absoluto comum
    a, b = 0, ny
    ax.set_facecolor("0.85")
    im = ax.imshow(C[4][a:b]*100, origin="lower", cmap="viridis", vmin=0.3, vmax=2.8,
                   extent=[0, NX*DX, y[0], y[-1]], aspect="equal")
    ax.contour(x, y, C[2][a:b], [0.5], colors="w", linewidths=0.4)
    p = C[2][a:b]; h = (p > 0.5).sum(axis=0)
    ax.set_title(f"({'abc'[k]}) {rot(r)}", fontsize=11)
    ax.set_xlabel("x (µm)")
    ax.annotate("g", xy=(0.04, 0.92), xytext=(0.13, 0.92), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", color="r", lw=1.2), color="r", fontsize=10, va="center")
    ax.set_ylim(ya*DX, (yb - 1)*DX)
    if re.search(r"_\d", os.path.basename(r.rstrip("/"))):
        ax.annotate("U", xy=(0.97, (y[-1] - ya*DX)/((yb - 1 - ya)*DX) - 0.05), xytext=(0.80, (y[-1] - ya*DX)/((yb - 1 - ya)*DX) - 0.05),
                    xycoords="axes fraction", color="w", fontsize=10, va="center",
                    arrowprops=dict(arrowstyle="->", color="w", lw=1.4))
np.atleast_1d(axs)[0].set_ylabel("y (µm)")
fig.colorbar(im, ax=axs, shrink=0.75, aspect=25, label="Cu (mol%)" if en else "Cu (%mol)")
fig.suptitle((f"t = {D[0][1]:.0f} ms" + ("   (U: lid motion; gray: outside the moving window)" if en else "   (U: movimento do topo; cinza: fora da janela móvel)")),
             fontsize=10)
fig.savefig(png, dpi=300); print(png, [(rot(r), round(t), j) for r, t, C, j in D])
