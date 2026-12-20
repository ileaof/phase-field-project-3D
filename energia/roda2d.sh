#!/usr/bin/env bash
# Uso: bash roda2d.sh <pasta> <entrada.dat>   (2D casoE, serial)
set -e
d=$1; mkdir -p $d/output; cd $d
tr -d '\r' < "$2" > entrada.dat
~/pf_en/pf2d > log.txt 2>&1
echo fim
