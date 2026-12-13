#!/bin/bash
# Compila escoamento_ter para GPU (nvfortran -mp=gpu, RTX 4050 cc89): fontes de source/ (exceto o principal)
# + source_gpu/ (kernels_gpu.f90, principal_gpu.f90). Uso: bash build_gpu.sh [gpu|cpu] [exe]
#   gpu: binario na GPU (padrao ~/pf_eut/pf2dt_gpu)
#   cpu: gfortran com as regioes target no host (confere a conta sem GPU)
set -e
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter
MODO=${1:-gpu}; EXE=${2:-$HOME/pf_eut/pf2dt_gpu}
T=$(mktemp -d)
for f in $B/source/*.f90 $B/source/*.inc $B/source_gpu/*.f90; do tr -d '\r' < $f > $T/$(basename $f); done
cd $T
ORD="variaveis.f90 escoamento.f90 ternario2d.f90 eutetico2d.f90 W0_E0.f90 auxiliar.f90 temperatura.f90 \
Calc_TemperatureNew.f90 concentracao_soluto.f90 equacao_campo_fase.f90 saida.f90 entrada.f90 kernels_gpu.f90 principal_gpu.f90"
if [ "$MODO" = gpu ]; then
  source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh 2>/dev/null || true
  NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
  CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
  "$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 -Minfo=mp $ORD -o $EXE 2>&1 | grep -iv "^ *[0-9]*, \(Generating\|Loop\)" | grep -i "error\|warn\|severe" || true
else
  gfortran -O3 -march=native -fopenmp -foffload=disable -ffree-line-length-none $ORD -o $EXE 2>&1 | grep -i "error" || true
fi
rm -rf $T
ls -la $EXE
