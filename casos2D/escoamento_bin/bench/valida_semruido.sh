#!/bin/bash
# original (ref.x) sem ruido (AAA = 0), 300x400, 15 ms: o crescimento depende do ruido?
D=$HOME/pf_esc_bin/val_ref_AAA0; rm -rf $D; mkdir -p $D/output; cd $D
awk 'NR==14{$1=300} NR==15{$1=400} NR==21{$1="0.0d0"} NR==36{$1="1.5e-2"} NR==37{$1=1000} {print}' \
  /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin/entrada.dat > entrada.dat
/usr/bin/time -f "TEMPO %e s" $HOME/pf_esc_bin/ref.x > log.txt 2> tempo.txt; cat tempo.txt
