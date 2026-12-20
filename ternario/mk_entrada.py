# -*- coding: utf-8 -*-
"""Cria um entrada.dat a partir de outro, trocando o primeiro valor das linhas indicadas.
Uso: python mk_entrada.py base.dat saida.dat "chave=valor" ...  (chave = trecho do comentario da linha)"""
import sys
base, out, *pairs = sys.argv[1:]
L = open(base, encoding="latin-1").read().rstrip("\n").split("\n")
for p in pairs:
    key, val = p.split("=", 1)
    for n, l in enumerate(L):
        if key in l:
            parts = l.split(None, 1)
            L[n] = val + " " + (parts[1] if len(parts) > 1 else "")
            break
    else:
        raise SystemExit("linha nao encontrada: " + key)
open(out, "w", encoding="latin-1", newline="\n").write("\n".join(L) + "\n")
