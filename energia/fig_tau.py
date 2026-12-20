# -*- coding: utf-8 -*-
"""Demonstracao: balanco global de energia com a equacao de onda relativistica
(tau T'' + T' = -Tdot_ext + (L/cp) d<h>/dt) contra Fourier (tau = 0), 2D casoE.
Uso: python fig_tau.py <pasta_tau2d> <figura.png>"""
import sys, glob, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

base, png = sys.argv[1], sys.argv[2]
ler = lambda n: np.loadtxt(os.path.join(base, n, "energia.txt"), comments="#")
F = ler("fourier")
taus = sorted([(float(os.path.basename(d)[3:]), os.path.basename(d)) for d in glob.glob(os.path.join(base, "tau*"))])
T0, taxa = 922.0, 19.84

fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.2), constrained_layout=True)
cm = plt.cm.viridis(np.linspace(0, 0.9, len(taus)))
# (a) T(t)
ax[0].plot(F[:, 1]*1e3, T0 - taxa*F[:, 1], color="#999999", ls=":", lw=1.2, label="sem energia (T imposta)")
ax[0].plot(F[:, 1]*1e3, F[:, 2], color="k", lw=2.2, label="Fourier (τ = 0)")
res = []
for (tau, n), c in zip(taus, cm):
    A = ler(n); m = min(len(A), len(F))
    ax[0].plot(A[:, 1]*1e3, A[:, 2], color=c, lw=1.0, label=f"onda, τ = {tau:.0e} s")
    d = np.abs(A[:m, 2] - F[:m, 2])
    ax[1].semilogy(A[1:m, 1]*1e3, np.maximum(d[1:], 1e-14), color=c, lw=1.0, label=f"τ = {tau:.0e} s")
    res.append((tau, d.max(), abs(A[m-1, 3] - F[m-1, 3])))
ax[0].axhline(920.76, color="#c0504d", lw=0.8, ls="--"); ax[0].text(1, 920.9, "liquidus 920,76 K", color="#c0504d", fontsize=7)
ax[0].set_xlabel("t (ms)"); ax[0].set_ylabel("T do domínio (K)"); ax[0].legend(fontsize=6.5, loc="center right"); ax[0].grid(alpha=.3)
ax[0].set_title("(a) Temperatura média", fontsize=10)
ax[1].set_xlabel("t (ms)"); ax[1].set_ylabel("|T_onda − T_Fourier| (K)"); ax[1].grid(alpha=.3, which="both")
ax[1].set_title("(b) Diferença em relação a Fourier", fontsize=10); ax[1].legend(fontsize=6.5)
r = np.array(res)
ax[2].loglog(r[:, 0], np.maximum(r[:, 1], 1e-14), "o-", color="#1f4e79", label="máx |ΔT| (K)")
ax[2].loglog(r[:, 0], np.maximum(r[:, 2], 1e-16), "s--", color="#8c2d04", label="|Δ⟨h⟩| final")
ax[2].axvspan(1e-15, 1e-14, color="#2a7f62", alpha=.2); ax[2].text(1.2e-15, 1e-2, "elétrons", fontsize=7, rotation=90)
ax[2].axvspan(1e-12, 1e-11, color="#c0a000", alpha=.2); ax[2].text(1.2e-12, 1e-2, "fônons", fontsize=7, rotation=90)
ax[2].axvline(1.5e-6, color="#999999", ls=":"); ax[2].text(1.7e-6, 1e-10, "Δt", fontsize=7)
ax[2].set_xlabel("τ (s)"); ax[2].set_ylabel("desvio em relação a Fourier"); ax[2].grid(alpha=.3, which="both")
ax[2].set_title("(c) Desvio × tempo de relaxação", fontsize=10); ax[2].legend(fontsize=7)
fig.suptitle("Balanço global de energia, 2D Al-Cu (300×200, 19,84 K/s): onda relativística τT'' + T' = −Ṫ + (L/c_p) d⟨h⟩/dt", fontsize=10)
fig.savefig(png, dpi=150)
print("tau  max|dT|(K)  |dh| final")
for t, a, b in res: print(f"{t:8.0e}  {a:11.3e}  {b:11.3e}")
print("Fourier final: T = %.4f K, <h> = %.5f; sem energia T = %.4f K" % (F[-1, 2], F[-1, 3], T0 - taxa*F[-1, 1]))
