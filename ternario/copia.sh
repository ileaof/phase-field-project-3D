#!/usr/bin/env bash
# Copia saidas dos runs de $PF_WORK (~/pf_ter) para $PF_RES/ternario. Uso: bash copia.sh run1 run2 ...
PF_WORK=${PF_WORK:-$HOME/pf_ter}
PF_RES=${PF_RES:-/mnt/c/Users/ileao/pf_resultados}
for d in "$@"; do
  D=$PF_RES/ternario/$d
  mkdir -p $D/output; cp $PF_WORK/$d/output/*.dat $D/output/; cp $PF_WORK/$d/entrada.dat $D/
  [ -f $PF_WORK/$d/cadeia.log ] && cp $PF_WORK/$d/cadeia.log $D/
done
echo copiado
