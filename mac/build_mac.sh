#!/usr/bin/env bash
# Compila no macOS (Apple Silicon, gfortran do Homebrew, OpenMP na CPU):
#   3D (source/)              -> $PF_WORK/pf_omp   (binario, ternario, energia, periodico)
#   2D casoE (casos2D/casoE)  -> $PF_WORK/pf2d
# Uso: bash mac/build_mac.sh        (a partir da raiz do repositorio, ou com PF_REPO definido)
set -e
PF_REPO=${PF_REPO:-$(cd "$(dirname "$0")/.." && pwd)}
PF_WORK=${PF_WORK:-$HOME/pf_ter}
FC=${FC:-$(command -v gfortran || ls /opt/homebrew/bin/gfortran-* 2>/dev/null | sort -V | tail -1)}
[ -x "$FC" ] || { echo "gfortran nao encontrado (brew install gcc)"; exit 1; }
ARCH=${ARCH:--mcpu=native}   # no Linux x86: ARCH=-march=native
FLAGS="-O3 $ARCH -fopenmp -ffree-line-length-none"
echo "compilador: $FC ($($FC -dumpfullversion))"
mkdir -p $PF_WORK/src3d $PF_WORK/src2d
rm -f $PF_WORK/src3d/* $PF_WORK/src2d/*
for f in $PF_REPO/source/*.f90 $PF_REPO/source/*.inc; do tr -d '\r' < "$f" > $PF_WORK/src3d/$(basename "$f"); done
for f in $PF_REPO/casos2D/casoE/source/*.f90; do tr -d '\r' < "$f" > $PF_WORK/src2d/$(basename "$f"); done
cd $PF_WORK/src3d
$FC $FLAGS variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 \
  principal.f90 saida.f90 temperatura.f90 W0_E0.f90 ternario.f90 -o ../pf_omp.novo 2>&1 | grep -i -B2 error || true
mv -f ../pf_omp.novo ../pf_omp; rm -f *.mod
cd $PF_WORK/src2d
$FC -O3 $ARCH -ffree-line-length-none variaveis.f90 W0_E0.f90 auxiliar.f90 concentracao_soluto.f90 entrada.f90 \
  equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 Calc_TemperatureNew.f90 -o ../pf2d.novo 2>&1 | grep -i -B2 error || true
mv -f ../pf2d.novo ../pf2d; rm -f *.mod
ls -la $PF_WORK/pf_omp $PF_WORK/pf2d
