# -*- coding: utf-8 -*-
"""Scheil das ligas Al-6Cu-xSi (Hallstedt 2015): caminho de solidificacao, temperaturas de inicio de cada
fase (alfa, Si, Al2Cu=THETA), composicao do liquido nessas temperaturas e fracoes de eutetico.
Rodar no WSL Ubuntu-22.04: ~/venvs/calphad/bin/python scheil_AlCuSi.py <tdb> <saida.csv> [wt%Si ...]"""
import sys, numpy as np
from pycalphad import Database, variables as v
from pycalphad.core.utils import filter_phases
from scheil import simulate_scheil_solidification

tdb, csv = sys.argv[1], sys.argv[2]
teores = [float(s) for s in sys.argv[3:]] or [1.0, 2.0, 3.0]
dbf = Database(tdb)
comps = ["AL", "CU", "SI", "VA"]
phases = sorted(filter_phases(dbf, comps))
M = {"AL": 26.9815, "CU": 63.546, "SI": 28.0855}

def x_of_w(wCu, wSi):
    n = {"AL": (100-wCu-wSi)/M["AL"], "CU": wCu/M["CU"], "SI": wSi/M["SI"]}; s = sum(n.values())
    return n["CU"]/s, n["SI"]/s

def w_of_x(xc, xs):
    xa = 1 - xc - xs; m = xa*M["AL"] + xc*M["CU"] + xs*M["SI"]
    return 100*xc*M["CU"]/m, 100*xs*M["SI"]/m

out = open(csv, "w")
out.write("wSi,T,fL,xL_Cu,xL_Si,fases\n")
for wSi in teores:
    xc, xs = x_of_w(6.0, wSi)
    r = simulate_scheil_solidification(dbf, comps, phases, {v.X("CU"): xc, v.X("SI"): xs}, start_temperature=950,
                                       step_temperature=0.5, verbose=False)
    T = np.array(r.temperatures); fL = np.array(r.fraction_liquid)
    xLc = np.array(r.x_liquid["CU"]); xLs = np.array(r.x_liquid["SI"])
    cum = {p: np.array(f) for p, f in r.cum_phase_amounts.items()}
    print(f"\n=== Al-6Cu-{wSi:g}Si  x0 = {xc:.4f} Cu, {xs:.4f} Si ===")
    ativos = []
    for i in range(len(T)):
        at = sorted(p for p, f in cum.items() if p != "LIQUID" and i > 0 and f[i] - f[i-1] > 1e-6)
        out.write(f"{wSi},{T[i]:.2f},{fL[i]:.5f},{xLc[i]:.5f},{xLs[i]:.5f},{'+'.join(at)}\n")
        if at != ativos and fL[i] > 1e-4:
            wc, ws = w_of_x(xLc[i], xLs[i])
            print(f"  T = {T[i]:7.2f} K  fL = {fL[i]:.4f}  liquido {wc:5.2f} %Cu {ws:5.2f} %Si  "
                  f"(x {xLc[i]:.4f}, {xLs[i]:.4f})  fases: {'+'.join(at) or '-'}")
            ativos = at
    print(f"  fim: T = {T[-1]:.2f} K  fL = {fL[-1]:.4f}")
    for p, f in cum.items():
        if f[-1] > 1e-4: print(f"    fracao final {p:10s} {f[-1]:.4f}")
out.close(); print(csv)
