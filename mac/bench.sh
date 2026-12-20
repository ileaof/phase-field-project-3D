#!/usr/bin/env bash
# Benchmark curto (1 ms simulado ~ 1000 passos, sem saidas intermediarias) dos dois casos de referencia:
#   slab  200x6x400   (no PC: 0,0175-0,037 s/passo, CPU 12 threads)
#   3d    100x100x320 (no PC: 0,143 s/passo na RTX 4050)
# Uso: bash mac/bench.sh [threads...]     ex.: bash mac/bench.sh 6 10 14 20
# No PC (WSL): PF_REPO=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield bash bench.sh 12
set -e
PF_REPO=${PF_REPO:-$(cd "$(dirname "$0")/.." && pwd)}
PF_WORK=${PF_WORK:-$HOME/pf_ter}
B=$PF_WORK/bench; mkdir -p $B
TH=${@:-"$(getconf _NPROCESSORS_ONLN)"}
echo "caso threads s/passo" | tee $B/resultado.txt
for caso in ${CASOS:-slab 3d}; do
  [ $caso = slab ] && E=$PF_REPO/ternario/entrada_dir_slab.dat || E=$PF_REPO/ternario/entrada_dir_3d.dat
  for t in $TH; do
    d=$B/${caso}_t$t; rm -rf $d; mkdir -p $d/output
    python3 $PF_REPO/ternario/mk_entrada.py $E $d/entrada.dat "tempo de parada=1.0d-3" "Numeros de D_time=100000"
    tr -d '\r' < $PF_REPO/ternario/ternario.dat > $d/ternario.dat
    (cd $d && OMP_NUM_THREADS=$t ${PF_BIN:-$PF_WORK}/pf_omp > log.txt 2>&1)
    s=$(grep "Average Time/Step" $d/performance_log.txt | tail -1 | awk '{print $NF=="s" ? $(NF-1) : $NF}')
    echo "$caso $t $s" | tee -a $B/resultado.txt
  done
done
