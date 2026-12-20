#!/bin/bash
# Serie do ternario Al-3Cu-5Nb com escoamento (escoamento_ter): sem escoamento, conveccao natural e topo deslizante.
# Uso: [BASE=...] [DT=passos entre saidas, 5000] bash serie_ter.sh [NX=600] [NY=400] [stoptime=0.085] [U_topo=3e-3]
# Saidas em $BASE (padrao ~/pf_esc_ter/serie). A fase/soluto do ternario e serial (so o escoamento usa OpenMP).
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
NX=${1:-600}; NY=${2:-400}; ST=${3:-0.085}; UT=${4:-3e-3}
BASE=${BASE:-$HOME/pf_esc_ter/serie}
bash $B/casos2D/escoamento_ter/build.sh > /dev/null 2>&1 || { echo "falha na compilacao"; exit 1; }
LIN="-9.81d0 0.d0 1.17d-4 -0.9d0 -0.76d0 60.d0 1.66d-6 5.417d-7"
roda() {  # nome [linha de escoamento]
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/ternario.dat .
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
     "tempo de parada=${ST}d0" "Numeros de D_time=${DT:-5000}"
  [ -n "$2" ] && echo "$2" >> entrada.dat
  OMP_NUM_THREADS=4 /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
roda ter_sem "" &
roda ter_nat "1  100  $LIN" &
roda ter_${UT} "1  100  $LIN  $UT" &
wait
echo FIM
