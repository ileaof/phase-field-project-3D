#!/usr/bin/env bash
set -e
cd ~/pf_per/perfil
sed -i 's/^3.0d-4 /1.0d-4 /' entrada.dat
source ~/pf_ter/gpu_env.sh
NVCOMPILER_ACC_TIME=1 ~/pf_per/pf_gpu > log2.txt 2> tempos.txt || true
grep -v "^ *$" tempos.txt | grep -i -E "time|line|region|kernel" | head -60
