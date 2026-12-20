B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
T=$(mktemp -d); tr -d '\r' < $B/source_esc/escoamento.f90 > $T/e.f90; tr -d '\r' < $B/testes_esc/teste_hidro.f90 > $T/t.f90; cd $T
gfortran -O2 -ffree-line-length-none -fopenmp -foffload=disable -fcheck=bounds -g e.f90 t.f90 -o d.x && OMP_NUM_THREADS=4 timeout 500 ./d.x
