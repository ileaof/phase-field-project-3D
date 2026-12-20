# HANDOFF — 2D binário Al-Cu: aceleração (e, depois, escoamento)

Última atualização: 2026-11-27.

## Objetivo e ordem de trabalho (definida pelo usuário)

1. **Primeiro**, um algoritmo mais rápido para a solução 2D binária.
2. **Depois**, implementar o escoamento de fluido no 2D: binário e ternário.
3. **Se der certo**, copiar para o 3D.

Motivo: o 3D é caro demais para o hardware disponível (RTX 4050 laptop, limitada em FP64). O 3D com escoamento não roda nele.

## Regras

- O código 2D original **não é alterado**: `Documentos\Visual Studio 2022\Projects\PhaseFieldAlCu`. Antes de alterar, cria-se uma cópia (pedido explícito do usuário).
- Mudanças de **modelo** (física) só com aprovação. Mudanças de **esquema numérico** são documentadas e validadas contra o original.
- Não apagar resultados. Commit/push só quando o usuário pedir.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `casos2D/escoamento_bin/source/` | cópia **inalterada** do original (`source\*.f90`); `entrada.dat` ao lado |
| `casos2D/escoamento_bin/source_rapido/` | **etapa A**: mesmas contas, mais baratas, serial |
| `casos2D/escoamento_bin/source_par/` | **etapa B**: Jacobi + OpenMP |
| `casos2D/escoamento_bin/bench/` | scripts de compilação, medição e validação |
| `casos2D/escoamento_ter/` | cópia inalterada do `casos2D/casoT` (ternário 2D); só o `build.sh` aponta para cá (`~/pf_esc_ter`). Ainda não mexido |
| WSL `~/pf_esc_bin/` | executáveis (`ref.x`, `rapA.x`, `rapA3.x`, `par.x`) e runs de teste |

O original binário **não** tem as mudanças do caso F (h quíntico, ruído de média zero, bloco TX desligado). As cópias partem do original puro. Se o usuário quiser partir do caso F, basta outra cópia a partir de `casos2D/casoF/source`.

## O que se descobriu no código original

1. **`call temperatura` é custo sem efeito.**
   - A fase e a saída usam só a temperatura uniforme `TP = T0 − 19,84·t`.
   - `TOLD`/`TNEW` não entram em φ nem em c. A rotina ainda usa `TP` escalar no lugar de `TOLD(i,j)`, e com `D` térmico o passo seria instável.
   - O teste de "equilíbrio local" em `principal.f90` também só escreve `TNEW`.
2. **A fase é atualizada no lugar (Gauss-Seidel).**
   - Dentro do laço há `phase_field_old(i,j) = phase_field_new(i,j)`, então vizinhos já atualizados entram no cálculo.
   - O resultado depende da ordem de varredura e o laço não paraleliza nem vetoriza.
3. **A fase avança duas vezes por passo.**
   - `Do N=1,2` aplica a equação de fase duas vezes por Δt, uma com cada `TETA_0(:,:,N)`; as duas orientações são iguais (`Teta0_inic = 0`).
   - Efeito: a fase avança 2·Δt para cada Δt de soluto. **Mantido**, porque mexer nisso muda o modelo.
4. **O bloco `TX` é código morto.**
   - `TX` só é usado no próprio teste `IF(ABS(phase_field_old(0.30*nx+TX, 0.30*ny+TX))>1e-6) TX=TX+20`, executado em cada célula.
   - Quando a fase chega no ponto, `TX` cresce sem parar e o índice sai do array; no caso F isso "estourava o array".
5. **O ruído da concentração é sorteado e não é usado.**
   - `call random(ran)` e `ruidos` são calculados, mas `c_new` não soma `ruidos`.
6. **Saída e interpolação de Δt.**
   - `DELTA_T` é sobrescrito em `entrada.f90` por dx²/(5·D_liq) = 1,5e-6 s; o valor do `entrada.dat` é ignorado.
   - O formato `e14.7` grava `0.3944590-100` (sem o `E`) quando o expoente tem 3 dígitos; o `compara.py` corrige isso.
   - No Linux, o nome do arquivo de saída sai como `.\output\<espaços>saida_...dat` (arquivo oculto no diretório do run).
7. **`random` é extensão Intel.**
   - No gfortran o build troca por `random_number` e fixa a semente (só na cópia de compilação).

**Armadilha do Fortran.** Os nomes não distinguem maiúsculas. Variáveis locais `c0`, `s0` colidiam com `C0` (concentração inicial, no módulo) e `eE` com `EE`. Usar `use variaveis, only: ...` e nomes distintos.

## Etapa A — `source_rapido/` (resultado idêntico)

- **Anisotropia sem `atan/sin/cos`.** Com θ = atan(gy/(gx+small)) e ANI = 4:
  - cos 4θ = (gx⁴ − 6gx²gy² + gy⁴)/r⁴
  - sin 4θ = 4·gx·gy·(gx² − gy²)/r⁴
  - cos/sin(4(θ − θ0)) pelas fórmulas de soma, com cos/sin(4θ0) tabelados uma vez. Para ANI ≠ 4, volta à trigonometria.
- **Soluto.**
  - h, CL, G0 = (1−h)CL(1−CL) + h·CS(1−CS) e μ = log(CL/(1−CL)) calculados uma vez por célula; antes eram 5 h e 10 logs por célula.
  - As médias harmônicas nas faces são calculadas uma vez (cada face serve 2 células).
  - O D da célula central sai como fator comum: 2/(1/(Da) + 1/(Db)) = D·2/(1/a + 1/b).
- **`call temperatura` retirado**, e o `write` da fase passou de todo passo para cada 100 passos.
- **Mantidos**: a atualização no lugar, as duas passadas, o bloco TX e a mesma sequência de números aleatórios, para comparar bit a bit.

## Etapa B — `source_par/` (mudança de esquema numérico, mesmo modelo)

- **Jacobi**: cada passada calcula φ novo só a partir de φ velho. As duas passadas por passo foram mantidas.
- **Ruído**: `hash01(i,j,N,it,salt)`, o mesmo hash sem estado do 3D (`pseudo_random`, fmix64). Uniforme em [0,1), como o `random` original (média positiva). Determinístico e independente do número de threads.
- **Retirados**: bloco TX, `DPP`, o ruído não usado do soluto e o teste de equilíbrio local (`TNEW`).
- **OpenMP**:
  - `parallel do` sobre j com `schedule(dynamic,8)`; ajudou com os núcleos P/E.
  - Os kernels são funções `pure` com variáveis locais. As globais escalares do módulo `variaveis` não são escritas dentro dos laços.

## Medições (WSL, gfortran 11.4, i7-13650HX 10C/20T, com as cadeias 2D/3D rodando ao mesmo tempo)

Malha 1200×800, 1000 passos (`bench/roda.sh`):

| Versão | Tempo | Ganho | Comparação com o original |
|---|---|---|---|
| original (`-O2`) | 230 s | 1× | — |
| etapa A `-O2` | 202 s | 1,14× | idêntico (max \|Δφ\| = max \|Δc\| = 0 nos 7 dígitos) |
| etapa A `-O3` | 169 s | 1,36× | idêntico |
| etapa B, 1 thread `-O3` | 130 s | 1,8× | frente média 2,807 µm × 2,821 µm (ruído diferente) |
| etapa B, 8 threads (dinâmico) | ~37 s | ~6× | igual ao de 1 thread (determinístico) |
| etapa B, 12 threads | ~36 s | ~6× | satura em ~8 threads (memória e/ou núcleos E) |

Os valores de 4, 8 e 12 threads vieram de 300 passos, com ~2 s de escrita da saída.

**Perfil (gprof, etapa A).** `equacao_campo_fase` com `face` = 85% do tempo. O soluto dá 12%. O `random_number` custa ~4 ns por chamada (desprezível).

Para comparar: um run de 75 ms (~50 mil passos) em 1200×800 leva **~3,2 h no original** e **~30 min na etapa B**.

## Validação física — resultado (2026-11-27)

Tempos: original 373 s (1 thread) e etapa B 65 s (4 threads). Figuras em `C:\Users\ileao\pf_resultados\escoamento_bin\valida_15ms_{frente,Cu}.png`.

| t (ms) | ponta orig. | ponta par. | média orig. | média par. |
|---|---|---|---|---|
| 1,5 | 3,00 | 3,00 | 2,83 | 2,81 |
| 6,0 | 6,30 | 6,30 | 5,63 | 5,58 |
| 10,5 | 9,00 | 9,30 | 7,66 | 7,55 |
| 13,5 | 11,25 | 11,55 | 8,93 | 8,74 |

- **Morfologia igual**: frente plana ondulada e a mesma camada de Cu à frente da interface.
- **Ponta**: idêntica até ~8 ms. Depois oscila ±0,3 µm (2 células), com ondulações em posições diferentes por causa do ruído.
- **Altura média**: a paralela fica sistematicamente ~2% abaixo (−0,19 µm em 13,5 ms). O Cu máximo no líquido também fica ~0,05 mol% abaixo.
- **Causa provável**: a atualização no lugar (Gauss-Seidel) do original usa vizinhos já avançados e acelera um pouco a frente. Para separar esse efeito do ruído, rodar a paralela com outras sementes (outro `salt`) e ver se o desvio de 2% fica fora da dispersão.
- O run do original lançado com `( ... &)` dentro de `wsl bash -c` morreu quando a sessão do WSL fechou. Rodar como tarefa em primeiro plano ou com `setsid nohup`.

## Auditoria do 2D original (2026-11-28)

As contas do código foram refeitas com o `entrada.dat` original no script `audita2d.py`, que ficou no scratchpad da sessão. A tabela traz os números.

| # | Onde | Problema | Efeito |
|---|---|---|---|
| 1 | ruído da fase | `ran·AAA·16φ²(1−φ)²` com `ran` em [0,1): média positiva, +0,015 por varredura em φ = 0,5. A força termodinâmica M0·Δt·GG nesse ponto é ~0,006 (918 K). | o ruído empurra a frente |
| 2 | `T0 = 922 K` | a liquidus do código é Tm − Me·C0 = 920,76 K (o comentário diz 921,6). O líquido só passa abaixo da liquidus aos ~62 ms (19,84 K/s). | a frente cresce com o líquido acima da liquidus |
| 3 | `ajuste = 2` | σ efetivo = ajuste·σ = 0,186 J/m² (o `entrada.dat` tem 0,093). O M0 também é multiplicado por `ajuste`. | Γ dobra |
| 4 | `Do N=1,2` | 2 atualizações de fase por Δt, com a mesma orientação | mobilidade 2× (4× com o `ajuste`) |
| 5 | `TP = T0 − 19,84·t` fixo no código | T uniforme, G = 0 | não é o regime direcional do experimento (G ≈ 3294 K/m, VL ≈ 1 mm/s no Al-3Cu-5Nb) |
| 6 | `auxiliar` | as pontas do trapézio estão fixas (54,39 e 234,07). As corretas seriam ~13–18 e ~78–105. | M0 ~1,5% menor (desprezível) |
| 7 | `temperatura`, equilíbrio local, `TX` | código morto | nenhum |
| 8 | estabilidade | M0·E0²·Δt/dx² = 0,008 | ok |

**Teste decisivo.** O original foi rodado com AAA = 0 (`bench/valida_semruido.sh`, em `~/pf_esc_bin/val_ref_AAA0`, 300×400, 15 ms). **Sem ruído, o sólido inicial derrete por completo**:

| Passo | φ máximo |
|---|---|
| 1000 | 0,126 |
| 2000 | 1e-4 |
| 4000 | 5e-14 |

Com ruído, a frente sobe de 2,8 para 8,9 µm no mesmo intervalo. **O crescimento no 2D original (e nas dendritas do paper binário) é sustentado pelo ruído de média positiva**, porque o líquido começa acima da liquidus. No ternário dend5, com ruído de média zero e T0 = T_L − 3 K, a frente plana e lenta é o comportamento físico.

Correções possíveis (mudança de modelo, só com aprovação do usuário e só nas cópias):
- ruído de média zero;
- T0 abaixo da liquidus, ou G e V do experimento (temperatura congelada T = T0 + G(z − Vt));
- `ajuste = 1`;
- 1 varredura por passo.

## Etapa C — `source_fis/`: correções de física (aprovadas pelo usuário em 2026-11-28, "Prossiga")

A etapa C é uma cópia da `source_par`. A `source_par` continua sendo a referência numérica.

**Linha opcional no fim do `entrada.dat`:** `gradT (K/m)  velT (m/s)  varreduras  ruido`. Sem essa linha, o código se comporta como o original.

**O que mudou:**
- **Temperatura congelada.** T(y,t) = T0 + gradT·(y + yoff − velT·t), calculada por linha j na fase. A saída grava o T local. Com gradiente ligado, `TP` vale a liquidus e serve só para o M0 em `auxiliar`.
- **Ruído de média zero** (`2·ran − 1`) com `ruido = 1`.
- **Varreduras da fase por passo** configuráveis (`nvarr`; o original usa 2).
- **`ajuste = 1`** no `entrada_fis*.dat`: σ = 0,093 J/m² e o M0 da interface fina.
- **h(φ) quíntico**, φ³(10 − 15φ + 6φ²), na fase e no soluto.
  - Sem ele, o líquido super-resfriado de 3 K ficou instável (run `fis2`). Uma "fase" com φ ≈ 0,3 avançou a ~1,5 mm/s e se quebrou em gotas: espuma, não dendritas.
  - Com o h cúbico e `ajuste = 1`, a barreira W0 cai pela metade e o limite de estabilidade (~0,7 K) baixa ainda mais.
- **Referencial móvel.** A cada 100 passos acha a linha mais alta com φ > 0,5. Se ela passar de 60% de ny, o domínio desce até deixá-la em 40%; o topo recebe líquido (φ = 0, c = C0) e `yoff` acumula o deslocamento. O log registra cada deslocamento.
- **Caminho da saída:** `output/` (Linux).

**Runs** (`bench/roda_fis.sh <nome> [threads]`, com `ENTRADA=<arquivo>`; saídas em `~/pf_esc_bin/<nome>`). Todos usam 1200×800 (180×120 µm), 8 threads, G = 9170 K/m e V = 1,19 mm/s, que são o G e o VL do experimento Al-3Cu-0,5Mg em P = 10 mm. A liga é a binária do código original (C0 = 0,0196, liquidus 920,76 K).

| Run | Entrada | Configuração | Resultado |
|---|---|---|---|
| `fis1` | `entrada_fis.dat` | frente partindo da liquidus (T0 = 920,75 K), 30 ms, h cúbico | A frente fica na base: em 30 ms o super-resfriamento é só ~0,3 K (G·V = 10,9 K/s). **É o comportamento físico.** |
| `fis2` | `entrada_fis2.dat` | frente em T_L − 3 K (T0 = 917,76), 0,2 s, h cúbico, referencial móvel | líquido instável (ver acima). 2689 s de cálculo |
| `fis3` | `entrada_fis2.dat` | igual ao `fis2`, com h quíntico | **físico.** Líquido estável. A frente plana sobe de 2,2 para 11 µm (média) e se desestabiliza sozinha em células a ~100 ms, com espaçamento inicial de ~9–10 µm (a mesma escala das células do 3D ternário). Ponta em 26 µm aos 200 ms, acelerando (0,19 mm/s, ainda abaixo de V). 3384 s de cálculo |
| `fis4` | `entrada_fis3.dat` | igual ao `fis3`, até 1,0 s, saída a cada 20 ms | 11 907 s (3,3 h, 8 threads). As células viram **dendritas colunares com braços secundários**; a competição elimina as menores e restam **3 troncos em 180 µm (λ1 ≈ 55–60 µm)**, dentro da faixa experimental 13–128 µm. Referencial móvel deslocou 17 vezes (yoff = 410 µm). Ponta em 474 µm em 1,0 s; velocidade da ponta 0,53 mm/s (450 ms) → 0,73 mm/s (1,0 s), **ainda acelerando para V = 1,19 mm/s**; atraso da ponta em relação à isoterma liquidus ≈ 1,05 mm (≈ 9,6 K) e ainda crescendo → não é regime permanente. Figuras: `pf_resultados/escoamento_bin/fis4_{frente,Cu}.png`. Com só 3 troncos, λ1 é limitado pela largura do domínio. |

**Estimativas para G = 9170 K/m e V = 1,19 mm/s:**
- D/V ≈ 2,5 µm;
- raio da ponta ~3 µm (KGT), ou seja ~20 dx: bem resolvido;
- λ1 de Hunt/Kurz–Fisher ~150 µm. O domínio de 180 µm só cabe 1 a 2 troncos; para comparar com o experimento é preciso alargar (GPU).

**Desempenho:** ~20 ms por passo com 8 threads em 1200×800, ou seja ~45 min para 0,2 s.

**Figuras** (`bench/fig_fis.py <run> <prefixo> NX NY T0`): mapas de Cu e ponta × isoterma liquidus, já corrigidos pelo `yoff`. Ficam em `C:\Users\ileao\pf_resultados\escoamento_bin\`.

## Etapa D — `source_gpu/`: GPU (OpenMP target, nvfortran) — 2026-11-30

Cópia da `source_fis` (mesmo modelo, mesma entrada, mesma saída). Só a fase, o soluto e o `principal` mudaram.

- **Campos residentes na GPU** (`target enter data` uma vez); voltam ao host só para gravar a saída.
- **Referencial móvel na GPU** (busca da frente por redução `max`, deslocamento com áreas de trabalho).
- **Parâmetros como variáveis locais** nos kernels; funções `face`/`hash01` com `declare target` e tudo por argumento.
- **ε e ε' por nó** (`EP`, `EPL`): as "faces" E/W/N/S do esquema original são os nós vizinhos; calcular uma vez por nó em vez de 4 vezes (mesmas operações → mesmo resultado).
- **Menos divisões**: média harmônica 2ab/(a+b) (1 divisão em vez de 3) e 1/r⁴ uma vez na anisotropia.
- `TETA_0` tem de ser uniforme (todas as entradas são); o código para se não for.
- `*.f90.bitident`: versão antes da redução de divisões (idêntica bit a bit à CPU); guardadas como referência, não são compiladas.
- **Variante FP32 da fase** (`equacao_campo_fase32.f90`, `PREC=32`):
  - φ e c continuam em FP64. O incremento é calculado em FP32 e somado em FP64 (forma de incremento, algebricamente igual ao original, sem o cancelamento de φ/MdT).
  - Na anisotropia, `small` = 1e-6 1/m (em FP32 o 1e-23 daria 0/0 no líquido).
  - O soluto continua todo em FP64 (conservação).
  - Motivo: a RTX 4050 laptop faz FP32 ~64× mais rápido que FP64.

**Compilar e rodar** (WSL):
```bash
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
bash $B/bench/build_gpu.sh gpu ~/pf_esc_bin/gpu.x            # FP64
PREC=32 bash $B/bench/build_gpu.sh gpu ~/pf_esc_bin/gpu32.x  # fase em FP32
bash $B/bench/build_gpu.sh cpu ~/pf_esc_bin/gpucpu.x         # mesmas diretivas na CPU (gfortran)
source /mnt/c/Users/ileao/OneDrive/Documentos/phasefield/ternario/gpu_env.sh   # antes de rodar
```
Testes: `bench/teste_gpu.sh` (2000 passos, CPU × GPU), `bench/compara_gpu.py`, `bench/valida_gpu.sh` (fis3 completo), `bench/compara_fis_gpu.py`.

**Validação.**
- 2000 passos (1200×800, entrada do fis4): GPU FP64 = CPU `source_fis` em todos os dígitos gravados (max |Δφ| ~ 1e-309, |Δc| = 0). FP32: |Δφ| ≈ 3,5e-6, |Δc| ≈ 1e-7, sem crescer.
- fis3 completo (0,2 s, 133 220 passos): ponta, altura média, desvio da altura e espaçamento dominante coincidem nas três versões (FP32 difere em ≤ 0,02 µm na ponta); mapas de Cu iguais célula a célula. Figura: `C:\Users\ileao\pf_resultados\escoamento_bin\valida_gpu_fis3.png`.

| fis3 (0,2 s, 1200×800) | Tempo | ms/passo | Ganho |
|---|---|---|---|
| CPU `source_fis`, 8 threads | 3384 s | 25,4 | 1× |
| GPU FP64 | 752 s | 5,6 | 4,5× |
| GPU, fase FP32 | 383 s | 2,9 | 8,8× |

Na GPU FP32 o soluto (FP64) passa a ser o maior custo (1,6 de 2,9 ms/passo). O fis4 (1,0 s) cairia de 3,3 h para ~25 min.

## Etapa E — `source_esc/`: escoamento termossolutal (Stokes–Brinkman) — 2026-11-30

Formulação, decisões do usuário e testes: `FORMULACAO_ESCOAMENTO.md` (seções 8 e 9). Resumo:
- **Modelo:** Stokes–Brinkman transiente com Euler implícito, Δt_f = N·Δt e inércia convectiva desprezada.
  - Amortecimento −νHφ²**q**/W², com H = 60 e W = 1,66 µm (largura medida no código).
  - Empuxo −[β_T ΔT + β_C Δw]**g**, com β_T = 1,17·10⁻⁴ e β_Cu = −0,90 por fração mássica.
  - Advecção conservativa de c_l.
- **Solver:** malha MAC; pressão do empuxo p_b separada (o campo hidrostático dá **q** = 0 exatamente); projeção incremental; CG com multigrid (7–15 iterações).
- **Código:** módulo `source_esc/escoamento.f90`; acoplamento em `principal.f90` (`atualiza_escoamento`), `concentracao_soluto.f90` (advecção) e `saida.f90` (colunas U, V).
- **Entrada:** linha opcional no fim do `entrada.dat`: `liga N gx gy beta_T beta_C H W nu`. Sem ela, o resultado é idêntico ao `source_gpu`.
- **Testes isolados** (`testes_esc/`):
  - fendas térmica e solutal: 0,48 % contra a solução analítica, com os sinais certos;
  - estratificação: |**q**| ~ 10⁻¹⁹;
  - calibração de H pela posição da parede efetiva.

**Compilar e rodar:**
```bash
SRC=source_esc PREC=32 bash $B/bench/build_gpu.sh gpu ~/pf_esc_bin/esc32.x
bash $B/bench/roda_esc.sh <nome> <N> [gx] [gy] [stoptime]   # entrada do fis3 + linha do escoamento
python3 $B/bench/fig_esc.py <png> <run_sem_escoamento> <run1> ...   # Cu + vetores, conservação
```

**Primeiro run acoplado, `esc_h100`.** Configuração: fis3 (Al-1,96Cu, G = 9170 K/m, V = 1,19 mm/s, 1200 × 800, 0,2 s), direcional horizontal (**g** = (−9,81; 0)), N = 100.
- **Tempo:** 31 min, 14 ms/passo (escoamento ~7 ms/passo).
- **Conservação:** Cu médio igual ao do run sem escoamento em 6 dígitos. A deriva de +0,95 % vem do contorno do campo de fase.
- **Circulação coerente:**
  - a camada densa rica em Cu, acima das células, escoa no sentido de **g** a ~10 µm/s;
  - o líquido leve de cima volta (+x);
  - entre as células, ~0,1 µm/s;
  - fluxo líquido numa seção ~10⁻¹⁸.
- **Efeito na frente em 0,2 s:** pequeno (ponta +0,08 µm). Numa cavidade fechada de 180 µm, a convecção natural é fraca, porque a velocidade cresce com L².
- **Figuras:** `pf_resultados\escoamento_bin\esc_h100.png` e `esc_h100_frente.png`.

## Validação física (como rodar)

- `bench/valida.sh`: 300×400 (45×60 µm), 15 ms, saída a cada 1000 passos.
- O original está em `~/pf_esc_bin/val_ref` (1 thread, ~5 min). A versão paralela, em `~/pf_esc_bin/val_par` (4 threads, 65 s).
- Comparar com `fig_valida.py`: ponta e altura média × t, Cu máximo no líquido e mapas de Cu a 5, 10 e 15 ms.

```bash
cd ~/pf_esc_bin && python3 /mnt/c/.../casos2D/escoamento_bin/bench/fig_valida.py val_ref val_par <prefixo_png>
```

**Critério**: a frente (ponta e média) e a morfologia (espaçamento, segregação de Cu) devem ser estatisticamente iguais. Bit a bit não é possível, porque o ruído é outro.

## Como reproduzir

Tudo no WSL, distro `Ubuntu`, usuário `ileaohpc`. Do Git Bash, chamar com `MSYS_NO_PATHCONV=1 wsl -d Ubuntu bash <script>`.

```bash
B=/mnt/c/Users/ileao/OneDrive/Documentos/phasefield/casos2D/escoamento_bin
bash $B/bench/build_ref.sh $B/source ~/pf_esc_bin/ref.x                          # original
FFLAGS='-O3' bash $B/bench/build_ref.sh $B/source_rapido ~/pf_esc_bin/rapA3.x     # etapa A
FFLAGS='-O3 -fopenmp' bash $B/bench/build_ref.sh $B/source_par ~/pf_esc_bin/par.x # etapa B
bash $B/bench/roda.sh ~/pf_esc_bin/par.x nome 1000          # 1200x800, N passos, mede tempo
THREADS='4 8' PASSOS=300 bash $B/bench/teste_par.sh         # compila etapa B, mede e compara
python3 $B/bench/compara.py ~/pf_esc_bin/ref ~/pf_esc_bin/par8
```

`build_ref.sh` copia os `.f90` para um diretório temporário. Só nessa cópia ele troca `random` por `random_number` e insere a semente fixa 12345 após `call entrada`; os arquivos da pasta não mudam.

## Próximos passos

1. **Terminar a validação física** da etapa B (figura acima) e mostrar ao usuário.
2. **Mais velocidade na CPU.**
   - Substituir `cA0/sA0` (2 arrays lidos por célula) por escalares quando `TETA_0` é uniforme.
   - Fundir as cópias old←new com o cálculo, ou trocar ponteiros.
   - Calcular 1/r⁴ uma vez por face. O código está limitado por memória acima de ~8 threads.
3. **GPU — FEITO (etapa D, `source_gpu`).** Plano original:
   - Portar a etapa B para OpenMP target com nvfortran 24.7 (`-mp=gpu -gpu=cc89`), como o 3D (`energia/build.sh`, `source/principal.f90`).
   - 1 milhão de células deve ficar em poucos ms por passo.
   - A GPU está ocupada com a cadeia 3D do ternário (`ternario/cadeia.sh`). Testar só quando ela terminar, ou com testes curtos.
4. **Ganhos de algoritmo além da paralelização** (discutir com o usuário):
   - **Referencial móvel e domínio só perto da frente**: o `casoT` já tem `cadeia2d.sh`.
   - **Δt**: o limite explícito do soluto é dx²/(4·D_liq). O Δt atual, dx²/(5·D_liq), já está a 80% dele; para mais, seria preciso tratar a difusão do soluto de forma semi-implícita (ADI ou multigrid).
   - **Malha adaptativa**: mais trabalho.
5. **Escoamento** (depois da aceleração e com aprovação do modelo):
   - Navier–Stokes no domínio todo, com atrito interfacial que zera u no sólido (Beckermann et al. 1999).
   - Advecção de soluto, e opcionalmente de T.
   - Projeção com Poisson da pressão: multigrid, ou FFT se x for periódico.
   - Primeiro em `escoamento_bin`, depois em `escoamento_ter`.
