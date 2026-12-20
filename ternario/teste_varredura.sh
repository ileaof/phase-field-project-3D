#!/usr/bin/env bash
# 2 varreduras (ajuste 2, AAA) x 1 varredura (ajuste 4, AAA*sqrt2), 48x48x96 periodico, 20 ms, GPU.
set -e
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario
source ~/pf_ter/gpu_env.sh
for v in 2 1; do
  d=~/pf_per/varr$v; rm -rf $d; mkdir -p $d/output; cd $d
  head -44 ~/pf_ter/testeC_omp/entrada.dat | tr -d '\r' > base.dat; printf '0\n1 1\n' >> base.dat
  if [ $v = 2 ]; then aj=2.d0; aaa=0.01d0; else aj=4.d0; aaa=0.0141421356d0; fi
  python3 $R/mk_entrada.py base.dat entrada.dat "tempo de parada=2.0d-2" "Numeros de D_time=5000" "ajuste=$aj" "amplitude do ruido=$aaa" "taxa de resfriamento=50.d0 $v"
  cp ~/pf_ter/testeC_omp/ternario.dat .
  ~/pf_per/pf_gpu > log.txt 2>&1
  grep "Varreduras\|AAA efetivo\|M0 =" log.txt | tail -3; grep "Average Time/Step" performance_log.txt | tail -1
done
