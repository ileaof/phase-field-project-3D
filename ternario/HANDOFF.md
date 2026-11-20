# Passagem: ramo `ternario` (atualizado em 20/11/2026, 19h50)

Este arquivo descreve o estado atual e o que falta fazer. O modelo, os dados e o uso estão no [README.md](README.md).

## Estado do repositório

- **Ramo `ternario`:** criado a partir do `main`. Tudo **ainda não commitado**: fontes alteradas, `source/ternario.f90`, `ter_part.inc`, `ter_body.inc` e a pasta `ternario/`. Fazer commit só com o pedido do usuário, e confirmar antes de qualquer push.
- **Tag `v1-binario-3d`:** marca no `main` o estado binário de partida. É local, não foi enviada.
- **`main` intocado.** O eutético fica só no ramo `eutetico`. O código 2D não é alterado.
- **Compatibilidade:** sem a linha 44 no `entrada.dat`, o código é idêntico bit a bit ao `main`, na CPU e na GPU.

## Ambiente (WSL Ubuntu, usuário `ileaohpc`)

- **Pasta de trabalho:** `~/pf_ter`, com os executáveis `pf_omp` e `pf_gpu`, os runs e os scripts.
- **Scripts:** `sync.sh` copia os `*.sh` de `ternario/` para lá, já sem CR.
- **Compilar:** `bash ~/pf_ter/build_test.sh omp|gpu`.
- **Rodar:** `bash ~/pf_ter/roda.sh <pasta> <entrada> omp|gpu [threads]`.
- **GPU:** precisa de `gpu_env.sh`, senão cai na CPU sem avisar. Conferir no log a linha `GPU offload ENABLED`.
- **Acompanhar e copiar:** `bash ~/pf_ter/progresso.sh <runs…>` mostra o andamento. `bash ~/pf_ter/copia.sh <runs…>` copia para `C:\Users\ileao\pf_resultados\ternario\`.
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
| `dir_3d` (GPU) | Trechos c1 a c4 prontos (0,55 s). A continuação c5 a c8 começou às 17h20 de 20/11 e termina por volta de 9h de 21/11 |

**Para continuar mais:** rodar de novo `bash cadeia.sh ~/pf_ter/<run> <omp|gpu> <threads> <n> 0.1`. O script retoma do último trecho registrado no log.

**Figuras já feitas** (em `pf_resultados\ternario\`):
- `historia_slab.png`, `historia_3d.png`;
- `dir_slab_c4.png`, `dir_slab_c8.png`;
- `dir_3d_c3_ponta.png`, `dir_3d_c4_ponta.png` e os mapas `*_frente.png`.

## Próximos passos

1. **Quando o 3D c8 terminar:**
   - `copia.sh dir_3d dir_3d_c5 … dir_3d_c8`;
   - `historia.py` para o 3D;
   - `cortaponta.py` e `alt3d.py` no trecho final.
2. **Correções propostas, aguardando aprovação do usuário.** Fazer as duas como opção só do ternário, para o binário continuar idêntico ao `main`:
   - **topo na composição nominal x0** ao deslocar o referencial, em `ler_restart` (`entrada.f90`). Hoje o topo recebe o último plano, e isso enriquece o líquido;
   - **contorno periódico em x e y:** células fantasmas vindas do lado oposto, sem zerar fluxos laterais em `ter_body.inc` e sem a cópia de duas camadas da fase.
3. **Depois das correções:** uma fatia mais larga (~60–90 µm) e, se der certo, um 3D mais largo.
4. **Dados a confirmar:**
   - D_l,Nb = 2·10⁻⁹ m²/s é um valor assumido;
   - a liquidus aditiva fica 10–15 K mais quente que o Scheil do TCMP2 depois de f_s ≈ 0,5;
   - o Al3Nb não é modelado.
5. **Limite do modelo:** super-resfriamento local acima de ~4 K faz o mush com φ ≈ 0,5 invadir o líquido. Não aconteceu nestes runs, porque o super-resfriamento da frente ficou abaixo de ~1 K.

## Pendências fora deste ramo

- **Artigo 2D × 3D:** falta o texto dos auxílios dos coautores da UFF (placeholder). A frase de IA está truncada em relação ao padrão Elsevier. A escolha é do usuário.
- **Aguardando decisão do usuário:** karma3d (tensor Γ e β dos dois lados) e eutetico2d (lamelas).
