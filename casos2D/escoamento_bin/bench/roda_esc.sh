#!/bin/bash
# Run acoplado (source_esc, fase FP32) com a entrada do fis3 + linha do escoamento.
# Uso: bash roda_esc.sh <nome> <N> [gx=-9.81] [gy=0] [stoptime=0.2] [U_topo=0 m/s] [EXE=esc32.x]
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
NOME=$1; N=$2; GX=${3:--9.81}; GY=${4:-0.0}; ST=${5:-0.2}; UT=${6:-0}; EXE=${7:-esc32.x}
D=~/pf_esc_bin/$NOME; rm -rf $D; mkdir -p $D/output; cd $D
python3 /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/mk_entrada.py ~/pf_esc_bin/fis3/entrada.dat entrada.dat "tempo de parada=${ST}d0"
sed -i -e :a -e '/^\n*$/{$d;N;ba' -e '}' entrada.dat   # tira linhas em branco do fim
echo "1  $N  ${GX}d0  ${GY}d0  1.17d-4  -0.9d0  60.d0  1.66d-6  5.417d-7  ${UT}   | escoamento: liga N gx gy beta_T beta_C(massica) H W(m) nu U_topo(m/s)" >> entrada.dat
tail -2 entrada.dat
/usr/bin/time -f "TEMPO %e s" ~/pf_esc_bin/$EXE > log.txt 2> tempo.txt
cat tempo.txt; grep -e "ms/passo" log.txt; grep -e "escoamento:" log.txt | tail -3
