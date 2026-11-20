"""Altura da ponta ao longo de toda a cadeia (run original + trechos), em t e z reais.
Uso: python historia.py <base_pf_resultados/run> <png> <titulo>"""
import sys, glob, os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
base, png, tit = sys.argv[1:4]
log = pd.read_csv(os.path.join(base, "cadeia.log"), sep=r"\s+")
runs = [(base, 0.0, 0.0)] + [(f"{base}_c{int(r.trecho)}", r.t_ini_s, r.z_desloc_um) for r in log.itertuples()]
T, Z, Zm = [], [], []
if len(sys.argv) > 4:   # so refaz o grafico a partir do csv
    T, Z, Zm = np.loadtxt(png.replace(".png", ".csv")).T.tolist(); runs = []
for d, t0, z0 in runs:
    fs = sorted(glob.glob(d + "/output/*.dat"), key=lambda f: float(f.split("_time_")[1].split("s")[0]))
    for f in fs:
        h = open(f).readlines(5000)[3]
        nx=int(h.split("I=")[1].split(",")[0]); ny=int(h.split("J=")[1].split(",")[0]); nz=int(h.split("K=")[1].split(",")[0])
        a = np.loadtxt(f, skiprows=4, usecols=(2, 3))
        p = a[:, 1].reshape(nz, ny, nx); z = a[::nx*ny, 0]*1e6
        top = np.array([z[np.where(c > 0.5)[0].max()] if (c > 0.5).any() else 0 for c in p.reshape(nz, -1).T])
        T.append((t0 + float(f.split("_time_")[1].split("s")[0]))*1e3); Z.append(z0 + top.max()); Zm.append(z0 + top.mean())
        print(f"{T[-1]:7.1f} ms  ponta {Z[-1]:6.2f}  media {Zm[-1]:6.2f} um", flush=True)
T, Z, Zm = map(np.array, (T, Z, Zm))
o = np.argsort(T); T, Z, Zm = T[o], Z[o], Zm[o]
ok = np.r_[True, np.diff(T) > 1.0]   # descarta a saida final duplicada de cada trecho (dt ~ 0,2 ms)
T, Z, Zm = T[ok], Z[ok], Zm[ok]
np.savetxt(png.replace(".png", ".csv"), np.c_[T, Z, Zm], header="t_ms z_ponta_um z_medio_um", fmt="%.3f")
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6), constrained_layout=True)
ax[0].plot(T, Z, "o-", ms=3, color="#1f4e79", label="ponta mais alta")
ax[0].plot(T, 0.2*T + Z[0] - 0.2*T[0], "--", color="#c0504d", lw=1, label="V = 0,2 mm/s (isoterma)")
ax[0].set_xlabel("t (ms)"); ax[0].set_ylabel("z real (µm)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
v = np.diff(Z)/np.diff(T); ax[1].plot(0.5*(T[1:]+T[:-1]), v, "o-", ms=3, color="#1f4e79")
ax[1].axhline(0.2, ls="--", color="#c0504d", lw=1); ax[1].set_xlabel("t (ms)"); ax[1].set_ylabel("velocidade da ponta (mm/s)"); ax[1].grid(alpha=.3)
fig.suptitle(tit, fontsize=10); fig.savefig(png, dpi=150)
