#!/usr/bin/env bash
# Perfil nsys (kernels GPU) de um 3D ternario periodico 100x100x160, 300 passos.
set -e
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario
d=~/pf_per/perfil; rm -rf $d; mkdir -p $d/output; cd $d
python3 $R/mk_entrada.py $R/entrada_dir_slab_per.dat entrada.dat "numero de pontos em x=100" "numero de pontos em y=100" \
  "numero de pontos em z=160" "tempo de parada=3.0d-4" "Numeros de D_time=100000"
tr -d '\r' < $R/ternario.dat > ternario.dat
source ~/pf_ter/gpu_env.sh
nsys profile -t cuda,openmp -o prof --force-overwrite true --stats=false ~/pf_per/pf_gpu > log.txt 2>&1
nsys stats -r cuda_gpu_kern_sum,cuda_api_sum --format csv -o resumo prof.nsys-rep > /dev/null 2>&1 || true
ls
grep "Average Time/Step" performance_log.txt | tail -1
