#!/bin/bash
# Serie Al-6Cu-xSi (x = 1, 2, 3 wt%) com INTERFACE MAIS FINA: dx = dy = 0,075 um (metade).
# O codigo recalcula a partir de dx: lambda = Thin_Interface*dx (metade), W0 x2, E0 / sqrt2 (mesmo sigma),
# M0 (thin-interface) e dt = dx^2/(5 D_l). Objetivo: dobrar o limite do "pastoso" (~4 K -> ~8 K) para
# ter pontas solidas e bracos secundarios, e comparar lambda2 x teor de Si (Cu fixo) com o experimento.
# Mesma receita direcional: G = 1e6 K/m, 1000 K/s (1 mm/s), base 3 K abaixo de T_L(x0), ruido 0,05, sem escoamento.
# Uso: bash serie_fina.sh [NX=600] [NY=1000] [stoptime=0.08]     Saidas em ~/pf_esc_ter/serie_fina/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
NX=${1:-600}; NY=${2:-1000}; ST=${3:-0.08}
BASE=$HOME/pf_esc_ter/serie_fina
roda() {  # nome arquivo.dat T_L(x0)
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/$2 ternario.dat
  T0=$(python3 -c "print(f'{$3-3.0:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
     "largura da malha em y=7.5d-08" "largura da malha em x=7.5d-08" \
     "tempo de parada=${ST}d0" "Numeros de D_time=${DT:-13334}" "temperatura inicial=$T0" "taxa de resfriamento=1000.d0" \
     "ternario:=1  1.d6" "amplitude do ruido=0.05d0"
  OMP_NUM_THREADS=1 /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
roda Si1 ternario_AlCu1Si.dat 911.101 &
roda Si2 ternario_AlCu2Si.dat ${TL2:?defina TL2} &
roda Si3 ternario_AlCuSi.dat  897.622 &
wait
echo FIM
