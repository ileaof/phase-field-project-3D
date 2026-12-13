#!/bin/bash
# Compila e roda testes_esc/teste_stokes.f90 com o modulo source_esc/escoamento.f90.  Uso: bash roda_teste.sh [gpu|cpu]
set -e
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
T=$(mktemp -d); tr -d '\r' < $B/source_esc/escoamento.f90 > $T/escoamento.f90; tr -d '\r' < $B/testes_esc/teste_stokes.f90 > $T/teste_stokes.f90
cd $T
if [ "${1:-gpu}" = gpu ]; then
  source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
  NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
  CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
  "$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 escoamento.f90 teste_stokes.f90 -o teste.x
else
  gfortran -O3 -fopenmp -foffload=disable -ffree-line-length-none escoamento.f90 teste_stokes.f90 -o teste.x
fi
OMP_NUM_THREADS=${OMP_NUM_THREADS:-4} ./teste.x ${2:-abcde}
rm -rf $T
