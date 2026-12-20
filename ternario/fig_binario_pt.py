# -*- coding: utf-8 -*-
r"""Versao em portugues das Figs. 2-4 do artigo binario 2D x 3D (fig_morph.py e fig_tips.py de pf_resultados\artigo2d3d),
para o documento de discussao da tese. NAO altera as figuras nem os dados do artigo: troca os rotulos e grava em
pf_resultados\ternario\artigo\fig\binario_pt\ (o growth.json do fig_tips vai para la tambem).
Uso: python fig_binario_pt.py"""
import os, sys
from pathlib import Path
SRC = Path(r"C:\Users\ileao\pf_resultados\artigo2d3d"); OUT = Path(r"C:\Users\ileao\pf_resultados\ternario\artigo\fig\binario_pt")
OUT.mkdir(parents=True, exist_ok=True)
TROCA = {
    "fig_morph.py": [('a3.set_title("3D section: Cu (mol%)")', 'a3.set_title("3D, corte: Cu (mol%)")'),
                     ('ai.set_title("3D: solid (φ = 0.5)")', 'ai.set_title("3D: sólido (φ = 0,5)")'),
                     ('H / "fig" / name', 'OUT / name')],
    "fig_tips.py": [('"tip height (µm)"', '"altura da ponta (µm)"'), ('"(a) highest tip"', '"(a) ponta mais alta"'),
                    ('"tip velocity (mm s$^{-1}$)"', '"velocidade da ponta (mm s$^{-1}$)"'), ('"(b) tip velocity"', '"(b) velocidade da ponta"'),
                    ('"(c) 3D front height, 75 ms"', '"(c) altura da frente 3D, 75 ms"'), ('"z of φ = 0.5 (µm)"', '"z de φ = 0,5 (µm)"'),
                    ('H / "fig" / "fig4_tips.png"', 'OUT / "fig4_tips.png"'), ('H / "data" / "growth.json"', 'OUT / "growth.json"')],
}
os.chdir(SRC); sys.path.insert(0, str(SRC)); sys.argv = [sys.argv[0]]
for nome, trocas in TROCA.items():
    s = open(SRC / nome, encoding="utf-8").read()
    for a, b in trocas:
        assert a in s, (nome, a); s = s.replace(a, b)
    exec(compile(s, nome + " (pt)", "exec"), {"__name__": "__main__", "OUT": OUT})
