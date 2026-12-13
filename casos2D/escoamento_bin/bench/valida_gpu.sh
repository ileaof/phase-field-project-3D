#!/bin/bash
# Validacao fisica da GPU: repete o fis3 (entrada do fis3, 0,2 s, 1200x800) com gpu.x (FP64) e gpu32.x (FP32),
# um depois do outro (a GPU e uma so). Comparar com ~/pf_esc_bin/fis3 (CPU, 3384 s).
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
for v in gpu gpu32; do
  D=~/pf_esc_bin/fis3_$v; rm -rf $D; mkdir -p $D/output; cp ~/pf_esc_bin/fis3/entrada.dat $D/; cd $D
  /usr/bin/time -f "TEMPO %e s" ~/pf_esc_bin/$v.x > log.txt 2> tempo.txt
  echo "$v: $(cat tempo.txt) $(grep ms/passo log.txt)"
done
