import sys, glob, numpy as np
from scipy import ndimage
for f in sorted(glob.glob(sys.argv[1]+"/output/*.dat"), key=lambda f: float(f.split("_time_")[1].split("s")[0])):
    z = open(f).readlines()[3]
    nx=int(z.split("I=")[1].split(",")[0]); ny=int(z.split("J=")[1].split(",")[0]); nz=int(z.split("K=")[1].split(",")[0])
    d = np.loadtxt(f, skiprows=4, usecols=(3,)); p = d.reshape(nz,ny,nx)
    lab, n = ndimage.label(p > 0.5)
    sizes = ndimage.sum(np.ones_like(p), lab, range(1, n+1))
    info = []
    for c in range(1, n+1):
        kk = np.where(lab == c)[0]
        info.append((int(sizes[c-1]), int(kk.min()), int(kk.max())))
    info.sort(reverse=True)
    pmin_liq = p[p < 0.5]
    print(f.split("_time_")[1].strip(), "componentes:", n, "(celulas, k_min, k_max):", info[:5])
