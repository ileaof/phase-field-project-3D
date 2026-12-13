# -*- coding: utf-8 -*-
r"""Serie Al-6Cu-xSi, interface fina: comparacao sem escoamento / conveccao natural / tampa (U = 3 mm/s)
num mesmo tempo total. Linhas = teor de Si, colunas = regime de escoamento. phi em azul->vermelho (RdBu_r).
Uso: python fig_fina_esc.py <png> <t_ms>      (roda dentro de ~/pf_esc_ter/serie_fina)"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
from fig_fina import saidas, medidas, DX

REG = [("", "sem escoamento"), ("_nat", "convecção natural"), ("_3e-3", "tampa U = 3 mm/s")]

if __name__ == "__main__":
    png, tq = sys.argv[1], float(sys.argv[2])
    fig, axs = plt.subplots(3, 3, figsize=(10.5, 11.5), constrained_layout=True)
    for i, si in enumerate((1, 2, 3)):
        for k, (suf, nome) in enumerate(REG):
            S = saidas(f"Si{si}{suf}")
            t = min(S, key=lambda v: abs(v - tq)); C = ft.ler(S[t]); p = C["p"]; ny, nx = p.shape
            tip, l1, l2, mush = medidas(p)
            q = np.hypot(C["u"], C["v"]) if "u" in C else np.zeros_like(p)
            jt = int(tip/DX); liq = q[jt:][p[jt:] < 0.1]; zp = q[:jt][p[:jt] < 0.1]
            print(f"   |q| max liquido acima da ponta {liq.max()*1e6:.3g} um/s, media no liquido interdendritico "
                  f"{(zp.mean() if zp.size else 0)*1e6:.3g} um/s")
            jm = min(ny, int((tip + 6)/DX))
            ax = axs[i, k]
            im = ax.imshow(p[:jm], origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=[0, nx*DX, 0, jm*DX])
            ax.set_title(f"Al-6Cu-{si}Si, {nome}\n{t:.0f} ms, ponta {tip:.1f} µm".replace(".", ","), fontsize=9)
            ax.tick_params(labelsize=7); ax.set_xlabel("x (µm)", fontsize=8)
            if k == 0: ax.set_ylabel("y (µm)", fontsize=8)
            print(f"     Si{si}{suf:6s} t={t:.1f} ms ponta={tip:.2f} um frac_pastosa={mush:.3f}")
    fig.colorbar(im, ax=axs.ravel().tolist(), shrink=0.5, label="φ (1 = sólido)")
    fig.suptitle("Al-6Cu-xSi, interface fina (Δx = 0,075 µm), G = 10⁶ K/m, V = 1 mm/s — efeito do escoamento", fontsize=11)
    fig.savefig(png, dpi=150); print(png)
