#!/bin/bash
# Al-6Cu-xSi, interface fina (dx = 0,075 um), DOMINIO GRANDE com FECHAMENTO EUTETICO, na GPU (pf2dt_gpu,
# build_gpu.sh). Mesma receita da serie_fina (G = 1e6 K/m, 1000 K/s = 1 mm/s, base 3 K abaixo de T_L(x0),
# ruido 0,05), com 1200 x 1800 celulas (90 x 135 um) e ate 115 ms: a base passa do eutetico ternario
# (797 K) por volta de 98 ms e a ponta fica ~30 um abaixo do topo.
# Uso: bash serie_eut_gpu.sh <caso> <ternario.dat> <T_L(x0)> [esc: sem|nat|tampa]   -> ~/pf_eut/grande/<caso>
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py
NX=${NX:-1200}; NY=${NY:-1800}; ST=${ST:-0.115}
CASO=$1; DAT=$2; TL=$3; ESC=${4:-sem}
D=$HOME/pf_eut/grande/$CASO; mkdir -p $D/output; cd $D
cp $B/casos2D/escoamento_ter/$DAT ternario.dat
cp $B/casos2D/escoamento_ter/eutetico_AlCuSi.dat eutetico.dat
T0=$(python3 -c "print(f'{$TL-3.0:.3f}d0')")
python3 $MK $B/casos2D/escoamento_ter/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
   "largura da malha em y=7.5d-08" "largura da malha em x=7.5d-08" \
   "tempo de parada=${ST}d0" "Numeros de D_time=${DT:-13334}" "temperatura inicial=$T0" "taxa de resfriamento=1000.d0" \
   "ternario:=1  1.d6" "amplitude do ruido=0.05d0"
LIN="-9.81d0 0.d0 1.17d-4 -0.9d0 0.1d0 60.d0 1.66d-6 5.417d-7"
case $ESC in
  nat)   echo "1  400  $LIN" >> entrada.dat ;;
  tampa) echo "1  400  $LIN  3.d-3" >> entrada.dat ;;
esac
echo "eutetico  1  1.21d-4  2.d0     | eutetico: chave, mu (m/(s K^2)), dTn (K)" >> entrada.dat
source $B/ternario/gpu_env.sh 2>/dev/null
/usr/bin/time -f "TEMPO %e s" $HOME/pf_eut/pf2dt_gpu > log.txt 2> tempo.txt
echo "FIM $CASO"
