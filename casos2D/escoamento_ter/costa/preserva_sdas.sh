#!/bin/bash
# Preserva o arquivo de campo usado na medida do lambda2 de cada posicao (copia em ~/pf_costa/medidas_sdas, nunca
# sobrescreve) e gera a figura correspondente em costa/figuras_sdas (para a tese).
# Uso: bash preserva_sdas.sh <caso> "<titulo>"   ex.: bash preserva_sdas.sh SiMg_P50 "Al-0,8Si-0,6Mg, P = 50 mm"
C=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_ter/costa
caso=$1; tit=$2; D=~/pf_costa/medidas_sdas; mkdir -p $D
seg=$(ls -d ~/pf_costa/$caso/e2_[0-9]* | sort -t_ -k3 -n | tail -1)
f=$(python3 - "$seg" <<'PY'
import sys, glob, re
fs = glob.glob(sys.argv[1] + "/output/*saida_*.dat")
print(max(fs, key=lambda f: float(re.search(r"time_\s*([\d.Ee+-]+)s", f).group(1))))
PY
)
dst=$D/${caso}_final.dat
[ -e "$dst" ] || cp "$f" "$dst"
echo "$caso <- $f" >> $D/origem.txt
python3 $C/figura_sdas.py "$dst" $C/figuras_sdas/SDAS_${caso}.png "$tit"
