#!/usr/bin/env bash
# Compila o ramo ternario em ~/pf_ter: gfortran OpenMP (pf_omp) e nvfortran GPU (pf_gpu).
set -e
cd ~/pf_ter/source
S="variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 W0_E0.f90 ternario.f90"
if [ "${1:-omp}" = "omp" ]; then
  gfortran -fopenmp -O2 -ffree-line-length-none $S -o ../pf_omp
else
  source ~/pf_ter/gpu_env.sh
  NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
  CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
  "$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 $S -o ../pf_gpu
fi
rm -f *.mod
ls -la ../pf_*
