#!/bin/bash
# Compila source_gpu (ou SRC=source_esc / source_flu). Uso: [SRC=source_esc] [PREC=32] bash build_gpu.sh gpu|cpu <exe>
#  gpu: nvfortran -mp=gpu (RTX 4050, cc89), como o 3D (energia/build.sh)
#  cpu: gfortran -fopenmp; as regioes target rodam no host (serve para conferir o resultado)
set -e
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
MODO=${1:-gpu}; EXE=$2
SRCD=${SRC:-source_gpu}
T=$(mktemp -d); for f in $B/$SRCD/*.f90; do tr -d '\r' < $f > $T/$(basename $f); done
cd $T
FASE=equacao_campo_fase.f90; [ "${PREC:-64}" = 32 ] && FASE=equacao_campo_fase32.f90   # PREC=32: fase em FP32
ESC=""; [ -f $T/escoamento.f90 ] && ESC=escoamento.f90
GR=""; [ -f $T/graos.f90 ] && GR=graos.f90   # source_flu
ORD="variaveis.f90 $ESC $GR $FASE concentracao_soluto.f90 auxiliar.f90 W0_E0.f90 entrada.f90 saida.f90 temperatura.f90 Calc_TemperatureNew.f90 principal.f90"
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
