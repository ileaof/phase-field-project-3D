# -*- coding: utf-8 -*-
r"""Animacao 3x3 da serie Al-6Cu-xSi com interface fina: linhas = 1/2/3 %Si, colunas = sem escoamento /
conveccao natural / tampa U = 3 mm/s. phi em azul (liquido) -> vermelho (solido). Um quadro a cada saida (5 ms).
Uso: python anim_fina_esc.py <gif> <tmax_ms>      (roda dentro de ~/pf_esc_ter/serie_fina)"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.animation import PillowWriter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
from fig_fina import saidas, medidas, DX
from fig_fina_esc import REG

gif, tmax = sys.argv[1], float(sys.argv[2])
runs = [(si, suf, nome) for si in (1, 2, 3) for suf, nome in REG]
S = {(si, suf): saidas(f"Si{si}{suf}") for si, suf, _ in runs}
ts = sorted(t for t in S[(1, "")] if 0 < t <= tmax + 0.5)
fig, axs = plt.subplots(3, 3, figsize=(8.4, 11.0), constrained_layout=True)
w = PillowWriter(fps=2)
with w.saving(fig, gif, dpi=100):
    for tq in ts:
        for ax, (si, suf, nome) in zip(axs.ravel(), runs):
            s = S[(si, suf)]; t = min(s, key=lambda v: abs(v - tq))
            p = ft.ler(s[t])["p"]; ny, nx = p.shape
            tip = medidas(p)[0]
            ax.clear()
            im = ax.imshow(p, origin="lower", cmap="RdBu_r", vmin=0, vmax=1, extent=[0, nx*DX, 0, ny*DX])
            ax.set_title(f"{si} % Si, {nome}\nponta {tip:.1f} µm".replace(".", ","), fontsize=8.5)
            ax.tick_params(labelsize=6)
        fig.suptitle(f"Al-6Cu-xSi, interface fina, G = 10⁶ K/m, V = 1 mm/s — t = {tq:.0f} ms", fontsize=11)
        w.grab_frame(); print(f"{tq:.1f} ms", flush=True)
print(gif)
