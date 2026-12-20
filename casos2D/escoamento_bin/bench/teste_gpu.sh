#!/bin/bash
# Compara source_gpu (GPU) com source_fis (CPU, 8 threads) num run curto com a entrada do fis4.
# Uso: bash teste_gpu.sh [passos=2000] [entrada=entrada_fis3.dat]
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
N=${1:-2000}; E=${2:-entrada_fis3.dat}
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
[ -x ~/pf_esc_bin/fis.x ] || FFLAGS='-O3 -fopenmp' bash $B/bench/build_ref.sh $B/source_fis ~/pf_esc_bin/fis.x
prep() { D=$HOME/pf_esc_bin/$1; rm -rf $D; mkdir -p $D/output; cd $D
  tr -d '\r' < $B/$E | python3 $B/../../ternario/mk_entrada.py /dev/stdin entrada.dat \
     "tempo de parada=$(python3 -c "print($N*1.5e-6)")d0" "Numeros de D_time=$((N/2))"; }
prep tg_cpu; OMP_NUM_THREADS=8 /usr/bin/time -f "CPU %e s" ~/pf_esc_bin/fis.x > log.txt 2> tempo.txt; cat tempo.txt
prep tg_gpu; /usr/bin/time -f "GPU %e s" ~/pf_esc_bin/gpu.x > log.txt 2> tempo.txt; cat tempo.txt; grep -i "parede\|dispositivos" log.txt
ls ~/pf_esc_bin/tg_cpu/output ~/pf_esc_bin/tg_gpu/output
