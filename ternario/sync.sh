#!/usr/bin/env bash
# Copia os scripts do ternario para ~/pf_ter sem CR
cd /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario
for f in *.sh; do tr -d "" < "$f" > ~/pf_ter/"$f"; done
ls ~/pf_ter/*.sh
