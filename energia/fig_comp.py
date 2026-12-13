# -*- coding: utf-8 -*-
"""Comparacao 2D x 3D, com e sem balanco global de energia, nos mesmos tempos.
Uso: python fig_comp.py <pasta comp (2d_en, 2d_sem, 3d_en, 3d_sem)> <png> [t_ms do corte] [altura max do corte, um]
Usa o que existir: os casos que ainda nao rodaram ficam de fora."""
import sys, glob, os, re
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

base, png = sys.argv[1], sys.argv[2]
t_corte = float(sys.argv[3]) if len(sys.argv) > 3 else 45.0
zmax = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
TAXA, T0, TL = 19.84, 922.0, 920.9          # K/s, K, liquidus de C0 = 0,0196 (m = 640 K)
CASOS = [("2d_sem", "2D sem energia", "#1f77b4", "--"), ("2d_en", "2D com energia", "#1f77b4", "-"),
         ("3d_sem", "3D sem energia", "#d62728", "--"), ("3d_en", "3D com energia", "#d62728", "-")]

def tempo(f):
    return float(re.search(r"time_\s*([0-9.]+)s", f).group(1)) * 1e3

def saidas(c):
    # os nomes comecam com espacos (formato do Fortran): por isso o * antes de saida_
    fs = sorted(glob.glob(os.path.join(base, c, "output", "*saida_*.dat")), key=tempo)
    unicos = {}                      # a ultima saida (75.00 ms) repete a de 74.93 ms: fica so uma por ms
    for f in fs:
        unicos[round(tempo(f))] = f
    return [unicos[k] for k in sorted(unicos)]

def ler(f):
    """Devolve dicionario de campos; 2D: (y, x); 3D: (z, y, x)."""
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nomes = re.findall(r'"([^"]+)"', cab[1])
    A = np.loadtxt(f, skiprows=4)
    dims = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    xfast = A[1, 0] != A[0, 0]
    M = {}
    for k, n in enumerate(nomes):
        v = A[:, k]
        M[n] = v.reshape(dims[::-1]) if xfast else v.reshape(dims).T
    M["dims"] = len(dims)
    return M

h = lambda p: p * p * (3 - 2 * p)
fig = plt.figure(figsize=(13, 7.2), constrained_layout=True)
g = fig.add_gridspec(2, 4, height_ratios=[1.15, 1])
aT, ah, az = fig.add_subplot(g[0, 0:2]), fig.add_subplot(g[0, 2]), fig.add_subplot(g[0, 3])
tt = np.linspace(0, 75, 50)
aT.plot(tt, T0 - TAXA * tt * 1e-3, color="0.5", ls="--", lw=1.5, label="sem energia (T imposta, 2D e 3D)")
aT.axhline(TL, color="0.3", ls=":", lw=1); aT.text(62, TL + 0.03, "liquidus 920,9 K", fontsize=8, color="0.3")
resumo = []
for c, nome, cor, ls in CASOS:
    d = os.path.join(base, c)
    if not os.path.isdir(d):
        continue
    fe = os.path.join(d, "energia.txt")
    tem_E = os.path.isfile(fe)
    if tem_E:
        E = np.loadtxt(fe, comments="#")
        aT.plot(E[:, 1] * 1e3, E[:, 2], color=cor, ls=ls, lw=2, label=nome)
        ah.plot(E[:, 1] * 1e3, E[:, 3], color=cor, ls=ls, lw=2, label=nome)
    ts, hs, zs = [], [], []
    for f in saidas(c):
        M = ler(f); p = M["PhaseField"]; t = tempo(f)
        ts.append(t); hs.append(h(p).mean())
        zc = M["Y"][:, 0] if M["dims"] == 2 else M["Z"][:, 0, 0]
        sol = (p > 0.5).reshape(p.shape[0], -1).any(axis=1)
        zs.append(zc[sol].max() * 1e6 if sol.any() else 0.0)
        resumo.append((c, t, M["Temp"].mean(), hs[-1], zs[-1]))
    if ts:
        if not tem_E:   # sem energia: fracao solida tirada das saidas
            ah.plot(ts, hs, color=cor, ls=ls, marker="o", ms=6, mfc="white", lw=1.5, label=nome)
        az.plot(ts, zs, color=cor, ls=ls, marker="o", ms=6, mfc="white" if "sem" in c else cor, lw=2, label=nome)
aT.set_xlabel("t (ms)"); aT.set_ylabel("T (K)"); aT.legend(fontsize=8, frameon=False, loc="upper right")
aT.set_title("Temperatura", fontsize=10)
ah.set_xlabel("t (ms)"); ah.set_ylabel("⟨h(φ)⟩"); ah.set_title("Fração sólida", fontsize=10)
az.set_xlabel("t (ms)"); az.set_ylabel("ponta da frente (µm)"); az.set_title("Altura da frente (φ > 0,5)", fontsize=10)
for a in (aT, ah, az):
    a.set_xlim(0, 76); a.grid(alpha=0.25); a.spines[["top", "right"]].set_visible(False)
ah.legend(fontsize=7, frameon=False, loc="center right"); az.legend(fontsize=7, frameon=False, loc="center right")

# linha de baixo: cortes no tempo t_corte (Cu e contorno phi = 0,5), so a parte de baixo do dominio
im, eixos = None, []
for j, (c, nome, cor, ls) in enumerate(CASOS):
    a = fig.add_subplot(g[1, j]); eixos.append(a)
    fs = saidas(c)
    if not fs:
        a.set_axis_off(); a.text(0.5, 0.5, nome + "\n(ainda rodando)", ha="center", va="center", transform=a.transAxes)
        continue
    f = min(fs, key=lambda s: abs(tempo(s) - t_corte))
    M = ler(f); p = M["PhaseField"]; C = M["Conc_Solute"]
    if M["dims"] == 3:
        jy = p.shape[1] // 2
        p, C = p[:, jy, :], C[:, jy, :]
        x, y = M["X"][0, jy, :] * 1e6, M["Z"][:, jy, 0] * 1e6
        rot = "corte x–z no meio de y"
    else:
        x, y = M["X"][0, :] * 1e6, M["Y"][:, 0] * 1e6
        rot = "plano x–y"
    im = a.pcolormesh(x, y, C, cmap="viridis", vmin=0.0, vmax=0.04, shading="auto")
    if p.max() > 0.5:
        a.contour(x, y, p, [0.5], colors="w", linewidths=0.8)
    a.set_ylim(0, zmax); a.set_aspect("equal")
    a.set_title(f"{nome}, {tempo(f):.0f} ms ({rot})\nT = {M['Temp'].mean():.2f} K", fontsize=8)
    a.set_xlabel("x (µm)", fontsize=8); a.set_ylabel("altura (µm)", fontsize=8); a.tick_params(labelsize=7)
if im is not None:
    fig.colorbar(im, ax=eixos, shrink=0.7, label="Cu (fração mássica)")
fig.suptitle("Al-4,5Cu, 19,84 K/s, ruído de média zero: balanço global de energia × temperatura imposta, "
             "2D (300×200) e 3D (100×100×200)", fontsize=10)
fig.savefig(png, dpi=130)
for r in resumo:
    print("%-7s t=%5.1f ms  T=%8.3f K  <h>=%.4f  frente=%.2f um" % r)
