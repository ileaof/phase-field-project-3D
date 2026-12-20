#!/usr/bin/env bash
# Cadeia 2D (casoT) com referencial movel, mesmas regras do ternario/cadeia.sh do 3D:
# cada trecho le a ultima saida do anterior, descarta K linhas na base para deixar a frente
# (linha mais alta com phi > 0.5) em k_alvo, e corrige T0 = T0_ant - taxa*t_trecho + G*K*dy.
# Uso: bash cadeia2d.sh <pasta_run_original> <n_trechos> <dt_trecho_s> [k_alvo=60]
# Trechos em <pasta>_c1, _c2, ...; historico em <pasta>/cadeia.log (t e z acumulados).
set -e
PF_REPO=${PF_REPO:-/mnt/c/Users/ileao/OneDrive/Documentos/phasefield}
BIN=${PF2DT:-$HOME/pf_t2d/pf2dt}
orig=$1; n=$2; dtt=$3; kalvo=${4:-60}
mk=$PF_REPO/ternario/mk_entrada.py
val() { grep "$1" "$2" | awk '{print $1}' | sed 's/[dD]/e/'; }
log=$orig/cadeia.log
[ -f $log ] || echo "trecho t_ini_s z_desloc_um T0 K k_frente" > $log
t_acc=$(awk 'NR>1{t=$2}END{print t+0}' $log); z_acc=$(awk 'NR>1{z=$3}END{print z+0}' $log)
n0=$(awk 'NR>1{s=$1}END{print s+0}' $log)
if [ $n0 -gt 0 ]; then prev=${orig}_c$n0; else prev=$orig; fi
for s in $(seq $((n0+1)) $((n0+n))); do
  last=$(ls -1 $prev/output/ | awk '{split($0,a,"_time_"); print a[2]+0 "	" $0}' | sort -g | tail -1 | cut -f2-)
  last="$prev/output/$last"
  tlast=$(echo "$last" | awk '{split($0,a,"_time_"); print a[2]+0}')
  nx=$(sed -n 4p "$last" | sed 's/.*I= *\([0-9]*\).*/\1/')
  kf=$(awk -v nn=$nx 'NR>4 && NF>=6 && $3>0.5 {k=int((NR-5)/nn)+1; if(k>m)m=k} END{print m}' "$last")
  K=$(( kf > kalvo ? kf - kalvo : 0 ))
  T0a=$(val "temperatura inicial" $prev/entrada.dat); taxa=$(grep "taxa de resfriamento" $prev/entrada.dat | awk '{print $1}' | sed 's/[dD]/e/')
  G=$(grep "ternario:" $prev/entrada.dat | awk '{print $2}' | sed 's/[dD]/e/')
  dz=$(grep "largura da malha em y" $prev/entrada.dat | awk '{print $1}' | sed 's/[dD]/e/')
  T0n=$(awk -v a=$T0a -v r=$taxa -v t=$tlast -v g=$G -v k=$K -v d=$dz 'BEGIN{printf "%.6f", a - r*t + g*k*d}')
  t_acc=$(awk -v a=$t_acc -v t=$tlast 'BEGIN{printf "%.6f", a+t}')
  z_acc=$(awk -v a=$z_acc -v k=$K -v d=$dz 'BEGIN{printf "%.4f", a + k*d*1e6}')
  d=${orig}_c$s; while [ -d $d ]; do d=${d}x; done
  mkdir -p $d/output; ln -sf "$last" $d/restart.dat; cp $orig/ternario.dat $d/
  python3 $mk $prev/entrada.dat $d/entrada.dat "temperatura inicial=${T0n}d0" \
      "tempo de parada=${dtt}d0" "reinicio:=1 $K"
  echo "$s $t_acc $z_acc $T0n $K $kf" >> $log
  echo "trecho $s: $d  t0 = $t_acc s, frente k = $kf, K = $K, T0 = $T0n  ($(date +%H:%M))"
  [ -n "$DRY" ] && { grep -E "temperatura inicial|tempo de parada|reinicio" $d/entrada.dat; exit 0; }
  ( cd $d && $BIN > log.txt 2>&1 < /dev/null )
  grep "restart.dat lido" $d/log.txt
  prev=$d
done
