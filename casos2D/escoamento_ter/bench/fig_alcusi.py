# -*- coding: utf-8 -*-
r"""Al-6Cu-3Si direcional: por run, phi (azul->vermelho), Cu, Si (recorte da regiao da frente) e o perfil
medio em x de Cu e Si (liquido enriquecido a frente da interface) com a isoterma liquidus T_L(x0).
Uso: python fig_alcusi.py <png> <t_ms> <ymax_um> <run1> [run2 ...]   (G e taxa lidos do log de cada run)"""
import sys, os, re, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft

png, tq, ymax, runs = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
TL = float(os.environ.get("TL", "897.622"))          # T_L(x0); Al-6Cu-1Si: TL=911.101
LIGA = os.environ.get("LIGA", "Al-6Cu-3Si")
fig, axs = plt.subplots(len(runs), 4, figsize=(16, 3.0*len(runs) + 0.5), constrained_layout=True, squeeze=False)
for i, r in enumerate(runs):
    log = open(os.path.join(r, "log.txt"), errors="ignore").read()
    m = re.search(r"G =\s*([0-9.E+-]+) K/m, taxa =\s*([0-9.]+)", log); G, R = float(m.group(1)), float(m.group(2))
    A = ft.arquivos(r); t = min(A, key=lambda v: abs(v - tq)); C = ft.ler(A[t])
    ny, nx = C["p"].shape; jm = min(ny, int(ymax/ft.DX)); ext = [0, nx*ft.DX, 0, jm*ft.DX]
    y = np.arange(ny)*ft.DX
    T = C["T"][:, 0]; jl = np.argmin(abs(T - TL)) if T.min() < TL < T.max() else None
    tit = f"G = {G:.0e} K/m, {R:.0f} K/s (V_iso = {R/G*1e3:.2f} mm/s) — {t:.0f} ms"
    for k, (key, cm, lab, lim) in enumerate([("p", "RdBu_r", "φ", (0, 1)), ("cu", "viridis", "Cu (%mol)", None), ("nb", "magma", "Si (%mol)", None)]):
        Z = C[key][:jm]*(1 if key == "p" else 100)
        im = axs[i, k].imshow(Z, origin="lower", cmap=cm, extent=ext, aspect="auto",
                              vmin=lim[0] if lim else np.percentile(Z, 1), vmax=lim[1] if lim else np.percentile(Z, 99.5))
        if key != "p": axs[i, k].contour(np.arange(nx)*ft.DX, y[:jm], C["p"][:jm], [0.5], colors="w", linewidths=0.6)
        if jl is not None and jl < jm: axs[i, k].axhline(jl*ft.DX, color="k" if key == "p" else "w", ls="--", lw=0.8)
        fig.colorbar(im, ax=axs[i, k], shrink=0.85, label=lab)
        axs[i, k].set_title(tit if k == 0 else lab, fontsize=9); axs[i, k].tick_params(labelsize=7)
    a = axs[i, 3]
    a.plot(C["cu"].mean(axis=1)[:jm]*100, y[:jm], color="#257de0", lw=2, label="Cu")
    a.plot(C["nb"].mean(axis=1)[:jm]*100, y[:jm], color="#f47230", lw=2, label="Si")
    if jl is not None and jl < jm: a.axhline(jl*ft.DX, color="#666666", ls="--", lw=0.8); a.text(a.get_xlim()[1], jl*ft.DX, " T_L(x0)", va="bottom", ha="right", fontsize=7, color="#666666")
    a.set_ylim(0, jm*ft.DX); a.set_xlabel("média em x (%mol)", fontsize=8); a.grid(color="#e6e6e6", lw=0.6)
    a.legend(frameon=False, fontsize=8); a.tick_params(labelsize=7); a.set_title("perfis médios", fontsize=9)
    for k in range(4): axs[i, k].set_ylabel("y (µm)", fontsize=8)
fig.suptitle(f"{LIGA} (2D, direcional) — tracejado: isoterma liquidus T_L(x0) = {TL:.1f} K".replace(".", ","), fontsize=11)
fig.savefig(png, dpi=150); print(png)
