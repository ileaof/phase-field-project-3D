#!/usr/bin/env bash
# Progresso dos runs do ternario em ~/pf_ter (passos = linhas de log apos o cabecalho / 2 varreduras)
for r in "$@"; do
  L=$(wc -l < ~/pf_ter/$r/log.txt); H=$(grep -n "Ternario: m1" ~/pf_ter/$r/log.txt | cut -d: -f1)
  echo "$r: $(( (L - H) / 2 )) passos, saidas: $(ls ~/pf_ter/$r/output | wc -l), $(date +%H:%M:%S)"
done
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
