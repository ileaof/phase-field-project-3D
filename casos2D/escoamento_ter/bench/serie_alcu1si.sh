#!/bin/bash
# Al-6Cu-1Si (ternario_AlCu1Si.dat): mesma receita das dendritas do Al-6Cu-3Si (600x1000, ruido 0,05,
# G = 1e6 K/m, 1000 K/s, base 3 K abaixo de T_L(x0)) sem escoamento, com conveccao natural e com topo deslizante.
# beta_Cu = -0,9 ; beta_Si = +0,1 (estimativa). T_L(x0) lido da 1a coluna de T_L calculada a partir do .dat.
# Uso: TL=<T_L(x0)> [THR=6] bash serie_alcu1si.sh [stoptime=0.12] [U_topo=3e-3] [G=1.d6] [taxa=1000.d0]
# Saidas em ~/pf_esc_ter/serie_cu1si/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
ST=${1:-0.12}; UT=${2:-3e-3}; G=${3:-1.d6}; R=${4:-1000.d0}
[ -z "$TL" ] && { echo "defina TL"; exit 1; }
BASE=$HOME/pf_esc_ter/serie_cu1si
LIN="-9.81d0 0.d0 1.17d-4 -0.9d0 0.1d0 60.d0 1.66d-6 5.417d-7"
roda() {  # nome [linha de escoamento]
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/ternario_AlCu1Si.dat ternario.dat
  T0=$(python3 -c "print(f'{$TL-3.0:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=600" "pontos em y=1000" \
     "tempo de parada=${ST}d0" "Numeros de D_time=3334" "temperatura inicial=$T0" "taxa de resfriamento=$R" \
     "ternario:=1  $G" "amplitude do ruido=0.05d0"
  [ -n "$2" ] && echo "$2" >> entrada.dat
  OMP_NUM_THREADS=${THR:-6} /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
roda cu1si_sem "" &
roda cu1si_nat "1  100  $LIN" &
roda cu1si_${UT} "1  100  $LIN  $UT" &
wait
echo FIM
