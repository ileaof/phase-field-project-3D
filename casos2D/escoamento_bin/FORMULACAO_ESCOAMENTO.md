# Escoamento natural no 2D binário: formulação proposta (para aprovação)

Rascunho de 2026-11-30. Nada disto está implementado. Base: `source_gpu` (etapa D do HANDOFF).
Ordem combinada: convecção natural primeiro, binária e depois ternária; escoamento forçado depois.

## 1. Situação física

- Os experimentos de referência (Al-3Cu-5Nb-0,1Fe e Al-3Cu-0,5Mg-0,2Fe) são de **solidificação direcional horizontal**.
  - A gravidade é perpendicular ao gradiente térmico e à direção de crescimento.
  - Com ∇T e ∇c não paralelos a **g**, sempre existe convecção termossolutal: não há estado de repouso.
- Na vertical ascendente, a Al-Cu seria quase estável: o líquido rico em Cu é mais denso e fica embaixo, e o líquido quente fica em cima.
- No código, o crescimento é na direção y. A gravidade entra como vetor de entrada **g** = (g_x, g_y):
  - horizontal: **g** = (−9,81, 0);
  - vertical ascendente: (0, −9,81);
  - vertical descendente: (0, +9,81).

## 2. Ordens de grandeza (Al-Cu, domínio de ~100–200 µm)

| Grandeza | Valor |
|---|---|
| ν (líquido) | ~5·10⁻⁷ m²/s |
| D_l (Cu) | 3·10⁻⁹ m²/s |
| α (térmica) | ~3·10⁻⁵ m²/s |
| Velocidade de convecção esperada | µm/s a mm/s |
| Re = uL/ν (u = 1 mm/s, L = 10 µm) | ~0,02 |
| Pe térmico = uL/α | ~10⁻³ |
| Pe solutal = uL/D | ~3 |
| Tempo viscoso L²/ν (L = 10 µm) | ~2·10⁻⁴ s |
| Δt do soluto (atual) | 1,5·10⁻⁶ s |
| Δt viscoso explícito dx²/(4ν) | ~10⁻⁸ s |

O que isso implica:
1. **Inércia desprezível (Re ≪ 1).** O escoamento é de Stokes: responde quase instantaneamente às forças de empuxo.
2. **Viscosidade explícita inviável.** Exigiria Δt ~150 vezes menor que o atual.
3. **Escoamento quase estacionário.** Resolve-se o escoamento estacionário de Stokes–Brinkman a cada N passos do soluto, e a velocidade fica congelada entre as resoluções. N é escolhido por teste de sensibilidade; a forma da interface muda em ~ms.
4. **Temperatura continua imposta.** Com Pe térmico ~10⁻³, a advecção de calor é desprezível. A temperatura continua congelada T(y,t) = T0 + G(y − Vt), mas entra no empuxo.
5. **A advecção de soluto importa (Pe ~ 1).** É exatamente o efeito procurado na segregação e no espaçamento.

## 3. Equações (modelo de interface difusa de Beckermann et al., J. Comput. Phys. 154 (1999) 468)

Notação: φ = fração de sólido (como no código), f_l = 1 − φ; **u** = velocidade superficial (f_l · velocidade do líquido); c_l = composição do líquido (já calculada no KKS do código).

- **Continuidade:** ∇·**u** = 0
- **Quantidade de movimento** (Stokes–Brinkman, regime quase estacionário):

  0 = − f_l ∇p + μ ∇²**u** − μ h (1 − f_l)² **u** / W² + f_l ρ₀ **g** [ − β_T (T − T_ref) − β_C (c_l − c₀) ]

  - O 3º termo é o arrasto interfacial dissipativo, que leva **u** → 0 no sólido. Usa h = 2,757 e W = largura da interface. É a forma usada por Beckermann et al. (1999) e Tong et al. (PRE 63, 061601, 2001); **conferir a constante e a potência no artigo antes de programar.**
  - O 4º termo é o empuxo de Boussinesq, com ρ = ρ₀[1 − β_T(T − T_ref) − β_C(c_l − c₀)]. O Cu é mais pesado que o Al, então β_C < 0 nesta convenção.
- **Soluto** (a equação atual ganha a advecção do líquido):

  ∂c/∂t + ∇·(**u** c_l) = [termo de difusão atual do código]

- **Fase:** sem mudança. Seria possível acrescentar a advecção de φ pelo líquido; Beckermann a omite, porque o sólido é fixo.

## 4. Numérica proposta

- **Malha:** deslocada (MAC), com u_x e u_y nas faces e p no centro; mesmo dx do campo de fase.
- **Solver de Stokes–Brinkman na GPU.**
  - Iteração em pseudo-tempo com o arrasto tratado implicitamente.
  - Projeção a cada iteração, com Poisson da pressão por gradiente conjugado (ou multigrid, se o CG for lento).
  - Critério: resíduo de ∇·**u** e variação de **u** abaixo de tolerância.
  - Repetido a cada N passos do soluto, partindo da solução anterior: poucas iterações por resolução.
- **Advecção de soluto:** conservativa, upwind de 2ª ordem com limitador (van Leer) nas faces. CFL = uΔt/dx ~ 0,01, sem restrição de passo.
- **Contornos (proposta inicial):**
  - Paredes laterais x = 0 e x = L: não deslizamento (cavidade fechada na direção da gravidade).
  - Base: sólido (o arrasto já zera **u**).
  - Topo: deslizamento livre, com ∂u_x/∂y = 0 e u_y = 0.
  - Alternativa a discutir: x periódico com gradiente médio de pressão hidrostática.
- **Referencial móvel:** desloca **u** e p junto com φ e c. O topo novo recebe líquido em repouso com c = c₀; a correção do "topo nominal" já entra aqui.
- **Precisão:** o escoamento em FP64 no início. Avaliar FP32 depois, como foi feito na fase.

## 5. Propriedades

Valores fornecidos pelo usuário em 2026-11-30. β_T e β_Cu vêm de Diao e Tsai, Metall. Trans. A 24 (1993) 963–973. A fonte do β_Nb está a registrar.

| Propriedade | Valor | Observação |
|---|---|---|
| β_T | 1,17·10⁻⁴ 1/K | |
| β_Cu | −0,90 (kg/kg)⁻¹ | por fração mássica |
| β_Nb | −0,76 (kg/kg)⁻¹ | por fração mássica (ternária) |
| ρ₀, μ | a definir | na forma de Boussinesq só entra ν = μ/ρ₀ |

**Convenção (confirmada pelo usuário em 2026-11-30):** β_T = −(1/ρ)(∂ρ/∂T)_{p,C} > 0, porque a densidade do líquido cai com a temperatura. β_Cu e β_Nb são negativos: mais Cu ou Nb deixa o líquido mais denso. A magnitude de β_T é uma estimativa para a ternária Al-3Cu-5Nb; o valor de 1,17·10⁻⁴ vem da Al-Cu.

**Densidade:** ρ = ρ₀[1 − β_T(T − T_ref) − β_Cu(w_Cu,l − w_Cu,0) − β_Nb(w_Nb,l − w_Nb,0)].

**Sentido do empuxo solutal:** depende juntos do sinal de β e de k. O empuxo é calculado com a composição local do líquido, então os quatro casos (enriquecimento ou empobrecimento × contração ou expansão) saem das contas, sem tratamento especial.
- **Cu** (β < 0, k = 0,12 < 1): o líquido junto à interface fica enriquecido, portanto mais denso.
- **Nb** (β < 0, k = 2,19 > 1): o líquido junto à interface fica empobrecido, portanto mais leve.
- Na frente plana estacionária (Δx_l = x₀(1 − k)/k), o Cu dá Δρ/ρ ≈ +19 % e o Nb ≈ −2 %. A camada de soluto da ternária fica mais densa no total, com o Nb atenuando ~10 %.
- O escoamento por contração de solidificação (ρ_s ≠ ρ_l, como em Diao e Tsai) fica para uma etapa posterior.
- Com β < 0, o líquido enriquecido em Cu ou Nb fica mais denso, o que é coerente com os dois serem mais pesados que o Al.
- w é a fração mássica no líquido. O código trabalha com fração molar x, então converte x_l → w_l de forma exata em cada célula: w_i = x_i M_i / Σ x_j M_j, com M_Al = 26,98, M_Cu = 63,55 e M_Nb = 92,91 g/mol.

Equivalentes lineares em fração molar, só para referência e conferência:

| Liga | w₀ | Δρ/ρ₀ (parte solutal) |
|---|---|---|
| Binária Al-1,96 %mol Cu | w_Cu = 0,0450 (4,5 %p) | +2,01 Δx_Cu |
| Ternária Al-3Cu-5Nb | w_Cu = 0,030, w_Nb = 0,050 | +1,92 Δx_Cu + 2,33 Δx_Nb |

**Ordem de grandeza:**
- Solutal: na camada de soluto à frente da interface, Δx_Cu ~ 0,01–0,03, o que dá Δρ/ρ ~ 2–6 %.
- Térmica: com G = 9170 K/m, a variação em 100 µm é de ~0,9 K, o que dá Δρ/ρ ~ 10⁻⁴.
- O empuxo solutal domina por mais de 100 vezes. Na direcional horizontal, o líquido rico em Cu entre as células tende a escoar para baixo, no sentido da gravidade.

## 6. Testes de verificação (nesta ordem)

1. **g = 0 e escoamento desligado:** resultado idêntico ao `source_gpu`.
2. **Escoamento de Poiseuille** num canal sem sólido: perfil parabólico analítico.
3. **Cilindro sólido fixo (φ imposto) em escoamento:** convergência do arrasto com W/dx, comparando com Brinkman/Stokes.
4. **Teste de código (escoamento forçado):** semente equiaxial em escoamento uniforme. A ponta contra o escoamento deve crescer mais rápido (Beckermann 1999, Tong 2001).
5. **Convecção natural** na solidificação direcional horizontal da binária (G e V experimentais, como fis3/fis4). Comparar com g = 0: espaçamento, ponta e segregação de Cu.
6. Depois, a ternária (`casos2D/escoamento_ter`).

## 7. Custo esperado

- Fase e soluto: ~2,9 ms/passo (GPU, FP32 na fase).
- Stokes: estimativa grosseira de algumas dezenas de iterações de CG por resolução, ~0,1–0,5 ms cada em 1200×800 (FP64).
- Com N = 10–50, o escoamento deve custar de 10% a 100% a mais por passo. O valor real só se sabe medindo.

## Decisões pedidas ao usuário

1. Aprovar a formulação quase estacionária (Stokes–Brinkman a cada N passos) em vez de Navier–Stokes transiente.
2. Contornos laterais: paredes (cavidade) ou periódico?
3. ~~Fonte para β_T e β_C~~: respondido (seção 5). Faltam ρ₀ e μ do líquido (ou ν) e a fonte do β_Nb.

## 8. Decisões aprovadas pelo usuário (2026-11-30)

- Stokes–Brinkman aprovado; contração de solidificação desacoplada (fica para depois). Convecção térmica e solutal de Cu (e Nb na ternária) incluídas.
- Paredes sem deslizamento nos quatro lados (inclusive o topo); pressão com referência fixa.
- Propriedades provisórias: ρ₀ = 2400 kg/m³, μ = 1,30·10⁻³ Pa·s, ν = 5,417·10⁻⁷ m²/s, g = 9,81 m/s². Concentrações no empuxo em fração mássica do líquido.
- Amortecimento na interface difusa: **F**_d = −μ H φ² **q** / W² (φ = sólido), H a calibrar (início: 2,757).
- **q** = f_l **u** (velocidade superficial), ∇·**q** = 0, fluxo advectivo **q** c_l; empuxo com a composição do líquido (KKS).
- Malha deslocada; transporte de soluto conservativo; teste de independência de N.
- Testes isolados (térmico, solutal, amortecimento, estratificação) antes de acoplar ao campo de fase.

**Ajuste da formulação pela ressalva do tempo viscoso.**
- O critério L²/(ν τ_PF) ≪ 1 vale entre células (L ~ 10 µm: 0,1–0,4), mas não na escala do domínio (L ~ 100 µm: 10–40), com τ_PF ~ 0,5–2 ms.
- Por isso se mantém o termo transiente, implícito (Euler implícito) com Δt_f = N·Δt:
  (**q**ⁿ⁺¹ − **q**ⁿ)/Δt_f = −∇p + ν∇²**q**ⁿ⁺¹ − ν H φ² **q**ⁿ⁺¹/W² + f_l **F**_b/ρ₀
- Despreza-se só a inércia convectiva. O limite estacionário é recuperado quando Δt_f ≫ L²/ν.
- **Solução:** projeção incremental.
  - Helmholtz para **q*** com o arrasto implícito, por gradiente conjugado.
  - Poisson de coeficiente variável ∇·(β∇ψ) = ∇·**q***, com β = 1/(1/Δt_f + νHφ²/W²), por gradiente conjugado.
  - Correção **q** = **q*** − β∇ψ e p ← p + ψ.

**Eixos.** No código, y é a direção de crescimento. Na direcional horizontal, **g** = (−g, 0) (a gravidade ao longo de x); na vertical ascendente, (0, −g).

## 9. Implementação e testes isolados (2026-11-30)

**Código:**
- `source_esc/escoamento.f90` (módulo): MAC, Euler implícito, projeção incremental com a pressão do empuxo p_b e CG precondicionado por multigrid.
- O acoplamento fica em `source_esc/` (cópia do `source_gpu`). Testes em `testes_esc/` (`roda_teste.sh cpu|gpu <a|c|d|e>`).

**Pressão do empuxo.** A cada passo resolve-se ∇²p_b = ∇·**f**, e o preditor usa **f** − ∇p_b.
- Sem isso, a projeção incremental deixava um escoamento espúrio de ~4 % num campo hidrostático, decaindo só ~1,5 % por passo.
- Com isso, o campo hidrostático dá |**q**| ~ 10⁻¹⁹ m/s.

**Multigrid** (precondicionador do CG, genérico para os 4 operadores):
- agregação 2 × 2, com o operador grosso montado do fino (acoplamentos × 1/2, termos de reação somados);
- Gauss-Seidel vermelho-preto e ciclo V simétrico.

O número de iterações cai de 200–4600 (Jacobi) para 7–15.

| Teste | Resultado |
|---|---|
| A. Fenda, empuxo térmico (40 × 400) | Perfil cúbico analítico com erro de 0,48 %. O lado frio desce |
| B. Fenda, empuxo solutal (Cu) | Erro de 0,48 %. O lado rico em Cu desce |
| C. Amortecimento | Ver abaixo |
| D. Estratificação estável | max \|**q**\| ~ 10⁻¹⁹ m/s, contra a escala de 4,7·10⁻⁵ |
| E. Desempenho, 1200 × 800, GPU | ~0,4 s por passo de escoamento (7 iterações por sistema). Era 25 s com Jacobi |

**C. Calibração de H.**
- Método: ajuste da fenda analítica com a posição da parede livre. Mede onde fica a parede sem deslizamento efetiva em relação a φ = 0,5.
- Perfil de φ de referência: tanh(2x/W).
- Para W = 11 dx, a parede efetiva fica em φ = 0,5 com H ≈ 60. Com H = 22, que equivale ao h = 2,757 de Beckermann na largura deles, ela fica a ~0,2 W dentro do sólido.
- A velocidade no sólido (φ > 0,95) é ~10⁻¹¹ m/s.
- A largura real da interface do código (fis3, frente plana a 10 ms, ajuste a tanh(2x/W)) é **W = 1,66 µm ≈ 11 dx**.
- Valores adotados: **H = 60** e **W = 1,66·10⁻⁶ m**.

**Acoplamento.**
- O escoamento ocupa as células internas do campo de fase. As paredes coincidem com as fronteiras de fluxo nulo do soluto, então a advecção conserva o soluto.
- Empuxo: T(y,t) imposto e c_l (KKS) convertido para fração mássica, com T_ref = liquidus e w₀ = w(C₀).
- Advecção: −Δt ∇·(**q** c_l) nas faces, com média centrada (Pe de célula ~0,05).
- Saída: colunas U e V (m/s) no fim do arquivo.
- Linha opcional no fim do `entrada.dat`: `liga N gx gy beta_T beta_C H W nu`. Sem ela, o resultado é idêntico bit a bit ao `source_gpu` (verificado em 2000 passos).

## 10. Primeiros runs acoplados (2026-11-30)

Configuração: fis3 (Al-1,96Cu, G = 9170 K/m, V = 1,19 mm/s, 1200 × 800 = 180 × 120 µm, 0,2 s), direcional horizontal (**g** = (−9,81; 0)).

| Run | N (Δt_f) | Tempo | ms/passo (escoamento) | max \|U\|, \|V\| em 0,2 s |
|---|---|---|---|---|
| esc_h100 | 100 (0,15 ms) | 31 min | 14,0 (7,0) | 13,5 e 8,1 µm/s |
| esc_h50 | 50 (0,075 ms) | 44 min | 19,8 (12,7) | 13,5 e 8,0 µm/s |

**Independência de N:** ponta, altura média, rugosidade e espaçamento iguais entre N = 50 e N = 100. O campo de velocidade difere em ≤ 4 % ponto a ponto, e os máximos em 0,5 %. Fica N = 100.

**Física:**
- A camada densa (rica em Cu) acima das células escoa no sentido de **g**, e o líquido leve de cima retorna.
- Entre as células, a velocidade é ~100 vezes menor.
- Na cavidade fechada de 180 µm, a convecção natural (~10 µm/s) é fraca perante V = 1,19 mm/s: Pe = uL/D ≈ 0,5 na escala do domínio. Em 0,2 s, a ponta muda só +0,08 µm.
- No lingote real, o escoamento vem da escala macroscópica (mm a cm) e é muito mais forte. Uma cavidade fechada microscópica não o representa.
- **Ponto para decidir:** impor no topo, ou nas laterais, uma velocidade ou cisalhamento vindos da escala macroscópica. Seria uma forma de escoamento forçado, mesmo para representar a convecção natural do lingote.

## 11. Escoamento macroscópico imposto (topo deslizante) — 2026-12-01

- **Motivo:** na cavidade fechada de 180 µm, a convecção natural (~14 µm/s) não redistribui o soluto. A diferença com e sem convecção é de ~0,005 %mol (`bench/fig_redist.py`, figura `pf_resultados\escoamento_bin\esc_redist.png`). O parâmetro que governa é u/V ≈ 1 %: a camada de soluto tem D/V ≈ 2,5 µm.
- **Opção nova:** 10º valor (opcional) da linha do escoamento no `entrada.dat`, U_topo em m/s.
  - O topo desliza em +x; o fantasma de qx é 2U − q.
  - O retorno junto à frente vai no sentido de **g** (−x), como a célula convectiva do lingote.
  - Sem o 10º valor, U_topo = 0 e o resultado é o de antes.
  - Atenção: escrever `1e-3`, não `1e-3d0`. Um valor inválido cai silenciosamente para U = 0.
- **Perfil verificado** (U_topo = 1 mm/s, 10 ms, x = 90 µm): +0,74 mm/s junto ao topo, −0,29 mm/s no meio e −0,07 mm/s a 7 µm da frente. É o perfil clássico de cavidade com tampa móvel.
- **Série:** `bench/serie_tampa.sh` → `~/pf_esc_bin/tampa_{3e-4,1e-3,3e-3}`, com a entrada do fis3, g = (−9,81; 0) e 0,2 s.
- **Resultados em 0,2 s** (~22 min cada na GPU; 10 ms/passo, dos quais 4,7 ms do escoamento). Figura: `pf_resultados\escoamento_bin\tampa_redist.png`.

| Caso | Ponta (µm) | Cu no líquido acima das pontas (%mol) | Cu médio no sólido (%mol) |
|---|---|---|---|
| sem escoamento | 25,95 | 2,35–2,48 | 0,3858 |
| natural (esc_h100) | 26,25 | ≈ igual | 0,3861 |
| U = 0,3 mm/s | 26,85 | −0,02 | 0,3868 |
| U = 1 mm/s | 29,40 | −0,07 | 0,3892 |
| U = 3 mm/s | 35,10 | −0,1 a −0,25; assimétrico (2,30 a jusante, 2,13 no meio) | 0,3920 |

  - O escoamento lava a camada rica em Cu acima das pontas.
  - As células de montante (x grande) crescem mais.
  - O líquido de jusante (x → 0) fica mais rico.
