#!/usr/bin/env bash
# Cronometra fase e soluto por passo numa copia instrumentada do fonte (nao altera o repositorio).
set -e
S=~/pf_per/prof_src; rm -rf $S; mkdir -p $S
for f in /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/source/*.f90 /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/source/*.inc; do tr -d '\r' < $f > $S/$(basename $f); done
cd $S
python3 - <<'PY'
s=open('variaveis.f90').read()
s=s.replace('integer :: periodico = 0, topo_nominal = 0','integer :: periodico = 0, topo_nominal = 0\ndouble precision :: t_fase=0.d0, t_conc=0.d0, t_a=0.d0\ndouble precision, external :: omp_get_wtime',1)
open('variaveis.f90','w').write(s)
p=open('principal.f90').read()
assert p.count('              call equacao_campo_fase\n')==1 and p.count('              call concentracao_ternario\n')==1
p=p.replace('              call equacao_campo_fase\n','              t_a = omp_get_wtime()\n              call equacao_campo_fase\n              t_fase = t_fase + omp_get_wtime() - t_a\n')
p=p.replace('              call concentracao_ternario\n','              t_a = omp_get_wtime()\n              call concentracao_ternario\n              t_conc = t_conc + omp_get_wtime() - t_a\n              if (mod(IT,100) == 0) write(0,"(A,I6,2F10.5)") \'PERFIL IT, fase/passo, soluto/passo (s): \', IT, t_fase/IT, t_conc/IT\n')
open('principal.f90','w').write(p)
PY
source ~/pf_ter/gpu_env.sh
NV=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/compilers/bin | sort -V | tail -1)
CU=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CU=$(basename "${CU%/}")
"$NV/nvfortran" -mp=gpu -gpu=cc89,cuda$CU -O3 variaveis.f90 auxiliar.f90 concentracao_soluto.f90 diagnosticos.f90 entrada.f90 equacao_campo_fase.f90 principal.f90 saida.f90 temperatura.f90 W0_E0.f90 ternario.f90 -o ../pf_gpu_prof 2>&1 | grep -i error || true
cd ~/pf_per/perfil
sed -i 's/^1.0d-4 /3.0d-4 /' entrada.dat
~/pf_per/pf_gpu_prof > log3.txt 2> perfil.txt || true
grep PERFIL perfil.txt | tail -2; grep "Average Time/Step" performance_log.txt | tail -1
