#!/bin/bash
# Refaz SO a etapa 2 do Al-0.8Si-0.6Mg em P = 50, 70, 90 mm com dx maximo de 0,5 um (antes 1,0 um),
# porque na malha grossa as peliculas de liquido entre bracos somem e o lambda2 por bolsas fica superestimado.
# Roda depois da fila do Nb. Caso novo SiMg_P<P>r com e1 -> link para a etapa 1 original (nada e apagado).
# Uso: nohup bash fila_simg_r.sh > ~/pf_costa_fila_simg_r.log 2>&1 &
C=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter/costa
cd ~
until grep -qs "FIM FILA NB" ~/pf_costa_fila_nb.log; do sleep 300; done
grep '^AlSiMg' $C/plano_posicoes.csv | while IFS=, read -r liga P VL TR G tSL TRt R2 resto; do
  [ "$P" -lt 50 ] && continue
  CASO=SiMg_P${P}r
  mkdir -p ~/pf_costa/$CASO
  [ -e ~/pf_costa/$CASO/e1 ] || ln -s ~/pf_costa/SiMg_P$P/e1 ~/pf_costa/$CASO/e1
  python3 $C/etapa2.py $CASO $G $R2 827.6 6.13 0.362 10000 35 0.5 < /dev/null
  echo "$(date) FILA $CASO feito"
done
echo "FIM FILA SIMG R"
