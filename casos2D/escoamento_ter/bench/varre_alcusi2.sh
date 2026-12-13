#!/bin/bash
# 2a tentativa de dendritas no Al-6Cu-3Si (sem escoamento): velocidades maiores (transiente D/(k V^2) curto),
# dominio mais largo e alto (o liquido distante fica perto de x0) e ruido maior.
# Uso: [THR=6] [AAA=0.05d0] bash varre_alcusi2.sh [NX=600] [NY=1000] [stoptime=0.12]   Saidas em ~/pf_esc_ter/varre_cusi2/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
NX=${1:-600}; NY=${2:-1000}; ST=${3:-0.12}
TL=897.622
BASE=$HOME/pf_esc_ter/varre_cusi2
roda() {  # nome dT0 taxa G
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/ternario_AlCuSi.dat ternario.dat
  T0=$(python3 -c "print(f'{$TL-$2:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
     "tempo de parada=${ST}d0" "Numeros de D_time=${DT:-3334}" "temperatura inicial=$T0" "taxa de resfriamento=$3" \
     "ternario:=1  $4" "amplitude do ruido=${AAA:-0.05d0}"
  OMP_NUM_THREADS=${THR:-6} /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
roda G1e6_r1000 3.0 1000.d0 1.d6 &     # V = 1 mm/s
roda G1e6_r500  3.0 500.d0  1.d6 &     # V = 0,5 mm/s
roda G5e5_r1000 3.0 1000.d0 5.d5 &     # V = 2 mm/s
wait
echo FIM
