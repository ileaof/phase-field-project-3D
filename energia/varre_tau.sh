#!/usr/bin/env bash
# Varredura de tau no 2D casoE (300x200, 75 ms). Lanca todos os casos desacoplados.
cd ~/pf_en; mkdir -p tau2d
for f in /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/energia/varredura_tau/entrada_*.dat; do
  n=$(basename $f .dat); n=${n#entrada_}
  setsid nohup bash ~/pf_en/roda2d.sh ~/pf_en/tau2d/$n $f > ~/pf_en/tau2d/$n.out 2>&1 < /dev/null &
done
sleep 5; pgrep -af "[p]f2d" | wc -l
