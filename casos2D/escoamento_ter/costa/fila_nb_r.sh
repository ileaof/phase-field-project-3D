#!/bin/bash
# Refaz o Al-3Cu-5Nb em P = 30, 50, 70, 90 mm com janela maior (aprovado pelo usuario 2026-12-16):
#  antes a etapa 1 parava em 0,3 s (ponta ~90-120 um) e a fatia da etapa 2 tinha ~150x123 um com dx final 1,7 um:
#  as bolsas fechavam e o lambda2 (52-65 um) nao era medivel.
#  Agora: etapa 1 com dominio 300x320 um, dx 0,20 um, ate a ponta chegar a ~250 um (t = 0,25 mm / V_L);
#  etapa 2 com fatia de ponta-200 a ponta+35 um (toda a largura) e dx maximo 0,75 um.
#  Casos novos Nb_P<P>r (os antigos ficam intactos). No fim escreve "FIM FILA NB" no log antigo para liberar
#  fila_simg_r.sh (que espera essa linha).
# Uso: nohup bash fila_nb_r.sh > ~/pf_costa_fila_nb_r.log 2>&1 &
C=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter/costa
cd ~
grep '^AlCu5Nb' $C/plano_posicoes.csv | while IFS=, read -r liga P VL TR G tSL TRt R2 resto; do
  [ "$P" -lt 30 ] && continue
  CASO=Nb_P${P}r
  DT0=$(python3 -c "print(round(3.5 + 1.5*($VL - 0.274)/1.107, 2))")
  ST=$(python3 -c "print(round(0.25/$VL, 2))")
  if ! grep -qs TEMPO ~/pf_costa/$CASO/e1/tempo.txt; then
    DT0=$DT0 SEMENTE="15 8 2 1.5" bash $C/etapa1.sh $CASO ternario_AlCu5Nb_eut.dat eutetico_AlCuNb.dat 936.58 $G $VL 0.2 1500 1600 $ST
  fi
  python3 $C/etapa2.py $CASO $G $R2 822.4 5.60 0.443 200 35 0.75 < /dev/null
  echo "$(date) FILA $CASO feito"
done
echo "FIM FILA NB R"
echo "FIM FILA NB (via fila_nb_r)" >> ~/pf_costa_fila_nb.log
