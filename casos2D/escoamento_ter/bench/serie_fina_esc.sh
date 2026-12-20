#!/bin/bash
# Serie Al-6Cu-xSi (x = 1, 2, 3 wt%) com interface fina (dx = 0,075 um) e ESCOAMENTO: conveccao natural e topo deslizante.
# Mesma receita de serie_fina.sh (G = 1e6 K/m, 1 mm/s, 600x1000, ruido 0,05). beta_Cu = -0,9 ; beta_Si = +0,1 (estimativa).
# Escoamento atualizado a cada N = 400 passos (dt 4x menor que na malha 0,15 um -> mesmo intervalo fisico, 1,5e-4 s).
# Uso: [THR=3] bash serie_fina_esc.sh [stoptime=0.08] [U_topo=3e-3]     Saidas em ~/pf_esc_ter/serie_fina/<liga>_<nat|U>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
ST=${1:-0.08}; UT=${2:-3e-3}
BASE=$HOME/pf_esc_ter/serie_fina
LIN="-9.81d0 0.d0 1.17d-4 -0.9d0 0.1d0 60.d0 1.66d-6 5.417d-7"
roda() {  # nome arquivo.dat T_L(x0) linha_de_escoamento
  D=$BASE/$1; mkdir -p $D/output; cd $D
  cp $B/casos2D/escoamento_ter/$2 ternario.dat
  T0=$(python3 -c "print(f'{$3-3.0:.3f}d0')")
  python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=600" "pontos em y=1000" \
     "largura da malha em y=7.5d-08" "largura da malha em x=7.5d-08" \
     "tempo de parada=${ST}d0" "Numeros de D_time=13334" "temperatura inicial=$T0" "taxa de resfriamento=1000.d0" \
     "ternario:=1  1.d6" "amplitude do ruido=0.05d0"
  echo "$4" >> entrada.dat
  OMP_NUM_THREADS=${THR:-3} /usr/bin/time -f "TEMPO %e s" ~/pf_esc_ter/pf2dt > log.txt 2> tempo.txt
}
for s in "Si1 ternario_AlCu1Si.dat 911.101" "Si2 ternario_AlCu2Si.dat 904.412" "Si3 ternario_AlCuSi.dat 897.622"; do
  set -- $s
  roda ${1}_nat  $2 $3 "1  400  $LIN" &
  roda ${1}_${UT} $2 $3 "1  400  $LIN  $UT" &
done
wait
echo FIM
