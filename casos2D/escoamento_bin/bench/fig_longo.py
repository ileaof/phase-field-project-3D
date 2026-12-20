# -*- coding: utf-8 -*-
r"""Runs longos com referencial movel: compara com escoamento x sem escoamento em coordenada ABSOLUTA
(y_abs = y + yoff; yoff lido do log.txt, 'referencial movel: it N ... yoff = Y um').
Uso: python fig_longo.py <prefixo_png> <run_sem> <run_com1> [run_com2 ...]
Gera: <prefixo>_mapas.png (ultimo tempo comum: Cu + linhas de corrente, dCu alinhado),
      <prefixo>_segregacao.png (Cu no solido e no liquido entre celulas ao longo de x; frente x t; n. de celulas x t),
      <prefixo>_anim.gif (sem | com ultimo run | dCu, todos os tempos)."""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter

pre, sem, runs = sys.argv[1], sys.argv[2], sys.argv[3:]
NX, NY, DX = 1200, 800, 0.15
JB = 133              # faixa de baixo da janela (20 µm) usada para o Cu no solido
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))*1e3
itf = lambda f: int(re.search(r"saida_\s*(\d+)_", f).group(1))

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    L = s.split("\n"); nc = len(L[0].split())
    L = [l for l in L if len(l.split()) == nc]
    if len(L) < NX*NY: raise IOError("incompleto: " + f)
    A = np.loadtxt(io.StringIO("\n".join(L[:NX*NY])))
    ny = A.shape[0]//NX
    return [A[:, k].reshape(ny, NX) for k in range(A.shape[1])]

def deslocamentos(r):
    L = [(0, 0)]
    for l in open(os.path.join(r, "log.txt"), errors="ignore"):
        m = re.search(r"referencial movel: it\s+(\d+)\s+desloca\s+(\d+)", l)
        if m: L.append((int(m.group(1)), L[-1][1] + int(m.group(2))))
    return np.array(L)

def jdesl(D, it):        # linhas deslocadas ate a iteracao it (deslocamento ocorre antes da escrita do mesmo passo)
    return int(D[D[:, 0] <= it, 1][-1])

import time as _t
def arquivos(r):   # ignora o arquivo que ainda esta sendo escrito (modificado ha menos de 90 s)
    return {round(tempo(f)): f for f in glob.glob(os.path.join(r, "output", "*saida_*"))
            if _t.time() - os.path.getmtime(f) > 90}

def rot(r):
    m = re.search(r"_(\d[0-9e.-]*)$", os.path.basename(r.rstrip("/")))
    return "U topo = %.1f mm/s" % (float(m.group(1))*1e3) if m else "sem escoamento"

def frente(p, j0):       # ponta e altura media (absolutas, µm)
    h = (p > 0.5).sum(axis=0)
    return (h.max() + j0)*DX, (h.mean() + j0)*DX

def ncel(p):             # numero de celulas: cortes da isolinha 0.5 numa linha a 70 % da altura da ponta
    h = (p > 0.5).sum(axis=0); jc = int(0.5*(h.max() + np.median(h)))
    lin = p[min(jc, p.shape[0]-1)] > 0.5
    return int(np.sum(lin[1:] & ~lin[:-1]))

RS = [sem] + runs
F = {r: arquivos(r) for r in RS}
D = {r: deslocamentos(r) for r in RS}
ts = sorted(set.intersection(*[set(F[r]) for r in RS]))
print("tempos comuns:", ts)

# series temporais
serie = {r: [] for r in RS}
cache = {}
for t in ts:
    for r in RS:
        f = F[r][t]; C = ler(f); j0 = jdesl(D[r], itf(f))
        serie[r].append((t, *frente(C[2], j0), ncel(C[2])))
        if t == ts[-1]: cache[r] = (C, j0)
serie = {r: np.array(v) for r, v in serie.items()}

# ---- mapas no ultimo tempo comum ----
t = ts[-1]
(CS, j0s) = cache[sem]
n = len(runs)
fig, axs = plt.subplots(n + 1, 2, figsize=(15, 3.3*(n + 1)), constrained_layout=True, squeeze=False)
x = np.arange(NX)*DX
ny = CS[2].shape[0]
def mapa(ax, C, j0, titulo, linhas=True):
    y = (np.arange(ny) + j0)*DX
    im = ax.imshow(C[4]*100, origin="lower", cmap="viridis", vmin=0.3, vmax=2.8,
                   extent=[0, NX*DX, y[0], y[-1]], aspect="equal")
    ax.contour(x, y, C[2], [0.5], colors="w", linewidths=0.4)
    if linhas and len(C) >= 7:
        ax.streamplot(x, y, C[5], C[6], color="w", density=[2.2, 1.2], linewidth=0.4, arrowsize=0.5)
    ax.set_title(titulo, fontsize=10); ax.set_ylabel("y absoluto (µm)")
    ax.annotate("g", xy=(0.02, 0.9), xytext=(0.08, 0.9), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", color="r"), color="r")
    return im
im = mapa(axs[0, 0], CS, j0s, f"sem escoamento — Cu, {t:.0f} ms", False)
axs[0, 1].axis("off")
for k, r in enumerate(runs):
    C, j0 = cache[r]
    mapa(axs[k + 1, 0], C, j0, f"{rot(r)} — Cu e linhas de corrente, {t:.0f} ms")
    s = j0 - j0s                      # linhas: C[j] <-> CS[j + s]
    a0, a1 = max(0, -s), min(ny, ny - s)
    d = (C[4][a0:a1] - CS[4][a0 + s:a1 + s])*100
    y = (np.arange(a0, a1) + j0)*DX
    ax = axs[k + 1, 1]
    b = ax.imshow(d, origin="lower", cmap="RdBu_r", vmin=-1, vmax=1, extent=[0, NX*DX, y[0], y[-1]], aspect="equal")
    ax.contour(x, y, C[2][a0:a1], [0.5], colors="k", linewidths=0.3)
    ax.set_title(f"ΔCu = com − sem, mesma posição absoluta", fontsize=10)
    fig.colorbar(b, ax=ax, shrink=0.85, label="ΔCu (%mol)")
fig.colorbar(im, ax=axs[:, 0], shrink=0.5, label="Cu (%mol)")
for ax in axs[-1]: ax.set_xlabel("x (µm)")
fig.savefig(pre + "_mapas.png", dpi=120); plt.close(fig); print(pre + "_mapas.png")

# ---- segregacao ao longo de x (faixa solidificada abaixo das raizes das celulas) ----
fig, axs = plt.subplots(2, 2, figsize=(15, 9), constrained_layout=True)
k = 25; mm = lambda a: np.convolve(np.nan_to_num(a, nan=np.nanmean(a)), np.ones(k)/k, mode="same"); e = slice(k, -k)
cores = ["k"] + list(plt.cm.plasma(np.linspace(0.15, 0.8, n)))
for r, cor in zip(RS, cores):
    C, j0 = cache[r]; p, c = C[2], C[4]
    h = (p > 0.5).sum(axis=0); jr = int(np.percentile(h, 5))      # raiz das celulas (vales)
    # solido mais antigo que ainda esta na janela: faixa de baixo (JB linhas); a zona pastosa pode ser mais funda
    # que a janela do referencial movel, entao nao ha 'raiz' visivel
    jb = max(jr, JB); sol = p[:jb] > 0.9
    with np.errstate(all="ignore"):
        cs = np.nanmean(np.where(sol, c[:jb], np.nan), axis=0)
        # Cu total (solido + liquido) na zona pastosa, entre a raiz e a ponta: o que fica retido
        jt = h.max(); cz = c[jr:jt].mean(axis=0)
    ls = "--" if r == sem else "-"
    axs[0, 0].plot(x[e], mm(cs)[e]*100, ls, color=cor, lw=1, label=f"{rot(r)} (média {np.nanmean(cs)*100:.3f})")
    axs[0, 1].plot(x[e], mm(cz)[e]*100, ls, color=cor, lw=1, label=f"{rot(r)} (média {np.nanmean(cz)*100:.3f})")
    S = serie[r]
    axs[1, 0].plot(S[:, 0], S[:, 1], ls, color=cor, label=f"ponta, {rot(r)}")
    axs[1, 0].plot(S[:, 0], S[:, 2], ":", color=cor)
    axs[1, 1].plot(S[:, 0], S[:, 3], ls + "o", ms=3, color=cor, label=rot(r))
axs[0, 0].set_title(f"Cu no sólido (φ > 0,9) nos {JB*DX:.0f} µm de baixo da janela, {t:.0f} ms (média móvel {k*DX:.1f} µm)", fontsize=10)
axs[0, 1].set_title(f"Cu médio na zona pastosa (sólido + líquido), {t:.0f} ms", fontsize=10)
for ax in axs[0]: ax.set_xlabel("x (µm)   (retorno do escoamento e g apontam para x = 0)"); ax.set_ylabel("Cu (%mol)"); ax.legend(fontsize=8)
axs[1, 0].set_xlabel("t (ms)"); axs[1, 0].set_ylabel("posição absoluta (µm)"); axs[1, 0].legend(fontsize=8)
axs[1, 0].set_title("Frente: ponta (cheio) e altura média (pontilhado)", fontsize=10)
axs[1, 1].set_xlabel("t (ms)"); axs[1, 1].set_ylabel("número de células"); axs[1, 1].legend(fontsize=8)
axs[1, 1].set_title("Número de células (espaçamento = 180 µm / n)", fontsize=10)
fig.savefig(pre + "_segregacao.png", dpi=120); plt.close(fig); print(pre + "_segregacao.png")
for r in RS:
    print(rot(r), "ponta final %.1f um, media %.1f um, celulas %d" % tuple(serie[r][-1, 1:]))

# ---- animacao: sem | com (ultimo run) | dCu ----
r = runs[-1]
fig, axs = plt.subplots(3, 1, figsize=(10, 10), constrained_layout=True)
w = PillowWriter(fps=3)
with w.saving(fig, pre + "_anim.gif", dpi=100):
    for i, t in enumerate(ts):
        A = ler(F[sem][t]); B = ler(F[r][t])
        ja = jdesl(D[sem], itf(F[sem][t])); jb = jdesl(D[r], itf(F[r][t]))
        for ax in axs: ax.clear()
        im = mapa(axs[0], A, ja, f"sem escoamento — Cu, t = {t:.0f} ms", False)
        mapa(axs[1], B, jb, f"{rot(r)} — Cu e linhas de corrente, t = {t:.0f} ms")
        s = jb - ja; a0, a1 = max(0, -s), min(ny, ny - s)
        y = (np.arange(a0, a1) + jb)*DX
        b = axs[2].imshow((B[4][a0:a1] - A[4][a0 + s:a1 + s])*100, origin="lower", cmap="RdBu_r", vmin=-1, vmax=1,
                          extent=[0, NX*DX, y[0], y[-1]], aspect="equal")
        axs[2].contour(x, y, B[2][a0:a1], [0.5], colors="k", linewidths=0.3)
        axs[2].set_title("ΔCu = com − sem, mesma posição absoluta", fontsize=10); axs[2].set_xlabel("x (µm)")
        if i == 0:
            fig.colorbar(im, ax=axs[:2], shrink=0.7, label="Cu (%mol)"); fig.colorbar(b, ax=axs[2], shrink=0.9, label="ΔCu (%mol)")
        w.grab_frame()
    for _ in range(6): w.grab_frame()
plt.close(fig); print(pre + "_anim.gif")
