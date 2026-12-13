#!/bin/bash
# Recompila source_gpu e repete o run curto tg_gpu (compara depois com tg_cpu via compara_gpu.py)
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
bash $B/bench/build_gpu.sh gpu ~/pf_esc_bin/gpu.x || exit 1
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
cd ~/pf_esc_bin/tg_gpu && rm -rf output/* && ~/pf_esc_bin/gpu.x > log.txt 2>&1
grep -i -e "parede: " -e "ms/passo" -e "error" -e "stop" log.txt
