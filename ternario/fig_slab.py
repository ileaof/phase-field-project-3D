# -*- coding: utf-8 -*-
"""Figuras da fatia quase-2D do ternario: mapas de x_Cu e x_Nb (plano j = Ny/2) com o contorno
phi = 0.5, para os tempos escolhidos, e a altura da ponta ao longo do tempo.
Uso: python fig_slab.py <pasta_do_run> <figura.png> [t1_ms t2_ms ...]"""
import sys, glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

run, png = sys.argv[1], sys.argv[2]
want = [float(v) for v in sys.argv[3:]]
files = sorted(glob.glob(os.path.join(run, "output", "*.dat")),
               key=lambda f: float(f.split("_time_")[1].split("s")[0]))
tms = np.array([float(f.split("_time_")[1].split("s")[0])*1e3 for f in files])
pick = [files[int(np.argmin(abs(tms - w)))] for w in want] if want else files[-3:]

def load(f):
    with open(f) as h:
        h.readline(); h.readline(); h.readline(); z = h.readline()
    nx = int(z.split("I=")[1].split(",")[0]); ny = int(z.split("J=")[1].split(",")[0]); nz = int(z.split("K=")[1].split(",")[0])
    a = np.loadtxt(f, skiprows=4)
    sh = (nz, ny, nx)
    g = lambda c: a[:, c].reshape(sh)[:, ny//2, :]
    x = a[:nx, 0]*1e6; zz = a[::nx*ny, 2]*1e6
    return x, zz, g(3), g(4), g(5), g(6)

tip = []
for f in files:
    x, z, p, T, c1, c2 = load(f)
    rows = np.where((p > 0.5).any(axis=1))[0]
    tip.append(z[rows.max()] if len(rows) else 0.0)
tip = np.array(tip)

n = len(pick)
fig, ax = plt.subplots(2, n + 1, figsize=(3.0*(n + 1), 7.2), constrained_layout=True)
ax = np.atleast_2d(ax)
for c, f in enumerate(pick):
    x, z, p, T, c1, c2 = load(f)
    t = float(f.split("_time_")[1].split("s")[0])*1e3
    for r, (fld, lab, cm, vmax) in enumerate(((c1*100, "Cu (mol%)", "viridis", None), (c2*100, "Nb (mol%)", "magma", None))):
        a_ = ax[r, c]
        im = a_.imshow(fld, origin="lower", extent=[x[0], x[-1], z[0], z[-1]], cmap=cm, aspect="equal")
        a_.contour(x, z, p, levels=[0.5], colors="w", linewidths=0.6)
        a_.set_title(f"{lab}, t = {t:.0f} ms", fontsize=9)
        a_.set_xlabel("x (µm)", fontsize=8); a_.set_ylabel("z (µm)", fontsize=8); a_.tick_params(labelsize=7)
        fig.colorbar(im, ax=a_, shrink=0.8).ax.tick_params(labelsize=7)
ax[0, n].plot(tms, tip, "o-", ms=3, color="#1f4e79")
ax[0, n].set_xlabel("t (ms)", fontsize=8); ax[0, n].set_ylabel("ponta mais alta, phi > 0.5 (µm)", fontsize=8)
ax[0, n].tick_params(labelsize=7); ax[0, n].grid(alpha=0.3)
# perfil de x medio (media em x) no ultimo tempo
x, z, p, T, c1, c2 = load(files[-1])
ax[1, n].plot(c1.mean(1)*100, z, label="Cu", color="#2a7f62")
ax[1, n].plot(c2.mean(1)*100, z, label="Nb", color="#8c2d04")
ax[1, n].set_xlabel("media em x (mol%)", fontsize=8); ax[1, n].set_ylabel("z (µm)", fontsize=8)
ax[1, n].legend(fontsize=8); ax[1, n].tick_params(labelsize=7); ax[1, n].grid(alpha=0.3)
fig.savefig(png, dpi=150)
print("tempos (ms):", np.round(tms, 1)); print("ponta (µm):", np.round(tip, 2))
if len(tms) > 2:
    v = np.diff(tip)/np.diff(tms)
    print("velocidade da ponta (mm/s):", np.round(v, 3))
