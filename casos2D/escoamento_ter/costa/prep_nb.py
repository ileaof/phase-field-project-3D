# -*- coding: utf-8 -*-
"""Tabelas para Al-3Cu-5Nb com fechamento eutetico (alfa + Al2Cu).
1) eutetico_AlCuNb.dat: T_theta(x_Cu) do Al-Cu (pycalphad, Hallstedt 2015, extrapolada a x_Si = 0 a partir de
   eutetico_AlCuSi.dat), sem dependencia de x_Nb (2o eixo = x_Nb); T_Si = 700 K (nunca ativa).
2) ternario_AlCu5Nb_eut.dat: ternario.dat (TCMP2) com o liquidus alfa T_Cu(x) prolongado linearmente alem de
   x = 0,19 (ultima inclinacao) ate 0,26, para que o KKS siga definido abaixo de 831,8 K ate o eutetico."""
import numpy as np
L = open("../eutetico_AlCuSi.dat").read().split("\n")
n1, n2 = map(int, L[1].split()); x1 = np.array(L[2].split(), float); x2 = np.array(L[3].split(), float)
Tth = np.array([l.split() for l in L[4+n1:4+2*n1]], float)
th0 = 2*Tth[:, 0] - Tth[:, 1]
th0 = np.where(Tth[:, 0] <= 770.01, 770.0, th0)
xn = np.array([0.0, 0.01, 0.02, 0.03, 0.05])
with open("../eutetico_AlCuNb.dat", "w", newline="\n") as f:
    f.write("Al-Cu-Nb: T_Si (inativo, 700 K) e T_theta(x_Cu) do Al-Cu (Hallstedt 2015, x_Si->0); 2o eixo = x_Nb\n")
    f.write(f"{n1} {len(xn)}\n" + " ".join(f"{v:.4f}" for v in x1) + "\n" + " ".join(f"{v:.4f}" for v in xn) + "\n")
    for a in range(n1): f.write(" ".join(["700.00"]*len(xn)) + "\n")
    for a in range(n1): f.write(" ".join([f"{th0[a]:.2f}"]*len(xn)) + "\n")
T = open("../ternario.dat", encoding="latin-1").read().split("\n")
xs = np.array(T[7].split(), float); Ts = np.array(T[8].split(), float)
s = (Ts[-1]-Ts[-2])/(xs[-1]-xs[-2]); xn_ = 0.26; Tn = Ts[-1] + s*(xn_-xs[-1])
T[0] += " ; liquidus alfa prolongado alem de x=0,19 (prep_nb.py)"
T[6] = T[6].replace(T[6].split()[0], str(len(xs)+1), 1)
T[7] += f" {xn_:.8e}"; T[8] += f" {Tn:.8e}"
open("../ternario_AlCu5Nb_eut.dat", "w", encoding="latin-1", newline="\n").write("\n".join(T))
# inicio do eutetico: cruzamento do liquidus alfa (secao 5Nb) com T_theta
xa = np.linspace(0.12, 0.26, 1401); Ta = np.interp(xa, np.r_[xs, xn_], np.r_[Ts, Tn])
Tt = np.interp(xa, x1, th0); i = np.argmax(Tt >= Ta)
print(f"inclinacao final {s:.0f} K; T_Cu(0,26) = {Tn:.1f} K; eutetico alfa+theta em x_Cu = {xa[i]:.4f}, T = {Ta[i]:.1f} K")
print("T_theta(x_Cu):", dict(zip(np.round(x1, 3)[-8:], np.round(th0, 1)[-8:])))
