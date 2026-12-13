#!/usr/bin/env bash
# Pausa o dir3p (ternario) e roda os dois 3D da comparacao de energia.
# (versao 1 esperava "30.00 %" no performance_log, mas o codigo grava "30.01 %": a pausa nunca disparou.)
# Para retomar o dir3p depois: bash ~/pf_ter/dir3p.sh 3  (o cadeia.sh continua da ultima saida do c1).
pkill -f "dir3p.sh" || true
pkill -f "cadeia.sh /home/ileaohpc/pf_ter/dir3p" || true
for p in $(pgrep -f pf_per/pf_gpu); do
  [ "$(readlink /proc/$p/cwd)" = "$HOME/pf_ter/dir3p_c1" ] && kill $p && echo "dir3p pausado (pid $p) $(date +%H:%M)"
done
ls ~/pf_ter/dir3p_c1/output
source ~/pf_ter/gpu_env.sh
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/energia/comp2d3d
for c in 3d_en 3d_sem; do
  d=~/pf_en/comp/$c; rm -rf $d; mkdir -p $d/output; cd $d
  tr -d '\r' < $R/entrada_$c.dat > entrada.dat
  ~/pf_per/pf_gpu > log.txt 2>&1
  echo "$c fim $(date +%H:%M)"; grep "Average Time/Step" performance_log.txt | tail -1
done
