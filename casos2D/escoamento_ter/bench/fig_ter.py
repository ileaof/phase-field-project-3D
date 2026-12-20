# -*- coding: utf-8 -*-
r"""Ternario Al-3Cu-5Nb com escoamento: Cu e Nb de cada run e a diferenca para o run sem escoamento
(mesma entrada e mesmo ruido). Colunas da saida: X Y phi T Cu Nb [U V] (fracao molar; U, V em m/s).
Uso: python fig_ter.py <png> <t_ms> <run_sem> <run_com1> [run_com2 ...]
     python fig_ter.py --anim <gif> <run_sem> <run_com>        (animacao: Cu | Nb | dCu | dNb)
Gravidade ao longo de -x (direcional horizontal)."""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

DX = 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))*1e3

def ler(f):
    L = open(f).read().split("\n")
    m = re.search(r"I=\s*(\d+),J=\s*(\d+)", L[3]); nx, ny = int(m.group(1)), int(m.group(2))
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", "\n".join(L[4:]))
    A = np.loadtxt(io.StringIO(s), max_rows=nx*ny)
    nomes = "x y p T cu nb u v".split()
    if "Eutetico" in L[1]:          # escoamento_ter: coluna do eutetico (psi) e sempre a ultima
        nomes = nomes[:A.shape[1]-1] + ["eut"]
    return {k: A[:, n].reshape(ny, nx) for n, k in enumerate(nomes[:A.shape[1]])}

arquivos = lambda r: {round(tempo(f), 1): f for f in glob.glob(os.path.join(r, "output", "*saida_*"))}

def rot(r):
    b = os.path.basename(r.rstrip("/"))
    if b.endswith("_sem"): return "sem escoamento"
    if b.endswith("_nat"): return "convecção natural"
    m = re.search(r"_(\d[0-9e.-]*)$", b)
    return "U topo = %.0f mm/s" % (float(m.group(1))*1e3) if m else b

def campo(ax, C, k, tit, vmin, vmax, linhas=False, cmap="viridis"):
    ny, nx = C["p"].shape; x = np.arange(nx)*DX; y = np.arange(ny)*DX
    im = ax.imshow(C[k]*100, origin="lower", cmap=cmap, vmin=vmin, vmax=vmax, extent=[0, nx*DX, 0, ny*DX])
    ax.contour(x, y, C["p"], [0.5], colors="w", linewidths=0.4)
    if linhas and "u" in C and np.abs(C["u"]).max() > 0:
        q = np.hypot(C["u"], C["v"]).max()
        ax.streamplot(x, y, C["u"], C["v"], color="w", density=[1.6, 1.0], linewidth=0.4, arrowsize=0.5)
        ax.set_xlim(0, nx*DX); ax.set_ylim(0, ny*DX)
        tit += f"  (|q| máx {q*1e3:.2g} mm/s)"
    ax.set_title(tit, fontsize=9)
    return im

def dif(ax, C, S, k, tit, lim):
    ny, nx = C["p"].shape; x = np.arange(nx)*DX; y = np.arange(ny)*DX
    im = ax.imshow((C[k] - S[k])*100, origin="lower", cmap="RdBu_r", vmin=-lim, vmax=lim, extent=[0, nx*DX, 0, ny*DX])
    ax.contour(x, y, C["p"], [0.5], colors="k", linewidths=0.4)
    ax.contour(x, y, S["p"], [0.5], colors="m", linewidths=0.4, linestyles="--")
    ax.set_title(tit, fontsize=9)
    return im

def figura(png, tq, sem, runs):
    FS = arquivos(sem); t = min(FS, key=lambda v: abs(v - tq)); S = ler(FS[t])
    n = len(runs) + 1
    fig, axs = plt.subplots(n, 4, figsize=(17, 2.9*n + 0.4), constrained_layout=True, squeeze=False)
    cu = (0.3, 3.5); nb = (1.0, 2.6)
    for k, r in enumerate([sem] + runs):
        C = S if r == sem else ler(arquivos(r)[t])
        a = campo(axs[k, 0], C, "cu", f"{rot(r)} — Cu, {t:.0f} ms", *cu, linhas=(r != sem))
        b = campo(axs[k, 1], C, "nb", f"{rot(r)} — Nb", *nb, cmap="magma")
        if r == sem:
            axs[k, 2].axis("off"); axs[k, 3].axis("off")
            fig.colorbar(a, ax=axs[k, 0], shrink=0.85, label="Cu (%mol)"); fig.colorbar(b, ax=axs[k, 1], shrink=0.85, label="Nb (%mol)")
            continue
        lc = max(np.percentile(np.abs(C["cu"] - S["cu"]), 99.5)*100, 1e-3)
        ln = max(np.percentile(np.abs(C["nb"] - S["nb"]), 99.5)*100, 1e-3)
        c = dif(axs[k, 2], C, S, "cu", "ΔCu = com − sem (magenta: interface sem escoamento)", lc)
        d = dif(axs[k, 3], C, S, "nb", "ΔNb = com − sem", ln)
        for im, ax, lb in [(a, axs[k, 0], "Cu (%mol)"), (b, axs[k, 1], "Nb (%mol)"), (c, axs[k, 2], "ΔCu (%mol)"), (d, axs[k, 3], "ΔNb (%mol)")]:
            fig.colorbar(im, ax=ax, shrink=0.85, label=lb)
        h = lambda P: (P > 0.5).sum(axis=0)
        print(f"{rot(r)}: ponta {h(C['p']).max()*DX:.2f} um (sem {h(S['p']).max()*DX:.2f}); "
              f"Cu no solido {C['cu'][C['p'] > 0.9].mean()*100:.4f} (sem {S['cu'][S['p'] > 0.9].mean()*100:.4f}); "
              f"Nb no solido {C['nb'][C['p'] > 0.9].mean()*100:.4f} (sem {S['nb'][S['p'] > 0.9].mean()*100:.4f}) %mol")
    for ax in axs.flat: ax.tick_params(labelsize=7)
    for ax in axs[:, 0]:
        ax.annotate("g", xy=(0.03, 0.88), xytext=(0.12, 0.88), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="->", color="r"), color="r")
    fig.savefig(png, dpi=130); print(png)

def anim(gif, sem, com):
    from matplotlib.animation import PillowWriter
    FS, FC = arquivos(sem), arquivos(com); ts = sorted(set(FS) & set(FC))
    fig, axs = plt.subplots(2, 2, figsize=(13, 6.6), constrained_layout=True)
    w = PillowWriter(fps=3)
    with w.saving(fig, gif, dpi=100):
        for i, t in enumerate(ts):
            S, C = ler(FS[t]), ler(FC[t])
            for ax in axs.flat: ax.clear()
            a = campo(axs[0, 0], C, "cu", f"{rot(com)} — Cu, t = {t:.0f} ms", 0.3, 3.5, linhas=True)
            b = campo(axs[0, 1], C, "nb", f"{rot(com)} — Nb", 1.0, 2.6, cmap="magma")
            c = dif(axs[1, 0], C, S, "cu", "ΔCu = com − sem (magenta: interface sem escoamento)", 1.0)
            d = dif(axs[1, 1], C, S, "nb", "ΔNb = com − sem", 0.3)
            if i == 0:
                for im, ax, lb in [(a, axs[0, 0], "Cu (%mol)"), (b, axs[0, 1], "Nb (%mol)"), (c, axs[1, 0], "ΔCu (%mol)"), (d, axs[1, 1], "ΔNb (%mol)")]:
                    fig.colorbar(im, ax=ax, shrink=0.85, label=lb)
            w.grab_frame()
        for _ in range(6): w.grab_frame()
    print(gif)

if __name__ == "__main__":
    if sys.argv[1] == "--anim":
        anim(*sys.argv[2:5])
    else:
        figura(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4:])
