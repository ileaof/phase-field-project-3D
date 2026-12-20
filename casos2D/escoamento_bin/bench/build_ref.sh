#!/bin/bash
# Compila a copia INALTERADA do 2D original (../source) no WSL para medir tempo e servir de referencia.
# Ajustes so na copia de compilacao (os .f90 da pasta nao mudam):
#   call random(ran) -> call random_number(ran)  (random e extensao Intel; gfortran nao tem)
#   semente fixa logo apos "call entrada" (ruido reprodutivel para comparar versoes)
#   ".\output\" -> "./output/"
# Uso: bash build_ref.sh <src_dir> <exe>
set -e
SRC=$1; EXE=$2
B=$(mktemp -d)
cp $SRC/*.f90 $B/
sed -i 's/call random(ran)/call random_number(ran)/' $B/*.f90
sed -i 's#"\.\output\\"#"./output/"#' $B/saida.f90
grep -q "random_seed" $B/principal.f90 || sed -i '0,/^call entrada/s//call entrada\nblock\ninteger :: ns\ninteger, allocatable :: sem(:)\ncall random_seed(size=ns); allocate(sem(ns)); sem = 12345\ncall random_seed(put=sem)\nend block/' $B/principal.f90
cd $B
FL="-O2 -march=native -ffree-line-length-none ${FFLAGS}"
gfortran $FL -c variaveis.f90
for f in $(ls *.f90 | grep -v variaveis); do gfortran $FL -c $f; done
gfortran $FL -o $EXE *.o
rm -rf $B
echo "ok $EXE"
