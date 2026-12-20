#!/bin/bash
# Varredura rapida Al-6Cu-3Si (sem escoamento) para achar a receita de dendritas "bonitas"
# (solido pleno, sem estado pastoso): super-resfriamento inicial dT0 e taxa de resfriamento.
# Uso: [MODO=iso|dir] bash varre_alcusi.sh [NX=300] [NY=200] [stoptime=0.15]     Saidas em ~/pf_esc_ter/varre_cusi/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
NX=${1:-300}; NY=${2:-200}; ST=${3:-0.15}
TL=897.622                       # T_L(x0) do Al-6Cu-3Si (pycalphad, Hallstedt 2015)
BASE=$HOME/pf_esc_ter/varre_cusi
roda() {  # nome dT0 taxa [G em K/m]
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/ternario_AlCuSi.dat ternario.dat
  T0=$(python3 -c "print(f'{$TL-$2:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
     "tempo de parada=${ST}d0" "Numeros de D_time=10000" "temperatura inicial=$T0" "taxa de resfriamento=$3" "ternario:=1  ${4:-0.d0}"
  OMP_NUM_THREADS=1 /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
if [ "${MODO:-iso}" = iso ]; then          # 1a varredura: T uniforme (G = 0)
roda dT2_r20  2.0 19.84d0 &
roda dT2_r5   2.0 5.d0    &
roda dT1_r10  1.0 10.d0   &
roda dT3_r0   3.0 0.d0    &
else                                      # 2a varredura: direcional, dT0 = T_L - T na base (isoterma liquidus a dT0/G)
roda G1e6_r200 3.0 200.d0 1.d6 &
roda G1e6_r100 3.0 100.d0 1.d6 &
roda G3e5_r60  1.0 60.d0  3.d5 &
fi
wait
echo FIM
