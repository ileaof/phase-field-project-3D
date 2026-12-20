# -*- coding: utf-8 -*-
"""Mapa rapido de uma saida (fase e Cu) + ponta, T na ponta e super-resfriamento.
Uso: python ver_saida.py <saida.dat> <png> <T_L(x0)>"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
src, png, TL = sys.argv[1], sys.argv[2], float(sys.argv[3])
L = open(src).read().split("\n", 4)
nomes = [s.strip('"') for s in L[1].split("=", 1)[1].split(",")]
I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
A = np.loadtxt(src, skiprows=4, max_rows=I*J).reshape(J, I, -1)
x = A[0, :, 0]*1e6; y = A[:, 0, 1]*1e6
p = A[:, :, nomes.index("PhaseField")]; c = A[:, :, nomes.index("Conc_Solute")]; T = A[:, :, nomes.index("Temp")]
psi = A[:, :, nomes.index("Eutetico")] if "Eutetico" in nomes else 0*p
j = np.where((p > 0.5).any(axis=1))[0].max(); Tt = T[j, 0]
print(f"ponta y = {y[j]:.2f} um  T = {Tt:.3f} K  dT = {TL-Tt:.3f} K  phi max liquido-topo {p[-5:].max():.3f}  "
      f"eutetico max {psi.max():.3f}")
ext = [x[0], x[-1], y[0], y[-1]]
fig, ax = plt.subplots(1, 2, figsize=(8, 8*(y[-1]-y[0])/(x[-1]-x[0])/2 + 1.2), constrained_layout=True)
ax[0].imshow(p, origin="lower", extent=ext, cmap="gray_r", vmin=0, vmax=1); ax[0].set_title("fase")
im = ax[1].imshow(c, origin="lower", extent=ext, cmap="RdBu_r"); ax[1].set_title("x_Cu")
fig.colorbar(im, ax=ax[1], shrink=0.6)
for a in ax: a.set_xlabel("x (µm)")
ax[0].set_ylabel("y (µm)")
fig.suptitle(src.replace("\\", "/").split("/")[-1].strip() + f" | ponta {y[j]:.1f} µm, ΔT {TL-Tt:.2f} K", fontsize=9)
fig.savefig(png, dpi=110)
