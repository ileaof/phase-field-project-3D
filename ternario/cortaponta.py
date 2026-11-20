import sys, glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fs = sorted(glob.glob(sys.argv[1]+"/output/*.dat"), key=lambda f: float(f.split("_time_")[1].split("s")[0]))
fs = [fs[i] for i in (2, 4, 6)]
fig, ax = plt.subplots(2, 3, figsize=(9, 8.5), constrained_layout=True)
for c, f in enumerate(fs):
    z = open(f).readlines()[3]
    nx=int(z.split("I=")[1].split(",")[0]); ny=int(z.split("J=")[1].split(",")[0]); nz=int(z.split("K=")[1].split(",")[0])
    d = np.loadtxt(f, skiprows=4); sh=(nz,ny,nx)
    p = d[:,3].reshape(sh); c1 = d[:,5].reshape(sh)*100; c2 = d[:,6].reshape(sh)*100
    x = d[:nx,0]*1e6; zz = d[::nx*ny,2]*1e6
    top = np.array([[np.max(np.where(p[:,j,i]>0.5)[0], initial=0) for i in range(nx)] for j in range(ny)])
    jt, it = np.unravel_index(np.argmax(top), top.shape)
    t = float(f.split("_time_")[1].split("s")[0])*1e3
    for r, (fld, lab, cm) in enumerate(((c1, "Cu (mol%)", "viridis"), (c2, "Nb (mol%)", "magma"))):
        a = ax[r, c]; im = a.imshow(fld[:, jt, :], origin="lower", extent=[x[0], x[-1], zz[0], zz[-1]], cmap=cm)
        a.contour(x, zz, p[:, jt, :], levels=[0.5], colors="w", linewidths=0.7)
        a.set_title(f"{lab}, t = {t:.0f} ms\ncorte y = {jt*0.15:.1f} µm (pela ponta)", fontsize=9)
        a.set_xlabel("x (µm)"); a.set_ylabel("z (µm)"); fig.colorbar(im, ax=a, shrink=0.8)
fig.savefig(sys.argv[2], dpi=150)
