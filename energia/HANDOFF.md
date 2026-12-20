# Passagem: equação da energia (ramo `energia`), atualizado em 21/11/2026, 16h50

O modelo, a entrada e os resultados estão no [README.md](README.md). O ternário tem o próprio [HANDOFF](../ternario/HANDOFF.md).

## Pedido do usuário

> "Implemente agora a solução da equação da energia para os modelos 2D e 3D, compare-os para os mesmos tempos."

Decisões do usuário:
- **balanço global** ("ficamos com 1 balanço global"), sem campo T(x, t);
- trabalho no **ramo novo `energia`**;
- a energia tem **prioridade**: o 3D ternário foi pausado para liberar a GPU.

## Estado do repositório

- **Commit `84f9b3e`** no ramo `energia`, sem push. Contém:
  - o balanço de energia no 2D e no 3D, com a opção da onda relativística;
  - o contorno periódico do ternário;
  - o kit do Mac (`mac/`);
  - as entradas `.dat`, que o `*.dat` do `.gitignore` excluía; foram incluídas com `git add -f`.
- **Ainda sem commit:**
  - `casos2D/casoE`: opção de ruído de média zero (linha depois da linha da energia);
  - `energia/comp2d3d/*.dat`, `comp2d.sh`, `comp3d.sh`, `README.md` e este HANDOFF;
  - `ternario/compara_varredura.py`, `perfil*.sh` e `teste_varredura.sh`.
- **Regras:**
  - commit só quando o usuário pedir, e confirmar antes de qualquer push;
  - o `main` e o 2D original (`Visual Studio 2022\Projects\PhaseFieldAlCu`) não são alterados.

## O que está feito

1. **Balanço global** no 3D (`source/principal.f90`, função `media_h`) e no 2D (`casoE`).
2. **Opção relativística** (`energia = 2`, τ). Demonstração: com τ físico, o resultado é idêntico a Fourier (README, seção 1).
3. **2D 1200×800 com e sem energia,** nos mesmos tempos (README, seção 2). Com energia, T sobe para ~926 K e o crescimento fica limitado pela extração de calor. Achado: T fica 5,6 K acima da liquidus por causa do ruído de média positiva.
4. **Ruído de média zero no 2D (`casoE`)** e semente fixa.

## Em andamento (21/11/2026, ~16h50)

| Run | Onde | Estado |
|---|---|---|
| `~/pf_en/comp/2d_en`, `2d_sem` | CPU | **terminados** |
| `~/pf_en/comp/3d_en`, `3d_sem` | GPU | **terminados** (19h42 e 21h35); resultados no README. `dir3p` retomado às 21h36 (trecho c2) |

**Quando terminarem:**
1. Copiar `energia.txt` e as saídas para `C:\Users\ileao\pf_resultados\energia\comp\`. Atenção: o `pf2d` grava em `./output/` só depois da recompilação de 21/11, e os runs `comp` já usam essa versão.
2. Fazer a figura 2D × 3D:
   - T(t) e ⟨h⟩(t) dos quatro casos;
   - morfologia aos 15, 45 e 75 ms (2D: mapa de Cu; 3D: corte central e altura da frente).
3. Verificar o que se espera: com ruído de média zero, T deve ficar perto da liquidus, e não ~6 K acima.

**Depois:** retomar o ternário com `bash ~/pf_ter/dir3p.sh 3` (`setsid nohup … &`). O `cadeia.sh` continua da última saída do `dir3p_c1`.

## Próximos passos possíveis

- **Tempos mais longos,** de alguns décimos de segundo. Com a extração limitando o crescimento, 75 ms mostra pouca evolução.
- **Domínio mais alto ou mais largo** no 3D. O 3D da comparação tem só 15 µm de lado.
- **Campo T(x, t)** com ADI (Douglas–Gunn, Thomas em lote), só se for preciso, por exemplo para o Atomizer.
- **Aceleração do 3D** (ver o HANDOFF do ternário, seção "Desempenho"): uma varredura com `ajuste` dobrado, precisão mista e soluto semi-implícito.
