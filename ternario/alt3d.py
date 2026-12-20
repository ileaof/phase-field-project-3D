import sys, glob, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fs = sorted(glob.glob(sys.argv[1]+"/output/*.dat"), key=lambda f: float(f.split("_time_")[1].split("s")[0]))
fs = [fs[1], fs[-1]]
fig, ax = plt.subplots(1, 2, figsize=(9, 4), constrained_layout=True)
for a_, f in zip(ax, fs):
    z = open(f).readlines()[3]
    nx=int(z.split("I=")[1].split(",")[0]); ny=int(z.split("J=")[1].split(",")[0]); nz=int(z.split("K=")[1].split(",")[0])
    d = np.loadtxt(f, skiprows=4); p = d[:,3].reshape(nz,ny,nx); zz = d[::nx*ny,2]*1e6
    x = d[:nx,0]*1e6; y = d[::nx,1][:ny]*1e6
    # altura da interface phi=0.5 por coluna (interpolada)
    H = np.zeros((ny,nx))
    for j in range(ny):
        for i in range(nx):
            c = p[:,j,i]; k = np.where(c > 0.5)[0]
            if len(k)==0: continue
            k = k.max()
            H[j,i] = zz[k] + (c[k]-0.5)/(c[k]-c[k+1])*(zz[k+1]-zz[k]) if k+1<nz else zz[k]
    t = float(f.split("_time_")[1].split("s")[0])*1e3
    im = a_.imshow(H, origin="lower", extent=[x[0],x[-1],y[0],y[-1]], cmap="cividis")
    a_.set_title(f"t = {t:.0f} ms: altura da frente (µm)\nmédia {H.mean():.2f}, amplitude {H.max()-H.min():.2f} µm", fontsize=9)
    a_.set_xlabel("x (µm)"); a_.set_ylabel("y (µm)"); fig.colorbar(im, ax=a_, shrink=0.85)
fig.savefig(sys.argv[2], dpi=150)
