#!/bin/bash
# validacao fisica: original (ref.x) x paralela (par.x), 300x400 (45x60 um), 15 ms, saida a cada 1000 passos
# Uso: bash valida.sh <exe> <nome> [threads]
EXE=$1; N=$2; export OMP_NUM_THREADS=${3:-1}
D=$HOME/pf_esc_bin/val_$N; rm -rf $D; mkdir -p $D/output; cd $D
awk 'NR==14{$1=300} NR==15{$1=400} NR==36{$1="1.5e-2"} NR==37{$1=1000} {print}' \
  /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin/entrada.dat > entrada.dat
/usr/bin/time -f "TEMPO %e s" $EXE > log.txt 2> tempo.txt
cat tempo.txt
