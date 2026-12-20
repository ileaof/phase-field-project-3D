# Compara as saidas de dois runs 2D (mesmos passos): max |dphi|, max |dc|, ponta e altura media.
# Uso: python compara_gpu.py <run_a> <run_b> [nx=1200] [dx_um=0.15]
import sys, glob, re, io, os
import numpy as np
a_dir, b_dir = sys.argv[1], sys.argv[2]
nx = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
dx = float(sys.argv[4]) if len(sys.argv) > 4 else 0.15
def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)   # Fortran grava 0.77-100 sem o E
    return np.loadtxt(io.StringIO(s))
passo = lambda f: int(re.search(r"saida_\s*(\d+)_time", f).group(1))
fa = {passo(f): f for f in glob.glob(os.path.join(a_dir, "output", "*saida_*"))}
fb = {passo(f): f for f in glob.glob(os.path.join(b_dir, "output", "*saida_*"))}
for n in sorted(set(fa) & set(fb)):
    a, b = ler(fa[n]), ler(fb[n])
    pa, pb = a[:, 2].reshape(-1, nx), b[:, 2].reshape(-1, nx)
    fr = lambda p: (np.where((p > 0.5).any(axis=1))[0].max()*dx, (p > 0.5).sum(axis=0).mean()*dx)
    print(f"passo {n}: max|dphi| = {abs(a[:,2]-b[:,2]).max():.2e}  max|dc| = {abs(a[:,4]-b[:,4]).max():.2e}  "
          f"ponta/media A = {fr(pa)[0]:.3f}/{fr(pa)[1]:.4f}  B = {fr(pb)[0]:.3f}/{fr(pb)[1]:.4f} um")
