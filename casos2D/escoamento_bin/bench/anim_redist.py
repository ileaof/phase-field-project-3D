# -*- coding: utf-8 -*-
r"""Animacao (GIF) da redistribuicao de Cu: sem escoamento | com escoamento (+ linhas de corrente) | dCu.
Uso: python anim_redist.py <gif> <run_sem> <run_com> [rotulo] [fps=3]"""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter

gif, sem, com = sys.argv[1], sys.argv[2], sys.argv[3]
rot = sys.argv[4] if len(sys.argv) > 4 else os.path.basename(com)
fps = float(sys.argv[5]) if len(sys.argv) > 5 else 3
NX, DX = 1200, 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))*1e3

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    A = np.loadtxt(io.StringIO(s))
    ny = A.shape[0]//NX
    return [A[:, k].reshape(ny, NX) for k in range(A.shape[1])]

arq = lambda r: {round(tempo(f)): f for f in glob.glob(os.path.join(r, "output", "*saida_*"))}
FS, FC = arq(sem), arq(com)
ts = sorted(set(FS) & set(FC))
JT = 440                                   # janela fixa: 66 µm (frente chega a ~35 µm em 200 ms)
x = np.arange(NX)*DX; y = np.arange(JT)*DX
fig, axs = plt.subplots(3, 1, figsize=(10, 9.5), constrained_layout=True)
ims = []
w = PillowWriter(fps=fps)
with w.saving(fig, gif, dpi=110):
    for k, t in enumerate(ts):
        S, C = ler(FS[t]), ler(FC[t])
        for ax in axs: ax.clear()
        kw = dict(origin="lower", extent=[0, NX*DX, 0, JT*DX], aspect="equal")
        a = axs[0].imshow(S[4][:JT]*100, cmap="viridis", vmin=0.3, vmax=2.8, **kw)
        axs[0].contour(x, y, S[2][:JT], [0.5], colors="w", linewidths=0.5)
        axs[0].set_title(f"Sem escoamento — Cu, t = {t:.0f} ms", fontsize=11)
        axs[1].imshow(C[4][:JT]*100, cmap="viridis", vmin=0.3, vmax=2.8, **kw)
        axs[1].contour(x, y, C[2][:JT], [0.5], colors="w", linewidths=0.5)
        axs[1].streamplot(x, y, C[5][:JT], C[6][:JT], color="w", density=[2.2, 0.9], linewidth=0.5, arrowsize=0.6)
        axs[1].set_title(f"{rot} — Cu e linhas de corrente, t = {t:.0f} ms", fontsize=11)
        d = (C[4] - S[4])[:JT]*100
        b = axs[2].imshow(d, cmap="RdBu_r", vmin=-1, vmax=1, **kw)
        axs[2].contour(x, y, C[2][:JT], [0.5], colors="k", linewidths=0.4)
        axs[2].contour(x, y, S[2][:JT], [0.5], colors="m", linewidths=0.4, linestyles="--")
        axs[2].set_title("ΔCu = com − sem escoamento (traço magenta: interface sem escoamento)", fontsize=11)
        for ax in axs:
            ax.set_ylabel("y (µm)")
            ax.annotate("g", xy=(0.02, 0.86), xytext=(0.08, 0.86), xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="->", color="r"), color="r")
        axs[2].set_xlabel("x (µm)")
        if k == 0:
            fig.colorbar(a, ax=axs[:2], shrink=0.8, label="Cu (%mol)")
            fig.colorbar(b, ax=axs[2], shrink=0.9, label="ΔCu (%mol)")
        w.grab_frame()
        if t == ts[-1]:
            fig.savefig(gif.replace(".gif", "_final.png"), dpi=130)
        print(t, flush=True)
    for _ in range(int(2*fps)): w.grab_frame()   # pausa no ultimo quadro
print(gif)
