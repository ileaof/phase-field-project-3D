# -*- coding: utf-8 -*-
r"""lambda_2 no fim da etapa 2 pelas bolsas de liquido interdendritico: rotula regioes phi < 0,5 (liquido/eutetico
residual), agrupa os centroides por coluna (contornos entre troncos, com periodicidade em x) e toma a mediana
das distancias verticais entre bolsas consecutivas de cada coluna (excluindo 10 um no topo e na base).
Distancias < DYMIN (padrao 5 um, menor que a espessura de um braco) sao bolsas dos dois lados do mesmo contorno, nao
bracos consecutivos, e sao descartadas.
Uso: python lambda2_bolsas.py <saida.dat> [larg_coluna_um=8] [DYMIN_um=5] [PHI_LIM=0.5]"""
import sys, numpy as np
from scipy import ndimage
f = sys.argv[1]; wc = float(sys.argv[2]) if len(sys.argv) > 2 else 8.0
dymin = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
phil = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
L = open(f).read().split("\n", 4)
nomes = [s.strip('"') for s in L[1].split("=", 1)[1].split(",")]
I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
A = np.loadtxt(f, skiprows=4, max_rows=I*J).reshape(J, I, -1)
x = A[0, :, 0]*1e6; y = A[:, 0, 1]*1e6; p = A[:, :, nomes.index("PhaseField")]; W = x[-1] - x[0] + (x[1] - x[0])
lab, n = ndimage.label(p < phil)
c = np.array(ndimage.center_of_mass(np.ones_like(p), lab, range(1, n + 1)))
yc = np.interp(c[:, 0], np.arange(J), y); xc = np.interp(c[:, 1], np.arange(I), x)
ok = (yc > y[0] + 10) & (yc < y[-1] - 10); yc, xc = yc[ok], xc[ok]
# colunas: agrupa x com periodicidade
def cmed(v):   # media circular em x (periodico)
    a = 2*np.pi*(np.asarray(v) - x[0])/W
    return x[0] + (np.angle(np.mean(np.exp(1j*a))) % (2*np.pi))*W/(2*np.pi)
ordem = np.argsort(xc); cols = []
for i in ordem:
    for cl in cols:
        d = abs(xc[i] - cmed(xc[cl])); d = min(d, W - d)
        if d < wc: cl.append(i); break
    else: cols.append([i])
esp = []
for cl in cols:
    ys = np.sort(yc[cl])
    if len(ys) > 2: esp += list(np.diff(ys)); print(f"coluna x~{cmed(xc[cl]):.1f} um: {len(ys)} bolsas, dy = {np.round(np.diff(ys),1)}")
esp = np.array(esp); esp = esp[esp >= dymin]
print(f"lambda2 bolsas: mediana {np.median(esp):.2f} um  media {esp.mean():.2f} um  (n = {len(esp)})")
