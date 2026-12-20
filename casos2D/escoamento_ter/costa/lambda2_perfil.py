# -*- coding: utf-8 -*-
r"""lambda_2 pela microssegregacao final (analogo ao ataque metalografico): em cada coluna x, o perfil vertical de
x_soluto1 (Si) oscila com os bracos secundarios (centro do braco pobre, contorno rico). Conta-se, por coluna, os
maximos de proeminencia >= PROM (fracao da amplitude da coluna) e lambda_2 = comprimento util / numero de bracos;
tambem o espectro medio (comprimento de onda dominante). Exclui 10 um no topo e na base.
Uso: python lambda2_perfil.py <saida.dat> [PROM=0.15]"""
import sys, numpy as np
from scipy.signal import find_peaks
f = sys.argv[1]; prom = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
L = open(f).read().split("\n", 4)
nomes = [s.strip('"') for s in L[1].split("=", 1)[1].split(",")]
I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
A = np.loadtxt(f, skiprows=4, max_rows=I*J).reshape(J, I, -1)
y = A[:, 0, 1]*1e6; dy = y[1] - y[0]
c = np.log(A[:, :, nomes.index("Conc_Solute")])     # log: contornos eutéticos nao dominam
ok = (y > y[0] + 10) & (y < y[-1] - 10); c = c[ok]; Lu = ok.sum()*dy
lam = []
for i in range(I):
    p = c[:, i]; amp = p.max() - p.min()
    if amp <= 0: continue
    pk, _ = find_peaks(p, prominence=prom*amp)
    if len(pk) >= 2: lam.append(np.diff(pk).mean()*dy)
lam = np.array(lam)
P = np.abs(np.fft.rfft(c - c.mean(axis=0), axis=0))**2; fr = np.fft.rfftfreq(c.shape[0], dy)
esp = P.mean(axis=1); k = np.argmax(esp[2:]) + 2
print(f"lambda2 picos: mediana {np.median(lam):.2f} um  media {lam.mean():.2f}  p25-p75 {np.percentile(lam,25):.1f}-{np.percentile(lam,75):.1f}  "
      f"(colunas {len(lam)}/{I})   espectro: {1/fr[k]:.2f} um")
