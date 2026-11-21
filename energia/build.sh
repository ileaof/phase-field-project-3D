#!/usr/bin/env bash
# Compila o ramo energia em ~/pf_en (separado de ~/pf_ter, que pode estar rodando):
# gfortran OpenMP (pf_omp) e nvfortran GPU (pf_gpu). Uso: bash build.sh omp|gpu
set -e
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
mkdir -p ~/pf_en/source; rm -f ~/pf_en/source/*
for f in $R/source/*.f90 $R/source/*.inc; do tr -d '\r' < "$f" > ~/pf_en/source/$(basename "$f"); done
tr -d '\r' < $R/ternario/gpu_env.sh > ~/pf_en/gpu_env.sh
cd ~/pf_en/source
S="variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 W0_E0.f90 ternario.f90"
if [ "${1:-omp}" = "omp" ]; then
  gfortran -fopenmp -O2 -ffree-line-length-none $S -o ../pf_omp.novo && mv -f ../pf_omp.novo ../pf_omp
else
  source ~/pf_en/gpu_env.sh
  NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
  CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
  "$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 $S -o ../pf_gpu.novo && mv -f ../pf_gpu.novo ../pf_gpu
fi
rm -f *.mod
ls -la ../pf_*
