# -*- coding: utf-8 -*-
"""Figuras 2D x 3D do ternario Al-3Cu-5Nb no formato do artigo binario (CMS, Figs. 2-4).
  morfologia: por tempo, 2D Cu | 3D corte x-z Cu (pela ponta mais alta) | 2D Nb | 3D corte Nb | 3D iso-superficie (Tecplot)
  crescimento: (a) ponta e altura media, (b) velocidade da frente, (c) rugosidade, (d) mapa de altura 3D
Entradas (pasta ART = C:\\Users\\ileao\\pf_resultados\\ternario\\artigo):
  data/d2_<ms>.npz  (extrai2d_artigo.py, no WSL)
  ../dend5_3d_<ms>ms_base.dat (recortes da base do 3D) -> data/d3_<ms>.npz (cache)
  ../dend5_3d_tecplot_fase_<ms>ms.png (iso-superficie do Tecplot)
Uso: python fig_artigo_ternario.py [t1 t2 t3 (ms) da morfologia]"""
import sys, re, glob, json
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image

T = Path(r"C:\Users\ileao\pf_resultados\ternario"); ART = T / "artigo"; DAT = ART / "data"; FIG = ART / "fig"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})
C2, C3 = "#2a78d6", "#eb6834"; GRID = "#e6e8eb"
DX = 0.15  # um, as duas malhas

def altura(p):
    """altura (celulas, interpolada) da isolinha phi = 0,5, primeira travessia de cima; p[z, ...]"""
    nz = p.shape[0]; sol = p > 0.5
    k = nz - 1 - np.argmax(sol[::-1], axis=0)
    pk = np.take_along_axis(p, k[None], 0)[0]; pk1 = np.take_along_axis(p, np.minimum(k + 1, nz - 1)[None], 0)[0]
    return k + np.where(pk != pk1, (pk - 0.5) / (pk - pk1 + 1e-30), 0.0)

# ---- cache 3D a partir dos recortes da base
for f in glob.glob(str(T / "dend5_3d_*ms_base.dat")):
    ms = float(re.search(r"_([0-9.]+)ms_base", f).group(1)); dst = DAT / f"d3_{ms:.1f}.npz"
    if dst.exists():
        continue
    with open(f) as fh:
        cab = [fh.readline() for _ in range(4)]
    nx, ny, nz = [int(v) for v in re.findall(r"[IJK]=\s*(\d+)", cab[3])]
    A = pd.read_csv(f, sep=r"\s+", skiprows=4, header=None, usecols=[3, 5, 6], quoting=3).to_numpy()
    if A.shape[0] < nx * ny * nz:
        continue
    phi, cu, nb = (A[:, c].reshape(nz, ny, nx) for c in range(3))
    h = altura(phi)
    inner = h.copy(); inner[:12, :] = -1; inner[-12:, :] = -1
    jt, it = np.unravel_index(np.argmax(inner), h.shape)
    np.savez_compressed(dst, h=h.astype(np.float32), jt=jt, it=it, S_phi=phi[:, jt, :].astype(np.float32),
                        S_cu=cu[:, jt, :].astype(np.float32), S_nb=nb[:, jt, :].astype(np.float32), zoff=0.0, t=ms)
    print("3D", ms, "ms")

def tempos(pref):
    return sorted(float(re.search(rf"{pref}_([0-9.]+)\.npz", str(p)).group(1)) for p in DAT.glob(f"{pref}_*.npz"))
t2, t3 = tempos("d2"), tempos("d3")
D2 = {t: np.load(DAT / f"d2_{t:.1f}.npz") for t in t2}
D3 = {t: np.load(DAT / f"d3_{t:.1f}.npz") for t in t3}

# ---- morfologia
want = [float(v) for v in sys.argv[1:]] or [7.5, 30.0, t3[-1]]
comuns = [t for t in want if t in D2 and t in D3]
HW = 8.0  # janela vertical (um)
W3 = D3[t3[0]]["S_cu"].shape[1] * DX
def lim_c(chave2, chave3):
    v = np.concatenate([np.ravel(D2[t][chave2]) for t in comuns] + [np.ravel(D3[t][chave3]) for t in comuns]) * 100
    return np.percentile(v, 0.5), np.percentile(v, 99.5)
LCU, LNB = lim_c("cu", "S_cu"), lim_c("nb", "S_nb")
fig, axs = plt.subplots(len(comuns), 5, figsize=(11, 1.3 * len(comuns) + 1.4),
                        gridspec_kw=dict(width_ratios=[1, 1, 1, 1, 1.25], wspace=0.25, hspace=0.18))
axs = np.atleast_2d(axs)
for r, t in enumerate(comuns):
    d2, d3 = D2[t], D3[t]
    ny2, nx2 = d2["phi"].shape; nz3, nx3 = d3["S_phi"].shape
    # recorte do 2D com a mesma largura do 3D, centrado na coluna mais alta do 2D
    h2 = altura(d2["phi"]); i2 = int(np.argmax(h2)); n = nx3
    a0 = int(np.clip(i2 - n // 2, 0, nx2 - n))
    for c, (campo2, campo3, lim, cm) in enumerate((("cu", "S_cu", LCU, "viridis"), ("nb", "S_nb", LNB, "magma"))):
        for k, (M, P) in enumerate(((d2[campo2][:, a0:a0 + n], d2["phi"][:, a0:a0 + n]), (d3[campo3], d3["S_phi"]))):
            a = axs[r, 2 * c + k]
            nzz = M.shape[0]; ext = [0, n * DX, 0, nzz * DX]
            im = a.imshow(M * 100, origin="lower", extent=ext, cmap=cm, vmin=lim[0], vmax=lim[1], interpolation="bilinear")
            a.contour(np.arange(n) * DX, np.arange(nzz) * DX, P, [0.5], colors="w", linewidths=0.5)
            a.set_ylim(0, HW); a.set_aspect("equal")
            if r == 0:
                a.set_title(("2D: " if k == 0 else "3D, corte x-z: ") + ("Cu" if c == 0 else "Nb") + " (mol%)", fontsize=8.5)
            if r == len(comuns) - 1:
                a.set_xlabel("x (µm)")
            else:
                a.tick_params(labelbottom=False)
            if 2 * c + k == 0:
                a.set_ylabel(f"t = {t:g} ms\n\naltura (µm)".replace(".", ","))
            else:
                a.tick_params(labelleft=False)
            if r == len(comuns) - 1 and k == 1:
                cax = a.inset_axes([-1.05, -0.95, 2.0, 0.09])
                cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label(("Cu" if c == 0 else "Nb") + " (mol%)")
    ai = axs[r, 4]
    png = T / f"dend5_3d_tecplot_fase_{t:.1f}ms.png"
    if png.exists():
        ai.imshow(Image.open(png).convert("RGB").crop((0, 230, 1630, 1370)))
    ai.axis("off")
    if r == 0:
        ai.set_title("3D: sólido (φ = 0,5)", fontsize=8.5)
fig.suptitle("Al-3Cu-5Nb, sem gradiente, 19,84 K/s, T0 = T_L − 3 K: código 2D (1200×800, recorte de 25,5 µm) × código 3D (170×170×700)", fontsize=9.5)
fig.subplots_adjust(left=0.07, right=0.99, top=0.88, bottom=0.24)
nome = FIG / "fig_morfologia_ternario.png"; fig.savefig(nome, dpi=220); plt.close(fig); print(nome)

# ---- crescimento
def serie(D, chave):
    out = []
    for t in sorted(D):
        h = altura(D[t]["phi"]) if chave == "2" else D[t]["h"]
        h = h * DX + float(D[t]["zoff"])
        out.append((t, h.max(), h.mean(), h.std()))
    return np.array(out)
S2, S3 = serie(D2, "2"), serie(D3, "3")
fig, ax = plt.subplots(1, 4, figsize=(14, 3.5), gridspec_kw=dict(wspace=0.38, width_ratios=[1, 1, 1, 0.95]))
for S, cor, lab in ((S2, C2, "2D"), (S3, C3, "3D")):
    ax[0].plot(S[:, 0], S[:, 1], "-o", color=cor, lw=2, ms=4, label=f"{lab} ponta")
    ax[0].plot(S[:, 0], S[:, 2], "--", color=cor, lw=1.5, label=f"{lab} média")
    v = np.diff(S[:, 2]) / np.diff(S[:, 0]); tm = 0.5 * (S[1:, 0] + S[:-1, 0])
    ax[1].plot(tm, v, "-o", color=cor, lw=2, ms=4, label=lab)
    ax[2].plot(S[:, 0], S[:, 1] - S[:, 2], "-o", color=cor, lw=2, ms=4, label=f"{lab} ponta − média")
    ax[2].plot(S[:, 0], S[:, 3], "--", color=cor, lw=1.5, label=f"{lab} desvio-padrão")
ax[0].set_ylabel("altura da frente φ = 0,5 (µm)"); ax[0].set_title("(a) ponta e altura média", loc="left", fontsize=9.5)
ax[1].set_ylabel("velocidade média da frente (mm s$^{-1}$)"); ax[1].set_ylim(0, None); ax[1].set_title("(b) velocidade", loc="left", fontsize=9.5)
ax[2].set_ylabel("amplitude da ondulação (µm)"); ax[2].set_title("(c) rugosidade da frente", loc="left", fontsize=9.5)
for a in ax[:3]:
    a.set_xlabel("t (ms)"); a.grid(color=GRID, lw=0.6); a.legend(frameon=False, fontsize=7.5)
    a.spines[["top", "right"]].set_visible(False)
tl = t3[-1]; hm = D3[tl]["h"] * DX + float(D3[tl]["zoff"])
im = ax[3].imshow(hm, origin="lower", extent=[0, hm.shape[1] * DX, 0, hm.shape[0] * DX], cmap="viridis")
ax[3].set_xlabel("x (µm)"); ax[3].set_ylabel("y (µm)"); ax[3].set_title(f"(d) altura da frente 3D, {tl:g} ms".replace(".", ","), loc="left", fontsize=9.5)
cb = fig.colorbar(im, ax=ax[3], fraction=0.046, pad=0.04); cb.set_label("z de φ = 0,5 (µm)")
nome = FIG / "fig_crescimento_ternario.png"; fig.savefig(nome, dpi=220, bbox_inches="tight"); plt.close(fig); print(nome)
json.dump(dict(S2=S2.tolist(), S3=S3.tolist()), open(DAT / "crescimento.json", "w"), indent=1)
for S, lab in ((S2, "2D"), (S3, "3D")):
    print(lab, " ".join(f"{t:g}:{p:.2f}/{m:.2f}/{s:.3f}" for t, p, m, s in S))
