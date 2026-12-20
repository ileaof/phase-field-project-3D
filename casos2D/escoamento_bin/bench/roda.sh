#!/bin/bash
# Roda um executavel em $HOME/pf_esc_bin/<nome> com entrada de bench (1200x800, N passos), mede o tempo.
# Uso: bash roda.sh <exe> <nome> [passos=1000]
EXE=$1; N=$2; P=${3:-1000}
D=$HOME/pf_esc_bin/$N; rm -rf $D; mkdir -p $D/output; cd $D
awk -v p=$P 'NR==14{$1=1200} NR==15{$1=800} NR==36{$1=sprintf("%.6e", p*1.5e-6-1e-9)} NR==37{$1=100000000} {print}' \
  /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin/entrada.dat > entrada.dat
/usr/bin/time -f "TEMPO %e s (user %U, sys %S)" $EXE > log.txt 2> tempo.txt
cat tempo.txt; ls output | head
