# -*- coding: utf-8 -*-
r"""Validacao fisica da GPU: compara runs 2D (mesma entrada) ao longo do tempo.
Uso: python compara_fis_gpu.py <png> <run1> <run2> ... (pastas com output/ ; rotulo = nome da pasta)
Por saida: ponta (linha mais alta com phi > 0,5), altura media, desvio-padrao da altura e espacamento
dominante das celulas (pico do espectro da altura h(x)). Embaixo: mapas de Cu no ultimo tempo comum.
Sem referencial movel (yoff = 0), como no fis3."""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

png, runs = sys.argv[1], sys.argv[2:]
NX, DX = 1200, 0.15
passo = lambda f: int(re.search(r"saida_\s*(\d+)_time", f).group(1))
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    A = np.loadtxt(io.StringIO(s))
    return A[:, 2].reshape(-1, NX), A[:, 4].reshape(-1, NX)

def altura(p):
    sol = p > 0.5; n = p.shape[0]
    k = np.where(sol.any(axis=0), n - 1 - np.argmax(sol[::-1], axis=0), 0)
    pk = np.take_along_axis(p, k[None], 0)[0]; pk1 = np.take_along_axis(p, np.minimum(k + 1, n - 1)[None], 0)[0]
    return (k + np.clip((pk - 0.5)/np.maximum(pk - pk1, 1e-12), 0, 1))*DX

def espac(h):
    H = np.abs(np.fft.rfft(h - h.mean()))**2; f = np.fft.rfftfreq(len(h), DX)
    k = 1 + np.argmax(H[1:]); return 1/f[k]

dados, ultimo = {}, {}
for r in runs:
    fs = sorted(glob.glob(os.path.join(r, "output", "*saida_*")), key=passo)
    L = []
    for f in fs:
        p, c = ler(f); h = altura(p)
        L.append((tempo(f)*1e3, h.max(), h.mean(), h.std(), espac(h)))
        ultimo[r] = (tempo(f)*1e3, p, c)
    dados[r] = np.array(L)
    print(os.path.basename(r))
    for t, pt, me, sd, la in L[::2]:
        print(f"  t={t:6.1f} ms ponta={pt:6.2f} media={me:6.2f} desvio={sd:5.2f} espac={la:5.1f} um")

fig = plt.figure(figsize=(13, 8), constrained_layout=True)
g = fig.add_gridspec(2, 4)
for j, (col, lab) in enumerate([(1, "ponta (µm)"), (2, "altura média (µm)"), (3, "desvio da altura (µm)"), (4, "espaçamento dominante (µm)")]):
    ax = fig.add_subplot(g[0, j])
    for r, m in zip(runs, ["o-", "s--", "^:"]):
        ax.plot(dados[r][:, 0], dados[r][:, col], m, ms=4, label=os.path.basename(r))
    ax.set_xlabel("t (ms)"); ax.set_title(lab, fontsize=10)
    if j == 0: ax.legend(fontsize=8)
vmax = max(ultimo[r][2].max() for r in runs)*100
for j, r in enumerate(runs):
    t, p, c = ultimo[r]
    ax = fig.add_subplot(g[1, j])
    ny = p.shape[0]; jt = int(min(ny, (np.where((p > 0.5).any(axis=1))[0].max() + 60)))
    ax.imshow(c[:jt]*100, origin="lower", cmap="viridis", vmax=vmax, extent=[0, NX*DX, 0, jt*DX], aspect="equal")
    ax.contour(np.arange(NX)*DX, np.arange(jt)*DX, p[:jt], [0.5], colors="w", linewidths=0.5)
    ax.set_title(f"{os.path.basename(r)}: Cu em {t:.0f} ms", fontsize=10); ax.set_xlabel("x (µm)")
fig.savefig(png, dpi=150); print(png)
