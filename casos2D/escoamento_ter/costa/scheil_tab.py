# -*- coding: utf-8 -*-
"""Scheil com as tabelas do modelo (ternario.dat aditivo + eutetico.dat): T e composicao do liquido no inicio
do eutetico (T_2 = max(T_X1, T_X2) alcanca o liquidus alfa) e fracao de liquido nesse ponto.
Uso: python scheil_tab.py <ternario.dat> <eutetico.dat>"""
import sys, numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
T = [l for l in open(sys.argv[1], encoding="latin-1").read().split("\n")]
x0 = np.array(T[1].split()[:2], float); Tsh = float(T[5].split()[0])
def tab(i): return np.array(T[i+1].split(), float), np.array(T[i+2].split(), float)
(xa, ya), (xb, yb), (xk1, k1), (xk2, k2) = tab(6), tab(9), tab(12), tab(15)
TL = lambda c: np.interp(c[0], xa, ya) + np.interp(c[1], xb, yb) - Tsh
E = open(sys.argv[2]).read().split("\n"); n1, n2 = map(int, E[1].split())
e1 = np.array(E[2].split(), float); e2 = np.array(E[3].split(), float)
A = np.array([l.split() for l in E[4:4+2*n1]], float)
f1 = RGI((e1, e2), A[:n1], bounds_error=False, fill_value=None); f2 = RGI((e1, e2), A[n1:], bounds_error=False, fill_value=None)
c = x0.copy(); fl = 1.0; df = 1e-4
print(f"T_L(x0) = {TL(c):.2f} K")
while fl > 1e-3:
    t2 = max(f1(c)[0], f2(c)[0])
    if t2 >= TL(c): break
    kk = np.array([np.interp(c[0], xk1, k1), np.interp(c[1], xk2, k2)])
    c = c + c*(1-kk)*df/fl; fl -= df
print(f"inicio do eutetico: T = {TL(c):.2f} K, liquido x1 = {c[0]:.4f} x2 = {c[1]:.4f}, f_L = {fl:.3f}; "
      f"T_X1 = {f1(c)[0]:.1f}, T_X2 = {f2(c)[0]:.1f}")
