# -*- coding: utf-8 -*-
"""Analisa o teste quase-1D do ternario: perfis medios em z, conservacao e particao na interface."""
import sys, glob, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
d = sys.argv[1]
tab = {}
lines = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ternario.dat")).read().split("\n")
x0 = [float(v) for v in lines[1].split()[:2]]
Tshift = float(lines[5].split()[0])
def rdtab(n0):
    n = int(lines[n0].split()[0]); xs = np.array(lines[n0+1].split(), float); ys = np.array(lines[n0+2].split(), float)
    return xs, ys
T1, T2, K1, K2 = rdtab(6), rdtab(9), rdtab(12), rdtab(15)
TL = lambda a, b: np.interp(a, *T1) + np.interp(b, *T2) - Tshift
TL2 = lambda a, b: np.interp(a, *T1) + (T2[1][0] + (T2[1][1]-T2[1][0])*(np.clip(b, T2[0][0], T2[0][1])-T2[0][0])/(T2[0][1]-T2[0][0])) - Tshift
k1 = lambda x: np.interp(x, *K1); k2 = lambda x: np.interp(x, *K2)
files = sorted(glob.glob(os.path.join(d, "output", "*.dat")), key=lambda f: float(f.split("_time_")[1].split("s")[0]))
TP = None
for f in files:
    a = np.loadtxt(f, skiprows=4)
    nz = len(np.unique(a[:, 2]))
    z = np.unique(a[:, 2]); TP = a[0, 4]
    phi = a[:, 3].reshape(nz, -1); c1 = a[:, 5].reshape(nz, -1); c2 = a[:, 6].reshape(nz, -1)
    pz, c1z, c2z = phi.mean(1), c1.mean(1), c2.mean(1)
    zi = np.argmax(pz < 0.5)
    t = float(f.split("_time_")[1].split("s")[0])
    # liquido KKS na celula de interface mais proxima de phi=0.5 e no liquido logo a frente
    cl1 = c1z[zi+3]; cl2 = c2z[zi+3]
    print(f"t={t*1e3:6.2f} ms  frente z={z[zi]*1e6:6.2f} um  <Cu>={c1.mean():.6f}  <Nb>={c2.mean():.6f}  "
          f"Cu solido(z=10)={c1z[10]:.5f} (k*x0={k1(x0[0])*x0[0]:.5f})  Nb solido={c2z[10]:.5f} (k*x0={k2(x0[1])*x0[1]:.5f})  "
          f"liq frente: Cu={cl1:.5f} Nb={cl2:.5f}  T_L(cl)={TL2(cl1,cl2):.2f} K  TP={TP:.2f}")
print(f"conservacao inicial: x0 = {x0}")
np.savetxt(os.path.join(d, "perfil_final.csv"), np.c_[z*1e6, pz, c1z, c2z], delimiter=",", header="z_um,phi,x_Cu,x_Nb", comments="")
