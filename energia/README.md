# Equação da energia nos modelos 2D e 3D (ramo `energia`)

O pedido foi implementar a equação da energia no 2D e no 3D e comparar os dois nos mesmos tempos. Este arquivo descreve o modelo, como usar e os resultados obtidos até agora. O estado dos runs e os próximos passos estão no [HANDOFF.md](HANDOFF.md).

## O que existia antes

Os dois códigos tinham uma rotina de temperatura (`temperatura.f90` no 3D e `Calc_TemperatureNew.f90`/`temperatura.f90` no 2D), mas ela não funcionava:
- **o laplaciano usava TP no centro** (`TE − 2TP + TW`), e não o valor da célula;
- **a fase usava TP**, porque a linha `!TP = Told(i,j)` está comentada.

Na prática, os dois códigos eram isotérmicos: TP = T0 − Ṫ·t imposto. Com `energia ≥ 1`, essa rotina não é chamada. Sem a opção, nada muda.

## Por que um balanço global, e não o campo T(x, t)

O número de Lewis é α/D ≈ 3,2·10⁻⁵ / 3·10⁻⁹ ≈ 10⁴.
- **Passo de tempo:** um campo térmico explícito exigiria Δt ~ 10⁻¹⁰ s, contra 10⁻⁶ s do soluto.
- **Escala espacial:** o comprimento térmico α/V ≈ 16 mm é muito maior que o domínio (~0,1 mm), então T é praticamente uniforme no domínio.

Com isso, a energia entra como um balanço concentrado (decisão do usuário: "ficamos com 1 balanço global"):

  c_p dT/dt = −c_p Ṫ_ext + L d⟨h⟩/dt

No passo discreto: T^{n+1} = T^n − Ṫ_ext Δt + L (⟨h⟩^{n+1} − ⟨h⟩^n)/c_p.
- c_p = c_p,l + (c_p,s − c_p,l)⟨h⟩;
- L = ΔH = 0,891·10⁹ J/m³, com L/c_p,l = 339,26 K;
- ⟨h⟩ é a média de h(φ) no interior do domínio (função `media_h`, com redução OpenMP na CPU e na GPU).

**Consequência física:** o crescimento fica limitado pela extração de calor. Em média, d⟨h⟩/dt ≈ c_p Ṫ/L ≈ 0,06 s⁻¹ para Ṫ = 19,84 K/s.

**Limitação:** o balanço trata o domínio como um volume representativo. Por isso o resultado depende da altura do domínio (a fração inicial de sólido e o volume de líquido). Para comparar 2D e 3D, a altura e a condição inicial precisam ser iguais.

## Opção relativística (`energia = 2`)

A equação de onda τ T̈ + Ṫ = F, com F = −Ṫ_ext + (L/c_p) d⟨h⟩/dt, segue a forma relativística de Ali & Zhang (2005), discutida em López Molina et al., Proc. R. Soc. A 470:20140547 (2014): ela não tem o termo τ ∂S/∂t do Cattaneo.

**Solução exata em cada passo,** com F constante no passo:
- T += F Δt + (Ṫ − F) τ (1 − e^(−Δt/τ))
- Ṫ = F + (Ṫ − F) e^(−Δt/τ)

O esquema é estável para qualquer τ, e τ → 0 recupera o caso de Fourier.

**O tempo de relaxação τ não é conhecido.** Ordem de grandeza pelo modelo de Drude:
- elétrons no Al: ~10⁻¹⁵ a 10⁻¹⁴ s;
- fônons: ~10⁻¹² a 10⁻¹¹ s.

## Entrada

**3D** (`source/`), linha opcional 45 do `entrada.dat`: `energia [tau]`
- `0` ou ausente: T imposta;
- `1`: balanço global (Fourier);
- `2 1e-12`: onda relativística com τ = 10⁻¹² s.

Os 0,891·10⁹ J/m³, c_p e Ṫ vêm das linhas 6, 12–13 e 42.

**2D** (`casos2D/casoE/`, cópia do projeto 2D original; **o original não foi alterado**):
- linha opcional depois da linha do intervalo de escrita: `energia [tau]`, como no 3D. A taxa de 19,84 K/s é fixa no código 2D;
- linha opcional seguinte: **ruído da fase**. `0` é o original (média positiva, `ran ∈ [0,1)`); `1` é média zero (`2·ran − 1`), igual ao `ruido_tipo = 1` do 3D;
- outras mudanças do `casoE` em relação ao original:
  - semente fixa do gerador aleatório, para que os runs sejam reprodutíveis;
  - `random` (extensão Intel) trocado por `random_number`;
  - saída em `./output/`.

**Arquivo `energia.txt`:** os dois códigos gravam, a cada 100 passos, `IT, t, T, ⟨h⟩`.

## Resultados

### 1. Demonstração de τ (2D 300×200, 75 ms, semente fixa)

Figura: `C:\Users\ileao\pf_resultados\energia\demo_tau.png` (`fig_tau.py`).

| τ (s) | máx \|T_onda − T_Fourier\| | \|Δ⟨h⟩\| final |
|---|---|---|
| 10⁻¹⁵, 10⁻¹² | 0 (idêntico bit a bit) | 0 |
| 10⁻⁹ | 1·10⁻⁵ K | 0 |
| 10⁻⁶ | 6·10⁻³ K | 3·10⁻⁶ |
| 10⁻⁵ | 0,026 K | ~10⁻⁷ |
| 10⁻⁴ | 0,88 K | 1·10⁻⁵ |
| 10⁻³ | 2,4 K | 8·10⁻⁵ |

**Conclusão:** com τ físico (≤ 10⁻¹² s), o resultado é idêntico ao de Fourier nesta escala (mm/s, ms). A forma relativística só importa quando o processo tem escala de tempo próxima de τ (ps a ns), como na recalescência rápida do Atomizer ou em laser ultrarrápido.

A primeira varredura, feita sem semente fixa, está em `~/pf_en/tau2d_semente_aleatoria`. Ela mostra que o ruído sozinho causa variações de ~0,01 K em T.

### 2. 2D 1200×800 com e sem energia (75 ms, ruído original de média positiva)

Figura: `C:\Users\ileao\pf_resultados\energia\d2_en_sem.png` (`fig_d2.py`).

| t (ms) | T sem energia (K) | f_s sem energia | T com energia (K) | f_s com energia |
|---|---|---|---|---|
| 15 | 921,70 | 0,057 | 926,09 | 0,016 |
| 45 | 921,11 | 0,161 | 926,37 | 0,018 |
| 75 | 920,51 | 0,337 | 926,44 | 0,020 |

**Sem energia, o crescimento não conserva energia.** Para remover o calor latente de f_s = 0,34 em 75 ms seria preciso extrair calor a ~1450 K/s, e não a 19,84 K/s.

**Com energia,** o calor latente liberado no início aquece o domínio para ~926 K, e a frente fica plana perto da base.

**Ressalva:** T fica ~5,6 K **acima** da liquidus (920,9 K, com C0 = 0,0196 e m = 640 K) e mesmo assim o sólido não refunde. A causa provável é o ruído de média positiva do 2D original, que age como uma força motriz média. Isso motivou a comparação com ruído de média zero (seção 4).

### 3. 3D 64×64×200 com energia (30 ms, ruído original)

T vai de 922 a 926,4 K em 2,5 ms e chega a 926,77 K aos 30 ms; ⟨h⟩ vai de 0,0152 a 0,0310. É o mesmo comportamento do 2D.

### 4. Comparação 2D × 3D com ruído de média zero (em andamento, 21/11/2026)

Entradas em `comp2d3d/`:

| Caso | Malha | Onde roda |
|---|---|---|
| `2d_en`, `2d_sem` | 300×200 (45×30 µm) | CPU |
| `3d_en`, `3d_sem` | 100×100×200 (15×15×30 µm) | GPU |

As duas malhas têm a mesma altura e os mesmos parâmetros: dx = 0,15 µm, T0 = 922 K, Ṫ = 19,84 K/s, AAA = 0,03, h(φ) cúbico, 2 varreduras e frente plana inicial. As saídas saem a cada 15 ms até 75 ms. Resultados: ver o HANDOFF.

## Scripts (pasta `energia/`)

| Script | O que faz |
|---|---|
| `build.sh`, `build2d.sh` | compilam o 3D em `~/pf_en` e o 2D em `~/pf_en/pf2d` (gravam em `.novo` e depois fazem `mv`, para não sobrescrever um binário em execução) |
| `roda.sh`, `roda2d.sh` | rodam um caso |
| `varre_tau.sh`, `status_tau.sh`, `teste_rep.sh` | varredura de τ e teste de reprodutibilidade |
| `fig_tau.py` | figura da demonstração de τ: `python fig_tau.py <pasta_tau2d> <png>` |
| `fig_d2.py` | 2D com × sem energia nos mesmos tempos: `python fig_d2.py <pasta_energia> <png>` |
| `comp2d.sh`, `comp3d.sh` | lançam a comparação 2D × 3D. O `comp3d.sh` pausa o `dir3p` do ternário depois da saída de 30 ms e roda os dois 3D |

**Cuidados no WSL:**
- o Git Bash expande `$var` dentro de `wsl -- bash -lc '…'`, então use scripts em arquivo;
- jobs longos precisam de `setsid nohup … < /dev/null &`;
- o 2D antigo gravava em `.\output\`, que no Linux vira parte do nome do arquivo. Isso já está corrigido no `casoE`.

## Comparação 2D × 3D com ruído de média zero (21/11/2026)

Casos em `energia/comp2d3d/`: 2D 300×200 e 3D 100×100×200, mesmos parâmetros, 75 ms, 19,84 K/s, partida a 922 K (liquidus 920,9 K). Figuras: `pf_resultados\energia\comp_final.png` (`fig_comp.py`) e `3d_en_75ms.png` (`fig_3d.py`).

| Caso | T aos 75 ms (K) | ⟨h⟩ | Ponta da frente (µm) |
|---|---|---|---|
| 2D sem energia | 920,51 (imposta) | 0 | — |
| 3D sem energia | 920,51 (imposta) | 0 | — |
| 2D com energia | 920,71 | 0,0175 | 1,80 |
| 3D com energia | 920,74 | 0,0170 | 1,95 |

- **Sem energia,** a semente derrete nos dois casos: T fica acima da liquidus até ~55 ms, e o modelo não nucleia.
- **Com energia,** a fusão inicial absorve calor latente e leva T à liquidus em ~1 ms; a semente sobrevive.
  - Depois disso, ⟨h⟩ cresce a taxa·c_p/L ≈ 0,059 s⁻¹, imposto pela extração de calor, igual no 2D e no 3D.
- **2D × 3D com energia:** o 3D fica até ~0,2 K mais sub-resfriado entre 10 e 50 ms. Hipótese não verificada: curvatura dupla (Gibbs–Thomson). Aos 75 ms os dois convergem em T e em ⟨h⟩.
- **Tempo por passo na GPU:** 3D com energia 0,087 s, 3D sem energia 0,090 s.
