#!/usr/bin/env bash
# Continuacoes encadeadas de um run ternario direcional (tipo_inicial = 4, referencial movel).
# Uso: bash cadeia.sh <pasta_run_original> <omp|gpu> <threads> <n_trechos> <dt_trecho_s> [k_alvo]
# Cada trecho le a ultima saida do anterior, descarta K camadas na base para deixar a frente
# (phi > 0.5 mais alta) em k_alvo, e corrige T0:  T0 = T0_ant - taxa*t_trecho + G*K*dz
# (a origem de z sobe K*dz e o gradiente esta congelado em T = T0 - taxa t + G z).
# Trechos em <pasta>_c1, _c2, ...; historico em <pasta>/cadeia.log (t e z acumulados).
set -e
# Caminhos (WSL por padrao; no Mac exporte PF_REPO, PF_WORK e PF_RES, ver mac/LEIAME.md)
PF_REPO=${PF_REPO:-/mnt/c/Users/ileao/OneDrive/Documentos/phasefield}
PF_WORK=${PF_WORK:-$HOME/pf_ter}
orig=$1; modo=$2; thr=$3; n=$4; dtt=$5; kalvo=${6:-60}
mk=$PF_REPO/ternario/mk_entrada.py
val() { grep "$1" "$2" | awk '{print $1}' | sed 's/[dD]/e/'; }
log=$orig/cadeia.log
[ -f $log ] || echo "trecho t_ini_s z_desloc_um T0 K k_frente" > $log
t_acc=$(awk 'NR>1{t=$2}END{print t+0}' $log); z_acc=$(awk 'NR>1{z=$3}END{print z+0}' $log)
# retomada: continua do ultimo trecho registrado no cadeia.log
n0=$(awk 'NR>1{s=$1}END{print s+0}' $log)
if [ $n0 -gt 0 ]; then prev=${orig}_c$n0; else prev=$orig; fi
for s in $(seq $((n0+1)) $((n0+n))); do
  last=$(ls -1 $prev/output/ | awk '{split($0,a,"_time_"); print a[2]+0 "	" $0}' | sort -g | tail -1 | cut -f2-)
  last="$prev/output/$last"
  tlast=$(echo "$last" | awk '{split($0,a,"_time_"); print a[2]+0}')
  hdr=$(sed -n 4p "$last")
  nx=$(echo "$hdr" | sed 's/.*I= *\([0-9]*\).*/\1/'); ny=$(echo "$hdr" | sed 's/.*J= *\([0-9]*\).*/\1/')
  kf=$(awk -v nn=$((nx*ny)) 'NR>4 && $4>0.5 {k=int((NR-5)/nn)+1; if(k>m)m=k} END{print m}' "$last")
  K=$(( kf > kalvo ? kf - kalvo : 0 ))
  T0a=$(val "temperatura inicial" $prev/entrada.dat); taxa=$(val "taxa de resfriamento" $prev/entrada.dat)
  G=$(grep "ternario:" $prev/entrada.dat | awk '{print $2}' | sed 's/[dD]/e/')
  dz=$(val "largura da malha em z" $prev/entrada.dat)
  T0n=$(awk -v a=$T0a -v r=$taxa -v t=$tlast -v g=$G -v k=$K -v d=$dz 'BEGIN{printf "%.6f", a - r*t + g*k*d}')
  t_acc=$(awk -v a=$t_acc -v t=$tlast 'BEGIN{printf "%.6f", a+t}')
  z_acc=$(awk -v a=$z_acc -v k=$K -v d=$dz 'BEGIN{printf "%.4f", a + k*d*1e6}')
  d=${orig}_c$s; while [ -d $d ]; do d=${d}x; done
  mkdir -p $d/output; ln -sf "$last" $d/restart.dat
  python3 $mk $prev/entrada.dat $d/entrada_novo.dat "temperatura inicial=${T0n}d0" \
      "tempo de parada=${dtt}d0" "condicao inicial=4 $K"
  echo "$s $t_acc $z_acc $T0n $K $kf" >> $log
  echo "trecho $s: $d  t0 = $t_acc s, frente k = $kf, K = $K, T0 = $T0n  ($(date +%H:%M))"
  [ -n "$DRY" ] && { cat $d/entrada_novo.dat | sed -n "5p;38p;41p;44p"; ls -l $d/restart.dat; exit 0; }
  bash $PF_WORK/roda.sh $d $d/entrada_novo.dat $modo $thr | tail -2
  prev=$d
done
