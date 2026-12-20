# -*- coding: utf-8 -*-
"""Condicao inicial semeada para a etapa 1 (sem mudar o codigo: entra como restart.dat, reinicio 1 0).
Base solida de altura h0 + agulhas verticais (largura a, altura H, ponta semicircular) a cada 'esp' um, com
deslocamento e altura aleatorios (+-25 %), para que a frente nao precise sair de uma interface plana (no Al-3Cu-5Nb
a frente plana fica presa a ~0,06 mm/s por dezenas de ms). Solido com x = k*x0, liquido com x0.
Uso: python mk_semente.py <ternario.dat> <restart.dat> <NX> <NY> <dx_um> <esp_um> [H_um=8] [a_um=2] [h0_um=1.5]"""
import sys, numpy as np
ter, dst = sys.argv[1], sys.argv[2]
nx, ny = int(sys.argv[3]), int(sys.argv[4]); dx = float(sys.argv[5])*1e-6; esp = float(sys.argv[6])*1e-6
H = float(sys.argv[7])*1e-6 if len(sys.argv) > 7 else 8e-6
a = float(sys.argv[8])*1e-6 if len(sys.argv) > 8 else 2e-6
h0 = float(sys.argv[9])*1e-6 if len(sys.argv) > 9 else 1.5e-6
T = open(ter, encoding="latin-1").read().split("\n")
x01, x02 = map(float, T[1].split()[:2])
k1 = np.interp(x01, np.array(T[13].split(), float), np.array(T[14].split(), float))
k2 = np.interp(x02, np.array(T[16].split(), float), np.array(T[17].split(), float))
rng = np.random.default_rng(7)
x = (np.arange(nx) + 0.5)*dx; y = (np.arange(ny) + 0.5)*dx
X, Y = np.meshgrid(x, y)                       # (ny, nx)
d = Y - h0                                      # distancia (sinal: >0 no liquido) a base
L = nx*dx; n = max(int(round(L/esp)), 1)
for i in range(n):
    xc = (i + 0.5)*L/n + rng.uniform(-0.25, 0.25)*L/n
    Hi = H*rng.uniform(0.75, 1.25); r = a/2
    # agulha: segmento vertical [h0, h0+Hi-r] engrossado de r (capsula)
    yc = np.clip(Y, h0, h0 + Hi - r)
    di = np.hypot(X - xc, Y - yc) - r
    d = np.minimum(d, di)
W = 1.5*dx
phi = 0.5*(1 - np.tanh(d/(np.sqrt(2)*W)))
c1 = x01*(k1*phi + (1 - phi)); c2 = x02*(k2*phi + (1 - phi))
with open(dst, "w") as f:
    f.write('TITLE = "semente"\n')
    f.write('variables= "X","Y","PhaseField","Temp","Conc_Solute","Conc_Solute2","Eutetico"\n')
    f.write('ZONE\n')
    f.write(f' T=" " ,I={nx},J={ny},F=POINT\n')
    B = np.stack([X.ravel(), Y.ravel(), phi.ravel(), np.zeros(nx*ny), c1.ravel(), c2.ravel(), np.zeros(nx*ny)], axis=1)
    np.savetxt(f, B, fmt="%15.7E")
print(f"semente: {n} agulhas, esp {esp*1e6:.1f} um, H {H*1e6:.1f} um, a {a*1e6:.1f} um, k1 {k1:.3f} k2 {k2:.3f}")
