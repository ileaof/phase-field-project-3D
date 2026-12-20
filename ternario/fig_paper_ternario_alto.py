# -*- coding: utf-8 -*-
"""Figura 2D x 3D do ternario Al-3Cu-5Nb na fase colunar (recortes altos, 260 camadas = 39 um no 3D, 300 linhas no 2D).
Por linha: 2D Cu (dominio inteiro, 180 um) | 3D corte x-z Cu pela ponta mais alta | 3D iso-superficie phi (Tecplot, recorte alto).
Pares de tempo t3:t2 (ms) porque a cadeia 2D reinicia em 85 ms e cai 2,5 ms defasada da 3D.
Entradas: artigo/data_alto/d2_<ms>.npz (extrai2d_artigo.py ... data_alto 300), d3_<ms>.npz (cache3d_alto.py),
          dend5_3d_tecplot_fase_alto_<ms>ms.png (gera_alto_tmp.py).
Uso: python fig_paper_ternario_alto.py <cu|nb> <nome.png> t3:t2 [t3:t2 ...]"""
import sys
from pathlib import Path
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
T = Path(r"C:\Users\ileao\pf_resultados\ternario"); DAT = T / "artigo" / "data_alto"; FIG = T / "artigo" / "fig"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
campo, nome = sys.argv[1], sys.argv[2]
pares = [tuple(float(x) for x in a.split(":")) for a in sys.argv[3:]]
DX = 0.15
CM = "viridis" if campo == "cu" else "magma"; ROT = "Cu" if campo == "cu" else "Nb"
D2 = {t2: np.load(DAT / f"d2_{t2:.1f}.npz") for _, t2 in pares}
D3 = {t3: np.load(DAT / f"d3_{t3:.1f}.npz") for t3, _ in pares}
v = np.concatenate([np.ravel(D2[t2][campo]) for _, t2 in pares] + [np.ravel(D3[t3]["S_" + campo]) for t3, _ in pares]) * 100
VMIN, VMAX = np.percentile(v, 0.5), np.percentile(v, 99.5)
ny2, nx2 = D2[pares[0][1]]["phi"].shape; W2 = nx2 * DX
nz3, nx3 = D3[pares[0][0]]["S_phi"].shape; W3 = nx3 * DX
HW = max(ny2, nz3) * DX
n = len(pares)
fig, axs = plt.subplots(n, 3, figsize=(7.2, 1.55 * n + 0.9),
                        gridspec_kw=dict(width_ratios=[W2, W3 * 2.2, 60], wspace=0.25, hspace=0.3))
axs = np.atleast_2d(axs)
for r, (t3, t2) in enumerate(pares):
    a2, a3, ai = axs[r]
    d2, d3 = D2[t2], D3[t3]
    zo2, zo3 = float(d2["zoff"]), float(d3["zoff"])
    c2 = d2[campo] * 100; p2 = d2["phi"].astype(float); n2 = c2.shape[0]
    a2.imshow(c2, origin="lower", extent=[0, W2, zo2, zo2 + n2 * DX], cmap=CM, vmin=VMIN, vmax=VMAX, interpolation="bilinear", aspect="auto")
    a2.contour(np.arange(nx2) * DX, zo2 + np.arange(n2) * DX, p2, [0.5], colors="w", linewidths=0.35)
    S = d3["S_" + campo] * 100; P = d3["S_phi"].astype(float); n3 = S.shape[0]
    im = a3.imshow(S, origin="lower", extent=[0, W3, zo3, zo3 + n3 * DX], cmap=CM, vmin=VMIN, vmax=VMAX, interpolation="bilinear", aspect="auto")
    a3.contour(np.arange(nx3) * DX, zo3 + np.arange(n3) * DX, P, [0.5], colors="w", linewidths=0.35)
    a2.set_ylim(zo2, zo2 + HW); a3.set_ylim(zo3, zo3 + HW)
    a2.set_xlim(0, W2); a3.set_xlim(0, W3)
    a2.text(0.01, 0.95, f"2D, {t2:g} ms".replace(".", ","), transform=a2.transAxes, va="top", color="w", fontsize=7)
    a3.text(0.04, 0.95, f"3D, {t3:g} ms".replace(".", ","), transform=a3.transAxes, va="top", color="w", fontsize=6.5)
    a2.set_ylabel("y (µm)"); a3.set_ylabel("z (µm)")
    png = T / f"dend5_3d_tecplot_fase_alto_{t3:.1f}ms.png"
    if png.exists():
        ai.imshow(Image.open(png).convert("RGB").crop((360, 0, 1570, 1730)))
    ai.axis("off")
    if r == 0:
        a2.set_title(f"2D: {ROT} (mol%)"); a3.set_title(f"3D, corte: {ROT}", fontsize=8); ai.set_title("3D: sólido", fontsize=8)
    if r < n - 1:
        a2.tick_params(labelbottom=False); a3.tick_params(labelbottom=False)
    else:
        a2.set_xlabel("x (µm)"); a3.set_xlabel("x (µm)")
cax = fig.add_axes([0.12, 0.06, 0.45, 0.018])
cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label(f"{ROT} (mol%)")
fig.subplots_adjust(left=0.08, right=0.99, top=0.95, bottom=0.17)
fig.savefig(FIG / nome, dpi=250); plt.close(fig); print(FIG / nome)
