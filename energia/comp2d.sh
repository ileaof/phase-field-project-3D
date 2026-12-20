#!/usr/bin/env bash
# Comparacao 2D x 3D com energia: os dois casos 2D (com/sem energia, ruido media zero), em paralelo, CPU serial.
set -e
bash /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/energia/build2d.sh
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/energia/comp2d3d
for c in 2d_en 2d_sem; do
  d=~/pf_en/comp/$c; rm -rf $d; mkdir -p $d/output; cd $d
  tr -d '\r' < $R/entrada_$c.dat > entrada.dat
  setsid nohup ~/pf_en/pf2d > log.txt 2>&1 < /dev/null &
done
sleep 20; grep -h -i "energia\|ruido da fase" ~/pf_en/comp/*/log.txt
