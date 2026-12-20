#!/usr/bin/env bash
# Slab quase-2D periodico, 600x6x400 (~90 um), do zero ate ~0,95 s: run inicial + 8 trechos.
set -e
export PF_BIN=$HOME/pf_per
cd ~/pf_ter
bash ~/pf_ter/roda.sh ~/pf_ter/dir_slab_per /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/entrada_dir_slab_per.dat omp 12
bash ~/pf_ter/cadeia.sh ~/pf_ter/dir_slab_per omp 12 8 0.1
echo fim
