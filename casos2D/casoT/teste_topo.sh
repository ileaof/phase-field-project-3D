#!/usr/bin/env bash
# Teste do preenchimento do topo no referencial movel (caso B, G = 100 K/mm, 20 K/s).
# t2n_dir : igual ao t2d_dir (100 x 320) com topo_nominal = 1
# t2n_alto: topo_nominal = 1 e janela 2x mais alta (100 x 640)
# Cada um: run original de 0,15 s + 11 trechos de 0,1 s (ate 1,25 s), como o t2d_dir.
set -e
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield
export PF2D=$HOME/pf_t2n PF2DT=$HOME/pf_t2n/pf2dt
bash $R/casos2D/casoT/build.sh
prep() {  # nome Ny
  d=$PF2D/$1; mkdir -p $d/output
  cp $HOME/pf_t2d/t2d_dir/ternario.dat $d/
  python3 $R/ternario/mk_entrada.py $HOME/pf_t2d/t2d_dir/entrada.dat $d/entrada.dat "numero de pontos em y=$2"
  echo "1                    | topo nominal: 1 = linhas novas do topo com x0 no deslocamento" >> $d/entrada.dat
}
corre() {
  ( cd $PF2D/$1 && $PF2DT > log.txt 2>&1 < /dev/null )
  bash $R/casos2D/casoT/cadeia2d.sh $PF2D/$1 11 0.1
}
prep t2n_dir 320; prep t2n_alto 640
tail -3 $PF2D/t2n_alto/entrada.dat
corre t2n_dir  > $PF2D/t2n_dir.out  2>&1 &
corre t2n_alto > $PF2D/t2n_alto.out 2>&1 &
wait
echo FIM
