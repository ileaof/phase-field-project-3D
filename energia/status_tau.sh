#!/usr/bin/env bash
cd ~/pf_en/tau2d
for d in fourier sem tau1e-15 tau1e-12 tau1e-9 tau1e-6 tau1e-5 tau1e-4 tau1e-3; do
  echo "$d | $(tail -1 $d/energia.txt 2>/dev/null | cut -c1-60) | saidas $(ls $d/output | wc -l) | $(grep -c fim $d.out)"
done
pgrep -af "[p]f2d" | wc -l
