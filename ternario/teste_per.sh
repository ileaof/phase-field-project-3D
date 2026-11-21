#!/usr/bin/env bash
# Teste curto do contorno periodico: mesmo caso 48x48x96 com paredes espelhadas (per0)
# e periodico (per1), CPU. Uso: bash teste_per.sh
set -e
for c in 0 1; do
  d=~/pf_per/teste_per$c; rm -rf $d; mkdir -p $d/output; cd $d
  head -44 ~/pf_ter/testeC_omp/entrada.dat | tr -d '\r' > entrada.dat
  printf '0\n%s %s\n' $c $c >> entrada.dat
  cp ~/pf_ter/testeC_omp/ternario.dat .
  OMP_NUM_THREADS=8 ~/pf_per/pf_omp > log.txt 2>&1
  grep -i "contorno\|Average Time" log.txt || true
  ls output
done
