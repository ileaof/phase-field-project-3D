# Ligas ternárias não diluídas (ramo `ternario`)

Este ramo estende o modelo de campo de fases 3D do ramo `main` (WBM, run6) para ligas ternárias concentradas. O exemplo é a liga Al-3%p Cu-5%p Nb.

- O ramo `main` não foi alterado. A tag `v1-binario-3d` marca o estado binário de partida.
- Sem a linha 44 no `entrada.dat`, o código é **idêntico bit a bit ao `main`**, na CPU e na GPU (ver `teste_binario.sh`).
- Este ramo não tem eutético. O eutético está no ramo `eutetico`.

## Modelo

O solvente é o Al. O soluto 1 (Cu) fica em `conc_soluto_*` e o soluto 2 (Nb) em `conc2_*`. A termodinâmica é a de ligas técnicas multicomponentes, na linha de Eiken, Böttger e Steinbach, *Phys. Rev. E* 73 (2006) 066122.

| Equação | Forma |
|---|---|
| Fase | ∂φ/∂t = M [∇·(ε²∇φ) + A − w g′(φ) + h′(φ) ΔS_v (T_L(c_l,Cu, c_l,Nb) − T)] + ruído |
| Partição KKS | c_i = c_l,i [1 + (k_i(c_l,i) − 1) h(φ)],  c_s,i = k_i(c_l,i) c_l,i |
| Soluto i | ∂c_i/∂t = ∇·[D_l,i (1−h) ∇c_l,i + D_s,i h ∇c_s,i] |
| Temperatura | T(z,t) = T0 − Ṫ t + G z (gradiente congelado; com G = 0 é isotérmica) |
| Mobilidade | 1/M = (ε²/σ)[β ΔS_v + ε/√(2w) Σ_i ζ_i/D_l,i],  ζ_i = ΔS_v m_i (k_i−1) c_i⁰ ∫ h(1−h)/{[(1−h)+h k_i] φ(1−φ)} dφ |

**Por que é "não diluído":** k_i e T_L vêm de tabelas CALPHAD em fração molar e variam com a composição local do líquido. As tabelas do TCMP2 valem até 34 %p Cu. Nada é linearizado em c.

A única linearização é em T, em torno da liquidus local, como no MICRESS. No limite diluído e com a lei de van 't Hoff, a mobilidade recai na expressão binária de `auxiliar.f90`.

## Dados da Al-3Cu-5Nb

Os dados vêm do Thermo-Calc TCMP2 (documento "Transformation Thermodynamics data of AlCuNb", B-MRS 2026). `prep_AlCuNb.py` converte as tabelas para fração molar e gera `ternario.dat`.

- **Composição:** x0 = 0,013447 de Cu e 0,015329 de Nb.
- **Liquidus:** T_L(x0) = 936,58 K.
- **Inclinações:** m_Cu = −351 K e m_Nb = +697 K, por unidade de fração molar.
- **Partição:** k_Cu = 0,120 e k_Nb = 2,19. O Nb se concentra no sólido, porque k > 1.
- **ΔS_v** = ρ_L ΔH / T_L = 9,05·10⁵ J/(m³ K).

**Superfície liquidus.** Ela é a soma de duas seções do TCMP2: T_Cu(x_Cu) a 5 %p Nb e T_Nb(x_Nb) a 3 %p Cu (extrapolação multi-binária). Por isso, no Al puro o modelo dá T_L = 931,0 K, contra 933,47 K reais.

**Pontos descartados.** Os pontos a 9,9 e 11,9 %p Cu ficaram de fora. Neles a "liquidus" sobe, porque o BCC_A2 entra no cálculo; não são pontos da liquidus do FCC.

**Comparação com o Scheil do TCMP2.** O Scheil do modelo coincide com o do TCMP2 até f_s ≈ 0,5 (927 contra 925 K). Depois fica 10–15 K mais quente, por causa da extrapolação aditiva.

**Al3Nb.** O TCMP2 dá o FCC como fase primária a 5 %p Nb, e o Al3Nb não aparece nestes dados. Ele não é modelado aqui.

**Difusividades.** D_l,Cu = 3·10⁻⁹ m²/s. D_l,Nb = 2·10⁻⁹ m²/s é um valor **assumido**, a confirmar. D_s = 3·10⁻¹³ m²/s para os dois solutos.

## Como usar

- **`entrada.dat`, linha 44:** `1  G` liga o ternário, com G em K/m. `0`, ou a linha ausente, mantém o binário do `main`.
- **`ternario.dat`:** fica na pasta do run e é gerado por `python prep_AlCuNb.py`.
- **Saída:** 7.ª coluna `Conc_Solute2` (Nb). A coluna `Temp` passa a ser T(z) local.
- **Restart:** `tipo_inicial = 4` lê as 7 colunas.
- **Compilação:** `phasefield_gpu.sh` (GPU, nvfortran) e `compile_gpu.bat` / `parallel_compile.bat` já incluem `source/ternario.f90`.
- **Execução na GPU (WSL):** o executável precisa de `gpu_env.sh` (bibliotecas `/usr/lib/wsl/lib` e CUDA do HPC SDK, mais `OMP_TARGET_OFFLOAD=MANDATORY`). Sem isso, ele cai silenciosamente na CPU. Confira no log a linha `GPU offload ENABLED`.
- **Scripts de teste:** `build_test.sh` e `roda.sh` em `~/pf_ter`, copiados por `sync.sh`.
- **Continuações encadeadas:** `bash cadeia.sh <run> <omp|gpu> <threads> <n_trechos> <dt_trecho>`. Cada trecho reinicia da última saída do anterior (`tipo_inicial = 4`) e descarta camadas na base para deixar a frente em k = 60. Com o gradiente congelado, corrige T0 = T0_ant − Ṫ·t + G·K·dz. O tempo e o z acumulados ficam em `<run>/cadeia.log`. `DRY=1` só mostra o primeiro trecho, sem rodar. Chamar de novo com o mesmo `<run>` continua a partir do último trecho registrado no log.

Arquivos novos em `source/`:
- `ternario.f90`: leitura de `ternario.dat`, mobilidade, difusão dos dois solutos.
- `ter_part.inc`: partição KKS por célula.
- `ter_body.inc`: fluxos.
- `variaveis.f90`: tabelas na GPU (`declare target`) e as funções `interp_tab`, `k_ter`, `cl_ter` e `T_liq`.

## Verificação (19/11/2026)

| Teste | Resultado |
|---|---|
| Regressão binária, 64³ com 300 passos, `main` contra `ternario` sem a linha 44 | arquivos de saída idênticos (`cmp`), na CPU (gfortran) e na GPU (nvfortran) |
| CPU contra GPU no ternário, 48×48×96 com ruído | diferença máxima 0 em φ, Cu e Nb (RTX 4050, `OMP_TARGET_OFFLOAD=MANDATORY`) |
| Conservação, coluna 6×6×200 | Cu e Nb constantes até a 8.ª casa. Antes da correção do fluxo zero nas paredes, perdia 3,5 % de Cu |
| Equilíbrio isotérmico a 1 K abaixo da liquidus, 0,3 s | c_s/c_l = 0,120 (Cu) e 2,22 (Nb), igual a k(c_l); líquido final com T_L(c_l) = 935,60 K para T = 935,58 K; f_s ≈ 0,05, como na regra da alavanca |

## Runs de demonstração: solidificação direcional (19 a 21/11/2026)

**Condições comuns:**
- Ṫ = 20 K/s e G = 10⁵ K/m, ou seja, V da isoterma = 0,2 mm/s;
- T0 = 933,78 K, com a liquidus 28 µm acima da base;
- frente plana na base (`tipo_inicial = 3`);
- h quíntico e ruído de média zero, AAA = 0,01.

**Os dois runs:**

| Run | Malha | Domínio | Onde | Custo |
|---|---|---|---|---|
| `dir_slab` (fatia) | 200×6×400 | 30 × 60 µm | CPU, 12 threads | ~0,03–0,05 s/passo |
| `dir_3d` | 100×100×320 | 15 × 15 × 48 µm | GPU | 0,14 s/passo, ~4 h por 100 ms |

**Continuação:** de 150 ms em diante, os runs seguem por `cadeia.sh`, em trechos de 100 ms (`<run>_c1`, `_c2`, …). Os runs ficam em `~/pf_ter` no WSL. As cópias e as figuras estão em `C:\Users\ileao\pf_resultados\ternario\`.

**Sequência observada (fatia até 0,95 s; 3D até 0,55 s, com continuação em andamento):**
1. **Frente plana até ~300 ms.** A frente anda a 0,04–0,07 mm/s, muito atrás da isoterma. Ela está no transiente inicial de soluto: o Cu (k = 0,12) se acumula à frente, e o Nb (k = 2,19) empobrece o líquido e enriquece o sólido. Não há mush.
2. **Instabilidade a partir de ~120–150 ms.** No 3D aparecem ondulações de ~4–5 µm, coerentes com Mullins–Sekerka. O balanço de fluxo dá dT_L/dz ≈ 2,5·10⁵ K/m à frente, maior que G, e o Nb é quem mais contribui.
3. **Células e depois uma dendrita colunar dominante (300–450 ms).** Ela tem tronco rico em Nb (~2,2 mol%) e Cu acumulado nos sulcos (~2,6 mol%). A ponta 3D tem seção de losango, efeito da anisotropia de 4 pontas.
4. **Surto da ponta:** pico de 0,44 mm/s no 3D (≈ 420 ms) e de 0,57 mm/s na fatia (≈ 470 ms). Depois a ponta desacelera para ~0,08–0,09 mm/s.
5. **Fatia: volta ao regime.** A ponta reacelera de forma contínua e chega a 0,17–0,18 mm/s aos 0,95 s, aproximando-se de V = 0,2 mm/s.

**Limitações destes runs (corrigir antes de tirar números):**
- **Paredes laterais espelhadas** (Neumann), não periódicas. As células se prendem às paredes e o espaçamento fica restrito.
- **Domínio fechado.** Ao deslocar o referencial, o topo recebe a composição do último plano, e não x0. O líquido distante enriquece com o tempo: na fatia, Cu ≈ 2,1 mol% contra 1,34 e Nb ≈ 1,25 mol% contra 1,53 aos 0,95 s. Isso baixa a liquidus e freia a ponta.
- **O referencial móvel corta os sulcos.** A frente mais alta fica em k = 60, e o resto do domínio abaixo dela é descartado. A zona pastosa abaixo da ponta se perde.
- **3D estreito.** Com 15 µm de largura, só cabe uma dendrita.

**Scripts das figuras** (pasta `ternario/`):
- `fig_slab.py`: corte central, perfis médios e altura da ponta;
- `cortaponta.py`: corte x–z pela ponta mais alta;
- `alt3d.py`: altura da frente vista de cima;
- `historia.py`: ponta em t e z reais ao longo da cadeia; o argumento extra `csv` só refaz o gráfico;
- `conexo.py`: componentes sólidos conexos.

Para copiar do WSL: `bash ~/pf_ter/copia.sh <runs…>`.

### Correções de contorno (21/11/2026, ramo `energia`, ainda sem commit)

Linha opcional 46 do `entrada.dat`: `periodico topo_nominal` (só no ternário; ausente = `0 0`, comportamento antigo, bit a bit).
- **`periodico = 1`:** fase e solutos periódicos em x e y. O interior é 3..n−2 nos dois campos (período n−4); na concentração, as células 2 e n−1 viram fantasmas. O fluxo entre n−2 e n−1 é o mesmo que entre 2 e 3, então o soluto se conserva. Em z continuam as paredes espelhadas.
- **`topo_nominal = 1`:** no restart com deslocamento, as camadas novas do topo recebem x0 (Cu e Nb nominais), e não mais a composição do último plano. Em regime estacionário, isso fecha o balanço: sai sólido com ≈ k·x0 na base e entra líquido com x0 no topo.

**Verificação** (48×48×96, 1 ms):
- as médias de Cu e Nb no interior batem com as do caso espelhado até 10⁻¹¹;
- as fantasmas periódicas são exatamente iguais às imagens;
- GPU e CPU dão resultados idênticos bit a bit.

**Scripts:**
- `build_per.sh`: compila o fonte atual em `~/pf_per`, sem tocar em `~/pf_ter`;
- `teste_per.sh` e `teste_per_gpu.sh`: testes acima;
- `roda.sh`: aceita `PF_BIN=~/pf_per`;
- `ladrilha.py`: espelha uma saída com paredes espelhadas em 2×2, gerando um estado periódico com o dobro da largura.

**Runs lançados em 21/11/2026:**
- **`dir_slab_per`** (`slab_per.sh`): fatia quase-2D com 600×6×400, ~89 µm de período, partindo do zero. Run inicial de 0,15 s e depois 8 trechos de 0,1 s, na CPU com 12 threads.
- **`dir3p`** (`dir3p.sh`): 3D com 200×200×320, 29,4 µm de período, ladrilhado 2×2 do fim do `dir_3d_c8` (t real = 0,95 s). São 3 trechos de 0,1 s na GPU, ~16 h por trecho. O t do `dir3p/cadeia.log` conta a partir do início do c8, então t real = 0,85 s + t.

## Limitação importante (vale também para o binário)

Com a interface alargada para λ = 4Δx = 0,6 µm, a altura do poço é só w = 2·10⁶ J/m³. Quando o líquido fica super-resfriado mais que cerca de 4 K, a força motriz ΔS_v ΔT passa a ser comparável a w.

Nessa situação, o estado homogêneo com φ ≈ 0,5 (sólido e líquido misturados pela regra da alavanca, na partição KKS) fica mais estável que uma interface nítida. Ele invade o líquido.

Foi o que aconteceu na coluna isotérmica a 6,6 K: todo o líquido foi para φ ≈ 0,47. O binário do `main` faz o mesmo. Isso explica por que os runs binários só funcionaram perto da liquidus.

Na prática, o super-resfriamento local precisa ficar abaixo de cerca de 3 K. As saídas são:
- solidificação direcional com gradiente, que mantém o líquido à frente acima da liquidus;
- velocidades moderadas;
- ou o modelo quantitativo de Karma (antitrapping, W/d0 controlado), para condições mais severas.
