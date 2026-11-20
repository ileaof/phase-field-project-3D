# Ambiente de execucao da GPU no WSL (como em phasefield_gpu.sh): bibliotecas do driver WSL e do CUDA do HPC SDK,
# e OMP_TARGET_OFFLOAD=MANDATORY para abortar em vez de cair silenciosamente na CPU.
HPC_ROOT=$(ls -d /opt/nvidia/hpc_sdk/Linux_x86_64/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); HPC_ROOT=${HPC_ROOT%/}
CUDA_VER=$(ls -d "$HPC_ROOT"/cuda/*/ | grep -E '/[0-9]+\.[0-9]+/$' | sort -V | tail -1); CUDA_VER=$(basename "${CUDA_VER%/}")
export LD_LIBRARY_PATH="/usr/lib/wsl/lib:$HPC_ROOT/cuda/$CUDA_VER/lib64:$HPC_ROOT/compilers/lib:${LD_LIBRARY_PATH:-}"
export OMP_TARGET_OFFLOAD=MANDATORY
