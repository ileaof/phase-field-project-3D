#!/bin/bash
# Compila o casoT (2D ternario) em $PF2D (padrao ~/pf_t2d) e prepara o run em $PF2D/<nome>.
# Uso: bash build.sh [nome_do_run]
set -e
SRC=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/casoT
W=${PF2D:-$HOME/pf_t2d}
mkdir -p $W/obj
cd $W/obj
gfortran -O2 -march=native -ffree-line-length-none -c $SRC/source/variaveis.f90
for f in ternario2d W0_E0 auxiliar temperatura Calc_TemperatureNew concentracao_soluto equacao_campo_fase saida entrada principal; do
  gfortran -O2 -march=native -ffree-line-length-none -c $SRC/source/$f.f90
done
gfortran -O2 -march=native -ffree-line-length-none -o $W/pf2dt *.o
echo "binario: $W/pf2dt"
if [ -n "$1" ]; then
  mkdir -p $W/$1/output
  cp $SRC/entrada.dat $SRC/ternario.dat $W/$1/
  echo "run em $W/$1"
fi
