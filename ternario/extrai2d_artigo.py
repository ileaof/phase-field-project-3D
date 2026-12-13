# -*- coding: utf-8 -*-
"""Extrai das saidas 2D do casoT (run original + trechos _c*) phi, Cu e Nb das NY primeiras linhas,
com o tempo acumulado (cadeia.log), para a figura 2D x 3D do ternario.
Uso (WSL): python3 extrai2d_artigo.py <run_2d_orig> <pasta_npz> [NY=100]"""
import sys, os, re, glob, numpy as np, pandas as pd
orig, out = sys.argv[1], sys.argv[2]; NY = int(sys.argv[3]) if len(sys.argv) > 3 else 100
os.makedirs(out, exist_ok=True)
t0 = {0: 0.0}; zoff = {0: 0.0}
log = os.path.join(orig, "cadeia.log")
if os.path.exists(log):
    for l in open(log).read().split("\n")[1:]:
        if l.strip():
            s, t, z = l.split()[:3]; t0[int(s)] = float(t); zoff[int(s)] = float(z)
for s in sorted(t0):
    d = orig if s == 0 else f"{orig}_c{s}"
    for f in sorted(glob.glob(os.path.join(d, "output", "*saida_*.dat"))):
        tl = float(re.search(r"time_\s*([0-9.]+)s", f).group(1))
        ms = round((t0[s] + tl) * 1e3, 1)
        dst = os.path.join(out, f"d2_{ms}.npz")
        if os.path.exists(dst):
            continue
        with open(f) as fh:
            cab = [fh.readline() for _ in range(4)]
        nx, ny = [int(v) for v in re.findall(r"[IJ]=\s*(\d+)", cab[3])]
        try:
            A = pd.read_csv(f, sep=r"\s+", skiprows=4, header=None, usecols=[0, 2, 4, 5], quoting=3, nrows=nx * NY).to_numpy()
        except Exception:
            continue
        if A.shape[0] < nx * NY:
            continue
        dx = (A[1, 0] - A[0, 0]) * 1e6
        g = lambda c: A[:, c].reshape(NY, nx).astype(np.float32)
        np.savez_compressed(dst, phi=g(1), cu=g(2), nb=g(3), dx=dx, zoff=zoff[s], t=ms)
        print("2D", ms, "ms")
