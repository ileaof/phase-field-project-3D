#!/usr/bin/env bash
# Uso: bash roda.sh <pasta> <entrada.dat> <omp|gpu> [threads]
set -e
d=$1; mkdir -p $d/output; cd $d
tr -d '\r' < "$2" > entrada.dat
tr -d '\r' < /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/ternario.dat > ternario.dat
if [ "$3" = gpu ]; then source ~/pf_ter/gpu_env.sh; fi
OMP_NUM_THREADS=${4:-8} ~/pf_ter/pf_$3 > log.txt 2>&1
grep -m1 "GPU offload\|No OpenMP target" log.txt || true
grep -v "E0-EPSLON_Try" log.txt | grep -i "ternario\|x0 \|k1(\|T_L(\|D_liq\|M0\|AAA\|Average Time/Step" | head -12
ls output | wc -l
