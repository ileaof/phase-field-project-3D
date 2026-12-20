#!/bin/bash
# primeira serie acoplada: horizontal com N = 100 e N = 50 (independencia de N)
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin/bench
bash $B/roda_esc.sh esc_h100 100
bash $B/roda_esc.sh esc_h50 50
