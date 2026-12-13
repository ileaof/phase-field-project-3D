# compara os runs de validacao val_ref (original) e val_par (paralela): frente x tempo e mapas de Cu
import sys, glob, re, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
NX, NY, DX = 300, 400, 0.15
def le(f):
    with open(f) as fh:
        txt = " ".join(fh.read().splitlines()[4:])
    a = np.array(re.sub(r"(\d)([+-]\d{3})", r"\1E\2", txt).split(), dtype=float).reshape(-1, 5)
    return a[:, 2].reshape(NY, NX), a[:, 4].reshape(NY, NX)
def serie(d):
    fs = glob.glob(d + "/.*saida_*.dat") + glob.glob(d + "/output/*saida_*.dat")
    fs = sorted(fs, key=lambda f: int(re.search(r"saida_\s*(\d+)_", f).group(1)))
    out = {}
    for f in fs:
        it = int(re.search(r"saida_\s*(\d+)_", f).group(1)); out[it * 1.5e-3] = le(f)   # ms
    return out
R, P = serie(sys.argv[1]), serie(sys.argv[2])
def alt(p):
    sol = p > 0.5; k = NY - 1 - np.argmax(sol[::-1], axis=0); return (k + 1) * DX
ts = sorted(set(R) & set(P))
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for D, cor, lab in ((R, "#2a78d6", "original (Gauss-Seidel)"), (P, "#eb6834", "paralela (Jacobi, OpenMP)")):
    h = np.array([alt(D[t][0]) for t in ts])
    ax[0].plot(ts, h.max(1), "-o", color=cor, ms=3, label=lab + " ponta")
    ax[0].plot(ts, h.mean(1), "--", color=cor, label=lab + " média")
    ax[1].plot(ts, [D[t][1][D[t][0] < 0.5].max() * 100 for t in ts], "-o", color=cor, ms=3, label=lab)
ax[0].set_xlabel("t (ms)"); ax[0].set_ylabel("altura da frente φ=0,5 (µm)"); ax[0].legend(frameon=False, fontsize=7)
ax[1].set_xlabel("t (ms)"); ax[1].set_ylabel("Cu máximo no líquido (mol%)"); ax[1].legend(frameon=False, fontsize=7)
fig.tight_layout(); fig.savefig(sys.argv[3] + "_frente.png", dpi=180)
sel = [t for t in ts if abs(t - 5) < 0.8 or abs(t - 10) < 0.8 or abs(t - 15) < 0.8][:3] or ts[-3:]
fig, axs = plt.subplots(1, 2 * len(sel), figsize=(2.2 * 2 * len(sel), 3.6))
v = [D[t][1] for D in (R, P) for t in sel]; lo, hi = np.percentile(np.concatenate([x.ravel() for x in v]) * 100, [0.5, 99.5])
for k, t in enumerate(sel):
    for m, (D, lab) in enumerate(((R, "original"), (P, "paralela"))):
        a = axs[2 * k + m]; c, p = D[t][1] * 100, D[t][0]
        im = a.imshow(c, origin="lower", extent=[0, NX * DX, 0, NY * DX], cmap="viridis", vmin=lo, vmax=hi)
        a.contour(np.arange(NX) * DX, np.arange(NY) * DX, p, [0.5], colors="w", linewidths=0.4)
        a.set_title(f"{lab}, {t:g} ms".replace(".", ","), fontsize=8); a.tick_params(labelsize=6)
fig.colorbar(im, ax=axs, fraction=0.02, label="Cu (mol%)")
fig.savefig(sys.argv[3] + "_Cu.png", dpi=180, bbox_inches="tight")
for t in ts:
    print(f"{t:5.1f} ms  ref ponta {alt(R[t][0]).max():6.2f} media {alt(R[t][0]).mean():6.2f} | par ponta {alt(P[t][0]).max():6.2f} media {alt(P[t][0]).mean():6.2f}")
