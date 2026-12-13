#!/bin/bash
# compila source_fis (OpenMP) e roda o teste fisico com entrada_fis.dat
# Uso: bash roda_fis.sh <nome> [threads=8]
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
FFLAGS='-O3 -fopenmp' bash $B/bench/build_ref.sh $B/source_fis ~/pf_esc_bin/fis.x 2>&1 | grep -i 'error\|ok'
D=$HOME/pf_esc_bin/$1; rm -rf $D; mkdir -p $D/output; cd $D
tr -d '\r' < $B/${ENTRADA:-entrada_fis.dat} > entrada.dat
OMP_NUM_THREADS=${2:-8} /usr/bin/time -f "TEMPO %e s" ~/pf_esc_bin/fis.x > log.txt 2> tempo.txt
cat tempo.txt; grep -i "gradT" log.txt; ls output | wc -l
