# Passagem: ramo `ternario` (atualizado em 21/11/2026, 13h30)

Este arquivo descreve o estado atual e o que falta fazer. O modelo, os dados e o uso estão no [README.md](README.md).

## Estado do repositório

- **Ramo `ternario`:** commit 808157f, sem push.
- **Ramo `energia`:** criado a partir do 808157f, **sem commit**. Contém:
  - o balanço global de energia (linha 45);
  - o contorno periódico e o topo nominal (linha 46);
  - os scripts novos em `ternario/` e `energia/`.
- Fazer commit só com o pedido do usuário, e confirmar antes de qualquer push.
- **Tag `v1-binario-3d`:** marca no `main` o estado binário de partida. É local, não foi enviada.
- **`main` intocado.** O eutético fica só no ramo `eutetico`. O código 2D não é alterado.
- **Compatibilidade:** sem a linha 44 no `entrada.dat`, o código é idêntico bit a bit ao `main`, na CPU e na GPU.

## Ambiente (WSL Ubuntu, usuário `ileaohpc`)

- **Pasta de trabalho:** `~/pf_ter`, com os executáveis `pf_omp` e `pf_gpu`, os runs e os scripts.
- **Scripts:** `sync.sh` copia os `*.sh` de `ternario/` para lá, já sem CR.
- **Compilar:**
  - `bash ~/pf_ter/build_test.sh omp|gpu` gera os binários do ramo `ternario`;
  - `bash ~/pf_ter/build_per.sh omp|gpu` compila o fonte atual em `~/pf_per`. Os runs periódicos usam `PF_BIN=~/pf_per`.
- **Rodar:** `bash ~/pf_ter/roda.sh <pasta> <entrada> omp|gpu [threads]`.
- **GPU:** precisa de `gpu_env.sh`, senão cai na CPU sem avisar. Conferir no log a linha `GPU offload ENABLED`.
- **Acompanhar e copiar:** `bash ~/pf_ter/progresso.sh <runs…>` mostra o andamento. `bash ~/pf_ter/copia.sh <runs…>` copia para `C:\Users\ileao\pf_resultados\ternario\`.
- **Não rodar `sync.sh` enquanto `slab_per.sh` ou `dir3p.sh` estiverem rodando.** O bash lê o `cadeia.sh` aos poucos durante a execução. As versões do repositório (`roda.sh`, `cadeia.sh`, `copia.sh`) já usam `PF_REPO`, `PF_WORK` e `PF_RES` para o Mac (ver `mac/LEIAME.md`), com os padrões do WSL.
- **Cuidado com o Git Bash:** ele expande `$var` dentro de `wsl -- bash -lc '...'`. Usar scripts em arquivo.

## Runs

**Configuração:**
- Ṫ = 20 K/s, G = 10⁵ K/m, V = 0,2 mm/s;
- continuação em trechos de 100 ms com `cadeia.sh`;
- o histórico de t, z e T0 de cada trecho fica em `<run>/cadeia.log`.

**Andamento:**

| Run | Estado |
|---|---|
| `dir_slab` (fatia, CPU) | **Terminado até 0,95 s**, trechos c1 a c8. A ponta reacelera até 0,17–0,18 mm/s |
| `dir_3d` (GPU) | **Terminado até 0,95 s**, trechos c1 a c8. A ponta está a 0,13–0,15 mm/s, e cabe uma célula só (15 µm) |
| `dir_slab_per` (fatia 600×6×400, periódica, CPU 12 threads) | Lançado às 12h50 de 21/11 (`slab_per.sh`): 0,15 s e depois 8 trechos. Estimativa: ~13 min por saída |
| `dir3p` (3D 200×200×320, periódico, GPU) | Lançado às 12h58 de 21/11 (`dir3p.sh`): 3 trechos de 0,1 s, ~16 h cada. Parte do ladrilho 2×2 do fim do c8. t real = 0,85 s + t do log |

**Para continuar mais:** rodar de novo `bash cadeia.sh ~/pf_ter/<run> <omp|gpu> <threads> <n> 0.1`. O script retoma do último trecho registrado no log.

**Figuras já feitas** (em `pf_resultados\ternario\`):
- `historia_slab.png`, `historia_3d.png`;
- `dir_slab_c4.png`, `dir_slab_c8.png`;
- `dir_3d_c3_ponta.png`, `dir_3d_c4_ponta.png` e os mapas `*_frente.png`.

## Próximos passos

1. **Feito em 21/11:** figuras do 3D até 0,95 s; contorno periódico e topo nominal implementados e verificados (README, seção "Correções de contorno").
2. **Acompanhar `dir_slab_per` e `dir3p`:**
   - `copia.sh`, depois `historia.py`, `fig_slab.py`, `cortaponta.py` e `alt3d.py`;
   - contar células com `conexo.py` e medir o espaçamento.
3. **Se o `dir3p` mostrar competição entre as quatro células:** estender a cadeia com `bash dir3p.sh <n>`. O script retoma do log.
4. **Dados a confirmar:**
   - D_l,Nb = 2·10⁻⁹ m²/s é um valor assumido;
   - a liquidus aditiva fica 10–15 K mais quente que o Scheil do TCMP2 depois de f_s ≈ 0,5;
   - o Al3Nb não é modelado.
5. **Limite do modelo:** super-resfriamento local acima de ~4 K faz o mush com φ ≈ 0,5 invadir o líquido. Não aconteceu nestes runs, porque o super-resfriamento da frente ficou abaixo de ~1 K.

## Pendências fora deste ramo

- **Artigo 2D × 3D:** falta o texto dos auxílios dos coautores da UFF (placeholder). A frase de IA está truncada em relação ao padrão Elsevier. A escolha é do usuário.
- **Aguardando decisão do usuário:** karma3d (tensor Γ e β dos dois lados) e eutetico2d (lamelas).
