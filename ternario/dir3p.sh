#!/usr/bin/env bash
# 3D periodico 200x200x320 (29,4 um), ladrilhado 2x2 do fim do dir_3d_c8 (t real = 0,95 s).
# t do cadeia.log do dir3p conta a partir do inicio do c8 (t real = 0,85 s + t).
set -e
export PF_BIN=$HOME/pf_per
cd ~/pf_ter
bash ~/pf_ter/cadeia.sh ~/pf_ter/dir3p gpu 1 ${1:-3} 0.1
echo fim
