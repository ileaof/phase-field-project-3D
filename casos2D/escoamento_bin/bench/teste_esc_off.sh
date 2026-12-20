#!/bin/bash
# source_esc com o escoamento desligado deve reproduzir o source_gpu (tg_g32: 2000 passos, fase FP32)
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
D=~/pf_esc_bin/tg_esc_off; rm -rf $D; mkdir -p $D/output; cp ~/pf_esc_bin/tg_g32/entrada.dat $D/; cd $D
~/pf_esc_bin/esc32.x > log.txt 2>&1; grep -i -e "parede: " -e "ms/passo" -e "error" -e "stop" -e escoamento log.txt
