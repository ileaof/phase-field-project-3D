# -*- coding: utf-8 -*-
"""Cache dos recortes altos do 3D ternario (dend5_3d_<ms>ms_alto.dat, 260 camadas) -> artigo/data_alto/d3_<ms>.npz,
com o corte x-z pela ponta mais alta e o deslocamento zoff do trecho da cadeia (dend5_3d/cadeia.log).
Uso: python cache3d_alto.py"""
import re, glob
from pathlib import Path
import numpy as np, pandas as pd
T = Path(r"C:\Users\ileao\pf_resultados\ternario"); OUT = T / "artigo" / "data_alto"; OUT.mkdir(exist_ok=True)
# trechos da cadeia 3D: (t_ini ms, zoff um)
TRECHOS = [(52.5, 0.0), (75.0, 0.0), (97.5, 0.0), (120.0, 1.35), (142.5, 16.05)]
def zoff(ms):
    z = 0.0
    for t0, zz in TRECHOS:
        if ms > t0 + 1e-6:
            z = zz
    return z
def altura(p):
    nz = p.shape[0]; sol = p > 0.5
    k = nz - 1 - np.argmax(sol[::-1], axis=0)
    pk = np.take_along_axis(p, k[None], 0)[0]; pk1 = np.take_along_axis(p, np.minimum(k + 1, nz - 1)[None], 0)[0]
    hh = k + np.where(pk != pk1, (pk - 0.5) / (pk - pk1 + 1e-30), 0.0)
    return np.where(sol.any(axis=0), hh, 0.0)  # coluna so de liquido -> 0 (antes virava nz-1)
for f in sorted(glob.glob(str(T / "dend5_3d_*ms_alto.dat"))):
    ms = float(re.search(r"_([0-9.]+)ms_alto", f).group(1)); dst = OUT / f"d3_{ms:.1f}.npz"
    if dst.exists():
        continue
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nx, ny, nz = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    A = pd.read_csv(f, sep=r"\s+", skiprows=4, header=None, usecols=[3, 5, 6], quoting=3).to_numpy()
    phi, cu, nb = (A[:, c].reshape(nz, ny, nx) for c in range(3))
    h = altura(phi)
    inner = h.copy(); inner[:12, :] = -1; inner[-12:, :] = -1
    jt, it = np.unravel_index(np.argmax(inner), h.shape)
    np.savez_compressed(dst, h=h.astype(np.float32), jt=jt, it=it, S_phi=phi[:, jt, :].astype(np.float32),
                        S_cu=cu[:, jt, :].astype(np.float32), S_nb=nb[:, jt, :].astype(np.float32), zoff=zoff(ms), t=ms)
    print("3D", ms, "ms  zoff", zoff(ms), " ponta", h.max() * 0.15 + zoff(ms), "um", flush=True)
