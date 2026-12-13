# -*- coding: utf-8 -*-
r"""Runs com graos livres (source_flu), na orientacao do forno: crescimento da esquerda para a direita, g para baixo.
O codigo cresce em +y com g ao longo de +x; a figura mostra a transposta (x do codigo para baixo).
Uso: python fig_flu.py <png> <run> [t1 t2 t3 t4 (ms)]
Colunas: X, Y, phi, T, c, U, V, Grao. Linha de cima: phi (jet) com o contorno dos graos nucleados;
linha de baixo: Cu com vetores de velocidade. Painel extra: trajetoria do centro de cada grao nucleado."""
import sys, glob, re, os
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

png, run = sys.argv[1], sys.argv[2]
tsel = [float(v) for v in sys.argv[3:]]
NX, DX = 1200, 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def ler(f):
    cache = f[:-4] + ".npz"
    if os.path.exists(cache):
        z = np.load(cache); return {k: z[k] for k in z.files}
    A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, engine="c").values
    ny = A.shape[0]//NX
    d = {k: A[:ny*NX, n].reshape(ny, NX).astype(np.float32) for n, k in enumerate(["X", "Y", "p", "T", "c", "U", "V", "g"])}
    np.savez(cache, **d); return d

fs = sorted([f for f in glob.glob(os.path.join(run, "output", "*saida_*.dat")) if os.path.getsize(f) > 1000], key=tempo)
ts = np.array([tempo(f)*1e3 for f in fs])
# trajetorias dos centros dos graos nucleados (gid >= 2, phi > 0,5)
traj = {}
for f, t in zip(fs, ts):
    d = ler(f)
    g = d["g"].astype(int); m = (g >= 2) & (d["p"] > 0.5)
    for k in np.unique(g[m]):
        jj, ii = np.nonzero((g == k) & (d["p"] > 0.5))
        traj.setdefault(k, []).append((t, ii.mean()*DX, jj.mean()*DX, len(ii)*DX*DX))
for k, L in sorted(traj.items()):
    L = np.array(L)
    print(f"grao {k:3d}: t {L[0,0]:6.1f}-{L[-1,0]:6.1f} ms  x_codigo {L[0,1]:6.2f} -> {L[-1,1]:6.2f} um (afundou {L[-1,1]-L[0,1]:+.2f})"
          f"  y {L[0,2]:6.1f} -> {L[-1,2]:6.1f}  area {L[-1,3]:7.1f} um2")

if not tsel:
    tsel = list(ts[np.linspace(0, len(ts)-1, 4).astype(int)])
idx = [int(np.argmin(abs(ts - t))) for t in tsel]
n = len(idx)
fig, ax = plt.subplots(2, n + 1, figsize=(3.3*(n+1) + 1, 7.4), constrained_layout=True,
                       gridspec_kw=dict(width_ratios=[1]*n + [1.1]))
for k, i0 in enumerate(idx):
    d = ler(fs[i0]); ny = d["p"].shape[0]
    ext = [0, ny*DX, NX*DX, 0]   # horizontal = y do codigo (crescimento), vertical = x do codigo (g para baixo)
    a = ax[0, k]
    a.imshow(d["p"].T, cmap="jet", vmin=0, vmax=1, extent=ext, aspect="equal")
    g = d["g"].T
    if (g >= 2).any():
        a.contour(np.arange(ny)*DX, np.arange(NX)*DX, ((g >= 2) & (d["p"].T > 0.5)).astype(float), [0.5], colors="w", linewidths=0.6)
    a.set_title(f"φ, {ts[i0]:.0f} ms", fontsize=10)
    b = ax[1, k]
    im = b.imshow(d["c"].T*100, cmap="viridis", extent=ext, aspect="equal", vmin=1.0, vmax=3.0)
    st = 40
    yy, xx = np.mgrid[0:NX:st, 0:ny:st]
    sp = np.hypot(d["U"], d["V"]).max()
    b.quiver(xx*DX, yy*DX, d["V"].T[::st, ::st], -d["U"].T[::st, ::st], color="w", width=0.003)
    b.set_title(f"Cu e velocidade (max {sp*1e6:.1f} µm/s)", fontsize=9)
    for q in (a, b):
        q.set_xlabel("crescimento → (µm)"); q.set_ylabel("µm")
        q.annotate("", xy=(0.93, 0.25), xytext=(0.93, 0.08), xycoords="axes fraction",
                   arrowprops=dict(arrowstyle="<-", color="r", lw=1.5))
        q.text(0.88, 0.14, "g", color="r", transform=q.transAxes, fontsize=11)
fig.colorbar(im, ax=ax[1, :n], shrink=0.7, label="Cu (%mol)")
a = ax[0, n]
for k, L in sorted(traj.items()):
    L = np.array(L)
    a.plot(L[:, 0], L[:, 1] - L[0, 1], ".-", ms=3, lw=1, label=f"{k}")
a.set_xlabel("t (ms)"); a.set_ylabel("descida do centro (µm)"); a.invert_yaxis()
a.set_title("Afundamento de cada grão", fontsize=10)
if len(traj) <= 12: a.legend(fontsize=6, ncol=2)
a = ax[1, n]
for k, L in sorted(traj.items()):
    L = np.array(L)
    a.plot(L[:, 0], np.sqrt(L[:, 3]/np.pi)*2, ".-", ms=3, lw=1)
a.set_xlabel("t (ms)"); a.set_ylabel("diâmetro equivalente (µm)"); a.set_title("Crescimento dos grãos", fontsize=10)
fig.savefig(png, dpi=150); print(png)
