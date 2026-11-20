#!/usr/bin/env bash
# Copia saidas dos runs de ~/pf_ter para pf_resultados\ternario. Uso: bash copia.sh run1 run2 ...
for d in "$@"; do
  D=/mnt/c/Users/ileao/pf_resultados/ternario/$d
  mkdir -p $D/output; cp ~/pf_ter/$d/output/*.dat $D/output/; cp ~/pf_ter/$d/entrada.dat $D/
  [ -f ~/pf_ter/$d/cadeia.log ] && cp ~/pf_ter/$d/cadeia.log $D/
done
echo copiado
