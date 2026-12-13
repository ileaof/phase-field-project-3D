# Passagem: ramo `ternario` (atualizado em 21/11/2026, 16h50)

Este arquivo descreve o estado atual e o que falta fazer. O modelo, os dados e o uso estão no [README.md](README.md).

## Estado do repositório

- **Ramo `ternario`:** commit 808157f, sem push.
- **Ramo `energia`:** commit **84f9b3e** (sem push), criado a partir do 808157f. Contém:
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
| `dir3p` (3D 200×200×320, periódico, GPU) | Lançado às 12h58 de 21/11 (`dir3p.sh`): 0,477 s por passo, ~13,3 h por trecho de 0,1 s. **Pausado ~17h de 21/11** depois da saída de 30 ms do c1, para a comparação de energia (decisão do usuário, ver `energia/HANDOFF.md`). **Para retomar:** `setsid nohup bash ~/pf_ter/dir3p.sh 3 > ~/pf_ter/dir3p.out 2>&1 < /dev/null &`. O `cadeia.sh` continua da última saída do c1. t real = 0,85 s + t do log |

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

## Desempenho do 3D (21/11/2026)

**Perfil** (`perfil3.sh`, cópia instrumentada; o repositório não foi alterado), 3D ternário 100×100×160 na GPU:

| Parte | s por passo | Fração |
|---|---|---|
| Fase (2 varreduras) | 0,141 | 68% |
| Soluto (Cu + Nb) | 0,057 | 27% |
| Resto | ~0,01 | ~5% |

**Limites de estabilidade:**
- o Δt = 1 µs é ditado por D_l (dx²/(6D) ≈ 1,25 µs);
- a fase tem M·ε² ≈ 2·10⁻¹⁰ m²/s, e o limite dela seria ~19 µs.

O nsys não registra os kernels no WSL, e o `NVCOMPILER_ACC_TIME` só mostra a movimentação de dados.

**Opções, em ordem de custo:**
1. **Uma varredura com `ajuste` 4 e AAA·√2,** em vez de 2 varreduras com `ajuste` 2. Não muda o código. Ganho esperado: ~1,5×.
2. **nz menor:** 320 → ~240.
3. **Precisão mista:** FP32 na fase e nas tabelas. Ganho esperado: ~3–6× na RTX 4050, que tem FP64 a 1/64.
4. **Soluto semi-implícito (ADI):** Δt passa a ser limitado pela fase. Ganho esperado: ~5–10×.
5. **Anti-aprisionamento e dx maior.** É mudança de modelo; falar com o usuário antes.

**Teste da opção 1** (`teste_varredura.sh`): 48×48×96, periódico, 20 ms, GPU, em `~/pf_per/varr2` e `~/pf_per/varr1`. Comparar com `python compara_varredura.py <varr2> <varr1> <png>`. Ainda não analisado. Só aplicar nos trechos novos se a frente, f_s e os perfis de Cu/Nb coincidirem dentro do ruído.

## Atualização 22/11/2026, manhã

- **`dir_slab_per` terminado** (8 trechos, até 0,95 s). Figuras: `pf_resultados\ternario\slab_per_c8.png` e `historia_slab_per.png`.
  - Primeiro surto de alcance da isoterma: ~0,9 mm/s em ~430 ms.
  - Segundo surto, menor: ~0,33 mm/s em ~850 ms. Ao fim, a ponta volta a ~0,2 mm/s (a velocidade da isoterma).
  - No último trecho: três dendritas com ramos laterais, interface limpa.
- **`dir3p` pausado em 22/11, manhã, por estado pastoso espúrio.** No trecho c2, φ ≈ 0,6 numa coluna de 15–38 µm; a frente subiu a ~1,6 mm/s e encostou no topo (48 µm) aos 45 ms.
  - Causa: o líquido acima da frente estava ~8 K abaixo da liquidus nominal (~937 K, estimativa linear), acima do limite de ~4 K do modelo.
  - Não retomar como está. Refazer a partida com a frente perto da isoterma liquidus (T0 coerente com a altura da frente) ou com sub-resfriamento inicial < 4 K.
- **`fator_fase` (linha 47) validado:** 1 varredura com fator 2 equivale a 2 varreduras (fs 0,0573 × 0,0575 aos 20 ms) e roda 1,57× mais rápido.
- **Decisão do usuário (22/11):** voltar ao 3D que funcionava e manter as **2 varreduras** da fase (não usar `fator_fase`). O `dir3p` fica abandonado.
  - A cadeia original `dir_3d` foi retomada às 07h30: 100×100×320, contorno espelho, 2 varreduras, binário `~/pf_ter/pf_gpu` de 19/11.
  - Os trechos c9 a c11 vão de 0,95 a 1,25 s, ~4 h cada. Log: `~/pf_ter/dir_3d_cont.out`.

## Atualização 22/11/2026, tarde: comparação 2D (casoT) × 3D até 1,05 s

- casoT ganhou reinício com referencial móvel (linha opcional `reinicio K` no entrada.dat,
  `ler_restart2d` em ternario2d.f90) e o script `casos2D/casoT/cadeia2d.sh` (mesmas regras do
  cadeia.sh: trechos de 0,1 s, frente levada a k = 60, T0 corrigido). Run: ~/pf_t2d/t2d_dir + _c1.._c9
  (~12 min por trecho, 1 núcleo).
- Figura: `python compara_cadeia.py <2d> <3d> <png> 0.35 0.65 0.95` → pf_resultados/ternario/compara_cadeia.png
  (cache das medidas em compara_cadeia.csv).
- Resultado: idênticos até ~0,35 s (instabilidade começa em ~90–100 ms nos dois, rugosidade
  cresce igual). Entre 0,35 e 0,45 s o 3D tem o surto pastoso (ponta 21→52 µm, ~38 células
  intermediárias por coluna); o 2D tem um surto mais fraco e mais tarde (pico de 31 aos 0,55 s).
  Depois os dois viram uma célula única por domínio (15 µm), 3D mais larga, avançando a
  ~0,11 mm/s (2D) e ~0,13 mm/s (3D), abaixo da isoterma (0,2 mm/s).
