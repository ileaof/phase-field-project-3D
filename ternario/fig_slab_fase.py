# -*- coding: utf-8 -*-
"""Campo de fase phi da fatia quase-2D (plano j = Ny/2) num trecho da cadeia, em t e z reais.
Uso: python fig_slab_fase.py <pasta_original> <trecho> <png> [t1_ms t2_ms ...] (tempos locais do trecho)"""
import sys, glob, os, re
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

orig, tr, png = sys.argv[1], int(sys.argv[2]), sys.argv[3]
want = [float(v) for v in sys.argv[4:]] or [15.0, 50.0, 100.0]
t0, z0 = 0.0, 0.0
if tr > 0:
    for lin in open(os.path.join(orig, "cadeia.log")).read().splitlines()[1:]:
        c = lin.split()
        if int(c[0]) == tr:
            t0, z0 = float(c[1]), float(c[2])
run = orig if tr == 0 else f"{orig}_c{tr}"
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1)) * 1e3
fs = sorted(glob.glob(os.path.join(run, "output", "*saida_*.dat")), key=tempo)
esc = [min(fs, key=lambda f: abs(tempo(f) - w)) for w in want]

fig, ax = plt.subplots(1, len(esc), figsize=(4.3 * len(esc), 3.9), constrained_layout=True, sharey=True)
ax = np.atleast_1d(ax)
for a, f in zip(ax, esc):
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nx, ny, nz = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    A = np.loadtxt(f, skiprows=4, usecols=(0, 2, 3))
    p = A[:, 2].reshape(nz, ny, nx)[:, ny // 2, :]
    x = A[:nx, 0] * 1e6
    z = A[::nx * ny, 1] * 1e6 + z0
    # mesmo mapa das figuras do binario Al-Cu (jet: liquido azul, solido vermelho)
    im = a.pcolormesh(x, z, p, cmap="jet", vmin=0, vmax=1, shading="gouraud", rasterized=True)
    a.set_aspect("equal"); a.set_xlabel("x (µm)")
    a.set_title(f"t = {t0 + tempo(f) * 1e-3:.3f} s", fontsize=11)
    a.set_ylim(z[0], z[0] + 60)
ax[0].set_ylabel("z real (µm)")
fig.colorbar(im, ax=ax, shrink=0.85, label="φ  (0 = líquido, 1 = sólido)")
fig.suptitle("Al-3Cu-5Nb, solidificação direcional (G = 100 K/mm, V = 0,2 mm/s): campo de fase, slab periódico 600×6×400",
             fontsize=11)
fig.savefig(png, dpi=160)
print("t0 =", t0, "s, z0 =", z0, "um;", [os.path.basename(f).strip() for f in esc])
