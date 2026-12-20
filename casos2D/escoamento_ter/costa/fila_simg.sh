#!/bin/bash
# Fila Al-0.8Si-0.6Mg, P >= 15 mm (P5 e P10 ja feitos com 60x150 um, dx 0,1):
#  etapa 1 semeada, DT0 3 K, dx 0,15 um, 120x240 um (800x1600), 0,3 s - dominio maior porque lambda2 cresce com P;
#  etapa 2 com o solido inteiro (ponta-1e4 .. ponta+35 um) e R2 de plano_posicoes.csv.
# Uso: nohup bash fila_simg.sh > ~/pf_costa_fila_simg.log 2>&1 &
C=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter/costa
cd ~
grep '^AlSiMg' $C/plano_posicoes.csv | while IFS=, read -r liga P VL TR G tSL TRt R2 resto; do
  [ "$P" -lt 15 ] && continue
  CASO=SiMg_P$P
  if ! grep -qs TEMPO ~/pf_costa/$CASO/e1/tempo.txt; then
    SEMENTE="15 8 2 1.5" bash $C/etapa1.sh $CASO ternario_AlSiMg.dat eutetico_AlSiMg.dat 925.81 $G $VL 0.15 800 1600 0.3
  fi
  python3 $C/etapa2.py $CASO $G $R2 827.6 6.13 0.362 10000 35 1.0 < /dev/null
  echo "$(date) FILA $CASO feito"
done
echo "FIM FILA SIMG"
