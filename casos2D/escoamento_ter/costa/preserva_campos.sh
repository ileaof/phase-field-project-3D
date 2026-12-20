#!/bin/bash
# Preserva (copia, nunca sobrescreve) os campos com a microestrutura de bracos de cada posicao:
# fim da etapa 1 (crescimento direcional) e ultima saida de cada trecho da etapa 2 -> ~/pf_costa/medidas_sdas/<caso>/
# Uso: bash preserva_campos.sh <caso>
caso=$1; D=~/pf_costa/medidas_sdas/$caso; mkdir -p $D
for d in ~/pf_costa/$caso/e1 ~/pf_costa/$caso/e2_[0-9]*; do
  [ -d $d/output ] || continue
  f=$(python3 - "$d" <<'PY'
import sys, glob, re
fs = glob.glob(sys.argv[1] + "/output/*saida_*.dat")
print(max(fs, key=lambda f: float(re.search(r"time_\s*([\d.Ee+-]+)s", f).group(1))) if fs else "")
PY
)
  [ -n "$f" ] || continue
  t=$(echo "$f" | sed 's/.*time_ *\([0-9.Ee+-]*\)s.*/\1/')
  dst=$D/$(basename $d)_t${t}s.dat
  [ -e "$dst" ] || cp "$f" "$dst"
  echo "$dst <- $f" >> $D/origem.txt
done
ls -la $D
