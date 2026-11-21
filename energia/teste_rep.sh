#!/usr/bin/env bash
# Reprodutibilidade do 2D casoE: dois runs identicos curtos devem dar o mesmo T(t).
mkdir -p ~/pf_en/rep; cd ~/pf_en/rep
for k in 1 2; do
  rm -rf r$k; mkdir -p r$k/output; cd r$k
  tr -d '\r' < /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/energia/varredura_tau/entrada_fourier.dat | sed 's/^0.075d0/0.0015d0/' > entrada.dat
  ~/pf_en/pf2d > log.txt 2>&1; cd ..
done
tail -1 r1/energia.txt; tail -1 r2/energia.txt
