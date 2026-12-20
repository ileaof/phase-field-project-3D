#!/bin/bash
# Run com graos livres (source_flu, fase FP32): entrada do fis3 + linha do escoamento + (opcional) linha dos graos.
# Uso: bash roda_flu.sh <nome> <N> <gx> <gy> <stoptime> ["liga dens dTm sig r0 beta_s semente"] [ny] [saidas]
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
NOME=$1; N=$2; GX=$3; GY=$4; ST=$5; NUC=$6; NY=${7:-800}; NS=${8:-6667}
D=~/pf_esc_bin/$NOME; rm -rf $D; mkdir -p $D/output; cd $D
python3 /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/mk_entrada.py ~/pf_esc_bin/fis3/entrada.dat entrada.dat \
   "tempo de parada=${ST}d0" "pontos em y=${NY}" "arquivo de saida=${NS}"
sed -i -e :a -e '/^\n*$/{$d;N;ba' -e '}' entrada.dat
echo "1  $N  ${GX}d0  ${GY}d0  1.17d-4  -0.9d0  60.d0  1.66d-6  5.417d-7   | escoamento: liga N gx gy beta_T beta_C(massica) H W(m) nu" >> entrada.dat
[ -n "$NUC" ] && echo "$NUC   | graos: liga densidade(1/m2) dT_N(K) desvio(K) r0(m) beta_s semente" >> entrada.dat
tail -4 entrada.dat
/usr/bin/time -f "TEMPO %e s" ${EXE:-$HOME/pf_esc_bin/flu32.x} > log.txt 2> tempo.txt
cat tempo.txt; grep -e "ms/passo" log.txt; grep -e "graos:" log.txt | tail -3
