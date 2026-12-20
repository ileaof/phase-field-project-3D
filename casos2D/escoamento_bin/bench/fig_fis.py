# Figuras do teste source_fis: mapas de Cu (com phi = 0,5) e ponta x isoterma liquidus
# Uso: python3 fig_fis.py <dir_run> <prefixo_png> [NX NY]
import sys, glob, re, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
d, pre = sys.argv[1], sys.argv[2]
NX = int(sys.argv[3]) if len(sys.argv) > 3 else 1200; NY = int(sys.argv[4]) if len(sys.argv) > 4 else 800
DX = 0.15; DT = 1.5e-6; G, V, TL = 9170.0, 1.19e-3, 933.3 - 640 * 0.0196
T0 = float(sys.argv[5]) if len(sys.argv) > 5 else 920.75
# deslocamentos do referencial movel (log.txt): it -> yoff (um)
desl = [(int(m.group(1)), float(m.group(2))) for m in re.finditer(r"it\s+(\d+)\s+desloca\s+\d+\s+linhas; yoff =\s+([0-9.]+)", open(d + "/log.txt").read())]
def yoff_em(it):
    y = 0.0
    for i, v in desl:
        if i <= it: y = v
    return y
def le(f):
    txt = " ".join(open(f).read().splitlines()[4:])
    a = np.array(re.sub(r"(\d)([+-]\d{3})", r"\1E\2", txt).split(), dtype=float).reshape(-1, 5)
    return a[:, 2].reshape(NY, NX), a[:, 4].reshape(NY, NX)
fs = sorted(glob.glob(d + "/output/*saida_*.dat"), key=lambda f: int(re.search(r"saida_\s*(\d+)_", f).group(1)))
D = {}; YO = {}
for f in fs:
    it = int(re.search(r"saida_\s*(\d+)_", f).group(1)); t = it * DT * 1e3
    D[t] = le(f); YO[t] = yoff_em(it)
ts = sorted(D)
def alt(p):
    sol = p > 0.5; k = NY - 1 - np.argmax(sol[::-1], axis=0); k[~sol.any(0)] = -1; return (k + 1) * DX
yL = lambda t: ((TL - T0) / G + V * t * 1e-3) * 1e6     # posicao da isoterma liquidus (um)
fig, ax = plt.subplots(figsize=(5, 3.4))
h = np.array([alt(D[t][0]) + YO[t] for t in ts])
ax.plot(ts, h.max(1), "-o", color="#eb6834", ms=3, label="ponta (φ = 0,5)")
ax.plot(ts, h.mean(1), "--", color="#eb6834", label="altura média")
tt = np.linspace(0, ts[-1], 50); ax.plot(tt, yL(tt), color="#2a78d6", label="isoterma liquidus")
ax.set_xlabel("t (ms)"); ax.set_ylabel("y (µm)"); ax.legend(frameon=False, fontsize=8); ax.grid(color="#e6e8eb", lw=0.6)
fig.tight_layout(); fig.savefig(pre + "_frente.png", dpi=180)
sel = ts[1::max(1, len(ts) // 5)][:5]
fig, axs = plt.subplots(1, len(sel), figsize=(2.6 * len(sel), 2.3))
lo, hi = np.percentile(np.concatenate([D[t][1].ravel() for t in sel]) * 100, [0.5, 99.5])
for a, t in zip(np.atleast_1d(axs), sel):
    p, c = D[t]
    im = a.imshow(c * 100, origin="lower", extent=[0, NX * DX, 0, NY * DX], cmap="viridis", vmin=lo, vmax=hi)
    a.contour(np.arange(NX) * DX, np.arange(NY) * DX, p, [0.5], colors="w", linewidths=0.4)
    if yL(t) - YO[t] < NY * DX: a.axhline(yL(t) - YO[t], color="#ff4d4d", lw=0.6, ls=":")
    a.set_ylim(0, NY * DX)
    a.set_title(f"{t:.0f} ms (base em {YO[t]:.0f} µm)", fontsize=8); a.tick_params(labelsize=6)
fig.colorbar(im, ax=axs, fraction=0.02, label="Cu (mol%)")
fig.savefig(pre + "_Cu.png", dpi=180, bbox_inches="tight")
for t, hh in zip(ts, h):
    print(f"{t:6.1f} ms  ponta {hh.max():7.2f}  media {hh.mean():7.2f}  liquidus {yL(t):7.2f} um")
