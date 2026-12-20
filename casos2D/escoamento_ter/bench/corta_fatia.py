# -*- coding: utf-8 -*-
r"""Etapa 2 da reproducao dos experimentos (elemento de volume da zona pastosa): recorta uma fatia horizontal de
uma saida do escoamento_ter, interpola para uma nova malha (dx pode ser maior) e grava um restart.dat no mesmo
formato da saida (ler_restart2d le Nx x Ny valores, x mais rapido). Imprime Nx, Ny, dx e a temperatura na base
da fatia (T0 do trecho seguinte, com o mesmo G).
Uso: python corta_fatia.py <saida.dat> <restart.dat> <y0_um> <y1_um> <dx_novo_um>
     y0, y1: limites da fatia em um; "ponta-40" e "ponta-10" sao aceitos (relativos a ponta, phi > 0,5)."""
import sys, numpy as np
from scipy.interpolate import RegularGridInterpolator

src, dst, a0, a1, dxn = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])*1e-6
L = open(src).read().split("\n", 4)
nomes = [s.strip('"') for s in L[1].split("=", 1)[1].split(",")]
I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
A = np.loadtxt(src, skiprows=4, max_rows=I*J).reshape(J, I, -1)
x = A[0, :, 0]; y = A[:, 0, 1]; p = A[:, :, nomes.index("PhaseField")]
sol = np.where((p > 0.5).any(axis=1))[0]; tip = y[sol.max()]
def lim(s):
    return tip + float(s[5:])*1e-6 if s.startswith("ponta") else float(s)*1e-6
y0, y1 = max(lim(a0), y[0]), min(lim(a1), y[-1])
xn = np.arange(x[0], x[-1] + 1e-12, dxn); yn = np.arange(y0, y1 + 1e-12, dxn)
Y, X = np.meshgrid(yn, xn, indexing="ij")
pts = np.stack([np.clip(Y.ravel(), y[0], y[-1]), np.clip(X.ravel(), x[0], x[-1])], axis=1)  # arredondamento do arange
cols = []
for k, n in enumerate(nomes):
    if n == "X": v = X.ravel() - x[0]
    elif n == "Y": v = Y.ravel() - y0
    else: v = RegularGridInterpolator((y, x), A[:, :, k])(pts)
    if n in ("PhaseField", "Eutetico"): v = np.clip(v, 0, 1)
    cols.append(v)
B = np.stack(cols, axis=1)
with open(dst, "w") as f:
    f.write(L[0] + "\n" + L[1] + "\n" + L[2] + "\n")
    f.write(f' T=" " ,I={len(xn)},J={len(yn)},F=POINT\n')
    np.savetxt(f, B, fmt="%15.7E")
Tb = A[np.argmin(abs(y - y0)), 0, nomes.index("Temp")]
print(f"Nx {len(xn)}  Ny {len(yn)}  dx {dxn*1e6:.4f} um  fatia y = {y0*1e6:.2f}-{y1*1e6:.2f} um (ponta {tip*1e6:.2f})  "
      f"T base {Tb:.4f} K")
