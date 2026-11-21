#!/usr/bin/env bash
# Compila o 2D casoE (copia do original com balanco de energia) em ~/pf_en/pf2d
set -e
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/casoE/source
mkdir -p ~/pf_en/src2d; rm -f ~/pf_en/src2d/*
for f in $R/*.f90; do tr -d '\r' < "$f" > ~/pf_en/src2d/$(basename "$f"); done
cd ~/pf_en/src2d
gfortran -O3 -ffree-line-length-none variaveis.f90 W0_E0.f90 auxiliar.f90 concentracao_soluto.f90 entrada.f90 \
  equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 Calc_TemperatureNew.f90 -o ../pf2d.novo 2>&1 | grep -i error || true
mv -f ../pf2d.novo ../pf2d; rm -f *.mod; ls -la ../pf2d
