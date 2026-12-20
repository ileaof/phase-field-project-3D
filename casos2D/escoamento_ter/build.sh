#!/bin/bash
# Compila escoamento_ter (casoT 2D ternario + escoamento Stokes-Brinkman, OpenMP na CPU) em $PF2D (padrao ~/pf_esc_ter) e prepara o run em $PF2D/<nome>.
# Uso: bash build.sh [nome_do_run]
set -e
SRC=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter
W=${PF2D:-$HOME/pf_esc_ter}
mkdir -p $W/obj
cd $W/obj
F="gfortran -O2 -march=native -ffree-line-length-none -fopenmp"
$F -c $SRC/source/variaveis.f90
$F -c $SRC/source/escoamento.f90
for f in ternario2d eutetico2d W0_E0 auxiliar temperatura Calc_TemperatureNew concentracao_soluto equacao_campo_fase saida entrada principal; do
  $F -c $SRC/source/$f.f90
done
$F -o $W/pf2dt *.o
echo "binario: $W/pf2dt"
if [ -n "$1" ]; then
  mkdir -p $W/$1/output
  cp $SRC/entrada.dat $SRC/ternario.dat $W/$1/
  echo "run em $W/$1"
fi
