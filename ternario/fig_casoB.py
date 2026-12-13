# -*- coding: utf-8 -*-
r"""Caso B (direcional, G = 100 K/mm, V = 0,2 mm/s): figura 2D x 3D no formato do artigo.
Uso: python fig_casoB.py [t_real_s ...]   (padrao 0.45 0.85 1.25 = fim dos trechos c3, c7, c11)
Por linha (tempo): Cu 2D | Cu corte 3D pela ponta | Nb 2D | Nb corte 3D | superficie 3D phi = 0,5 colorida pelo Cu.
z real = z da janela + deslocamento acumulado do referencial movel (cadeia.log).
Cache dos cortes em pf_resultados\ternario\artigo\data_B\*.npz (os .dat 3D tem 360 MB)."""
import sys, os, glob, re
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import cm, colors

W = r"\\wsl.localhost\Ubuntu\home\ileaohpc"
RUN = {2: W + r"\pf_t2d\t2d_dir", 3: W + r"\pf_ter\dir_3d"}
OUT = r"C:\Users\ileao\pf_resultados\ternario\artigo"
CACHE = os.path.join(OUT, "data_B"); os.makedirs(CACHE, exist_ok=True)
want = [float(v) for v in sys.argv[1:]] or [0.45, 0.85, 1.25]
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))

def trechos(orig):
    out = [(orig, 0.0, 0.0)]
    for lin in open(os.path.join(orig, "cadeia.log")).read().splitlines()[1:]:
        c = lin.split(); out.append((f"{orig}_c{c[0]}", float(c[1]), float(c[2])))
    return out

def achar(d, t):
    best = None
    for pasta, t0, z0 in trechos(RUN[d]):
        for f in (g for g in glob.glob(os.path.join(pasta, "output", "*saida_*.dat")) if os.path.getsize(g) > 1000):
            tt = t0 + tempo(f)
            if best is None or abs(tt - t) < abs(best[1] - t):
                best = (f, tt, z0)
    return best

def altura(p, dz):
    sol = p > 0.5; n = p.shape[0]
    k = np.where(sol.any(axis=0), n - 1 - np.argmax(sol[::-1], axis=0), 0)
    pk = np.take_along_axis(p, k[None], 0)[0]
    pk1 = np.take_along_axis(p, np.minimum(k + 1, n - 1)[None], 0)[0]
    return (k + np.clip((pk - 0.5) / np.maximum(pk - pk1, 1e-12), 0, 1)) * dz, k

def carregar(d, t):
    f, tt, z0 = achar(d, t)
    npz = os.path.join(CACHE, f"B{d}d_{tt:.3f}.npz")
    if os.path.exists(npz):
        return dict(np.load(npz))
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    dims = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    if d == 2:
        nx, nz = dims
        A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, usecols=[0, 1, 2, 4, 5], nrows=nx*nz).values
        x, z = A[:nx, 0]*1e6, A[::nx, 1]*1e6
        P, C, N = (A[:, i].reshape(nz, nx) for i in (2, 3, 4))
        r = dict(x=x, z=z + z0, phi=P, cu=C, nb=N, t=tt)
    else:
        nx, ny, nz = dims
        A = pd.read_csv(f, skiprows=4, sep=r"\s+", header=None, quoting=3, usecols=[0, 1, 2, 3, 5, 6], nrows=nx*ny*nz).values
        x, y, z = A[:nx, 0]*1e6, A[:nx*ny:nx, 1]*1e6, A[::nx*ny, 2]*1e6
        P, C, N = (A[:, i].reshape(nz, ny, nx) for i in (3, 4, 5))
        H, k = altura(P, z[1] - z[0])
        jt, it = np.unravel_index(np.argmax(H), H.shape)
        cu_s = np.take_along_axis(C, np.minimum(k + 1, nz - 1)[None], 0)[0]   # Cu no liquido junto a frente
        r = dict(x=x, y=y, z=z + z0, phi=P[:, jt, :], cu=C[:, jt, :], nb=N[:, jt, :], H=H + z0, cuS=cu_s,
                 ycorte=y[jt], t=tt)
    np.savez_compressed(npz, **r)
    print(f"{d}D t={tt:.3f} s  {os.path.basename(f).strip()}", flush=True)
    return r

dados = [(carregar(2, t), carregar(3, t)) for t in want]
cu_all = np.concatenate([np.r_[a["cu"].ravel(), b["cu"].ravel()] for a, b in dados]) * 100
nb_all = np.concatenate([np.r_[a["nb"].ravel(), b["nb"].ravel()] for a, b in dados]) * 100
ncu = colors.Normalize(*np.percentile(cu_all, [0.5, 99.5]))
nnb = colors.Normalize(*np.percentile(nb_all, [0.5, 99.5]))

plt.rcParams.update({"font.size": 9})
fig = plt.figure(figsize=(13, 3.55*len(want) + 0.9))
g = fig.add_gridspec(len(want) + 1, 5, height_ratios=[1]*len(want) + [0.06], width_ratios=[1, 1, 1, 1, 1.75],
                     hspace=0.32, wspace=0.28, left=0.05, right=0.99, top=0.95, bottom=0.07)
for i, (a, b) in enumerate(dados):
    for j, (dd, campo, nrm, cmap, tit) in enumerate([(a, "cu", ncu, "viridis", "2D: Cu"), (b, "cu", ncu, "viridis", "3D (corte): Cu"),
                                                     (a, "nb", nnb, "magma", "2D: Nb"), (b, "nb", nnb, "magma", "3D (corte): Nb")]):
        ax = fig.add_subplot(g[i, j])
        ax.imshow(dd[campo]*100, origin="lower", cmap=cmap, norm=nrm, aspect="equal", interpolation="bilinear",
                  extent=[dd["x"][0], dd["x"][-1], dd["z"][0], dd["z"][-1]])
        ax.contour(dd["x"], dd["z"], dd["phi"], [0.5], colors="w", linewidths=0.7)
        ax.set_xticks([0, 5, 10, 15]); ax.set_xlabel("x (µm)", labelpad=1)
        if j == 0:
            ax.set_ylabel(f"t = {a['t']:.2f} s\nz (µm)", fontsize=10)
        if i == 0:
            ax.set_title(tit, fontsize=10)
    ax = fig.add_subplot(g[i, 4], projection="3d")
    X, Y = np.meshgrid(b["x"], b["y"])
    fc = cm.viridis(ncu(b["cuS"]*100))
    ax.plot_surface(X, Y, b["H"], facecolors=fc, rstride=2, cstride=2, linewidth=0, antialiased=False, shade=True)
    ax.set_box_aspect((1, 1, (b["H"].max() - b["H"].min() + 2) / 15))
    ax.view_init(28, -55)
    ax.set_xlabel("x (µm)", labelpad=-2); ax.set_ylabel("y (µm)", labelpad=-2); ax.set_zlabel("z (µm)", labelpad=2)
    ax.tick_params(pad=0, labelsize=7)
    if i == 0:
        ax.set_title("3D: frente φ = 0,5 (cor: Cu no líquido)", fontsize=10)
for j, (nrm, cmap, lab) in enumerate([(ncu, "viridis", "Cu (%mol)"), (nnb, "magma", "Nb (%mol)")]):
    cax = fig.add_subplot(g[-1, 2*j:2*j + 2])
    fig.colorbar(cm.ScalarMappable(nrm, cmap), cax=cax, orientation="horizontal", label=lab)
fig.suptitle("Al-3Cu-5Nb, solidificação direcional: G = 100 K/mm, V = 0,2 mm/s; 2D (100 × 320) e 3D (100 × 100 × 320), 15 µm de largura",
             fontsize=10.5)
png = os.path.join(OUT, "fig", "fig_casoB_2d3d.png")
fig.savefig(png, dpi=200); print(png)
for a, b in dados:
    print(f"t={a['t']:.3f}/{b['t']:.3f} s  ponta 2D={a['z'][np.where((a['phi']>0.5).any(axis=1))[0].max()]:.1f} µm  "
          f"ponta 3D={b['H'].max():.1f} µm  corte y={b['ycorte']:.1f} µm")
