#!/usr/bin/env bash
# Compila (omp e gpu) e roda o caso periodico 48x48x96 nos dois, para comparar.
set -e
bash /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/build_per.sh omp > /dev/null 2>&1
bash /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/build_per.sh gpu 2>&1 | grep -v -i warn | tail -2
source ~/pf_ter/gpu_env.sh
for b in omp gpu; do
  d=~/pf_per/teste_per1_$b; rm -rf $d; mkdir -p $d/output; cd $d
  head -44 ~/pf_ter/testeC_omp/entrada.dat | tr -d '\r' > entrada.dat
  printf '0\n1 1\n' >> entrada.dat
  cp ~/pf_ter/testeC_omp/ternario.dat .
  OMP_NUM_THREADS=8 ~/pf_per/pf_$b > log.txt 2>&1
  grep -i "contorno\|GPU offload\|Average Time/Step" log.txt | head -3
  cp output/*saida* /mnt/c/Users/ileao/AppData/Local/Temp/claude/3bf6b52cffa5124c/6cc0be97-75dc-4cc3-9516-ef862fd9d482/scratchpad/per1_$b.dat
done
