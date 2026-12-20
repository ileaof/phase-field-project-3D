# -*- coding: utf-8 -*-
r"""Espacamentos dendriticos primario (lambda_1) e secundario (lambda_2) da serie eutetica grande.
lambda_1: troncos = maximos da altura da frente h(x) (phi > 0,5 mais alto de cada coluna, suavizada), com
          proeminencia >= PROM um; lambda_1 = largura / numero de troncos.
lambda_2: para cada tronco, segue-se a linha central x_c(y) de cima para baixo (celula solida mais proxima do
          x_c da linha anterior) e mede-se, em cada linha, a extensao do solido conexo a esquerda e a direita do
          centro; cada braco secundario e um maximo dessa extensao. lambda_2 = media das distancias entre maximos
          consecutivos (dos dois lados), na faixa de y entre a frente eutetica + 5 um e a ponta - 10 um.
FAIXA=fixa: lambda_2 na mesma faixa para todas as ligas (ponta - 40 a ponta - 10 um).
lambda_1 tambem e dado como media em t, t-5, t-10 e t-15 ms.
Uso (dentro de ~/pf_eut/grande): python espacamentos.py <t_ms> [runs...]   -> tabela no stdout + espacamentos.csv"""
import sys, os, numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig_ter as ft
DX = ft.DX = 0.075
PROM = 3.0                       # um, proeminencia minima de um tronco na frente
tq = float(sys.argv[1])
runs = sys.argv[2:] or [f"Si{s}_{r}" for s in (1, 2, 3) for r in ("sem", "nat", "tampa")]

def lambda1(p):
    sol = p > 0.5; ny, nx = p.shape
    h = np.where(sol.any(axis=0), ny - 1 - np.argmax(sol[::-1], axis=0), 0)*DX
    hs = uniform_filter1d(h.astype(float), int(1.0/DX), mode="nearest")
    pk, _ = find_peaks(hs, prominence=PROM, distance=int(3.0/DX))
    return nx*DX/len(pk), pk, h

def lambda2(p, pk, h, y0, y1):
    sol = p > 0.5; ny, nx = p.shape; dist = []
    for i0 in pk:
        xc = i0; ext = {-1: [], 1: []}; ys = []
        for j in range(int(h[i0]/DX) - 1, int(y0/DX), -1):
            lin = sol[j]
            if not lin[xc]:                                  # recentra na celula solida mais proxima
                cand = np.where(lin[max(0, xc - 8):xc + 9])[0]
                if not len(cand): break
                xc = max(0, xc - 8) + cand[np.argmin(np.abs(cand - (xc - max(0, xc - 8))))]
            l = xc
            while l > 0 and lin[l - 1]: l -= 1
            r = xc
            while r < nx - 1 and lin[r + 1]: r += 1
            xc = (l + r)//2 if r - l < int(2.5/DX) else xc     # so recentra pela largura se nao houver braco
            if j*DX <= y1:
                ys.append(j*DX); ext[-1].append((xc - l)*DX); ext[1].append((r - xc)*DX)
        for s in (-1, 1):
            e = np.array(ext[s])
            if len(e) < 20: continue
            m, _ = find_peaks(e, prominence=0.25, distance=int(0.4/DX))
            if len(m) > 1: dist += list(np.diff(np.array(ys)[m])*-1)
    return (np.mean(dist), np.std(dist), len(dist)) if dist else (np.nan, np.nan, 0)

linhas = ["run,t_ms,ponta_um,n_troncos,lambda1_media4_um,y0_um,y1_um,lambda2_um,dp_lambda2_um,n_bracos"]
for run in runs:
    S = ft.arquivos(run); t = min(S, key=lambda v: abs(v - tq)); C = ft.ler(S[t]); p = C["p"]
    e = (1 - p**3*(10 - 15*p + 6*p*p))*C.get("eut", np.zeros_like(p))
    lin = np.where((e > 0.3).mean(axis=1) > 0.02)[0]
    yf = lin.max()*DX if len(lin) else 8.0
    l1, pk, h = lambda1(p); tip = h.max()
    l1s = [lambda1(ft.ler(S[min(S, key=lambda v: abs(v - tt))])["p"])[0] for tt in (tq - 15, tq - 10, tq - 5)]
    l1m = np.mean(l1s + [l1])                                          # media em 4 instantes (contagem oscila)
    y0, y1 = max(yf + 5, 10.0), tip - 10
    if os.environ.get("FAIXA") == "fixa": y0 = max(y0, tip - 40)       # mesma faixa para todas as ligas
    l2, d2, n2 = lambda2(p, pk, h, y0, y1)
    print(f"{run:10s} t={t:5.1f}  ponta {tip:6.1f}  troncos {len(pk):2d}  lambda1 {l1:5.2f} (media {l1m:5.2f}) um  "
          f"faixa {y0:5.1f}-{y1:5.1f}  lambda2 {l2:5.2f} +- {d2:4.2f} um (n={n2})", flush=True)
    linhas.append(f"{run},{t:.1f},{tip:.2f},{len(pk)},{l1m:.3f},{y0:.1f},{y1:.1f},{l2:.3f},{d2:.3f},{n2}")
open(f"espacamentos_{tq:.0f}ms.csv", "w").write("\n".join(linhas) + "\n")
