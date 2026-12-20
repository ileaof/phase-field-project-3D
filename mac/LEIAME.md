# Rodar o phase-field no Mac (Apple Silicon)

No Mac, o código roda **só na CPU**, com gfortran e OpenMP.
- O offload para GPU usa o nvfortran, que só existe para placas NVIDIA.
- As GPUs da Apple não têm FP64 em hardware.

Isso não é perda grande: no PC, a RTX 4050 é limitada pelo FP64 e rende por célula quase o mesmo que a CPU. O phase-field é limitado pela banda de memória, e é nela que o Mac leva vantagem.

## 1. Ambiente

```bash
brew install gcc            # traz o gfortran (gfortran-NN em /opt/homebrew/bin)
export PF_REPO=<caminho do repositorio phasefield no Mac>
export PF_WORK=$HOME/pf_ter         # executaveis e runs
export PF_RES=$HOME/pf_resultados   # copias para figuras (copia.sh)
```

Ponha os `export` no `~/.zshrc`. Os scripts do ternário (`roda.sh`, `cadeia.sh`, `copia.sh`) usam essas variáveis. Sem elas, assumem os caminhos do WSL.

**Repositório:** a pasta está no OneDrive. Usar a mesma pasta nas duas máquinas funciona para ler e editar, mas **não rode git nas duas ao mesmo tempo**, porque o OneDrive sincroniza a pasta `.git` arquivo por arquivo e pode corrompê-la. O mais seguro é fazer commit e push no PC e um `git clone` no Mac.

## 2. Compilar

```bash
bash $PF_REPO/mac/build_mac.sh
```

O script compila o 3D (`source/`) em `$PF_WORK/pf_omp` e o 2D (`casos2D/casoE`) em `$PF_WORK/pf2d`. Ele usa `-O3 -mcpu=native -fopenmp`; num Linux x86, rode com `ARCH=-march=native`.

## 3. Benchmark (antes de migrar os runs)

```bash
bash $PF_REPO/mac/bench.sh 6 10 14 20     # numeros de threads a testar
```

O benchmark roda 1 ms simulado (~1000 passos) de dois casos, sem saídas intermediárias. O resultado fica em `$PF_WORK/bench/resultado.txt`. Referências do PC:

| Caso | PC | s/passo |
|---|---|---|
| slab 200×6×400 | CPU, 12 threads | 0,0175–0,037 (varia com a carga) |
| 3D 100×100×320 | RTX 4050 (FP64) | 0,143 |

**Núcleos híbridos:** o M5 Pro tem núcleos de desempenho e de eficiência, e o macOS não permite fixar threads. Os laços usam `schedule(static)`, então a thread mais lenta segura o passo inteiro. Por isso, compare o número de núcleos de desempenho com o total. Se usar todos os núcleos render pouco, vale trocar os laços principais para `schedule(guided)`.

## 4. Continuar os runs do PC no Mac

As saídas `saida_*.dat` são texto e servem de restart.
1. Copie a pasta do run e os trechos já feitos (`<run>`, `<run>_c1`…, com o `cadeia.log`) para `$PF_WORK`.
2. Rode `bash $PF_REPO/ternario/cadeia.sh $PF_WORK/<run> omp <threads> <n> 0.1`. O script retoma do último trecho registrado.

Use o mesmo executável para todos os trechos de um run. Para runs periódicos (linha 46 = `1 1`), o `pf_omp` do `build_mac.sh` já inclui a opção.

## 5. CALPHAD

O pycalphad, o OpenCalphad e as bases já estão no Mac. O `ternario/prep_AlCuNb.py` gera o `ternario.dat`, e esse arquivo é o mesmo nas duas máquinas.
