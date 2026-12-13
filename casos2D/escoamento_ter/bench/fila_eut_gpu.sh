#!/bin/bash
# Fila da serie eutetica grande na GPU (serie_eut_gpu.sh): espera a rodada atual acabar e roda em sequencia.
# Ordem: 3Si com escoamento primeiro (fecha a tabela do 3Si), depois 1Si e 2Si nos tres regimes.
# Uso: nohup bash fila_eut_gpu.sh > ~/pf_eut/grande/fila.log 2>&1 &
H=$(dirname "$(readlink -f "$0")")
while pgrep -x pf2dt_gpu > /dev/null; do sleep 60; done
while read caso dat tl esc; do
  [ -z "$caso" ] && continue
  if [ -f $HOME/pf_eut/grande/$caso/tempo.txt ] && grep -q TEMPO $HOME/pf_eut/grande/$caso/tempo.txt; then
    echo "pula $caso (ja feito)"; continue; fi
  echo "$(date '+%F %T') inicia $caso"; bash $H/serie_eut_gpu.sh $caso $dat $tl $esc
  echo "$(date '+%F %T') $(cat $HOME/pf_eut/grande/$caso/tempo.txt | tail -1)"
done <<'EOF'
Si3_nat   ternario_AlCuSi.dat   897.622 nat
Si3_tampa ternario_AlCuSi.dat   897.622 tampa
Si1_sem   ternario_AlCu1Si.dat  911.101 sem
Si2_sem   ternario_AlCu2Si.dat  904.412 sem
Si1_nat   ternario_AlCu1Si.dat  911.101 nat
Si2_nat   ternario_AlCu2Si.dat  904.412 nat
Si1_tampa ternario_AlCu1Si.dat  911.101 tampa
Si2_tampa ternario_AlCu2Si.dat  904.412 tampa
EOF
echo "$(date '+%F %T') FILA COMPLETA"
