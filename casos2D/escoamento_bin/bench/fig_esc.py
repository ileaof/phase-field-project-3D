# -*- coding: utf-8 -*-
r"""Runs com escoamento (source_esc): mapa de Cu com vetores de velocidade no ultimo tempo, e o Cu total x t
(conservacao). Uso: python fig_esc.py <png> <run_ref_sem_escoamento> <run1> [run2 ...]
Arquivos com 7 colunas (X, Y, phi, T, c, U, V); o run de referencia pode ter 5 (sem U, V).
Gravidade horizontal no codigo: g ao longo de -x (seta no grafico)."""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

png, ref, runs = sys.argv[1], sys.argv[2], sys.argv[3:]
NX, DX = 1200, 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    A = np.loadtxt(io.StringIO(s))
    ny = A.shape[0]//NX
    camp = [A[:, k].reshape(ny, NX) for k in range(A.shape[1])]
    return camp

todos = [ref] + runs
serie = {}
fim = {}
for r in todos:
    fs = sorted(glob.glob(os.path.join(r, "output", "*saida_*")), key=tempo)
    L = []
    for f in fs:
        C = ler(f)
        L.append((tempo(f)*1e3, C[4][1:-1, 1:-1].mean()))   # Cu medio nas celulas internas
    serie[r] = np.array(L)
    fim[r] = (tempo(fs[-1])*1e3, ler(fs[-1]))
    print(os.path.basename(r), " Cu medio inicial/final = %.6f / %.6f  (variacao relativa %.2e)"
          % (L[0][1], L[-1][1], L[-1][1]/L[0][1] - 1))

n = len(todos)
fig = plt.figure(figsize=(5.2*n, 8.5), constrained_layout=True)
g = fig.add_gridspec(2, n, height_ratios=[1.6, 1])
vmax = max(fim[r][1][4].max() for r in todos)*100; vmin = min(fim[r][1][4].min() for r in todos)*100
for k, r in enumerate(todos):
    t, C = fim[r]
    p, c = C[2], C[4]
    jt = int(min(p.shape[0], np.where((p > 0.5).any(axis=1))[0].max() + 80))
    ax = fig.add_subplot(g[0, k])
    im = ax.imshow(c[:jt]*100, origin="lower", cmap="viridis", vmin=vmin, vmax=vmax,
                   extent=[0, NX*DX, 0, jt*DX], aspect="equal")
    ax.contour(np.arange(NX)*DX, np.arange(jt)*DX, p[:jt], [0.5], colors="w", linewidths=0.5)
    titulo = f"{os.path.basename(r)}: Cu, {t:.0f} ms"
    if len(C) >= 7:
        U, V = C[5][:jt], C[6][:jt]
        sp = np.hypot(U, V)
        st = 24
        yy, xx = np.mgrid[0:jt:st, 0:NX:st]
        ax.quiver(xx*DX, yy*DX, U[::st, ::st], V[::st, ::st], color="w", scale=None, width=0.002)
        titulo += f"\n|q| max = {sp.max()*1e3:.3f} mm/s"
        ax.annotate("g", xy=(0.04, 0.9), xytext=(0.16, 0.9), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", color="r"), color="r")
    ax.set_title(titulo, fontsize=10); ax.set_xlabel("x (µm)"); ax.set_ylabel("y (µm)")
fig.colorbar(im, ax=fig.axes[:n], shrink=0.6, label="Cu (%mol)")
ax = fig.add_subplot(g[1, :])
for r in todos:
    S = serie[r]
    ax.plot(S[:, 0], (S[:, 1]/S[0, 1] - 1)*100, "o-", ms=3, label=os.path.basename(r))
ax.set_xlabel("t (ms)"); ax.set_ylabel("variação do Cu médio (%)"); ax.legend(); ax.set_title("Conservação do soluto", fontsize=10)
fig.savefig(png, dpi=150); print(png)
