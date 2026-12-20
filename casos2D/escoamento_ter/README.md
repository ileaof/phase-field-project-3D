# escoamento_ter — 2D ternário Al-3Cu-5Nb, base para o acoplamento com escoamento

Cópia **inalterada** (2026-11-27) de `casos2D/casoT` (fontes, `ternario.dat`,
`entrada_dend5.dat`, também copiado como `entrada.dat`). A única mudança é o `build.sh`,
que agora compila esta pasta em `~/pf_esc_ter`, para não interferir no casoT nem nas cadeias em andamento.

## Escoamento (2026-12-05)

Acoplamento com o mesmo módulo do binário (`source/escoamento.f90`, Stokes–Brinkman em malha MAC,
formulação em `../escoamento_bin/FORMULACAO_ESCOAMENTO.md`, aprovada em 2026-11-30):

- **Linha opcional** no fim do `entrada.dat`, após a do reinício:
  `liga N gx gy beta_T beta_Cu beta_Nb H W nu [U_topo]`
  (ex.: `1 100 -9.81d0 0.d0 1.17d-4 -0.9d0 -0.76d0 60.d0 1.66d-6 5.417d-7 3e-3`).
  Sem a linha, ou com `liga = 0`, o resultado é **idêntico bit a bit** ao casoT (verificado, 300×200, 3000 passos).
- **Empuxo:** Δρ/ρ₀ = −[β_T (T − T_L(x₀)) + β_Cu (w_Cu,l − w_Cu,0) + β_Nb (w_Nb,l − w_Nb,0)], com x_l de cada soluto
  pela partição KKS (`cl_ter`) e conversão exata fração molar → mássica (M_Al, M_Cu, M_Nb).
  Cu (k ≈ 0,12) enriquece e Nb (k ≈ 2,2) empobrece o líquido junto à frente: os dois efeitos solutais competem.
- **Advecção** conservativa div(q c_l) nos dois solutos (`difusao_comp`), faces centradas, fluxo zero nas paredes.
  Massa de Cu e Nb conservada até a 10ª casa com o topo a 3 mm/s.
- **Saída:** com escoamento, colunas extras U, V (m/s) — `X Y phi T Cu Nb U V`. O reinício continua lendo as 6 primeiras.
- **Compilação:** `build.sh` usa `-fopenmp` (o escoamento roda em OpenMP na CPU; fase e soluto do ternário são seriais).
  Custo: ~25 ms/passo em 300×200 (2 threads); o escoamento (a cada 100 passos) acrescenta ~8 %.
- **Scripts:** `bench/serie_ter.sh` (sem / natural / topo deslizante), `bench/fig_ter.py` (Cu, Nb, ΔCu, ΔNb; `--anim` para GIF).
