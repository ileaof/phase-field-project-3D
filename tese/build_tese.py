# -*- coding: utf-8 -*-
"""Monta a tese (Word) em duas passadas (numeracao e documento).
Saida: C:\\Users\\ileao\\pf_resultados\\tese\\Tese_Walter_PhaseField_2D_3D.docx
Uso: python build_tese.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import tdoc
from tdoc import Tese, REFS, CITADAS
from cap_outros import pretextuais, cap1, cap3, cap6, referencias, apendice
from cap2_revisao import cap2
from cap4_modelo import cap4
from cap5_resultados import cap5
from cap_teoria import apendice_b

OUTD = Path(r"C:\Users\ileao\pf_resultados\tese"); OUTD.mkdir(exist_ok=True)
OUT = OUTD / "Tese_Walter_PhaseField_2D_3D.docx"


def monta(d):
    pretextuais(d)
    sec = d.nova_secao_doc()
    for c in (cap1, cap2, cap3, cap4, cap5, cap6):
        c(d)
    referencias(d)
    apendice(d)
    apendice_b(d)
    return sec


seca = Tese(dry=True)
monta(seca)
CITADAS.clear()

d = Tese(dry=False)
d.lab = seca.lab
sec_texto = monta(d)
d.numera_paginas(d.doc.sections[0], "lowerRoman")
d.numera_paginas(sec_texto, "decimal")

usadas = set(CITADAS)
nao = sorted(set(REFS) - usadas)
print(f"referências confirmadas: {len(REFS)}; citadas: {len(usadas)}; não citadas: {nao}")
d.doc.save(OUT)
print(OUT)
