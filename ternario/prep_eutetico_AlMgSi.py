# -*- coding: utf-8 -*-
"""Tabelas para o fechamento eutetico do modelo ternario Al-Si-Mg (soluto 1 = Si, 2 = Mg; 2a tabela = Mg2Si) (escoamento_ter, eutetico.dat):
liquidus das segundas fases, T_X(x_Cu, x_Si) para X = Si (DIAMOND_A4) e theta (AL2CU_C16), numa grade de
composicoes do liquido. T_X e a temperatura em que a forca motriz de X a partir do liquido se anula:
    DF_X(T, x) = min_y [ G_X(y, T) - sum_i y_i mu_i^L(T, x) ] = 0
(mu^L do liquido sozinho; X supersaturada para T < T_X). Tambem compara com o liquidus do alfa e o
eutetico ternario. Base Al-Cu-Si de Hallstedt et al. (2015).
Rodar no WSL Ubuntu-22.04: ~/venvs/calphad/bin/python prep_eutetico_AlMgSi.py <tdb> <eutetico.dat>"""
import sys, numpy as np
from pycalphad import Database, equilibrium, calculate, variables as v

tdb, dst = sys.argv[1], sys.argv[2]
dbf = Database(tdb)
comps = ["AL", "MG", "SI", "VA"]
X1 = np.round(np.arange(0.005, 0.1501, 0.005), 4)     # x_Si no liquido (soluto 1)
X2 = np.round(np.arange(0.0, 0.1001, 0.005), 4)       # x_Mg no liquido (soluto 2)
TT = np.arange(780.0, 960.01, 2.0)
el = ["AL", "SI", "MG"]

# potenciais quimicos do liquido (so a fase LIQUID), vetorizado em T, x_Cu, x_Si
eq = equilibrium(dbf, comps, ["LIQUID"], {v.T: TT, v.P: 101325, v.N: 1, v.X("SI"): X1, v.X("MG"): np.maximum(X2, 1e-6)})
MU = eq.MU.squeeze()                       # dims: T, X_CU, X_SI, component
cmp_ = list(eq.component.values)
mu = np.stack([MU.values[..., cmp_.index(e)] for e in el], axis=-1)   # (nT, n1, n2, 3)
print("mu do liquido:", mu.shape, "NaN:", np.isnan(mu).sum())

def TX(fase):
    DF = np.full(mu.shape[:3], np.nan)
    for it, T in enumerate(TT):
        c = calculate(dbf, comps, fase, T=T, P=101325, N=1, pdens=2000, output="GM")
        G = np.atleast_1d(c.GM.values.squeeze())
        Xa = c.X.values.reshape(-1, c.X.values.shape[-1])     # fases estequiometricas: 1 ponto so
        Xp = np.stack([Xa[:, c.component.values.tolist().index(e)] for e in el], axis=-1)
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

TSi = TX("DIAMOND_A4").T; Tth = TX("MG2SI").T   # pycalphad ordena X_MG antes de X_SI -> (x_Si, x_Mg)
with open(dst, "w") as f:
    f.write("Al-Si-Mg: liquidus das segundas fases T_Si(x_Si,x_Mg) e T_Mg2Si(x_Si,x_Mg) (pycalphad, almgsi_lac.tdb)\n")
    f.write(f"{len(X1)} {len(X2)}\n")
    f.write(" ".join(f"{x:.4f}" for x in X1) + "\n")
    f.write(" ".join(f"{x:.4f}" for x in X2) + "\n")
    for T in (TSi, Tth):
        for a in range(len(X1)):
            f.write(" ".join(f"{t:.2f}" for t in T[a]) + "\n")
print(dst)
