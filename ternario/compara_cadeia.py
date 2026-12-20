# -*- coding: utf-8 -*-
"""Comparacao 2D (casoT) x 3D ao longo das cadeias com referencial movel (cadeia2d.sh / cadeia.sh).
Uso: python compara_cadeia.py <run2d_orig> <run3d_orig> <png> [t1_s t2_s t3_s]
Le o run original e os trechos _c1, _c2, ... de cada cadeia (cadeia.log da t e z acumulados).
Guarda as grandezas por saida em <png>.csv para nao reler os arquivos 3D.
Linha de cima: phi (jet) 2D e corte central 3D nos tempos pedidos, em z real.
Linha de baixo: ponta e frente media x t com a isoterma liquidus; rugosidade (desvio da altura);
celulas de phi intermediario (0,1-0,9) por coluna (indicador do estado pastoso)."""
import sys, glob, os, re
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

r2, r3, png = sys.argv[1], sys.argv[2], sys.argv[3]
want = [float(v) for v in sys.argv[4:]] or [0.35, 0.65, 0.95]
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def trechos(orig):
    out = [(orig, 0.0, 0.0)]
    lg = os.path.join(orig, "cadeia.log")
    if os.path.exists(lg):
        for lin in open(lg).read().splitlines()[1:]:
            c = lin.split()
            d = f"{orig}_c{c[0]}"
            if glob.glob(os.path.join(d, "output", "*saida_*.dat")):
                out.append((d, float(c[1]), float(c[2])))
    return out

def ler(f):
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    dims = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    if len(dims) == 2:
        nx, ny = dims
        A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, usecols=[0, 1, 2], nrows=nx*ny).values
        return A[:nx, 0]*1e6, A[::nx, 1]*1e6, A[:, 2].reshape(ny, nx)[:, None, :]
    nx, ny, nz = dims
    A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, usecols=[0, 2, 3], nrows=nx*ny*nz).values
    return A[:nx, 0]*1e6, A[::nx*ny, 1]*1e6, A[:, 2].reshape(nz, ny, nx)

def medidas(z, p):
    sol = p > 0.5
    n = p.shape[0]
    k = np.where(sol.any(axis=0), n - 1 - np.argmax(sol[::-1], axis=0), 0)
    pk = np.take_along_axis(p, k[None], 0)[0]
    pk1 = np.take_along_axis(p, np.minimum(k + 1, n - 1)[None], 0)[0]
    H = (k + np.clip((pk - 0.5)/np.maximum(pk - pk1, 1e-12), 0, 1)) * (z[1] - z[0])
    mush = ((p > 0.1) & (p < 0.9)).sum(axis=0).mean()
    return H.max(), H.mean(), H.std(), mush

csv = png.replace(".png", ".csv")
antigo = pd.read_csv(csv) if os.path.exists(csv) else pd.DataFrame(columns=["dim", "arq", "t", "ponta", "media", "desvio", "pastoso"])
feitos = set(antigo["arq"])
novos, mapas = [], {}
for d, run in ((2, r2), (3, r3)):
    for pasta, t0, z0 in trechos(run):
        fs = sorted(glob.glob(os.path.join(pasta, "output", "*saida_*.dat")), key=tempo)
        for f in fs:
            t = t0 + tempo(f)
            alvo = any(abs(t - w) < 0.004 for w in want)
            if f in feitos and not alvo:
                continue
            try:
                x, z, p = ler(f)
            except Exception:       # saida ainda sendo escrita
                continue
            if alvo:
                mapas[(d, round(t, 2))] = (x, z + z0, p[:, p.shape[1]//2, :])
            if f not in feitos:
                pt, me, dv, mu = medidas(z, p)
                novos.append(dict(dim=d, arq=f, t=t, ponta=pt + z0, media=me + z0, desvio=dv, pastoso=mu))
                print(f"{d}D t={t*1e3:7.1f} ms ponta={pt+z0:7.2f} media={me+z0:7.2f} desvio={dv:.3f} pastoso={mu:.1f}", flush=True)
H = pd.concat([antigo, pd.DataFrame(novos)], ignore_index=True)
H.to_csv(csv, index=False)

fig = plt.figure(figsize=(14, 9.5), constrained_layout=True)
g = fig.add_gridspec(2, 6, height_ratios=[1.35, 1])
im = None
for jj, w in enumerate(want):
    for d in (2, 3):
        a = fig.add_subplot(g[0, 2*jj + d - 2])
        ch = [k for k in mapas if k[0] == d and abs(k[1] - w) < 0.004]
        if not ch:
            a.text(0.5, 0.5, f"{d}D: sem saída\nem {w:.2f} s", ha="center", transform=a.transAxes); a.axis("off"); continue
        x, z, p = mapas[ch[0]]
        im = a.pcolormesh(x, z, p, cmap="jet", vmin=0, vmax=1, shading="gouraud", rasterized=True)
        a.set_aspect("equal"); a.set_title(f"{d}D, {w:.2f} s" + (" (corte central)" if d == 3 else ""), fontsize=9)
        a.set_xlabel("x (µm)", fontsize=8); a.tick_params(labelsize=7)
        if jj == 0 and d == 2:
            a.set_ylabel("z real (µm)", fontsize=8)
if im is not None:
    fig.colorbar(im, ax=fig.axes, location="right", shrink=0.4, anchor=(0, 1), label="φ")

cores = {2: "#1f77b4", 3: "#d62728"}
a1, a2, a3 = fig.add_subplot(g[1, 0:2]), fig.add_subplot(g[1, 2:4]), fig.add_subplot(g[1, 4:6])
for d in (2, 3):
    S = H[H.dim == d].sort_values("t")
    S = S[np.r_[True, np.diff(S.t.values) > 1e-3]]
    t = S.t.values*1e3
    a1.plot(t, S.ponta, "-", color=cores[d], lw=2, label=f"{d}D ponta")
    a1.plot(t, S.media, "--", color=cores[d], lw=1.5, label=f"{d}D média")
    a2.semilogy(t, S.desvio, "-o", ms=2.5, color=cores[d], label=f"{d}D")
    a3.plot(t, S.pastoso, "-o", ms=2.5, color=cores[d], label=f"{d}D")
a1.set_xlabel("t (ms)"); a1.set_ylabel("altura da frente φ > 0,5 (µm)"); a1.legend(fontsize=8, frameon=False)
a2.set_xlabel("t (ms)"); a2.set_ylabel("rugosidade: desvio da altura (µm)"); a2.legend(fontsize=8, frameon=False)
a3.set_xlabel("t (ms)"); a3.set_ylabel("células com 0,1 < φ < 0,9 por coluna"); a3.legend(fontsize=8, frameon=False)
for a in (a1, a2, a3):
    a.grid(alpha=0.3); a.spines[["top", "right"]].set_visible(False)
fig.suptitle("Al-3Cu-5Nb, G = 100 K/mm, 20 K/s, referencial móvel: código 2D (casoT, 100×320) × código 3D (100×100×320)", fontsize=11)
fig.savefig(png, dpi=140)
print("figura:", png)
