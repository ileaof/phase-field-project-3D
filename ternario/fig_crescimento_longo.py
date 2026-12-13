# -*- coding: utf-8 -*-
"""Crescimento 2D x 3D do ternario Al-3Cu-5Nb (caso dend5, G = 0, 19,84 K/s) de 7,5 a ~167 ms:
(a) altura da ponta, (b) velocidade da ponta, (c) indicador de mush (fracao das celulas com phi>0,5 que tem phi<0,9).
2D: artigo/data_alto/d2_*.npz (300 linhas). 3D: recortes da base (100 camadas, ate 120 ms) e altos (260 camadas, >=127,5 ms).
Uso: python fig_crescimento_longo.py"""
import re, glob
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
T = Path(r"C:\Users\ileao\pf_resultados\ternario"); A = T / "artigo"; FIG = A / "fig"; DB = A / "data_base"; DB.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
C2, C3 = "#2a78d6", "#eb6834"; DX = 0.15
def altura(p):
    nz = p.shape[0]; sol = p > 0.5
    k = nz - 1 - np.argmax(sol[::-1], axis=0)
    pk = np.take_along_axis(p, k[None], 0)[0]; pk1 = np.take_along_axis(p, np.minimum(k + 1, nz - 1)[None], 0)[0]
    return np.where(sol.any(axis=0), k + np.where(pk != pk1, (pk - 0.5) / (pk - pk1 + 1e-30), 0.0), 0.0)
def mush(P):
    m = P > 0.5
    return ((P > 0.5) & (P < 0.9)).sum() / max(m.sum(), 1)  # fracao do 'solido' (phi>0,5) que nao chega a 0,9
# 3D base (ate 120 ms): cache proprio com altura corrigida
for f in glob.glob(str(T / "dend5_3d_*ms_base.dat")):
    ms = float(re.search(r"_([0-9.]+)ms_base", f).group(1)); dst = DB / f"d3_{ms:.1f}.npz"
    if ms > 121 or dst.exists():
        continue
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nx, ny, nz = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    phi = pd.read_csv(f, sep=r"\s+", skiprows=4, header=None, usecols=[3], quoting=3).to_numpy().reshape(nz, ny, nx)
    h = altura(phi); jt, it = np.unravel_index(np.argmax(h), h.shape)
    np.savez_compressed(dst, h=h.astype(np.float32), S_phi=phi[:, jt, :].astype(np.float32), zoff=0.0 if ms < 120.1 else 1.35)
    print("base", ms, flush=True)
S3 = []
for f in list(DB.glob("d3_*.npz")) + list((A / "data_alto").glob("d3_*.npz")):
    ms = float(re.search(r"d3_([0-9.]+)\.npz", f.name).group(1)); d = np.load(f)
    if "data_base" in str(f) and ms > 121: continue
    S3.append((ms, float(d["h"].max()) * DX + float(d["zoff"]), mush(d["S_phi"]), ms >= 150))
S2 = []
for f in (A / "data_alto").glob("d2_*.npz"):
    ms = float(re.search(r"d2_([0-9.]+)\.npz", f.name).group(1)); d = np.load(f)
    S2.append((ms, float(altura(d["phi"].astype(float)).max()) * DX + float(d["zoff"]), mush(d["phi"]), False))
S2 = np.array(sorted(S2)); S3 = np.array(sorted(S3))
np.savetxt(A / "data_alto" / "crescimento_longo_2d.txt", S2[:, :3], fmt="%.4f", header="t_ms ponta_um mush")
np.savetxt(A / "data_alto" / "crescimento_longo_3d.txt", S3[:, :3], fmt="%.4f", header="t_ms ponta_um mush (>=157,5 ms: ponta no topo do recorte)")
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.5))
for S, c, lab, topo in [(S2, C2, "2D", 82.4), (S3, C3, "3D", 54.8)]:
    ok = S[:, 1] < topo
    ax[0].plot(S[ok, 0], S[ok, 1], "-o", color=c, ms=2.5, lw=1.4, label=lab)
    if (~ok).any():
        ax[0].plot(S[~ok, 0], S[~ok, 1], "^", color=c, ms=4, mfc="none", label=f"{lab}: ≥ topo do recorte")
    v = np.diff(S[ok, 1]) / np.diff(S[ok, 0])  # um/ms = mm/s
    ax[1].plot(0.5 * (S[ok, 0][1:] + S[ok, 0][:-1]), v, "-o", color=c, ms=2.5, lw=1.4, label=lab)
    ax[2].plot(S[:, 0], 100 * S[:, 2], "-o", color=c, ms=2.5, lw=1.4, label=lab)
ax[0].set_ylabel("altura da ponta (µm)"); ax[1].set_ylabel("velocidade da ponta (mm/s)"); ax[2].set_ylabel("sólido com φ < 0,9 (%)")
for a, t in zip(ax, ["(a) ponta", "(b) velocidade", "(c) indicador de mush"]):
    a.set_xlabel("t (ms)"); a.set_title(t, loc="left", fontsize=8.5); a.grid(color="#e6e8eb", lw=0.6)
    a.spines[["top", "right"]].set_visible(False)
ax[0].legend(frameon=False, fontsize=6.5, loc="upper left"); ax[1].set_yscale("log")
fig.tight_layout(); fig.savefig(FIG / "fig_crescimento_longo.png", dpi=250); print(FIG / "fig_crescimento_longo.png")
for r in S2: print("2D %6.1f ponta %6.2f mush %.3f" % tuple(r[:3]))
for r in S3: print("3D %6.1f ponta %6.2f mush %.3f" % tuple(r[:3]))
