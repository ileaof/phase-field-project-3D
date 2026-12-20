# -*- coding: utf-8 -*-
r"""Figura do campo onde o lambda2 (SDAS) foi medido: (a) phi com as bolsas de liquido/eutetico (phi < 0,5) e os
centroides usados, coloridos por coluna; (b) soluto 1 (Conc_Solute). A medida e a mesma de lambda2_bolsas.py
(colunas periodicas em x, 10 um excluidos no topo/base, dy < DYMIN descartados, mediana).
Uso: python figura_sdas.py <saida.dat> <saida.png> "<titulo>" [larg_coluna_um=8] [DYMIN_um=5] [nome_soluto1=Si] [PHI_LIM=0.5]"""
import sys, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import ndimage
f, png, titulo = sys.argv[1], sys.argv[2], sys.argv[3]
wc = float(sys.argv[4]) if len(sys.argv) > 4 else 8.0
dymin = float(sys.argv[5]) if len(sys.argv) > 5 else 5.0
sol1 = sys.argv[6] if len(sys.argv) > 6 else "Si"
phil = float(sys.argv[7]) if len(sys.argv) > 7 else 0.5
L = open(f).read().split("\n", 4)
nomes = [s.strip().strip('"') for s in L[1].split("=", 1)[1].split(",")]
I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
A = np.loadtxt(f, skiprows=4, max_rows=I*J).reshape(J, I, -1)
x = A[0, :, 0]*1e6; y = A[:, 0, 1]*1e6; p = A[:, :, nomes.index("PhaseField")]
c1 = A[:, :, nomes.index("Conc_Solute")]; W = x[-1] - x[0] + (x[1] - x[0])
lab, n = ndimage.label(p < phil)
c = np.array(ndimage.center_of_mass(np.ones_like(p), lab, range(1, n + 1)))
yc = np.interp(c[:, 0], np.arange(J), y); xc = np.interp(c[:, 1], np.arange(I), x)
ok = (yc > y[0] + 10) & (yc < y[-1] - 10); yc, xc = yc[ok], xc[ok]
def cmed(v):
    a = 2*np.pi*(np.asarray(v) - x[0])/W
    return x[0] + (np.angle(np.mean(np.exp(1j*a))) % (2*np.pi))*W/(2*np.pi)
ordem = np.argsort(xc); cols = []
for i in ordem:
    for cl in cols:
        d = abs(xc[i] - cmed(xc[cl])); d = min(d, W - d)
        if d < wc: cl.append(i); break
    else: cols.append([i])
esp = []; usados = []
for cl in cols:
    ys = np.sort(yc[cl])
    if len(ys) > 2: esp += list(np.diff(ys)); usados.append(cl)
esp = np.array(esp); esp = esp[esp >= dymin]
lam = np.median(esp)
print(f"{f}: lambda2 mediana {lam:.2f} um (n = {len(esp)})")

ext = [x[0], x[-1], y[0], y[-1]]
r = (y[-1]-y[0])/(x[-1]-x[0])
fig = plt.figure(figsize=(7.5, 3.4*r + 1.6), constrained_layout=True)
gs = fig.add_gridspec(1, 2)
ax = [fig.add_subplot(gs[0])]; ax.append(fig.add_subplot(gs[1], sharey=ax[0]))
CM = os.environ.get("CMAP", "gray")   # CMAP=jet: azul = liquido, vermelho = solido
ax[0].imshow(p, origin="lower", extent=ext, cmap=CM, vmin=0, vmax=1)
ax[0].contour(x, y, p, [phil], colors="tab:orange" if CM == "gray" else "k", linewidths=0.6)
cores = plt.cm.tab10.colors if CM == "gray" else ["w"]*10
for k, cl in enumerate(usados):
    ax[0].plot(xc[cl], yc[cl], "o", ms=5, mfc="none", mec=cores[k % 10], mew=1.5)
    ys = np.sort(yc[cl]); xm = cmed(xc[cl]); xl = xm + 3 if xm + 9 < x[-1] else xm - 3
    ha = "left" if xl > xm else "right"
    for y0, y1 in zip(ys[:-1], ys[1:]):
        if y1 - y0 < dymin: continue
        ax[0].plot([xl, xl], [y0, y1], "-", color=cores[k % 10], lw=1.2)
        ax[0].text(xl + (1 if ha == "left" else -1), 0.5*(y0 + y1), f"{y1-y0:.0f}", ha=ha, color=("k" if CM != "gray" else cores[k % 10]), fontsize=6.5, va="center",
                   bbox=dict(fc="w", ec="none", alpha=0.7, pad=0.3))
ax[0].axhline(y[0] + 10, color="w", ls=":", lw=0.8); ax[0].axhline(y[-1] - 10, color="w", ls=":", lw=0.8)
ax[0].set_title(r"(a) $\phi$ e bolsas ($\phi<" + f"{phil:g}".replace(".", "{,}") + r"$), $\Delta y$ [$\mu$m]", fontsize=10)
im = ax[1].imshow(c1, origin="lower", extent=ext, cmap="viridis")
ax[1].set_title(f"(b) {sol1} (fra\u00e7\u00e3o)", fontsize=10)
fig.colorbar(im, ax=ax[1], shrink=0.6, pad=0.02)
ax[1].tick_params(labelleft=False)
for a in ax: a.set_xlabel(r"x [$\mu$m]")
ax[0].set_ylabel(r"y [$\mu$m]"); ax[0].set_xlim(x[0], x[-1])
fig.suptitle(f"{titulo}\n" + (r"$\lambda_2$ = " + f"{lam:.1f}" + r" $\mu$m (mediana, n = " + f"{len(esp)})" if len(esp) >= 3 else r"$\lambda_2$ " + "n\u00e3o medido: " + f"{len(esp)} espa\u00e7amento(s) (menos de 3 bolsas por coluna)"), fontsize=11)
fig.savefig(png, dpi=200); print("->", png)
