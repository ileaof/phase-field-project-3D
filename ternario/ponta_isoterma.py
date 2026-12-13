# -*- coding: utf-8 -*-
r"""Cadeias 2D do caso B (casoT, referencial movel): posicao da ponta, temperatura na ponta e super-resfriamento
da ponta dT = T_L(x0) - T(ponta), e o Cu do liquido no topo da janela, ao longo do tempo.
Uso: python ponta_isoterma.py <png> <run_orig_1> [<run_orig_2> ...]   (pastas com cadeia.log e _c1, _c2, ...)
Colunas das saidas 2D ternarias: X, Y, phi, T, Cu, Nb. T_L(x0) = 936,58 K (Al-3Cu-5Nb)."""
import sys, glob, re, io, os
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

png, runs = sys.argv[1], sys.argv[2:]
TL0 = 936.58
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def trechos(orig):
    out = [(orig, 0.0, 0.0)]
    lg = os.path.join(orig, "cadeia.log")
    for lin in open(lg).read().splitlines()[1:]:
        c = lin.split(); d = f"{orig}_c{c[0]}"
        if glob.glob(os.path.join(d, "output", "*saida_*.dat")):
            out.append((d, float(c[1]), float(c[2])))
    return out

def ler(f):
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nx, ny = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, usecols=[1, 2, 3, 4], nrows=nx*ny).values
    return nx, ny, A[::nx, 0]*1e6, A[:, 1].reshape(ny, nx), A[:, 2].reshape(ny, nx), A[:, 3].reshape(ny, nx)

dados = {}
for r in runs:
    L = []
    for pasta, t0, z0 in trechos(r):
        for f in sorted(glob.glob(os.path.join(pasta, "output", "*saida_*.dat")), key=tempo):
            if os.path.getsize(f) < 1000:
                continue
            try:
                nx, ny, y, p, T, c = ler(f)
            except Exception:
                continue
            sol = (p > 0.5).any(axis=1)
            jt = np.where(sol)[0].max()
            it = np.argmax(p[jt])
            L.append((t0 + tempo(f), y[jt] + z0, T[jt, it], TL0 - T[jt, it], c[-3:, :].mean()*100, y[-1] - y[jt]))
    dados[r] = np.array(sorted(L))
    print(os.path.basename(r))
    for t, z, T, dT, cu, liq in dados[r][::4]:
        print(f"  t={t:5.3f} s ponta={z:7.1f} um  T_ponta={T:7.2f} K  dT_ponta={dT:6.2f} K  Cu topo={cu:5.2f} %mol  liquido acima={liq:5.1f} um")

fig, ax = plt.subplots(1, 3, figsize=(15, 4.5), constrained_layout=True)
for r in runs:
    D = dados[r]; lab = os.path.basename(r)
    ax[0].plot(D[:, 0], D[:, 1], ".-", label=lab)
    ax[1].plot(D[:, 0], D[:, 3], ".-", label=lab)
    ax[2].plot(D[:, 0], D[:, 4], ".-", label=lab)
ax[0].set_ylabel("ponta (µm, z real)"); ax[1].set_ylabel("super-resfriamento da ponta T_L(x0) − T (K)")
ax[2].set_ylabel("Cu no topo da janela (%mol)"); ax[2].axhline(1.3447, color="k", ls=":", lw=1)
for a in ax:
    a.set_xlabel("t (s)"); a.legend(fontsize=8)
fig.savefig(png, dpi=150); print(png)
