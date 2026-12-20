# -*- coding: utf-8 -*-
"""Comparacao 2D (casoT) x 3D (codigo 3D) do ternario nos mesmos tempos, como no binario.
Uso: python compara_2d3d.py <run_2d> <run_3d> <png> [t1_ms t2_ms t3_ms]
2D: X, Y, phi, T, Cu, Nb (y = crescimento). 3D: X, Y, Z, phi, T, Cu, Nb (z = crescimento).
Linha de cima: phi (jet) do 2D e do corte central do 3D nos tempos escolhidos.
Linha de baixo: ponta e altura media da frente x t; perfis medios de Cu e Nb no ultimo tempo."""
import sys, glob, os, re
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

r2, r3, png = sys.argv[1], sys.argv[2], sys.argv[3]
want = [float(v) for v in sys.argv[4:]] or [45.0, 90.0, 150.0]
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1)) * 1e3
# opcionais por variavel de ambiente: TITULO (titulo da figura), XMAX (recorte em x dos mapas, um)
TITULO = os.environ.get("TITULO")
XMAX = float(os.environ.get("XMAX", "0"))

def lista(run):
    fs = sorted(glob.glob(os.path.join(run, "output", "*saida_*.dat")), key=tempo)
    u = {}
    for f in fs:
        u[round(tempo(f))] = f
    return [u[k] for k in sorted(u)]

def ler(f):
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    dims = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    A = np.loadtxt(f, skiprows=4)
    if len(dims) == 2:
        nx, ny = dims
        g = lambda c: A[:, c].reshape(ny, nx)
        return dict(x=A[:nx, 0]*1e6, z=A[::nx, 1]*1e6, phi=g(2), cu=g(4), nb=g(5), dim=2)
    nx, ny, nz = dims
    g = lambda c: A[:, c].reshape(nz, ny, nx)
    return dict(x=A[:nx, 0]*1e6, z=A[::nx*ny, 2]*1e6, phi=g(3), cu=g(5), nb=g(6), dim=3)

def frente(M):
    p = M["phi"]
    sol = p > 0.5
    eixo = (1,) if M["dim"] == 2 else (1, 2)
    k = np.where(sol.any(axis=0), p.shape[0] - 1 - np.argmax(sol[::-1], axis=0), 0)   # mapa da altura (indice)
    dz = M["z"][1] - M["z"][0]
    return (k.max() * dz, k.mean() * dz, sol.mean(axis=eixo))

L2, L3 = lista(r2), lista(r3)
t2 = np.array([tempo(f) for f in L2]); t3 = np.array([tempo(f) for f in L3])
comuns = [t for t in t2 if np.min(np.abs(t3 - t)) < 0.5]
print("tempos comuns (ms):", [round(t, 1) for t in comuns])

fig = plt.figure(figsize=(14, 8.6), constrained_layout=True)
g = fig.add_gridspec(2, 2 * len(want))
hist = {2: [], 3: []}
cache = {}
for t in comuns:
    for d, L, tt in ((2, L2, t2), (3, L3, t3)):
        f = L[int(np.argmin(np.abs(tt - t)))]
        M = ler(f); cache[(d, round(t))] = M
        hist[d].append((t,) + frente(M)[:2])
        print(f"{d}D t={t:6.1f} ms  ponta={hist[d][-1][1]:6.2f} um  media={hist[d][-1][2]:6.2f} um")
for jj, w in enumerate(want):
    t = min(comuns, key=lambda s: abs(s - w))
    for d in (2, 3):
        M = cache[(d, round(t))]
        p = M["phi"] if d == 2 else M["phi"][:, M["phi"].shape[1] // 2, :]
        a = fig.add_subplot(g[0, 2 * jj + (d - 2)])
        im = a.pcolormesh(M["x"], M["z"], p, cmap="jet", vmin=0, vmax=1, shading="gouraud", rasterized=True)
        ztopo = (np.nonzero((M["phi"] > 0.01).reshape(M["phi"].shape[0], -1).any(axis=1))[0].max() + 25) * (M["z"][1] - M["z"][0])
        a.set_ylim(0, min(M["z"][-1], max(ztopo, 12.0)))
        if XMAX:
            a.set_xlim(0, XMAX)
        a.set_aspect("equal"); a.set_title(f"{d}D, {t:.0f} ms" + (" (corte central)" if d == 3 else ""), fontsize=9)
        a.set_xlabel("x (µm)", fontsize=8); a.tick_params(labelsize=7)
        if jj == 0 and d == 2:
            a.set_ylabel("altura (µm)", fontsize=8)
fig.colorbar(im, ax=fig.axes, location="right", shrink=0.45, anchor=(0, 1), label="φ")

nb = len(want)
a1 = fig.add_subplot(g[1, 0:nb])
for d, cor in ((2, "#1f77b4"), (3, "#d62728")):
    H = np.array(hist[d])
    a1.plot(H[:, 0], H[:, 1], "-o", color=cor, ms=4, lw=2, label=f"{d}D ponta")
    a1.plot(H[:, 0], H[:, 2], "--", color=cor, lw=1.5, label=f"{d}D altura média")
a1.set_xlabel("t (ms)"); a1.set_ylabel("altura da frente φ > 0,5 (µm)"); a1.grid(alpha=0.3)
a1.legend(fontsize=8, frameon=False); a1.spines[["top", "right"]].set_visible(False)

a2 = fig.add_subplot(g[1, nb:])
t = comuns[-1]
for d, cor in ((2, "#1f77b4"), (3, "#d62728")):
    M = cache[(d, round(t))]
    eixo = (1,) if d == 2 else (1, 2)
    a2.plot(M["cu"].mean(axis=eixo) * 100, M["z"], color=cor, lw=2, label=f"{d}D Cu")
    a2.plot(M["nb"].mean(axis=eixo) * 100, M["z"], color=cor, lw=2, ls="--", label=f"{d}D Nb")
a2.set_xlabel(f"composição média no plano (mol%), t = {t:.0f} ms"); a2.set_ylabel("altura (µm)")
a2.grid(alpha=0.3); a2.legend(fontsize=8, frameon=False); a2.spines[["top", "right"]].set_visible(False)
fig.suptitle(TITULO or "Al-3Cu-5Nb ternário, G = 100 K/mm, 20 K/s: código 2D (casoT, 100×320) × código 3D (100×100×320), mesmos parâmetros",
             fontsize=11)
fig.savefig(png, dpi=140)
