#!/bin/bash
# Serie Al-6Cu-3Si com escoamento: mesmo caso direcional das dendritas (varre_alcusi2.sh, G = 1e6 K/m, 1000 K/s,
# 600x1000, ruido 0,05) sem escoamento, com conveccao natural e com topo deslizante.
# beta_Cu = -0,9 (Cu deixa o liquido mais denso); beta_Si = +0,1 (Si deixa o liquido um pouco mais leve; estimativa).
# Uso: [THR=6] bash serie_alcusi.sh [stoptime=0.12] [U_topo=3e-3] [G=1.d6] [taxa=1000.d0]   Saidas em ~/pf_esc_ter/serie_cusi/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
ST=${1:-0.12}; UT=${2:-3e-3}; G=${3:-1.d6}; R=${4:-1000.d0}
TL=897.622
BASE=$HOME/pf_esc_ter/serie_cusi
LIN="-9.81d0 0.d0 1.17d-4 -0.9d0 0.1d0 60.d0 1.66d-6 5.417d-7"
roda() {  # nome [linha de escoamento]
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/ternario_AlCuSi.dat ternario.dat
  T0=$(python3 -c "print(f'{$TL-3.0:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=600" "pontos em y=1000" \
     "tempo de parada=${ST}d0" "Numeros de D_time=3334" "temperatura inicial=$T0" "taxa de resfriamento=$R" \
     "ternario:=1  $G" "amplitude do ruido=0.05d0"
  [ -n "$2" ] && echo "$2" >> entrada.dat
  OMP_NUM_THREADS=${THR:-6} /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
roda cusi_nat "1  100  $LIN" &
roda cusi_${UT} "1  100  $LIN  $UT" &
wait
echo FIM
