#!/usr/bin/env bash
# Uso: bash roda.sh <pasta> <entrada.dat> <omp|gpu> [threads]
set -e
d=$1; mkdir -p $d/output; cd $d
tr -d '\r' < "$2" > entrada.dat
if [ "$3" = gpu ]; then source ~/pf_en/gpu_env.sh; fi
OMP_NUM_THREADS=${4:-8} ~/pf_en/pf_$3 > log.txt 2>&1
grep -m1 "GPU offload\|No OpenMP target" log.txt || true
grep -i "Energia:\|Average Time/Step" log.txt | tail -2
