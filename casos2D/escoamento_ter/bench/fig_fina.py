# -*- coding: utf-8 -*-
r"""Serie Al-6Cu-xSi com interface fina (dx = 0,075 um): phi (azul->vermelho) por liga e tempo, e medidas
de lambda1 (espectro em x), lambda2 (espectro em y ao longo das colunas, faixa abaixo da ponta) e fracao pastosa.
Os runs continuam de <run>_c1 (reinicio); o tempo do trecho soma t0 de <run>/cadeia.log.
Uso: python fig_fina.py <png> <t1,t2,...(ms totais)> <run1> [run2 ...]      (roda dentro de ~/pf_esc_ter/serie_fina)"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = 0.075

def saidas(r):
    """{t_total_ms: arquivo} juntando o run original e os trechos _c1, _c2 ..."""
    S = dict(ft.arquivos(r))
    log = os.path.join(r, "cadeia.log")
    if os.path.exists(log):
        for ln in open(log).read().split("\n")[1:]:
            c = ln.split()
            if len(c) < 2: continue
            t0 = float(c[1])*1e3
            for t, f in ft.arquivos(f"{r}_c{c[0]}").items():
                if t > 0: S[round(t + t0, 3)] = f
    return S

def medidas(p):
    ny, nx = p.shape
    jt = max(j for j in range(ny) if p[j].max() > 0.5)
    P = 0
    for j in range(max(0, jt - int(15/DX)), max(1, jt - int(5/DX))):
        s = p[j] - p[j].mean(); P = P + np.abs(np.fft.rfft(s))**2
    f = np.fft.rfftfreq(nx, DX); l1 = 1/f[np.argmax(P[1:]) + 1]
    j0, j1 = max(0, jt - int(25/DX)), max(10, jt - int(3/DX))
    P = 0
    for i in range(nx):
        s = p[j0:j1, i] - p[j0:j1, i].mean(); P = P + np.abs(np.fft.rfft(s*np.hanning(len(s))))**2
    f = np.fft.rfftfreq(j1 - j0, DX); m = (f > 1/6) & (f < 1/0.4)
    l2 = 1/f[np.argmax(np.where(m, P, 0))] if j1 - j0 > 20 else np.nan
    banda = p[max(0, jt - int(10/DX)):jt + 1]
    return jt*DX, l1, l2, ((banda > 0.3) & (banda < 0.7)).mean()

if __name__ == "__main__":
    png, ts, runs = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], sys.argv[3:]
    fig, axs = plt.subplots(len(runs), len(ts), figsize=(3.2*len(ts) + 1.2, 3.9*len(runs)),
                            constrained_layout=True, squeeze=False)
    for i, r in enumerate(runs):
        S = saidas(r); liga = open(os.path.join(r, "ternario.dat")).readline().split()[0].replace("wt%", "")
        for k, tq in enumerate(ts):
            t = min(S, key=lambda v: abs(v - tq)); p = ft.ler(S[t])["p"]; ny, nx = p.shape
            tip, l1, l2, mush = medidas(p)
            jm = min(ny, int((tip + 6)/DX))
            ax = axs[i, k]
            im = ax.imshow(p[:jm], origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=[0, nx*DX, 0, jm*DX])
            ax.set_title(f"{liga} — {t:.0f} ms", fontsize=10); ax.tick_params(labelsize=7)
            ax.set_xlabel("x (µm)", fontsize=8)
            if k == 0: ax.set_ylabel("y (µm)", fontsize=8)
            print(f"{liga} t={t:.0f} ms ponta={tip:.1f} um lambda1={l1:.2f} um lambda2={l2:.2f} um frac_pastosa={mush:.3f}")
    fig.colorbar(im, ax=axs.ravel().tolist(), shrink=0.6, label="φ (1 = sólido)")
    fig.suptitle("Al-6Cu-xSi, interface fina (Δx = 0,075 µm), G = 10⁶ K/m, V = 1 mm/s, sem escoamento", fontsize=11)
    fig.savefig(png, dpi=150); print(png)
