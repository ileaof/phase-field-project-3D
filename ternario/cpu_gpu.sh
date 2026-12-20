#!/usr/bin/env bash
# Roda o mesmo caso com pf_omp e pf_gpu e copia para pf_resultados. Uso: bash cpu_gpu.sh <nome> <entrada.dat>
set -e
for e in omp gpu; do
  rm -rf ~/pf_ter/$1_$e
  bash ~/pf_ter/roda.sh ~/pf_ter/$1_$e "$2" $e 8 | grep -i "time/step" | tail -1 | sed "s/^/$e: /"
done
mkdir -p /mnt/c/Users/ileao/pf_resultados/ternario
rm -rf /mnt/c/Users/ileao/pf_resultados/ternario/$1_omp /mnt/c/Users/ileao/pf_resultados/ternario/$1_gpu
cp -r ~/pf_ter/$1_omp ~/pf_ter/$1_gpu /mnt/c/Users/ileao/pf_resultados/ternario/
