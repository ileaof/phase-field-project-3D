# -*- coding: utf-8 -*-
"""Tabelas para o fechamento eutetico do modelo ternario Al-Cu-Si (escoamento_ter, eutetico.dat):
liquidus das segundas fases, T_X(x_Cu, x_Si) para X = Si (DIAMOND_A4) e theta (AL2CU_C16), numa grade de
composicoes do liquido. T_X e a temperatura em que a forca motriz de X a partir do liquido se anula:
    DF_X(T, x) = min_y [ G_X(y, T) - sum_i y_i mu_i^L(T, x) ] = 0
(mu^L do liquido sozinho; X supersaturada para T < T_X). Tambem compara com o liquidus do alfa e o
eutetico ternario. Base Al-Cu-Si de Hallstedt et al. (2015).
Rodar no WSL Ubuntu-22.04: ~/venvs/calphad/bin/python prep_eutetico_AlCuSi.py <tdb> <eutetico.dat>"""
import sys, numpy as np
from pycalphad import Database, equilibrium, calculate, variables as v

tdb, dst = sys.argv[1], sys.argv[2]
dbf = Database(tdb)
comps = ["AL", "CU", "SI", "VA"]
X1 = np.round(np.arange(0.02, 0.2001, 0.01), 4)       # x_Cu no liquido
X2 = np.round(np.arange(0.005, 0.1301, 0.005), 4)     # x_Si no liquido
TT = np.arange(770.0, 960.01, 2.0)
el = ["AL", "CU", "SI"]

# potenciais quimicos do liquido (so a fase LIQUID), vetorizado em T, x_Cu, x_Si
eq = equilibrium(dbf, comps, ["LIQUID"], {v.T: TT, v.P: 101325, v.N: 1, v.X("CU"): X1, v.X("SI"): X2})
MU = eq.MU.squeeze()                       # dims: T, X_CU, X_SI, component
cmp_ = list(eq.component.values)
mu = np.stack([MU.values[..., cmp_.index(e)] for e in el], axis=-1)   # (nT, n1, n2, 3)
print("mu do liquido:", mu.shape, "NaN:", np.isnan(mu).sum())

def TX(fase):
    DF = np.full(mu.shape[:3], np.nan)
    for it, T in enumerate(TT):
        c = calculate(dbf, comps, fase, T=T, P=101325, N=1, pdens=2000, output="GM")
        G = c.GM.values.squeeze(); Xp = np.stack([c.X.values.squeeze()[..., c.component.values.tolist().index(e)]
                                                  for e in el], axis=-1)
        # DF = min_pontos (G - X.mu)
        DF[it] = np.min(G[None, None, :] - np.einsum("pc,abc->abp", Xp, mu[it]), axis=-1)
    # T_X: cruzamento DF = 0 (DF cresce com T); interpolacao linear entre os T da grade
    T = np.full(DF.shape[1:], np.nan)
    for a in range(DF.shape[1]):
        for b in range(DF.shape[2]):
            d = DF[:, a, b]; s = np.where((d[:-1] <= 0) & (d[1:] > 0))[0]
            if len(s): k = s[-1]; T[a, b] = TT[k] + (TT[k+1]-TT[k])*(-d[k])/(d[k+1]-d[k])
            elif np.all(d > 0): T[a, b] = TT[0]          # nunca supersatura na faixa: abaixo de 770 K
            else: T[a, b] = TT[-1]
    return T

TSi = TX("DIAMOND_A4"); Tth = TX("AL2CU_C16")
# conferencia nos pontos do Scheil (liquido no inicio de cada eutetico)
for nome, x1, x2 in [("1Si a+theta 798.5", 0.14665, 0.05447), ("2Si a+Si 814.0", 0.10157, 0.07449),
                     ("3Si a+Si 823.0", 0.07623, 0.08512), ("E ternario 797.0", 0.1445, 0.0576)]:
    from scipy.interpolate import RegularGridInterpolator as RGI
    print(f"{nome}: T_Si = {RGI((X1, X2), TSi)((x1, x2)):.1f} K, T_theta = {RGI((X1, X2), Tth)((x1, x2)):.1f} K")

with open(dst, "w") as f:
    f.write("Al-Cu-Si: liquidus das segundas fases T_Si(x_Cu,x_Si) e T_theta(x_Cu,x_Si) (pycalphad, Hallstedt 2015)\n")
    f.write(f"{len(X1)} {len(X2)}\n")
    f.write(" ".join(f"{x:.4f}" for x in X1) + "\n")
    f.write(" ".join(f"{x:.4f}" for x in X2) + "\n")
    for T in (TSi, Tth):
        for a in range(len(X1)):
            f.write(" ".join(f"{t:.2f}" for t in T[a]) + "\n")
print(dst)
