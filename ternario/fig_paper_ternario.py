# -*- coding: utf-8 -*-
"""Figs. 2-3 do artigo binario (fig_morph.py) refeitas para o ternario Al-3Cu-5Nb:
por tempo, 2D (dominio inteiro, 180 um) | 3D corte x-z pela ponta mais alta | 3D iso-superficie (Tecplot).
Usa o cache de fig_artigo_ternario.py (artigo/data/d2_*.npz e d3_*.npz) e as imagens dend5_3d_tecplot_fase_<ms>ms.png.
Uso: python fig_paper_ternario.py <cu|nb> <nome.png> t1 t2 t3 [janela_um]"""
import sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
T = Path(r"C:\Users\ileao\pf_resultados\ternario"); DAT = T / "artigo" / "data"; FIG = T / "artigo" / "fig"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
campo, nome = sys.argv[1], sys.argv[2]; times = [float(v) for v in sys.argv[3:6]]
HW = float(sys.argv[6]) if len(sys.argv) > 6 else 15.0
DX = 0.15
CM = "viridis" if campo == "cu" else "magma"
ROT = "Cu" if campo == "cu" else "Nb"
D2 = {t: np.load(DAT / f"d2_{t:.1f}.npz") for t in times}
D3 = {t: np.load(DAT / f"d3_{t:.1f}.npz") for t in times}
v = np.concatenate([np.ravel(D2[t][campo]) for t in times] + [np.ravel(D3[t]["S_" + campo]) for t in times]) * 100
VMIN, VMAX = np.percentile(v, 0.5), np.percentile(v, 99.5)
ny2, nx2 = D2[times[0]]["phi"].shape; W2 = nx2 * DX
nz3, nx3 = D3[times[0]]["S_phi"].shape; W3 = nx3 * DX
fig, axs = plt.subplots(3, 3, figsize=(7.2, 3.3), gridspec_kw=dict(width_ratios=[W2, W3 * 1.6, 48], wspace=0.3, hspace=0.25))
for r, t in enumerate(times):
    a2, a3, ai = axs[r]
    d2, d3 = D2[t], D3[t]
    zo2, zo3 = float(d2["zoff"]), float(d3["zoff"])
    c2 = d2[campo] * 100; p2 = d2["phi"].astype(float); n2 = c2.shape[0]
    a2.imshow(c2, origin="lower", extent=[0, W2, zo2, zo2 + n2 * DX], cmap=CM, vmin=VMIN, vmax=VMAX, interpolation="bilinear", aspect="auto")
    a2.contour(np.arange(nx2) * DX, zo2 + np.arange(n2) * DX, p2, [0.5], colors="w", linewidths=0.35)
    S = d3["S_" + campo] * 100; P = d3["S_phi"].astype(float); n3 = S.shape[0]
    im = a3.imshow(S, origin="lower", extent=[0, W3, zo3, zo3 + n3 * DX], cmap=CM, vmin=VMIN, vmax=VMAX, interpolation="bilinear", aspect="auto")
    a3.contour(np.arange(nx3) * DX, zo3 + np.arange(n3) * DX, P, [0.5], colors="w", linewidths=0.35)
    a3.text(0.03, 0.93, f"y = {int(d3['jt']) * DX:.1f} µm".replace(".", ","), transform=a3.transAxes, va="top", color="w", fontsize=6.5)
    base = min(zo2, zo3); a2.set_ylim(base, base + HW); a3.set_ylim(base, base + HW)
    a2.set_ylabel(f"t = {t:g} ms\n\ny (µm)".replace(".", ",")); a3.set_ylabel("z (µm)")
    a2.set_xlim(0, W2); a3.set_xlim(0, W3)
    png = T / f"dend5_3d_tecplot_fase_{t:.1f}ms.png"
    if png.exists():
        ai.imshow(Image.open(png).convert("RGB").crop((0, 230, 1630, 1370)))
    ai.axis("off")
    if r == 0:
        a2.set_title(f"2D: {ROT} (mol%)"); a3.set_title(f"3D, corte: {ROT}", fontsize=8); ai.set_title("3D: sólido", fontsize=8)
    if r < 2:
        a2.tick_params(labelbottom=False); a3.tick_params(labelbottom=False)
    else:
        a2.set_xlabel("x (µm)"); a3.set_xlabel("x (µm)")
cax = fig.add_axes([0.13, 0.1, 0.45, 0.022])
cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label(f"{ROT} (mol%)")
fig.subplots_adjust(left=0.1, right=0.99, top=0.92, bottom=0.27)
fig.savefig(FIG / nome, dpi=250); plt.close(fig); print(FIG / nome)
