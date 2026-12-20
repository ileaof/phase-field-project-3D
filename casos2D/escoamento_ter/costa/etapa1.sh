#!/bin/bash
# Reproducao discreta dos lingotes (Costa 2015, Al-6Cu-4Si; Mendes 2023, Al-3Cu-5Nb), uma simulacao por posicao.
# ETAPA 1: crescimento direcional com G e V_L da posicao (T = T0 - G*V_L*t + G*y), base T_L(x0) - 3 K.
# Opcional: SEMENTE="esp_um [H a h0]" semeia agulhas (mk_semente.py) em vez da frente plana.
# Opcional: DT0=K define T0 = T_L(x0) - DT0 (padrao 3 K).
# Uso: bash etapa1.sh <caso> <ternario.dat> <eutetico.dat> <T_L(x0)> <G K/m> <V_L mm/s> <dx um> <NX> <NY> <t_parada s>
#      -> ~/pf_costa/<caso>/e1
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
MK=$B/ternario/mk_entrada.py; C=$B/casos2D/escoamento_ter
CASO=$1; TER=$2; EUT=$3; TL=$4; G=$5; VL=$6; DX=$7; NX=$8; NY=$9; ST=${10}
D=$HOME/pf_costa/$CASO/e1; mkdir -p $D/output; cd $D
cp $C/$TER ternario.dat; cp $C/$EUT eutetico.dat
read T0 TR DXM NS <<< $(python3 -c "
dx=$DX*1e-6; dt=dx*dx/(5*3e-9)
print(f'{$TL-${DT0:-3}:.3f}d0', f'{$G*$VL*1e-3:.5g}d0', f'{dx:.4e}'.replace('e','d'), int(round($ST/10/dt)))")
python3 $MK $C/entrada.dat entrada.dat "pontos em x=$NX" "pontos em y=$NY" \
   "largura da malha em y=$DXM" "largura da malha em x=$DXM" \
   "tempo de parada=${ST}d0" "Numeros de D_time=$NS" "temperatura inicial=$T0" "taxa de resfriamento=$TR" \
   "ternario:=1  ${G}d0" "amplitude do ruido=0.05d0"
echo "eutetico  1  1.21d-4  2.d0     | eutetico: chave, mu (m/(s K^2)), dTn (K)" >> entrada.dat
if [ -n "$SEMENTE" ]; then   # SEMENTE="esp_um [H_um a_um h0_um]": condicao inicial semeada via restart.dat
  python3 $C/costa/mk_semente.py ternario.dat restart.dat $NX $NY $DX $SEMENTE
  python3 $MK entrada.dat entrada.dat "reinicio:=1  0"
fi
echo "$CASO DT0=${DT0:-3} SEMENTE=${SEMENTE// /_} G=$G VL=$VL TR=$TR dx=$DX NX=$NX NY=$NY ST=$ST T0=$T0" > caso.txt
source $B/ternario/gpu_env.sh 2>/dev/null
/usr/bin/time -f "TEMPO %e s" $HOME/pf_eut/pf2dt_gpu > log.txt 2> tempo.txt
echo "FIM $CASO etapa 1"
