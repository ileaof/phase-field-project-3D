#!/bin/bash
# Fila Al-3Cu-5Nb (aprovada pelo usuario 2026-12-14), roda depois da fila do SiMg (espera "FIM FILA SIMG").
#  P5: etapa 1 ja feita em Nb_P5e (DT0 5 K, 60x300 um, dx 0,1). Demais: etapa 1 semeada, dx 0,15 um, 0,3 s,
#  DT0 = 3,5 + 1,5 (V_L - 0,274)/1,107 K (a ponta do Nb precisa de mais super-resfriamento quanto maior V_L);
#  dominio 120x240 um (P <= 30) ou 150x360 um (P >= 50, lambda2 ate 65 um).
#  Etapa 2: lei experimental lambda2 = 5,60 t^0,443, T_fim = 825,4 - 3 K (inicio do eutetico do modelo), dx ate 2 um.
# Limite conhecido: ponta com dT > ~4 K (P5, P10) mostra "mush" do KKS; registrado na tese.
C=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter/costa
cd ~
until grep -qs "FIM FILA SIMG" ~/pf_costa_fila_simg.log; do sleep 300; done
grep '^AlCu5Nb' $C/plano_posicoes.csv | while IFS=, read -r liga P VL TR G tSL TRt R2 resto; do
  if [ "$P" = 5 ]; then CASO=Nb_P5e
  else
    CASO=Nb_P$P
    DT0=$(python3 -c "print(round(3.5 + 1.5*($VL - 0.274)/1.107, 2))")
    if [ "$P" -ge 50 ]; then NX=1000; NY=2400; else NX=800; NY=1600; fi
    if ! grep -qs TEMPO ~/pf_costa/$CASO/e1/tempo.txt; then
      DT0=$DT0 SEMENTE="15 8 2 1.5" bash $C/etapa1.sh $CASO ternario_AlCu5Nb_eut.dat eutetico_AlCuNb.dat 936.58 $G $VL 0.15 $NX $NY 0.3
    fi
  fi
  python3 $C/etapa2.py $CASO $G $R2 822.4 5.60 0.443 10000 35 2.0 < /dev/null
  echo "$(date) FILA $CASO feito"
done
echo "FIM FILA NB"
