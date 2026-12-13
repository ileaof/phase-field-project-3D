#!/bin/bash
# Runs longos (1 s) com referencial movel: referencia sem escoamento e topo deslizante 1 e 3 mm/s, simultaneos na GPU.
# Saidas em $BASE (padrao ~/pf_esc_longo no WSL; antes /mnt/d), a cada 50 ms (33335 passos).
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh
MK=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/mk_entrada.py
BASE=${BASE:-$HOME/pf_esc_longo}; ST=${ST:-1.0}
roda() {   # nome U (U vazio = sem escoamento)
  D=$BASE/$1; rm -rf $D; mkdir -p $D/output; cd $D
  python3 $MK ~/pf_esc_bin/fis3/entrada.dat entrada.dat "tempo de parada=${ST}d0" "Numeros de D_time=33335"
  sed -i -e :a -e '/^\n*$/{$d;N;ba' -e '}' entrada.dat
  [ -n "$2" ] && echo "1  100  -9.81d0  0.0d0  1.17d-4  -0.9d0  60.d0  1.66d-6  5.417d-7  $2   | escoamento: liga N gx gy beta_T beta_C(massica) H W(m) nu U_topo(m/s)" >> entrada.dat
  /usr/bin/time -f "TEMPO %e s" ~/pf_esc_bin/esc32u.x > log.txt 2> tempo.txt
}
roda longo_sem "" &
roda longo_1e-3 1e-3 &
roda longo_3e-3 3e-3 &
wait
