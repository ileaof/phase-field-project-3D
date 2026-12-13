#!/bin/bash
# Serie com escoamento macroscopico imposto (topo desliza em +x; retorno junto a frente no sentido de g = -x).
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
for U in 1e-3 3e-4 3e-3; do
  bash $B/bench/roda_esc.sh tampa_$U 100 -9.81 0.0 0.2 ${U} esc32u.x
done
