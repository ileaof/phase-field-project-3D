# -*- coding: utf-8 -*-
"""Superficie da frente de uma saida 3D: altura do ultimo ponto com phi > 0,5 em cada coluna (x, y),
interpolada linearmente entre as celulas. Mapa e vista em perspectiva.
Uso: python fig_3d.py <saida.dat> <png> [titulo]"""
import sys, re
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

f, png = sys.argv[1], sys.argv[2]
tit = sys.argv[3] if len(sys.argv) > 3 else ""
with open(f) as fh:
    cab = [fh.readline() for _ in range(4)]
nx, ny, nz = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
A = np.loadtxt(f, skiprows=4, usecols=(0, 3))
p = A[:, 1].reshape(nz, ny, nx)
dx = (A[1, 0] - A[0, 0]) * 1e6
# altura da isolinha phi = 0,5 em cada coluna (de cima para baixo, primeira travessia)
sol = p > 0.5
k = np.where(sol.any(axis=0), nz - 1 - np.argmax(sol[::-1], axis=0), -1)
H = np.zeros((ny, nx))
for j in range(ny):
    for i in range(nx):
        kk = k[j, i]
        if kk < 0:
            continue
        if kk + 1 < nz and p[kk, j, i] != p[kk + 1, j, i]:
            fr = (p[kk, j, i] - 0.5) / (p[kk, j, i] - p[kk + 1, j, i])
        else:
            fr = 0.0
        H[j, i] = (kk + fr) * dx
x = np.arange(nx) * dx; y = np.arange(ny) * dx
X, Y = np.meshgrid(x, y)
fig = plt.figure(figsize=(12, 5), constrained_layout=True)
a1 = fig.add_subplot(1, 2, 1)
im = a1.pcolormesh(x, y, H, cmap="viridis", shading="auto")
a1.set_aspect("equal"); a1.set_xlabel("x (µm)"); a1.set_ylabel("y (µm)")
a1.set_title("altura da frente (φ = 0,5), vista de cima", fontsize=10)
fig.colorbar(im, ax=a1, shrink=0.8, label="altura (µm)")
a2 = fig.add_subplot(1, 2, 2, projection="3d")
a2.plot_surface(X, Y, H, cmap="viridis", rstride=1, cstride=1, lw=0, antialiased=True)
a2.set_box_aspect((1, 1, 0.35)); a2.view_init(elev=35, azim=-55)
a2.set_xlabel("x (µm)"); a2.set_ylabel("y (µm)"); a2.set_zlabel("z (µm)")
a2.set_title("perspectiva (z exagerado)", fontsize=10)
fig.suptitle(tit, fontsize=11)
fig.savefig(png, dpi=140)
print("altura media %.2f um, max %.2f um, colunas sem solido %d" % (H[k >= 0].mean() if (k >= 0).any() else 0, H.max(), (k < 0).sum()))
