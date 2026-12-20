# -*- coding: utf-8 -*-
r"""Microestrutura de bracos dendriticos (para a tese): mapas lado a lado de varios campos preservados
(~/pf_costa/medidas_sdas/<caso>/*.dat), na mesma escala em um.
Uso: python figura_bracos.py <saida.png> "<titulo>" <campo> <arq1.dat> "<rotulo1>" [<arq2.dat> "<rotulo2>" ...]
  campo = PhaseField | Conc_Solute | Conc_Solute2 | Eutetico;  CMAP=jet (env) troca o mapa de cores"""
import sys, os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
png, titulo, campo = sys.argv[1:4]
pares = list(zip(sys.argv[4::2], sys.argv[5::2]))
cmaps = {"PhaseField": "gray", "Conc_Solute": "viridis", "Conc_Solute2": "viridis", "Eutetico": "magma"}
dados = []
for f, rot in pares:
    L = open(f).read().split("\n", 4)
    nomes = [s.strip().strip('"') for s in L[1].split("=", 1)[1].split(",")]
    I = int(L[3].split("I=")[1].split(",")[0]); J = int(L[3].split("J=")[1].split(",")[0])
    A = np.loadtxt(f, skiprows=4, max_rows=I*J).reshape(J, I, -1)
    x = A[0, :, 0]*1e6; y = A[:, 0, 1]*1e6
    dados.append((x, y, A[:, :, nomes.index(campo)], rot))
H = max(d[1][-1] - d[1][0] for d in dados); Wt = sum(d[0][-1] - d[0][0] for d in dados)
Wf = min(1.0 + 7.0*Wt/H, 16.0); Hf = (Wf - 1.0)*H/Wt + 1.3
fig, ax = plt.subplots(1, len(dados), figsize=(Wf, Hf), squeeze=False,
                       gridspec_kw={"width_ratios": [d[0][-1] - d[0][0] for d in dados]}, constrained_layout=True)
for a, (x, y, v, rot) in zip(ax[0], dados):
    kw = dict(vmin=0, vmax=1) if campo == "PhaseField" else {}
    a.imshow(v, origin="lower", extent=[x[0], x[-1], y[0], y[-1]], cmap=os.environ.get("CMAP", cmaps.get(campo, "viridis")), **kw)
    a.set_title(rot.replace(", t =", "\nt =") if (x[-1]-x[0]) < 0.4*H else rot, fontsize=9); a.set_xlabel(r"x [$\mu$m]", fontsize=9); a.tick_params(labelsize=8); a.set_ylim(y[0], y[0] + H)
ax[0][0].set_ylabel(r"y [$\mu$m]")
fig.suptitle(titulo, fontsize=11)
fig.savefig(png, dpi=200); print("->", png)
