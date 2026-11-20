# -*- coding: utf-8 -*-
"""Thermodynamic input of the non-dilute ternary phase-field model for Al-3wt%Cu-5wt%Nb.

Source: Thermo-Calc TCMP2 data supplied by the user
(OneDrive/Documentos/B-MRS Meeting 2026/Al3Cu5Nb_Data/Transformation Thermodynamics data of AlCuNb.docx):
  - liquidus of FCC_A1 vs wt%Cu at 5 wt%Nb, and vs wt%Nb at 3 wt%Cu
  - partition coefficients k_Cu(wt%Cu) and k_Nb(wt%Nb)
  - T_L = 936.58 K, T_eut = 817.75 K, latent heat 335 300 J/kg, rho_L = 2527.05 kg/m3.
The two liquidus sections are combined additively (multi-binary extrapolation):
  T_L(x_Cu, x_Nb) = T_L0 + [T_Cu(x_Cu) - T_Cu(x0_Cu)] + [T_Nb(x_Nb) - T_Nb(x0_Nb)].
Everything is converted to mole fractions and written as piecewise-linear tables to ternario.dat (read by the solver).
"""
import numpy as np, sys, os
M = {"Al": 26.9815, "Cu": 63.546, "Nb": 92.906}

def x_of_w(wCu, wNb):
    nAl, nCu, nNb = (100 - wCu - wNb) / M["Al"], wCu / M["Cu"], wNb / M["Nb"]
    s = nAl + nCu + nNb
    return nCu / s, nNb / s

# --- TCMP2 tables (wt%) ---
wCu_TL = np.array([0, .9313, 2.173, 3.425, 5.029, 6.022, 7.326, 7.928, 9.888, 11.933, 17, 18, 19.82, 21.2, 22.5, 26.82, 30.3, 33.22, 34.347])
TL_Cu  = np.array([941.75, 940, 938, 936, 934, 933, 932, 931.6, 931.3, 932.35, 920, 915, 910, 905, 900, 880, 860, 840, 831.84])
wCu_k  = np.array([0, 5, 10, 15, 19.95, 25, 30, 34.35])
k_Cu   = np.array([.1236, .1174, .1078, .09709, .0936, .0970, .1075, .12619])
wNb_TL = np.array([0, 11.28])                      # only these two points below the maximum of the table
TL_Nb  = np.array([925.82, 951.1])
wNb_k  = np.array([0, 5, 10, 15, 20, 25])
k_Nb   = np.array([2.8338, 2.188, 2.049, 2.059, 2.106, 2.162])

w0Cu, w0Nb, TL0 = 3.0, 5.0, 936.58
x0Cu, x0Nb = x_of_w(w0Cu, w0Nb)
xCu_TL = np.array([x_of_w(w, w0Nb)[0] for w in wCu_TL])
xCu_k  = np.array([x_of_w(w, w0Nb)[0] for w in wCu_k])
xNb_TL = np.array([x_of_w(w0Cu, w)[1] for w in wNb_TL])
xNb_k  = np.array([x_of_w(w0Cu, w)[1] for w in wNb_k])


# Points at 9.888 and 11.933 wt%Cu (931.3 and 932.35 K) are dropped: the liquidus rises there,
# where BCC_A2 enters the TCMP2 calculation (see Ko_AlCuNb_Cu.png); they are not FCC_A1 liquidus.
keep = ~np.isin(wCu_TL, [9.888, 11.933])
xCu_TL, TL_Cu = xCu_TL[keep], TL_Cu[keep]

# Piecewise-linear tables in mole fraction (exact TCMP2 values). Sections combined additively:
# T_L(x1,x2) = T_Cu(x1) + T_Nb(x2) - Tshift, with Tshift such that T_L(x0) = TL0.
TCu = lambda x: np.interp(x, xCu_TL, TL_Cu)
TNb = lambda x: np.interp(x, xNb_TL, TL_Nb, right=None)
def TNb(x):                      # linear between the two points, linear extrapolation below 0 not needed
    return TL_Nb[0] + (TL_Nb[1]-TL_Nb[0])*(x - xNb_TL[0])/(xNb_TL[1]-xNb_TL[0])
Tshift = TCu(x0Cu) + TNb(x0Nb) - TL0
TL = lambda x1, x2: TCu(np.clip(x1, 0, xCu_TL[-1])) + TNb(np.clip(x2, 0, xNb_TL[-1])) - Tshift
kc = lambda x: np.interp(x, xCu_k, k_Cu)
kn = lambda x: np.interp(x, xNb_k, k_Nb)

rho, dH = 2527.05, 335300.0
dSv = rho*dH/TL0                     # J/(m3 K)
i = np.searchsorted(xCu_TL, x0Cu)
mCu = (TL_Cu[i]-TL_Cu[i-1])/(xCu_TL[i]-xCu_TL[i-1])
mNb = (TL_Nb[1]-TL_Nb[0])/(xNb_TL[1]-xNb_TL[0])
print(f"x0_Cu = {x0Cu:.6f}  x0_Nb = {x0Nb:.6f}  (mole fraction)")
print(f"k_Cu(x0) = {kc(x0Cu):.4f}   k_Nb(x0) = {kn(x0Nb):.4f}")
print(f"m_Cu = {mCu:.1f} K   m_Nb = {mNb:.1f} K (per unit mole fraction)")
print(f"T_L(x0) = {TL(x0Cu, x0Nb):.3f} K   T_L(0,0) = {TL(0,0):.2f} K (pure Al 933.47)   Tshift = {Tshift:.3f}")
print(f"dS_v = {dSv:.4e} J/(m3 K)")

# --- Scheil check with the tables ---
fs, cl1, cl2, out = 0.0, x0Cu, x0Nb, []
df = 1e-4
while fs < 0.9995:
    T = TL(cl1, cl2)
    out.append((fs, T, cl1, cl2))
    if T <= 817.75:
        break
    cl1 += cl1*(1 - kc(cl1))*df/(1 - fs)
    cl2 = max(cl2 + cl2*(1 - kn(cl2))*df/(1 - fs), 0.0)
    fs += df
out = np.array(out)
for f in (0, .1, .3, .5, .7, .8, .9, .93):
    r = out[np.argmin(abs(out[:, 0] - f))]
    print(f"Scheil (tabelas): fs={r[0]:.2f}  T={r[1]:7.2f} K  xl_Cu={r[2]:.4f}  xl_Nb={r[3]:.5f}")

def tab(f, name, xs, ys):
    f.write(f"{len(xs)}    | {name}: numero de pontos, depois x (fracao molar) e valores\n")
    f.write(" ".join(f"{v:.8e}" for v in xs) + "\n")
    f.write(" ".join(f"{v:.8e}" for v in ys) + "\n")

dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ternario.dat")
with open(dst, "w") as f:
    f.write("Al-3wt%Cu-5wt%Nb  (Thermo-Calc TCMP2; tabelas lineares por partes em fracao molar; gerado por prep_AlCuNb.py)\n")
    f.write(f"{x0Cu:.8e} {x0Nb:.8e}      | x0_Cu x0_Nb (fracao molar)\n")
    f.write("3.0d-09 2.0d-09               | D_liq Cu, Nb (m2/s)\n")
    f.write("3.0d-13 3.0d-13               | D_sol Cu, Nb (m2/s)\n")
    f.write(f"{dSv:.8e}                | dS_v = rho_L*dH/T_L (J/m3 K)\n")
    f.write(f"{Tshift:.8e}                | Tshift: T_L(x1,x2) = T_Cu(x1) + T_Nb(x2) - Tshift\n")
    tab(f, "T_Cu liquidus (secao 5 wt%Nb)", xCu_TL, TL_Cu)
    tab(f, "T_Nb liquidus (secao 3 wt%Cu)", xNb_TL, TL_Nb)
    tab(f, "k_Cu(xl_Cu)", xCu_k, k_Cu)
    tab(f, "k_Nb(xl_Nb)", xNb_k, k_Nb)
print("wrote", dst)
np.savetxt(os.path.join(os.path.dirname(dst), "scheil_modelo.csv"), out[::50], delimiter=",",
           header="fs,T_K,xl_Cu,xl_Nb", comments="")
