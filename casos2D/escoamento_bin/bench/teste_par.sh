#!/bin/bash
# compila a versao paralela e mede com 1 e 8 threads; compara com a referencia
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
FFLAGS='-O3 -fopenmp' bash $B/bench/build_ref.sh $B/source_par ~/pf_esc_bin/par.x 2>&1 | grep -i 'error\|ok'
for n in ${THREADS:-1 8}; do
  echo "threads $n"; OMP_NUM_THREADS=$n bash $B/bench/roda.sh ~/pf_esc_bin/par.x par$n ${PASSOS:-1000} | head -1
done
cd ~/pf_esc_bin
for n in ${THREADS:-1 8}; do python3 $B/bench/compara.py ref par$n; done
