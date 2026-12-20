#!/bin/bash
# Compila a variante FP32 da fase e roda o mesmo teste curto (tg_g32), para comparar com tg_cpu/tg_gpu.
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
PREC=32 bash $B/bench/build_gpu.sh gpu ~/pf_esc_bin/gpu32.x || exit 1
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
D=~/pf_esc_bin/tg_g32; rm -rf $D; mkdir -p $D/output; cp ~/pf_esc_bin/tg_gpu/entrada.dat $D/; cd $D
~/pf_esc_bin/gpu32.x > log.txt 2>&1
grep -i -e "parede: " -e "ms/passo" -e "error" -e "stop" log.txt
