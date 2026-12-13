# -*- coding: utf-8 -*-
"""Compara dois runs 3D (ex.: 2 varreduras x 1 varredura) nos mesmos tempos:
fracao solida, altura media e maxima da frente, perfis medios em z de Cu e Nb.
Uso: python compara_varredura.py <runA> <runB> <png>"""
import sys, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

A, B, png = sys.argv[1:4]
tempo = lambda f: float(f.split("_time_")[1].split("s")[0])

def ler(f):
    h = open(f).readlines(3000)[3]
    nx = int(h.split("I=")[1].split(",")[0]); ny = int(h.split("J=")[1].split(",")[0]); nz = int(h.split("K=")[1].split(",")[0])
    d = np.loadtxt(f, skiprows=4, usecols=(2, 3, 5, 6))
    s = (slice(None), slice(2, ny-2), slice(2, nx-2))
    p, c1, c2 = (d[:, i].reshape(nz, ny, nx)[s] for i in (1, 2, 3))
    z = d[::nx*ny, 0]*1e6
    alt = np.array([[z[np.where(p[:, j, i] > 0.5)[0].max()] if (p[:, j, i] > 0.5).any() else 0
                     for i in range(p.shape[2])] for j in range(p.shape[1])])
    return z, p.mean(), alt.mean(), alt.max(), c1.mean(axis=(1, 2))*100, c2.mean(axis=(1, 2))*100

fa = sorted(glob.glob(A + "/output/*.dat"), key=tempo); fb = sorted(glob.glob(B + "/output/*.dat"), key=tempo)
fig, ax = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
print("t(ms)   fs_A    fs_B    altmed_A altmed_B  altmax_A altmax_B  max|dCu| max|dNb| (mol%)")
for k, (a, b) in enumerate(zip(fa, fb)):
    za, fsa, ama, axa, c1a, c2a = ler(a); zb, fsb, amb, axb, c1b, c2b = ler(b)
    t = tempo(a)*1e3
    print(f"{t:5.1f}  {fsa:.4f}  {fsb:.4f}  {ama:7.3f}  {amb:7.3f}   {axa:7.3f}  {axb:7.3f}   {abs(c1a-c1b).max():.4f}  {abs(c2a-c2b).max():.4f}")
    cor = plt.cm.viridis(k/max(1, len(fa)-1))
    ax[0].plot(c1a, za, color=cor, lw=1.8, label=f"{t:.0f} ms"); ax[0].plot(c1b, zb, color=cor, lw=1, ls="--")
    ax[1].plot(c2a, za, color=cor, lw=1.8); ax[1].plot(c2b, zb, color=cor, lw=1, ls="--")
    ax[2].plot(t, ama, "o", color="#1f4e79"); ax[2].plot(t, amb, "x", color="#c0504d", ms=8)
ax[0].set_xlabel("Cu médio no plano (mol%)"); ax[0].set_ylabel("z (µm)"); ax[0].legend(fontsize=7, title="cheia: A, tracejada: B", title_fontsize=7)
ax[1].set_xlabel("Nb médio no plano (mol%)"); ax[1].set_ylabel("z (µm)")
ax[2].set_xlabel("t (ms)"); ax[2].set_ylabel("altura média da frente (µm)"); ax[2].legend(["A", "B"], fontsize=8)
for a_ in ax: a_.grid(alpha=.3)
fig.suptitle(f"A = {A.split('/')[-1]}   ×   B = {B.split('/')[-1]}", fontsize=10)
fig.savefig(png, dpi=140)
