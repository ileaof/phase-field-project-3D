#!/usr/bin/env bash
# Compila o fonte atual em ~/pf_fast (GPU) e roda 1 varredura com fator_fase = 2 (linha 47),
# mesmo caso do varr2 (2 varreduras): 48x48x96 periodico, 20 ms.
set -e
mkdir -p ~/pf_fast/source; cp /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/source/*.f90 /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/source/*.inc ~/pf_fast/source/
cd ~/pf_fast/source; for f in *; do sed -i 's/\r$//' $f; done
source ~/pf_ter/gpu_env.sh
NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
"$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 W0_E0.f90 ternario.f90 -o ../pf_gpu.novo 2>&1 | grep -i error || true
mv ../pf_gpu.novo ../pf_gpu; rm -f *.mod
R=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario
d=~/pf_per/varr1f; rm -rf $d; mkdir -p $d/output; cd $d
python3 $R/mk_entrada.py ~/pf_per/varr2/entrada.dat entrada.dat "taxa de resfriamento=50.d0 1"
printf '2.0 | fator_fase: 1 varredura com o passo da fase x 2\n' >> entrada.dat
cp ~/pf_per/varr2/ternario.dat .
~/pf_fast/pf_gpu > log.txt 2>&1
grep "Varreduras\|Fator do passo\|M0 =" log.txt | tail -3; grep "Average Time/Step" performance_log.txt | tail -1
