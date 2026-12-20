#!/usr/bin/env bash
# Teste de regressao: ramo ternario com ternario = 0 deve reproduzir o main (tag v1-binario-3d)
# bit a bit. Uso: bash teste_binario.sh <entrada.dat> <main_src.tar>
set -e
ENT=$1; TAR=$2
mkdir -p ~/pf_main && cd ~/pf_main && rm -rf source && tar xf "$TAR"
sed -i 's/\r$//' source/*
S="variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 W0_E0.f90"
NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
(cd source && gfortran -fopenmp -O2 -ffree-line-length-none $S -o ../pf_omp && "$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 $S -o ../pf_gpu && rm -f *.mod)
for v in main ter; do
  for e in omp gpu; do
    d=~/pf_regr/${v}_$e; rm -rf $d; mkdir -p $d/output; cd $d
    tr -d '\r' < "$ENT" > entrada.dat
    if [ $v = main ]; then B=~/pf_main/pf_$e; else B=~/pf_ter/pf_$e; fi
    if [ $e = gpu ]; then source ~/pf_ter/gpu_env.sh; else unset OMP_TARGET_OFFLOAD; fi
    OMP_NUM_THREADS=8 $B > log.txt 2>&1 || echo "FALHOU $v $e"
    grep -m1 "GPU offload\|No OpenMP target" log.txt | sed "s/^/$v $e: /"
    echo "$v $e: $(ls output | wc -l) arquivos, $(grep -c . log.txt) linhas de log"
  done
done
cd ~/pf_regr
for e in omp gpu; do
  for f in main_$e/output/*; do
    g=ter_$e/output/$(basename "$f")
    if cmp -s "$f" "$g"; then echo "IDENTICO  $e $(basename "$f")"; else echo "DIFERENTE $e $(basename "$f")"; fi
  done
done
