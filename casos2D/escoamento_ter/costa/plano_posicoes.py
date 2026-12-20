# -*- coding: utf-8 -*-
"""Plano da reproducao discreta, posicao a posicao, dos lingotes de Mendes et al. (2023, Al-3Cu-5Nb-0,1Fe) e
Al-0,8Si-0,6Mg-0,2Fe (Luane), ambos horizontais. Variaveis termicas pelos ajustes dos
scripts SDAS do autor: V_L(P), T_R(P), G = T_R/V_L, t_SL(P). Escreve plano_posicoes.csv."""
import numpy as np, csv
D = 3e-9
ligas = {
 # Mendes et al. (2023), horizontal; V_L, t_SL e G_L(P) quadratico de Thermal_data_Ivaldo_B_MRS_Meeting_2026_Al3Cu5Nb
 # e de scriptsdasmodelAl3Cu5Nb01Fe_..._SDAS_vs_GL.py (SDAS_exp = 54,19 (G V)^-1/3)
 "AlCu5Nb": dict(Gq=(10405.54, -200.22, 1.04692), VL=(3.4, -0.56), TR=(43.82, -0.78), tSL=(4.93116, 0.87606), TLTS=(936.58, 825.4),
     exp=([20.197, 37.069, 52.878, 68.035, 82.723, 97.050, 111.082, 124.868, 138.440, 151.827, 178.121,
           203.876, 229.177, 254.087, 278.656, 302.923],
          [20.74, 27.542, 32.589, 36.011, 39.579, 42.509, 46.543, 49.284, 51.264, 49.523, 56.547, 59.444,
           61.957, 64.785, 66.171, 68.273])),
 # Al-0,8Si-0,6Mg-0,2Fe, horizontal (Luane); V_L e T_R de Thermal_data_Luane, t_SL de sdasmodelAl08Si06Mg02Fe_2024
 "AlSiMg": dict(VL=(0.84, -0.086), TR=(305.7, -1.46), tSL=(0.93, 1.04), TLTS=(925.81, 830.6),
     exp=([4.9592, 10.19725, 15.54597, 19.87864, 31.96606, 54.37656, 77.1587, 100.20633],
          [11.6712, 13.69645, 15.69645, 18.3601, 20.626, 25.67347, 30.89785, 32.94919])),
}
P = [5, 10, 15, 20, 30, 50, 70, 90]
rows = []
for nome, L in ligas.items():
    b, a = np.polyfit(np.log(L["exp"][0]), np.log(L["exp"][1]), 1); a = np.exp(a)
    print(f"{nome}: lambda2_exp = {a:.2f} tSL^{b:.3f}")
    for p in P:
        VL = L["VL"][0]*p**L["VL"][1]; TR = L["TR"][0]*p**L["TR"][1]; G = TR/VL*1e3
        if "Gq" in L:   # G_L(P) quadratico do autor (SDAS_vs_GL); T_R da etapa 1 = G*V_L
            G = L["Gq"][0] + L["Gq"][1]*p + L["Gq"][2]*p**2; TR = G*VL*1e-3
        tsl = L["tSL"][0]*p**L["tSL"][1]; l2 = a*tsl**b
        l1 = 5*l2; R2 = (L["TLTS"][0]-L["TLTS"][1])/tsl
        dx = max(0.075, round(l2/50/0.025)*0.025)          # ~50 celulas por lambda2
        dt = (dx*1e-6)**2/(5*D)
        W = max(1.5*l1, 6*l2); H = 20*l2
        nx, ny = int(W/dx), int(H/dx)
        t1 = 0.8*H*1e-3/VL                                  # etapa 1: ponta percorre ~80% do dominio
        n1 = t1/dt; n2 = tsl/dt
        c = (nx*ny*n1 + nx*(ny//2)*n2)/4.7e7/3600           # h de GPU (4,7e7 celula-passos/s)
        rows.append([nome, p, round(VL, 3), round(TR, 3), round(G), round(tsl, 2), round(TR*tsl, 1), round(R2, 3),
                     round(l2, 2), round(l1, 1), dx, nx, ny, round(t1, 3), int(n1), int(n2), round(c, 2)])
cab = ["liga", "P_mm", "VL_mm_s", "TR_K_s", "G_K_m", "tSL_s", "TRxtSL_K", "R2_K_s", "l2exp_um", "l1_um", "dx_um",
       "Nx", "Ny", "t1_s", "passos1", "passos2", "h_GPU"]
print(("{:>9}"*len(cab)).format(*[c[:9] for c in cab]))
for r in rows: print(("{:>9}"*len(r)).format(*[str(x) for x in r]))
print("total h GPU:", round(sum(r[-1] for r in rows), 1))
csv.writer(open("plano_posicoes.csv", "w", newline="")).writerows([cab] + rows)
