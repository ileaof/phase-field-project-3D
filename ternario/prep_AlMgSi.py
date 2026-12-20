# -*- coding: utf-8 -*-
"""Entrada termodinamica do modelo ternario nao diluido para Al-0,8wt%Si-0,6wt%Mg (formato ternario.dat).
Soluto 1 = Si, soluto 2 = Mg; Fe (0,2 wt% na liga real) desprezado, Al = balanco (100 - Si - Mg).

Fonte: pycalphad + base Al-Mg-Si dos exemplos do pycalphad (almgsi_lac.tdb).
  - liquidus do FCC_A1 ao longo de x_Cu (x_Si = x0_Si fixo) e ao longo de x_Si (x_Cu = x0_Cu fixo);
  - k_i = x_i(FCC)/x_i(liquido) no liquidus, tabelado em funcao de xl_i;
  - dS_v = rho_L * (H_liq - H_fcc)/(M_med * T_L) em x0.
As duas secoes se combinam aditivamente (como no Al-Cu-Nb): T_L(x1,x2) = T_Cu(x1) + T_Si(x2) - Tshift.
Rodar no WSL Ubuntu-22.04: ~/venvs/calphad/bin/python prep_AlMgSi.py <tdb> <ternario.dat> [wt%Si=0.8] [wt%Mg=0.6]
"""
import sys, numpy as np
from pycalphad import Database, equilibrium, calculate, variables as v
from pycalphad.core.utils import filter_phases

tdb, dst = sys.argv[1], sys.argv[2]
dbf = Database(tdb)
comps = ["AL", "MG", "SI", "VA"]
phases = ["LIQUID", "FCC_A1"]   # liquidus do alfa (metaestavel alem dos vales eutéticos; Si e Mg2Si ficam no fechamento eutetico)
M = {"AL": 26.9815, "SI": 28.0855, "MG": 24.305}
w0Cu = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8     # wt% Si (soluto 1)
w0Si = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6     # wt% Mg (soluto 2)
RHO_L = 2375.0   # kg/m3, liquido Al-0,8Si-0,6Mg perto do liquidus (~ Al puro)

def x_of_w(wCu, wSi):
    n = {"AL": (100-wCu-wSi)/M["AL"], "SI": wCu/M["SI"], "MG": wSi/M["MG"]}; s = sum(n.values())
    return n["SI"]/s, n["MG"]/s

x0Cu, x0Si = x_of_w(w0Cu, w0Si)

def eq(T, xc, xs):
    return equilibrium(dbf, comps, phases, {v.T: T, v.P: 101325, v.N: 1, v.X("SI"): xc, v.X("MG"): xs})

def fases(r):
    ph = r.Phase.values.squeeze(); f = r.NP.values.squeeze()
    return {p: (i, fi) for i, (p, fi) in enumerate(zip(ph, f)) if p != "" and fi > 1e-8}

def liquidus(xc, xs, Thi=940.0, Tlo=800.0):
    """Maior T com solido (qualquer fase) em equilibrio; devolve T, fase primaria, k_Cu, k_Si (FCC)."""
    a, b = Tlo, Thi
    for _ in range(26):
        m = 0.5*(a+b); F = fases(eq(m, xc, xs))
        if set(F) == {"LIQUID"}: b = m
        else: a = m
    r = eq(a - 0.02, xc, xs); F = fases(r)
    sol = [p for p in F if p != "LIQUID"]
    prim = sol[0] if sol else "?"
    kc = ks = np.nan
    if "FCC_A1" in F and "LIQUID" in F:
        X = r.X.values.squeeze()   # (vertex, comp) ordenado como r.component
        cn = list(r.component.values)
        iL, iF = F["LIQUID"][0], F["FCC_A1"][0]
        kc = X[iF, cn.index("SI")]/X[iL, cn.index("SI")]
        ks = X[iF, cn.index("MG")]/X[iL, cn.index("MG")]
    return a, prim, kc, ks

T0, p0, kc0, ks0 = liquidus(x0Cu, x0Si)
print(f"x0 Si {x0Cu:.6f} Mg {x0Si:.6f}: T_L = {T0:.3f} K, primaria {p0}, k_Si {kc0:.4f}, k_Mg {ks0:.4f}")

def secao(var, xs_max, n):
    X, T, K = [], [], []
    for x in np.linspace(0.0, xs_max, n):
        xc, xsi = (max(x, 1e-6), x0Si) if var == "CU" else (x0Cu, max(x, 1e-6))
        t, p, kc, ks = liquidus(xc, xsi)
        k = kc if var == "CU" else ks
        print(f"  secao {var}: x={x:.4f} T_L={t:.2f} {p} k={k:.4f}")
        if p != "FCC_A1": break
        X.append(x); T.append(t); K.append(k)
    return np.array(X), np.array(T), np.array(K)

xC, TC, KC = secao("CU", 0.14, 29)   # "CU" = soluto 1 (Si)
xS, TS, KS = secao("SI", 0.10, 21)   # "SI" = soluto 2 (Mg)
Tshift = np.interp(x0Cu, xC, TC) + np.interp(x0Si, xS, TS) - T0

# calor latente em x0, T_L: H(liq) - H(fcc) nas composicoes do proprio x0 (por mol de atomos)
# H(liq) - H(fcc) na composicao x0, a T_L (por mol de atomos)
HL = float(equilibrium(dbf, comps, ["LIQUID"], {v.T: T0, v.P: 101325, v.N: 1, v.X("SI"): x0Cu, v.X("MG"): x0Si}, output="HM").HM.values.squeeze())
HF = float(equilibrium(dbf, comps, ["FCC_A1"], {v.T: T0, v.P: 101325, v.N: 1, v.X("SI"): x0Cu, v.X("MG"): x0Si}, output="HM").HM.values.squeeze())
Mmed = (1-x0Cu-x0Si)*M["AL"] + x0Cu*M["SI"] + x0Si*M["MG"]
dH = (HL - HF)/(Mmed*1e-3)            # J/kg
dSv = RHO_L*dH/T0
print(f"dH = {dH:.0f} J/kg  dS_v = {dSv:.4e} J/m3K  Tshift = {Tshift:.3f}")

def tab(f, name, xs, ys):
    f.write(f"{len(xs)}    | {name}: numero de pontos, depois x (fracao molar) e valores\n")
    f.write(" ".join(f"{q:.8e}" for q in xs) + "\n")
    f.write(" ".join(f"{q:.8e}" for q in ys) + "\n")

with open(dst, "w") as f:
    f.write(f"Al-{w0Cu:g}wt%Si-{w0Si:g}wt%Mg (Fe desprezado)  (pycalphad, almgsi_lac.tdb; tabelas lineares por partes em fracao molar; gerado por prep_AlMgSi.py)\n")
    f.write(f"{x0Cu:.8e} {x0Si:.8e}      | x0_Si x0_Mg (fracao molar)\n")
    f.write("3.0d-09 3.0d-09               | D_liq Si, Mg (m2/s)\n")
    f.write("3.0d-13 3.0d-13               | D_sol Si, Mg (m2/s)\n")
    f.write(f"{dSv:.8e}                | dS_v = rho_L*dH/T_L (J/m3 K)\n")
    f.write(f"{Tshift:.8e}                | Tshift: T_L(x1,x2) = T_Si(x1) + T_Mg(x2) - Tshift\n")
    tab(f, f"T_Si liquidus (secao x_Mg = {x0Si:.5f})", xC, TC)
    tab(f, f"T_Mg liquidus (secao x_Si = {x0Cu:.5f})", xS, TS)
    tab(f, "k_Si(xl_Si)", xC, KC)   # no liquidus, xl = x da liga
    tab(f, "k_Mg(xl_Mg)", xS, KS)
    f.write(f"{M['SI']:.4f} {M['MG']:.4f}         | massas molares dos solutos 1 e 2 (g/mol)\n")
print("escrito", dst)
