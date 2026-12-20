# -*- coding: utf-8 -*-
"""Figura do caminho de Scheil das ligas Al-6Cu-xSi (CSV de scheil_AlCuSi.py): T x fracao solida e
caminho do liquido (wt% Cu x wt% Si), com o inicio de cada eutetico marcado. Uso: python fig_scheil_AlCuSi.py <csv> <png>"""
import sys, csv, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

M = {"AL": 26.9815, "CU": 63.546, "SI": 28.0855}
def w_of_x(xc, xs):
    xa = 1 - xc - xs; m = xa*M["AL"] + xc*M["CU"] + xs*M["SI"]
    return 100*xc*M["CU"]/m, 100*xs*M["SI"]/m

R = list(csv.DictReader(open(sys.argv[1])))
cores = {"1.0": "#9ecae1", "2.0": "#4292c6", "3.0": "#08306b"}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
print("liga  T_L  T_e2  fs_e2  fase2  T_E3  fs_E3  wl_Cu wl_Si (E3)  f_eut2  f_eut3")
for s, c in cores.items():
    L = [r for r in R if r["wSi"] == s and r["xL_Cu"] != "nan" and float(r["fL"]) < 1]
    T = np.array([float(r["T"]) for r in L]); fs = 1 - np.array([float(r["fL"]) for r in L])
    wc, ws = w_of_x(np.array([float(r["xL_Cu"]) for r in L]), np.array([float(r["xL_Si"]) for r in L]))
    lab = f"Al-6Cu-{float(s):g}Si"
    a1.plot(fs, T, color=c, lw=2, label=lab); a2.plot(wc, ws, color=c, lw=2, label=lab)
    i2 = next(i for i, r in enumerate(L) if "+" in r["fases"])
    f2 = L[i2]["fases"].replace("FCC_A1", "α").replace("DIAMOND_A4", "Si").replace("AL2CU_C16", "θ").replace("+", " + ")
    for ax, X, Y in ((a1, fs, T), (a2, wc, ws)):
        ax.plot(X[i2], Y[i2], "o", color=c, mec="k", ms=7); ax.plot(X[-1], Y[-1], "s", color=c, mec="k", ms=7)
    print(f"{lab}  {T[0]:.1f}  {T[i2]:.1f}  {fs[i2]:.3f}  {f2}  {T[-1]:.1f}  {fs[-1]:.3f}  {wc[-1]:.1f} {ws[-1]:.1f}"
          f"  {fs[-1]-fs[i2]:.3f}  {1-fs[-1]:.3f}")
a1.axhline(797.0, color="#b2182b", ls="--", lw=1); a1.text(0.02, 799, "eutético ternário α + θ + Si (797 K)", color="#b2182b", fontsize=8)
a1.set_xlabel("fração sólida (Scheil)"); a1.set_ylabel("T (K)"); a1.set_xlim(0, 1); a1.legend(fontsize=8)
a1.set_title("Caminho de Scheil: ● início do eutético binário, ■ ternário", fontsize=9)
a2.set_xlabel("Cu no líquido (%p)"); a2.set_ylabel("Si no líquido (%p)"); a2.legend(fontsize=8)
a2.set_title("Composição do líquido durante a solidificação", fontsize=9)
fig.suptitle("Al-6Cu-xSi — Scheil com pycalphad (base Al-Cu-Si de Hallstedt et al., 2015)", fontsize=11)
fig.savefig(sys.argv[2], dpi=150); print(sys.argv[2])
