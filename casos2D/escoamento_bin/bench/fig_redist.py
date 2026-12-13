# -*- coding: utf-8 -*-
r"""Redistribuicao de soluto pela conveccao: compara runs com escoamento com o mesmo run sem escoamento
(mesma entrada e ruido). Uso: python fig_redist.py <png> <t_ms> <run_sem> <run_com1> [run_com2 ...]
Uma linha por run: Cu + linhas de corrente | dCu = com - sem. Embaixo: perfil lateral do Cu no liquido acima
das pontas, Cu no solido por coluna (segregacao) e frente (ponta e media) x t.
Gravidade ao longo de -x (direcional horizontal). Rotulo do run: ultimo campo do nome apos '_' (ex. tampa_1e-3)."""
import sys, glob, re, io, os
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

png, tq, sem, runs = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4:]
NX, DX = 1200, 0.15
tempo = lambda f: float(re.search(r"time_\s*([0-9.]+)s", f).group(1))*1e3

def ler(f):
    s = open(f).read().split("\n", 4)[4]
    s = re.sub(r"(\d)([+-]\d{3})\b", r"\1E\2", s)
    A = np.loadtxt(io.StringIO(s))
    ny = A.shape[0]//NX
    return [A[:, k].reshape(ny, NX) for k in range(A.shape[1])]

def arquivos(r):
    return {round(tempo(f)): f for f in glob.glob(os.path.join(r, "output", "*saida_*"))}

def rotulo(r):
    b = os.path.basename(r.rstrip("/"))
    m = re.match(r"tampa_(.+)", b)
    if m: return "U topo = %.1f mm/s" % (float(m.group(1))*1e3)
    return b

def frente(p):
    lin = (p > 0.5).sum(axis=0)          # altura do solido por coluna (celulas)
    return lin.max()*DX, lin.mean()*DX

def metricas(p, c):
    topo = np.where((p > 0.5).any(axis=1))[0].max()
    j0, j1 = topo + 3, min(p.shape[0], topo + 40)
    perf = c[j0:j1].mean(axis=0)
    base = max(1, topo - 120)                  # faixa so com celulas solidificadas e liquido entre elas
    sol = p[base:topo] > 0.9
    with np.errstate(all="ignore"):
        csol = np.nanmean(np.where(sol, c[base:topo], np.nan), axis=0)
    return topo, perf, csol, c[base:topo][sol].mean()

FS = arquivos(sem)
t = min(FS, key=lambda x: abs(x - tq))
S = ler(FS[t]); topo0, perf0, csol0, cm0 = metricas(S[2], S[4])
# frente x t do run sem escoamento
fr0 = np.array([(tt, *frente(ler(FS[tt])[2])) for tt in sorted(FS)]) if len(runs) else None

n = len(runs)
fig = plt.figure(figsize=(15, 3.2*n + 7), constrained_layout=True)
g = fig.add_gridspec(n + 2, 2, height_ratios=[1]*n + [1.3, 1.3])
x = np.arange(NX)*DX
res = []
for k, r in enumerate(runs):
    FC = arquivos(r)
    C = ler(FC[t])
    p, c, U, V = C[2], C[4], C[5], C[6]
    topo, perf, csol, cm = metricas(p, c)
    fr = np.array([(tt, *frente(ler(FC[tt])[2])) for tt in sorted(FC)])
    res.append((r, perf, csol, cm, fr))
    jt = min(p.shape[0], max(topo, topo0) + 200)
    y = np.arange(jt)*DX
    ax = fig.add_subplot(g[k, 0])
    im = ax.imshow(c[:jt]*100, origin="lower", cmap="viridis", vmin=0.3, vmax=max(2.8, c[:jt].max()*100),
                   extent=[0, NX*DX, 0, jt*DX], aspect="equal")
    ax.contour(x, y, p[:jt], [0.5], colors="w", linewidths=0.5)
    ax.streamplot(x, y, U[:jt], V[:jt], color="w", density=[2.5, 0.8], linewidth=0.5, arrowsize=0.6)
    ax.set_title(f"{rotulo(r)}: Cu e linhas de corrente, {t:.0f} ms   (|q| máx na janela = "
                 f"{np.hypot(U[:jt], V[:jt]).max()*1e3:.2f} mm/s)", fontsize=10)
    ax.set_ylabel("y (µm)")
    ax.annotate("g", xy=(0.02, 0.88), xytext=(0.08, 0.88), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="->", color="r"), color="r")
    fig.colorbar(im, ax=ax, shrink=0.9, label="Cu (%mol)")
    ax = fig.add_subplot(g[k, 1])
    d = (c - S[4])[:jt]*100
    lim = max(np.percentile(np.abs(d), 99.5), 1e-4)
    im = ax.imshow(d, origin="lower", cmap="RdBu_r", vmin=-lim, vmax=lim, extent=[0, NX*DX, 0, jt*DX], aspect="equal")
    ax.contour(x, y, p[:jt], [0.5], colors="k", linewidths=0.4)
    ax.contour(x, y, S[2][:jt], [0.5], colors="m", linewidths=0.4, linestyles="--")
    ax.set_title(f"ΔCu = com − sem escoamento (traço magenta: interface sem escoamento)", fontsize=10)
    fig.colorbar(im, ax=ax, shrink=0.9, label="ΔCu (%mol)")
    print(f"{rotulo(r)}: Cu medio no solido {cm*100:.4f} vs {cm0*100:.4f} %mol (sem); ponta {fr[-1,1]:.2f} vs {fr0[-1,1]:.2f} um")

cores = plt.cm.plasma(np.linspace(0, 0.8, n))
ax = fig.add_subplot(g[n, 0])
ax.plot(x, perf0*100, "k--", lw=1, label="sem escoamento")
for (r, perf, csol, cm, fr), cor in zip(res, cores):
    ax.plot(x, perf*100, color=cor, label=rotulo(r))
ax.set_xlabel("x (µm)   (g e o retorno do escoamento apontam para x = 0)")
ax.set_ylabel("Cu no líquido logo acima das pontas (%mol)")
ax.set_title(f"Perfil lateral do líquido enriquecido, {t:.0f} ms", fontsize=10); ax.legend(fontsize=8)
ax = fig.add_subplot(g[n, 1])
k = 25   # media movel (~4 µm) para ler a tendencia
mm = lambda a: np.convolve(np.nan_to_num(a, nan=np.nanmean(a)), np.ones(k)/k, mode="same")
e = slice(k, -k)   # tira as bordas (parede e janela da media)
ax.plot(x[e], mm(csol0)[e]*100, "k--", lw=1, label="sem escoamento")
for (r, perf, csol, cm, fr), cor in zip(res, cores):
    ax.plot(x[e], mm(csol)[e]*100, color=cor, label=f"{rotulo(r)} (média {cm*100:.3f})")
ax.set_xlabel("x (µm)"); ax.set_ylabel("Cu no sólido, média da coluna (%mol)")
ax.set_title(f"Segregação no sólido (média móvel de {k*DX:.1f} µm; sem esc.: {cm0*100:.3f})", fontsize=10)
ax.legend(fontsize=8)
ax = fig.add_subplot(g[n + 1, :])
ax.plot(fr0[:, 0], fr0[:, 1], "k--", label="ponta, sem escoamento"); ax.plot(fr0[:, 0], fr0[:, 2], "k:", label="média, sem escoamento")
for (r, perf, csol, cm, fr), cor in zip(res, cores):
    ax.plot(fr[:, 0], fr[:, 1], "-", color=cor, label=f"ponta, {rotulo(r)}")
    ax.plot(fr[:, 0], fr[:, 2], ":", color=cor)
ax.set_xlabel("t (ms)"); ax.set_ylabel("posição da frente (µm)"); ax.legend(fontsize=8, ncol=2)
ax.set_title("Frente: ponta (cheio) e altura média (pontilhado)", fontsize=10)
fig.savefig(png, dpi=130); print(png)
