# -*- coding: utf-8 -*-
"""Capitulo V - Resultados e discussao (dados do relatorio geral de 01/12/2026, figuras em pf_resultados\\figuras_tese)."""
from pathlib import Path
FT = Path(r"C:\Users\ileao\pf_resultados\figuras_tese")


def cap5(d):
    d.capitulo("Resultados e discussão", "res")
    d.p("Os resultados são apresentados na ordem dos objetivos específicos (Capítulo I). Começa-se pela verificação e "
        "pela validação do modelo e dos códigos (Seção {sec:r_verif}); seguem-se a comparação 2D × 3D na liga binária "
        "(Seção {sec:r_bin}) e o desempenho computacional (Seção {sec:r_perf}), a revisão física do modelo 2D nas "
        "condições experimentais (Seção {sec:r_fis}), os dados termodinâmicos (Seção {sec:r_calphad}), a liga ternária "
        "(Seção {sec:r_ter}), o balanço de energia (Seção {sec:r_en}), o escoamento com grãos livres (Seção "
        "{sec:r_esc}), a liga Al–6Cu–xSi, com o efeito do Si e da largura da interface (Seção {sec:r_cusi}), e a "
        "reprodução do espaçamento dendrítico secundário dos lingotes (Seção {sec:r_ling}). "
        "A Seção {sec:r_disc} confronta os resultados com a literatura. Todos os resultados são de "
        "simulação; as grandezas experimentais usadas para comparação são indicadas como tal.")

    # ------------------------------------------------------------------ 5.1
    d.secao("Verificação dos códigos e auditoria do modelo de partida", "r_verif")
    d.p("A primeira verificação foi a da extensão 3D. Uma fatia do código 3D com um único plano interno reproduziu o "
        "caso 2D, como previsto pela demonstração da Seção {sec:ext3d}, e os caminhos de CPU e GPU deram campos "
        "idênticos bit a bit. Como o código 3D não reproduzia dendritas a partir de semente isolada (resultado: "
        "octaedro arredondado sem braços), um solver quantitativo independente, com antiaprisionamento "
        "[@karma2001; @echebarria2004], foi usado como controle (Figura {fig:karma}). Ele produziu uma dendrita com "
        "ponta estacionária e braços secundários, o que indica que a ausência de braços no modelo WBM–KKS com "
        "semente isolada vem da resolução da interface — o comprimento de Mullins–Sekerka estimado (~0,3 µm) é menor "
        "que a largura da interface (0,6 µm) — e não de erro de implementação.")
    d.fig(FT / "00_historico" / "karma3d_dendrita.png",
          "Dendrita 3D obtida com o solver quantitativo de controle (modelo de liga isotérmico com antiaprisionamento, "
          "λ = 4, ε_{4} = 0,02, Ω = 0,55, octante de 200^{3} células). Iso-superfície renderizada no Tecplot.",
          "karma", largura=8.5)
    d.p("Em seguida, o código 2D original foi auditado com os parâmetros do arquivo de entrada original. A Tabela "
        "{tab:audit} resume os achados. O teste decisivo foi executar o código original sem ruído (A = 0): o sólido "
        "inicial derreteu por completo (Tabela {tab:semruido}), enquanto, com ruído, a frente subiu de 2,8 para "
        "8,9 µm no mesmo intervalo. O crescimento nas condições originais é, portanto, sustentado pelo ruído de "
        "média positiva da Equação ({eq:noise}): a temperatura inicial de 922 K está acima da liquidus do modelo "
        "(920,76 K), que só é cruzada aos ~62 ms. Esse resultado não invalida a comparação 2D × 3D nas condições "
        "originais, pois o forçamento é o mesmo nos dois códigos, mas restringe a sua interpretação à geometria.")
    d.tab(["#", "Onde", "Achado", "Efeito"],
          [["1", "Ruído da fase", "r ∈ [0, 1): média +0,015 por varredura em φ = 0,5, contra força termodinâmica ~0,006",
            "O ruído empurra a frente"],
           ["2", "T_{0} = 922 K", "Liquidus do código 920,76 K; cruzada só aos ~62 ms", "Frente cresce acima da liquidus"],
           ["3", "a = 2", "σ efetivo 0,186 J/m^{2}; M_{φ} também multiplicado", "Γ dobra"],
           ["4", "Laço N = 1, 2", "Duas atualizações da fase por Δt", "Mobilidade 2× (4× com a = 2)"],
           ["5", "Temperatura", "T uniforme, G = 0", "Não é o regime direcional do experimento"],
           ["6", "Mobilidade", "Extremos fixos da integral (54,39 e 234,07)", "M_{φ} ~1,5 % menor (desprezível)"],
           ["7", "Rotinas sem efeito", "Temperatura, teste de equilíbrio local, bloco TX", "Nenhum (custo)"]],
          [0.7, 2.8, 8.0, 4.5], "Achados da auditoria do código 2D original.", "audit")
    d.tab(["Passo", "φ máximo"], [["1000", "0,126"], ["2000", "1 × 10^{−4}"], ["4000", "5 × 10^{−14}"]], [4.0, 4.0],
          "Código 2D original sem ruído (A = 0), 300 × 400 células, 15 ms: fusão completa do sólido inicial.", "semruido")
    d.p("A Figura {fig:valida} compara a versão 2D com atualização de Jacobi e OpenMP com o original. A ponta coincide "
        "até ~8 ms e depois oscila ±0,3 µm (duas células), com as ondulações em posições diferentes por causa do "
        "ruído; a altura média da versão paralela fica sistematicamente ~2 % abaixo (−0,19 µm aos 13,5 ms), e o Cu "
        "máximo no líquido ~0,05 %mol abaixo. A diferença sistemática é atribuída à ordenação de Gauss–Seidel do "
        "original, que usa vizinhos já avançados; para separá-la da dispersão do ruído, seriam necessárias várias "
        "realizações [INFORMAÇÃO NECESSÁRIA: decidir se a análise de dispersão com várias sementes entra na tese].")
    d.fig(FT / "06_binario_2d" / "valida_15ms_frente.png",
          "Validação da atualização de Jacobi com OpenMP contra o código 2D original (Gauss–Seidel), 300 × 400 "
          "células, 15 ms: altura da frente (ponta e média) e Cu máximo no líquido.", "valida", largura=14.0)

    # ------------------------------------------------------------------ 5.2
    d.secao("Liga binária Al–Cu: comparação 2D × 3D", "r_bin")
    d.p("Com o código 3D verificado, as condições do código 2D original foram reproduzidas em 3D: frente plana fina na "
        "base, T_{0} = 922 K, Ṫ = 19,84 K/s, ruído original, h cúbico; domínio 2D de 1200 × 800 células "
        "(180 × 120 µm) e 3D de 340 × 340 × 700 células (51 × 51 × 105 µm), com dois deslocamentos de referencial "
        "móvel no 3D (em 52,5 e 75 ms). A Figura {fig:run6} mostra a evolução 3D. A frente plana se ondula aos 7,5 ms, "
        "vira um campo de cúpulas aos 15 ms e células alongadas entre 22,5 e 30 ms; ondulações laterais aparecem aos "
        "45 ms e braços secundários nítidos aos 52,5 ms. A ponta chegou a 185,7 µm em 85 ms (~2,7 µm/ms).")
    d.fig(FT / "00_historico" / "run6_fase_serie.png",
          "Simulação 3D da liga binária nas condições do código 2D original: iso-superfície φ = 0,5 de 7,5 a 85 ms "
          "(renderização no Tecplot; os rótulos usam ponto decimal).", "run6", largura=15.0)
    d.p("As Figuras {fig:early} e {fig:late} comparam os dois códigos nos mesmos tempos. Até 7,5 ms as duas frentes são "
        "planas e estão na mesma altura (7,2 µm em 2D; 7,0 µm em 3D); aos 15 ms ambas se tornam celulares. Entre 15 e "
        "30 ms as células 3D crescem muito mais: aos 30 ms a ponta 3D está em 43 µm e a 2D em 27 µm.")
    d.fig(FT / "01_binario_2d3d" / "fig2_morph_early.png",
          "Liga binária aos 7,5, 15 e 30 ms. Esquerda: Cu no 2D (180 µm). Centro: corte x–z do 3D pela ponta mais alta "
          "(51 µm). Direita: iso-superfície φ = 0,5 do 3D. Mesma escala de Cu nos dois cortes.", "early")
    d.fig(FT / "01_binario_2d3d" / "fig3_morph_late.png",
          "Liga binária aos 45, 60 e 75 ms (janela de 120 µm). A partir de 60 ms o corte 3D começa em z = 67,5 µm por "
          "causa do referencial móvel; as áreas brancas ficam fora da caixa 3D.", "late")
    d.p("A partir de 45 ms, os dois códigos formam dendritas colunares com braços secundários, mas com três diferenças "
        "(Figura {fig:late} e Tabela {tab:metricas}). Primeiro, as pontas 3D estão muito à frente (158 contra 87 µm "
        "aos 75 ms). Segundo, a competição é mais forte em 2D: três dendritas lideram e as demais ficam 20–25 µm "
        "atrás, enquanto em 3D 8 de 9 pontas ficam a menos de 20 µm da mais alta. Terceiro, os braços do 2D são "
        "saliências irregulares no plano, ao passo que os do 3D são regulares nas quatro faces {100}. O Cu "
        "interdendrítico chega a 4,0 %mol nos dois códigos, mas o líquido à frente da ponta é mais rico em 2D "
        "(3,22 %mol) que em 3D (2,53 %mol).")
    d.fig(FT / "01_binario_2d3d" / "fig4_tips.png",
          "Liga binária. (a) Altura da ponta mais alta; (b) velocidade da ponta; (c) mapa de altura da frente 3D aos "
          "75 ms visto de cima (os máximos locais são os troncos primários).", "tips", largura=15.5)
    d.tab(["Grandeza", "2D", "3D", "3D/2D"],
          [["Ponta mais alta aos 30 / 52,5 / 75 ms (µm)", "27 / 54 / 87", "43 / 99 / 158", "1,59 / 1,82 / 1,82"],
           ["Velocidade média da ponta, 45–75 ms (mm/s)", "1,42", "2,61", "1,84"],
           ["Espaçamento primário λ_{1} aos 75 ms (µm)", "21", "19", "0,91"],
           ["Pontas a menos de 20 µm da mais alta", "5 de 9", "8 de 9", "—"],
           ["Cu no líquido à frente da ponta, 75 ms (%mol)", "3,22", "2,53", "0,78"],
           ["Cu interdendrítico máximo, 75 ms (%mol)", "4,01", "4,02", "1,00"]],
          [7.4, 2.8, 2.8, 3.0], "Métricas de crescimento da liga binária em 2D e 3D.", "metricas")
    d.p("A Figura {fig:tips} mostra que as curvas de ponta coincidem até 15 ms: o código 3D, com outra ordem de "
        "atualização, outra forma de anisotropia, outro passo de tempo e outro gerador de ruído, reproduz o estágio "
        "plano e celular do 2D. Depois de 45 ms, a velocidade média é 2,61 mm/s em 3D e 1,42 mm/s em 2D (razão "
        "1,84). O espaçamento primário, estimado pelo número de máximos locais, é 21 µm em 2D (8,5 pontas em 180 µm) "
        "e 19 µm em 3D (7 pontas em 51 × 51 µm^{2}); o valor 3D é limitado pela largura da caixa e deve ser lido como "
        "ordem de grandeza.")
    d.p("Interpretação. As diferenças têm origem comum: o soluto rejeitado por uma ponta 2D só difunde lateralmente "
        "numa direção, enquanto a ponta 3D o descarta em toda a circunferência. Para a mesma supersaturação, a solução "
        "de Ivantsov dá número de Péclet maior para um paraboloide do que para uma parábola [@trivedi1994; @kurz2019], "
        "isto é, ponta mais rápida e camada de soluto mais fina, o que se vê no menor teor de Cu à frente das pontas "
        "3D. O mesmo argumento explica a competição mais fraca em 3D: uma ponta atrasada é menos blindada pelas "
        "vizinhas. Uma razão de velocidades próxima de dois é coerente com as comparações 2D × 3D de [!karma1998] e "
        "com as diferenças morfológicas relatadas por [!choudhury2012]. Limitação: como mostrado na Seção "
        "{sec:r_verif}, o crescimento é sustentado pelo ruído nas condições originais; a comparação vale para a "
        "geometria sob o mesmo forçamento, não para a cinética absoluta.")

    # ------------------------------------------------------------------ 5.3
    d.secao("Desempenho computacional", "r_perf")
    d.fig(FT / "01_binario_2d3d" / "fig5_perf.png",
          "Desempenho. (a) Aceleração do código 3D com OpenMP em relação a uma thread (linha vertical: 14 núcleos "
          "físicos). (b) Custo por célula e por passo de cada código e dispositivo. (c) Divisão do passo de tempo em "
          "256^{3} células.", "perf", largura=15.5)
    d.p("A Figura {fig:perf} resume as medições num notebook com processador de 14 núcleos (6 de desempenho e 8 de "
        "eficiência) e GPU RTX 4050 Laptop. O código 3D em série custa 152–159 ns por célula e passo, menos que o 2D "
        "original (204 ns), embora o seu estêncil tenha 25 pontos em vez de 13: a economia vem da anisotropia "
        "vetorial, sem funções transcendentais. Com 14 threads, a aceleração é 4,9 em 256^{3}; a GPU dá 3,9. Na malha "
        "de produção (81 milhões de células), a CPU (2,60 s por passo) é mais rápida que a GPU (3,31 s). As duas "
        "varreduras da fase consomem ~80 % do passo na GPU, e o núcleo da fase sustenta apenas ~1 % da banda de "
        "memória: ele é limitado pela aritmética em precisão dupla, que esta GPU executa a 1/64 da taxa de precisão "
        "simples. Em termos do modelo roofline [@williams2009], o núcleo está à direita do ponto de inflexão. Os "
        "ganhos de uma a duas ordens de grandeza relatados na literatura [@yamanaka2011; @shimokawabe2011] referem-se "
        "a GPU de centro de dados ou a precisão simples.")
    d.p("Essa conclusão orientou a aceleração do 2D (Tabela {tab:acel}). Contas mais baratas com resultado idêntico "
        "deram 1,36×; o esquema de Jacobi com OpenMP, ~6× em 8 threads; a transferência para GPU em precisão dupla, "
        "4,5× sobre 8 threads; e a variante com o incremento da fase em precisão simples, 8,8×, com diferença de "
        "≤ 0,02 µm na ponta (Figura {fig:gpu}).")
    d.tab(["Versão 2D", "Custo", "Ganho", "Comparação com a referência"],
          [["Original (-O2), 1000 passos em 1200 × 800", "230 s", "1×", "—"],
           ["Mesmas contas, mais baratas (-O3)", "169 s", "1,36×", "Idêntico (7 dígitos)"],
           ["Jacobi + OpenMP, 8 threads", "~37 s", "~6×", "Determinístico; frente média 2,807 × 2,821 µm"],
           ["GPU, precisão dupla (0,2 s simulados)", "5,6 ms/passo", "4,5× sobre 8 threads", "Idêntico em todos os dígitos gravados"],
           ["GPU, fase em precisão simples", "2,9 ms/passo", "8,8× sobre 8 threads", "|Δφ| ≈ 3,5 × 10^{−6}"]],
          [5.6, 3.0, 3.2, 4.2], "Etapas de aceleração do código 2D binário.", "acel")
    d.fig(FT / "06_binario_2d" / "valida_gpu_fis3.png",
          "Validação da GPU num caso direcional completo (0,2 s, 133 220 passos): ponta, altura média, desvio da altura "
          "e espaçamento dominante na CPU (fis3), na GPU em precisão dupla (fis3_gpu) e com a fase em precisão simples "
          "(fis3_gpu32); mapas de Cu aos 200 ms.", "gpu", largura=15.5)

    # ------------------------------------------------------------------ 5.4
    d.secao("Modelo 2D nas condições experimentais", "r_fis")
    d.p("Com as correções aprovadas — gradiente congelado (Equação {eq:Tdir}) com G = 9170 K/m e V = 1,19 mm/s "
        "(condições do experimento com Al–3Cu–0,5Mg a 10 mm da base [INFORMAÇÃO NECESSÁRIA: referência do "
        "experimento]), ruído de média zero, a = 1 e h quíntico —, o modelo 2D passou a descrever a solidificação "
        "direcional sem o forçamento do ruído (Tabela {tab:fis}). O h quíntico mostrou-se necessário: com h cúbico e "
        "a = 1, o líquido super-resfriado de 3 K tornou-se instável e formou uma \"espuma\" com φ ≈ 0,3 a ~1,5 mm/s.")
    d.tab(["Caso", "Configuração", "Resultado"],
          [["fis1", "Frente na liquidus, 30 ms, h cúbico", "Frente permanece na base (super-resfriamento ~0,3 K)"],
           ["fis2", "Frente em T_{L} − 3 K, 0,2 s, h cúbico", "Líquido instável; espuma em vez de dendritas"],
           ["fis3", "Igual ao fis2, h quíntico", "Frente plana 2,2 → 11 µm; células aos ~100 ms (~9–10 µm); ponta 26 µm em 0,2 s"],
           ["fis4", "Igual ao fis3 até 1,0 s", "Dendritas colunares; 3 troncos em 180 µm (λ_{1} ≈ 55–60 µm)"]],
          [1.4, 5.2, 9.4], "Casos 2D com a física corrigida (1200 × 800 células, 180 × 120 µm).", "fis")
    d.fig(FT / "06_binario_2d" / "fis4_frente.png",
          "Caso fis4: ponta (φ = 0,5), altura média e isoterma liquidus, corrigidas pelo deslocamento do referencial "
          "móvel.", "fis4f", largura=10.5)
    d.fig(FT / "06_binario_2d" / "fis4_Cu.png",
          "Caso fis4: Cu aos 40, 240, 440, 640 e 840 ms (a posição da base de cada janela está indicada no título).",
          "fis4c", largura=16.0)
    d.p("No caso fis4 (Figuras {fig:fis4f} e {fig:fis4c}), a frente passa de plana a células finas (240 ms) e a "
        "dendritas colunares com braços (a partir de 440 ms); a competição elimina as menores e restam três troncos em "
        "180 µm. A ponta chega a 474 µm em 1,0 s, e a sua velocidade sobe de 0,53 para 0,73 mm/s, ainda abaixo de "
        "V = 1,19 mm/s; o atraso em relação à isoterma liquidus é ~1,05 mm (~9,6 K) e continua a crescer, de modo que o "
        "regime não é estacionário. O espaçamento λ_{1} ≈ 55–60 µm está dentro da faixa medida experimentalmente "
        "(13–128 µm) [INFORMAÇÃO NECESSÁRIA: referência dos espaçamentos medidos], mas, com apenas três troncos, é "
        "limitado pela largura do domínio; a estimativa de Hunt e Kurz–Fisher [@hunt1984; @kurz1981] é ~150 µm. A "
        "comparação quantitativa com o experimento exige domínios mais largos, viáveis com a versão em GPU.")

    # ------------------------------------------------------------------ 5.5
    d.secao("Dados termodinâmicos e solidificação eutética", "r_calphad")
    d.fig(FT / "02_calphad" / "k_T_Al4.5Cu.png",
          "(a) Coeficiente de partição k(T) calculado por CALPHAD (bases de Hallstedt e COST507) e valor constante do "
          "modelo; (b) efeito no caminho de solidificação de Scheil da liga Al–4,5 %p Cu.", "kT", largura=15.0)
    d.p("A Figura {fig:kT} compara o coeficiente de partição constante do modelo com o calculado por CALPHAD "
        "[@otis2017]. Para Al–4,5 %p Cu, T_{L} = 921,5–922 K e T_{E} = 820,8 K; k vale ~0,103 junto à liquidus e 0,140 "
        "no eutético, de modo que o valor do modelo corresponde à temperatura eutética, e não à faixa de crescimento "
        "primário. Com k = 0,14 e liquidus linear, a regra de Scheil dá 7,8 % de eutético, contra 8,5 % do CALPHAD; "
        "um k efetivo de 0,112 reproduz a fração eutética. Num ramo separado do código, foi implementado um campo "
        "eutético homogeneizado com cinética de Jackson–Hunt e rastreamento de interface sem curvatura [@sun2007] "
        "(Figura {fig:eut}).")
    d.fig(FT / "02_calphad" / "eutetico_E6_fases.png",
          "Teste do campo eutético homogeneizado (fatia fina, resfriamento rápido): α primário φ, fração eutética "
          "(1 − φ)ψ e Cu num corte, aos 47 ms (T = 819,4 K) e 65 ms (T = 683,3 K).", "eut", largura=16.0)
    d.p("O eutético se forma no último líquido interdendrítico, enriquecido em Cu: 2,3 % do volume aos 47 ms e 7,3 % aos "
        "65 ms, quando o líquido restante cai a 0,4 %. Esse pacote (k(T), calor latente, antiaprisionamento e campo "
        "eutético) permanece separado do modelo principal e não entra nos demais resultados desta tese.")

    # ------------------------------------------------------------------ 5.6
    d.secao("Liga ternária Al–3Cu–5Nb", "r_ter")
    d.p("Com o modelo da Seção {sec:extmod}, foram feitos dois conjuntos de comparações 2D × 3D (Tabela {tab:terc}): o caso A, "
        "com resfriamento uniforme e sem gradiente, e o caso B, de solidificação direcional.")
    d.tab(["Parâmetro", "Caso A: sem gradiente", "Caso B: direcional"],
          [["Temperatura", "T = T_{0} − 19,84 t (uniforme)", "T = T_{0} − 20 t + G z; G = 100 K/mm (V = 0,2 mm/s)"],
           ["T_{0}", "933,58 K = T_{L}(x_{0}) − 3 K", "933,78 K (liquidus 28 µm acima da base)"],
           ["Malha 2D / 3D", "1200 × 800 / 170 × 170 × 700", "100 × 320 / 100 × 100 × 320 (15 µm de largura)"],
           ["Ruído; h(φ)", "Média zero (0,01); quíntico", "Média zero (0,01); quíntico"],
           ["Tempo simulado", "2D até 197,5 ms; 3D até 165 ms", "2D e 3D até 1,25 s (trechos de 100 ms)"]],
          [3.0, 6.0, 7.0], "Condições das comparações 2D × 3D da liga ternária.", "terc")
    d.subsecao("Caso A: resfriamento uniforme")
    d.fig(FT / "03_ternario_casoA" / "fig_morfologia_ternario.png",
          "Caso A: recorte de 25,5 µm do 2D (mesma largura do 3D) e corte do 3D, para Cu e Nb, aos 7,5, 30 e 52,5 ms.",
          "termorf", largura=16.0)
    d.p("Na fase de frente plana e de instabilidade inicial (Figura {fig:termorf}), os campos de Cu e Nb do 2D e do corte "
        "3D são praticamente indistinguíveis: com a frente quase plana, a difusão é perpendicular à frente e igual nas "
        "duas dimensões. O Cu (k < 1) forma uma camada enriquecida à frente da interface, com sólido pobre (~0,2 %mol); "
        "o Nb (k = 2,19) concentra-se no sólido (~2,7–2,9 %mol) e empobrece o líquido junto à interface (~1,2 %mol). "
        "Como as inclinações de liquidus têm sinais opostos, os dois efeitos se somam no super-resfriamento "
        "constitucional.")
    d.fig(FT / "03_ternario_casoA" / "fig_crescimento_ternario.png",
          "Caso A: (a) altura da ponta e altura média; (b) velocidade média da frente; (c) rugosidade (ponta − média e "
          "desvio-padrão); (d) mapa de altura da frente 3D aos 165 ms.", "tercin", largura=16.0)
    d.fig(FT / "03_ternario_casoA" / "fig_crescimento_longo.png",
          "Caso A, de 7,5 a ~200 ms: (a) altura da ponta; (b) velocidade da ponta (escala logarítmica); (c) indicador "
          "de estado pastoso (fração das células com φ > 0,5 que não chegam a φ = 0,9).", "terlongo", largura=15.0)
    d.p("Até ~120 ms, a altura média coincide em 0,01 µm e a velocidade (~0,05 mm/s) é a mesma nos dois códigos "
        "(Figura {fig:tercin}); a rugosidade cresce um pouco mais depressa em 3D a partir de ~50 ms. Depois de ~125 ms "
        "a ponta 3D acelera antes e mais que a 2D (Figura {fig:terlongo}). Parte dessa diferença é física, pelo mesmo "
        "mecanismo da liga binária. A outra parte é numérica: com G = 0, o líquido longe da frente fica cada vez mais "
        "super-resfriado (3 K no início, ~5,4 K aos 120 ms, ~6 K aos 150 ms), e, acima de ~4 K, o modelo forma o estado "
        "pastoso espúrio φ ≈ 0,5 previsto na Seção {sec:limites}. O 3D chega a esse limite aos 150 ms; o 2D, ~30 ms "
        "depois. O caso A só é válido até ~140 ms.")
    d.subsecao("Caso B: solidificação direcional")
    d.fig(FT / "04_ternario_casoB" / "compara_cadeia.png",
          "Caso B, cadeias de reinícios até 0,95 s com referencial móvel. Em cima: φ no 2D e no corte central do 3D aos "
          "0,35, 0,65 e 0,95 s. Embaixo: altura da ponta e média, rugosidade e número de células com 0,1 < φ < 0,9 por "
          "coluna (os dentes de serra vêm dos deslocamentos do referencial).", "cadeia", largura=16.0)
    d.fig(FT / "04_ternario_casoB" / "fig_casoB_2d3d.png",
          "Caso B aos 0,45, 0,85 e 1,25 s: Cu no 2D; Cu no corte 3D pela ponta mais alta; Nb no 2D; Nb no corte 3D; "
          "frente 3D (φ = 0,5) colorida pelo Cu no líquido junto à interface. z é a altura real.", "casoB", largura=16.0)
    d.p("No caso B (Figuras {fig:cadeia} e {fig:casoB}), a frente permanece plana até ~0,30 s, com altura e rugosidade "
        "iguais nos dois códigos; a instabilidade começa em ~90–100 ms em ambos. Depois, sobra uma única célula por "
        "domínio (15 µm), e a ponta 3D fica cada vez mais à frente: 52 contra 30 µm aos 0,45 s, 100 contra 77 µm aos "
        "0,85 s e 158 contra 114 µm aos 1,25 s. Entre 0,85 e 1,25 s, a ponta 3D avança a ~0,15 mm/s e a 2D a "
        "~0,09 mm/s (razão ~1,6), ambas abaixo da velocidade da isoterma (0,2 mm/s). A ponta 3D é um paraboloide de "
        "seção quase quadrada, e o líquido à frente da ponta é mais rico em Cu em 2D (3,7 e 5,1 %mol) que em 3D (3,0 e "
        "3,8 %mol), pelo mesmo mecanismo da liga binária. Com G > 0, o super-resfriamento fica limitado e não há estado "
        "pastoso: este é o par 2D × 3D fisicamente mais confiável da liga ternária.")
    d.fig(FT / "04_ternario_casoB" / "ponta_isoterma_topo.png",
          "Caso B, cadeia 2D até 1,25 s: posição real da ponta; super-resfriamento da ponta em relação à liquidus "
          "nominal T_{L}(x_{0}); Cu no topo da janela do referencial móvel (linha pontilhada: composição nominal).",
          "isoterma", largura=15.0)
    d.p("A Figura {fig:isoterma} identifica uma limitação do procedimento: o Cu no topo da janela sobe continuamente até "
        "~4,3 %mol (nominal 1,34 %mol), e o super-resfriamento da ponta em relação à liquidus nominal sobe de ~3 para "
        "~16 K. O soluto rejeitado acumula-se na janela de 48 µm, curta perante o comprimento de difusão "
        "(D_{Cu}/V ≈ 15 µm, com o perfil estendendo-se por vários D/V); isso freia as duas pontas e explica, ao menos "
        "em parte, por que nenhuma chega a 0,2 mm/s. A reposição do topo com a composição nominal foi implementada "
        "posteriormente e deve ser usada nos casos finais.")
    d.fig(FT / "04_ternario_casoB" / "slab_per_c8.png",
          "Fatia 3D periódica (600 × 6 × 400 células; 90 × 60 µm), último trecho da cadeia (~0,9–0,95 s): Cu, Nb, "
          "posição da ponta e perfis médios.", "slabper", largura=15.5)
    d.p("Com contorno periódico em vez de espelho (Figura {fig:slabper}), formam-se três dendritas com braços laterais e "
        "interface limpa; houve dois surtos de alcance da isoterma (~0,9 mm/s aos ~430 ms e ~0,33 mm/s aos ~850 ms), "
        "depois dos quais a ponta voltou a ~0,2 mm/s.")

    # ------------------------------------------------------------------ 5.7
    d.secao("Balanço de energia", "r_en")
    d.fig(FT / "05_energia" / "demo_tau.png",
          "Balanço global de energia no 2D (300 × 200, 75 ms, semente fixa): (a) temperatura média com Fourier e com a "
          "equação de onda para vários τ; (b) diferença |T_{onda} − T_{Fourier}|; (c) desvios em função de τ, com as "
          "faixas de τ de elétrons e fônons.", "tau", largura=16.0)
    d.p("A Figura {fig:tau} mostra que, para τ = 10^{−15} e 10^{−12} s, a forma relativística (Equação {eq:onda}) é idêntica "
        "bit a bit à de Fourier; a diferença só aparece para τ ≥ 10^{−6} s e chega a 2,4 K com τ = 10^{−3} s. Com τ "
        "físico (elétrons ~10^{−15}–10^{−14} s; fônons ~10^{−12}–10^{−11} s), a forma relativística não altera nada nesta "
        "escala; ela só importaria em processos de picossegundos a nanossegundos.")
    d.fig(FT / "05_energia" / "comp_final.png",
          "2D (300 × 200) e 3D (100 × 100 × 200) com ruído de média zero, com e sem balanço de energia: temperatura, "
          "fração sólida, altura da frente e cortes de Cu aos 45 ms.", "comp", largura=16.0)
    d.p("Com o ruído original, o balanço de energia mostrou que o crescimento com temperatura imposta não conserva "
        "energia: remover o calor latente de f_{s} = 0,34 em 75 ms exigiria extrair calor a ~1450 K/s, e não a "
        "19,84 K/s. Com ruído de média zero (Figura {fig:comp}), sem energia, a semente derrete em 2D e em 3D, porque "
        "T fica acima da liquidus até ~55 ms; com energia, a fusão inicial absorve calor latente, leva T à liquidus "
        "em ~1 ms e a semente sobrevive. Depois, ⟨h⟩ cresce a Ṫc_{p}/L ≈ 0,059 s^{−1}, imposto pela extração de calor e "
        "igual nas duas dimensões. O 3D fica até ~0,2 K mais super-resfriado entre 10 e 50 ms — hipótese não "
        "verificada: efeito da curvatura dupla na relação de Gibbs–Thomson — e os dois convergem aos 75 ms.")

    # ------------------------------------------------------------------ 5.8
    d.secao("Escoamento termossolutal e grãos livres", "r_esc")
    d.fig(FT / "07_escoamento" / "esc_h100.png",
          "Escoamento acoplado na solidificação direcional horizontal (g ao longo de x, N = 100): Cu aos 200 ms sem e "
          "com escoamento (vetores de q) e conservação do soluto nos dois casos.", "esc", largura=14.5)
    d.p("Na solidificação direcional horizontal (Figura {fig:esc}), a camada densa rica em Cu acima das células escoa "
        "no sentido de g a ~10 µm/s e o líquido leve retorna por cima; entre as células, a velocidade é ~100 vezes "
        "menor. O Cu médio coincide com o do caso sem escoamento em 6 dígitos. O efeito na frente em 0,2 s é pequeno "
        "(ponta +0,08 µm): numa cavidade fechada de 180 µm, a convecção natural é fraca perante V = 1,19 mm/s "
        "(Pe ≈ 0,5 na escala do domínio). Os resultados independem de N entre 50 e 100 (campo de velocidade com "
        "diferença ≤ 4 % ponto a ponto).")
    d.fig(FT / "07_escoamento" / "flu_a.png",
          "Grãos livres com densidade de sítios de 10^{9} m^{−2} (liga sem refinador), ΔT_{N} = 3,5 ± 0,5 K e "
          "r_{0} = 2,5 µm: φ aos 5, 70, 135 e 200 ms; Cu e velocidade; afundamento e diâmetro equivalente do grão.",
          "flua", largura=16.0)
    d.fig(FT / "07_escoamento" / "flu_refin.png",
          "Grãos livres com densidade de 10^{11} m^{−2} (liga refinada), ΔT_{N} = 1,0 ± 0,3 K e r_{0} = 1,5 µm, aos 10, "
          "50, 100 e 200 ms.", "flur", largura=16.0)
    d.p("Com densidade de liga sem refinador (Figura {fig:flua}), o domínio recebeu 16 sítios e apenas um nucleou; o "
        "grão tornou-se uma dendrita equiaxial de ~37 µm em 200 ms, desceu ~2,5 µm e foi levado de volta pela célula "
        "de convecção (até ~29 µm/s). Com densidade de liga refinada (Figura {fig:flur}), 2126 sítios produziram 38 "
        "grãos, todos nos primeiros 10 ms; os grãos ficaram a ~25 µm uns dos outros, numa rede quase regular. Esse "
        "espaçamento é a assinatura da folga mínima de r_{0} + 6W ≈ 11,5 µm exigida pelo código para colocar uma "
        "semente (Seção {sec:extmod}): cabem ~40 quadrados desse tamanho no domínio. O número de grãos foi fixado pela "
        "folga, e não pela física. Os grãos enriqueceram o líquido (Cu de ~2 para 2,7–3 %mol), apagaram o "
        "super-resfriamento e bloquearam a frente colunar.")
    d.p("Esses resultados explicam por que não surgem \"muitos núcleos pequenos\" nessas condições: há poucos sítios "
        "sem refinador; com G = 9170 K/m e V = 1,19 mm/s, o super-resfriamento à frente das células fica numa camada "
        "de ~2D/V ≈ 5 µm, onde a folga do código impede sementes, e mais longe o gradiente aquece o líquido — pelo "
        "critério de [!hunt1984], o regime é colunar; e a convecção de micrômetros por segundo numa cavidade de "
        "180 µm não fragmenta braços. Na peça, grãos pequenos vêm de fragmentos arrastados pela convecção "
        "macroscópica, de núcleos da parede fria e de refinadores, mecanismos ausentes numa cavidade fechada.")

    # ------------------------------------------------------------------ 5.9
    N = "[INFORMAÇÃO NECESSÁRIA"
    FA = FT / "08_alcusi"
    d.secao("Liga ternária Al–6Cu–xSi: efeito do Si e da largura da interface", "r_cusi")
    d.p("O modelo ternário não diluído foi aplicado a ligas Al–6 %p Cu–x %p Si (x = 1, 2 e 3), com o Cu fixo, para "
        "investigar o efeito do teor de Si na morfologia dendrítica. Os dados termodinâmicos foram calculados com o "
        f"pycalphad [@otis2017] e a base Al–Cu–Si de Hallstedt et al. (2015) {N}: referência completa da base "
        "AlCuSi-15Hal, a verificar no Crossref], pelo mesmo procedimento da liga Al–3Cu–5Nb, que segue os princípios "
        "de acoplamento entre a termodinâmica da liga e o campo de fases revistos por [!wang2015]: liquidus da fase "
        "CFC ao longo de x_{Cu} (com x_{Si} nominal) e de x_{Si} (com x_{Cu} nominal), combinadas aditivamente, e "
        "coeficientes de partição k_{i} = x_{i}^{CFC}/x_{i}^{L} no liquidus (Tabela {tab:cusi_termo}). O empuxo "
        "solutal usou β_{Cu} = −0,9 e β_{Si} = +0,1 por fração mássica; o valor do Si, que torna o líquido um pouco "
        f"mais leve, é uma estimativa {N}: fonte de β_{{Si}}].")
    d.tab(["Liga (%p)", "x_{Cu}; x_{Si}", "T_{L}(x_{0}) (K)", "k_{Cu}; k_{Si}", "m_{Cu}; m_{Si} (K)"],
          [["Al–6Cu–1Si", "0,02640; 0,00995", "911,10", "0,107; 0,113", "−609; −665"],
           ["Al–6Cu–2Si", "0,02641; 0,01992", "904,41", "0,111; 0,114", "−625; −672"],
           ["Al–6Cu–3Si", "0,02642; 0,02989", "897,62", "0,115; 0,116", "−641; −680"]],
          [3.0, 3.6, 2.6, 3.0, 3.4],
          "Dados termodinâmicos das ligas Al–6Cu–xSi (pycalphad, base Al–Cu–Si de Hallstedt et al., 2015); m_{i} é a "
          "inclinação da liquidus em fração molar.", "cusi_termo")
    d.p("O intervalo de solidificação dessas ligas é grande: ΔT_{0} = m c_{0}(1 − k)/k ≈ 130 K só pelo Cu e ≈ 50–155 K "
        "pelo Si, contra ~35 K na liga Al–3Cu–5Nb. Na solidificação direcional (T = T_{0} − Ṫt + Gy, com G = 10^{6} K/m), "
        "a 0,2 mm/s a frente permaneceu plana por 200 ms, porque o transiente inicial da camada de soluto, "
        "D/(kV^{2}) ≈ 0,65 s, é muito mais longo que o tempo simulado e, num domínio fechado de 60 µm, o líquido distante "
        "se enriquece. Com V de 0,5 a 2 mm/s, domínio de 90 × 150 µm e ruído de amplitude 0,05, formaram-se dendritas "
        "colunares (Figura {fig:cusi_grossa}), mas as pontas e a metade superior dos troncos ficaram num estado pastoso "
        "(φ ≈ 0,5–0,7), com o sólido salpicado de bolsões de líquido. É o mesmo limite de ~4 K de super-resfriamento "
        "local discutido na Seção {sec:r_ter}: com o intervalo de solidificação dessa liga, o super-resfriamento da "
        "ponta ultrapassa o limite já a 0,5 mm/s, e para ficar abaixo dele seria preciso V ≲ 0,03 mm/s, inviável pelo "
        "transiente. Reduzir o Si de 3 para 1 %p não removeu o estado pastoso, porque o Cu, sozinho, responde pela maior "
        "parte do intervalo.")
    d.fig(FA / "alcusi2_120ms.png",
          "Al–6Cu–3Si com interface de 0,6 µm (Δx = 0,15 µm), sem escoamento, aos 120 ms: φ, Cu, Si e perfis médios "
          "para V = 0,5, 1 e 2 mm/s. O tracejado é a isoterma liquidus T_{L}(x_{0}).", "cusi_grossa", largura=16.0)
    d.p("Nessa malha, a convecção teve efeito desprezível (Figura {fig:cusi_conv}). Na liga Al–6Cu–3Si a 1 mm/s, a "
        "convecção natural ficou em ~5 µm/s e a tampa deslizante a 3 mm/s gerou recirculação forte no líquido, mas que "
        "quase não penetra na zona dendrítica: aos 120 ms, a ponta ficou em 98,2, 98,8 e 99,0 µm e a fração sólida em "
        "0,475, 0,475 e 0,474 (sem escoamento, natural e tampa), com o Cu e o Si no sólido iguais em três algarismos. "
        "Nessa escala (cavidade de 90 µm, V = 1 mm/s, espaçamento de ~8 µm), a solidificação é rápida demais para a "
        "convecção alterar a morfologia.")
    d.fig(FA / "cusi_conv_fase.png",
          "Al–6Cu–3Si (interface de 0,6 µm, G = 10^{6} K/m, V = 1 mm/s): φ aos 30, 60, 90 e 120 ms sem escoamento, com "
          "convecção natural e com tampa a 3 mm/s; linhas de corrente em preto.", "cusi_conv", largura=16.0)
    d.p("Como o limite de ~4 K escala com a altura da barreira, W_{0}/ΔS_{v}, e W_{0} ∝ σ/λ, reduzir à metade a "
        "largura da interface mantendo σ dobra o limite. No código, a largura é λ = 4Δx e W_{0}, ε_{0}, a mobilidade de "
        "interface fina e o passo de tempo são recalculados a partir de Δx; com Δx = 0,075 µm, λ passou de 0,6 para "
        "0,3 µm, W_{0} de 2,01 × 10^{6} para 3,99 × 10^{6} J/m^{3}, ε_{0} de 5,57 × 10^{−4} para 3,95 × 10^{−4} (J/m)^{1/2} "
        "e Δt de 1,5 × 10^{−6} para 3,75 × 10^{−7} s. Com essa interface, nas mesmas condições (G = 10^{6} K/m, "
        "V = 1 mm/s, domínio de 45 × 75 µm), o estado pastoso desapareceu: troncos e braços são sólido pleno, com "
        "interface nítida, e surgem braços secundários (Figura {fig:cusi_fina}). Apenas os 2–3 µm mais altos da ponta "
        "ficam parcialmente pastosos (Tabela {tab:cusi_80}). Esse resultado mostra que o estado pastoso é um artefato "
        "da largura da interface, e não da física da liga, e indica que a convergência com λ é o caminho para "
        "simulações quantitativas dessas ligas.")
    d.fig(FA / "fina_serie.png",
          "Al–6Cu–xSi (x = 1, 2 e 3 %p) com interface de 0,3 µm (Δx = 0,075 µm), G = 10^{6} K/m e V = 1 mm/s, sem "
          "escoamento: φ aos 40, 60 e 80 ms.", "cusi_fina", largura=15.0)
    d.tab(["Aos 80 ms", "Escoamento", "1 %p Si", "2 %p Si", "3 %p Si"],
          [["Altura da ponta (µm)", "sem", "71,4", "70,2", "68,4"],
           ["", "natural", "71,9", "70,0", "70,0"],
           ["", "tampa 3 mm/s", "72,2", "72,1", "70,0"],
           ["Fração pastosa na ponta", "sem", "0,13", "0,17", "0,19"],
           ["", "natural", "0,15", "0,18", "0,16"],
           ["", "tampa 3 mm/s", "0,12", "0,13", "0,16"]],
          [4.4, 2.8, 2.4, 2.4, 2.4],
          "Ligas Al–6Cu–xSi com interface de 0,3 µm, sem escoamento, com convecção natural e com tampa deslizante a "
          "3 mm/s. Fração pastosa: fração das células com 0,3 < φ < 0,7 nos 10 µm abaixo da ponta.", "cusi_80")
    d.p("Com o Cu fixo, o aumento do Si reduz levemente a velocidade da ponta e aumenta a fração pastosa na ponta "
        "(Tabela {tab:cusi_80}). A morfologia muda de forma qualitativa (Figura {fig:cusi_fina}): com 1 %p Si, os troncos "
        "são mais grossos e os braços secundários mais curtos, alguns já incorporados ao tronco; com 3 %p Si, os braços "
        "são mais numerosos, finos e irregulares, e as pontas mais ramificadas. Essa tendência é coerente com a "
        "observação experimental de aumento da degeneração dos braços secundários com o teor de Si a Cu constante "
        f"{N}: fonte, teores de Si e condições (V, G) do estudo experimental]. A medida quantitativa de λ_{{2}} pelo "
        "espectro das colunas ficou limitada pelo tamanho da janela, e a largura de 45 µm comporta apenas 4–5 troncos; a "
        "comparação numérica com λ_{2} experimental exige contar os braços ao longo de cada tronco e um domínio mais "
        "largo.")
    d.p("A mesma série foi repetida com convecção natural e com a tampa deslizante a 3 mm/s (Figura {fig:cusi_fina_esc} "
        "e Tabela {tab:cusi_80}). A convecção natural é praticamente nula nessa escala: a velocidade máxima no líquido "
        "acima das pontas ficou em 0,3–0,4 µm/s aos 80 ms, e a média no líquido interdendrítico em ~0,08 µm/s, muito "
        "abaixo da velocidade da frente (1 mm/s). As diferenças de altura da ponta em relação ao caso sem escoamento "
        "(−0,2 a +1,6 µm) são da ordem das flutuações entre troncos vizinhos, e a morfologia é a mesma. Com a tampa, o "
        "líquido acima das pontas escoa a ~2,9 mm/s e a recirculação penetra entre os troncos, com velocidade média de "
        "~0,16–0,18 mm/s no líquido interdendrítico. Ainda assim, o efeito sobre a microestrutura é pequeno: as pontas "
        "avançam 0,8–1,9 µm (1–3 %) em relação ao caso sem escoamento, a fração pastosa na ponta cai levemente "
        "(0,19 → 0,16 com 3 %p Si) e os braços secundários não mostram inclinação sistemática contra o escoamento. "
        "Em todos os regimes, a ordem das ligas se mantém: a ponta fica mais atrasada e os braços mais finos e "
        "irregulares com o aumento do Si. Portanto, nas condições simuladas (V = 1 mm/s, espaçamento primário de "
        "~10 µm), a tendência de degeneração dos braços secundários com o Si é um efeito termodinâmico e difusivo, "
        "e não do escoamento. Uma ressalva é que, aos 80 ms, as pontas estão a apenas 3–5 µm do topo do domínio, onde "
        "atua a tampa; por isso a série foi repetida num domínio maior, descrito a seguir.")
    d.fig(FA / "fina_esc_80ms.png",
          "Al–6Cu–xSi (x = 1, 2 e 3 %p) com interface de 0,3 µm (Δx = 0,075 µm), G = 10^{6} K/m e V = 1 mm/s, aos 80 ms: "
          "sem escoamento, com convecção natural e com tampa deslizante a 3 mm/s. φ em azul (líquido) a vermelho "
          "(sólido).", "cusi_fina_esc", largura=15.0)
    d.p("Pelo cálculo de Scheil, o líquido dessas ligas termina a solidificação em eutético: na liga com 3 %p Si, o "
        "eutético binário α + Si começa a 823 K, com 70 % de sólido, e o ternário α + Al_{2}Cu + Si a 797 K, somando "
        "0,30 de eutético; com 2 e 1 %p Si, o eutético binário começa a 814 K (α + Si) e a 798,5 K (α + Al_{2}Cu), e a "
        "fração total cai para 0,21 e 0,14. Para seguir a solidificação até o fim, a série com interface de 0,3 µm foi "
        "repetida com o fechamento eutético da Seção {sec:extmod}, num domínio de 1200 × 1800 células (90 × 135 µm), "
        "até 115 ms, quando a base do domínio passa pelo eutético ternário e as pontas ainda estão ~30 µm abaixo do "
        "topo. Cada caso, com 307 371 passos, levou 3,7 h na GPU sem escoamento e 4,3–5,2 h com escoamento, graças à "
        "versão 2D em GPU com a fase em precisão simples (Seção {sec:ext3d}).")
    d.p("No caso com 3 %p Si sem escoamento (Figura {fig:cusi_eut}), o eutético nucleia no líquido interdendrítico perto "
        "da base por volta de 70 ms e, a partir daí, a frente eutética sobe com a isoterma, sempre a ~830 K: 16 µm aos "
        "80 ms, 36 µm aos 100 ms e 51 µm aos 115 ms. O eutético preenche os canais e os bolsões entre os braços de α "
        "e, por isso, reproduz o negativo da forma dendrítica, mas a frente em si é quase plana, com diferenças de "
        "2–3 µm entre canais vizinhos. Abaixo dela, o líquido é todo convertido, e a fração de eutético na faixa já "
        "solidificada, 0,28, concorda com a do Scheil (0,30) (Tabela {tab:cusi_eut}). A frente fica ~7 K acima do "
        "início do eutético α + Si no Scheil (823 K), porque a liquidus do α do modelo, construída por superposição "
        "das inclinações de cada soluto, fica 3–7 K acima da do CALPHAD perto da calha eutética, e o líquido chega à "
        "calha com menos sólido formado. No domínio maior, a ponta aos 80 ms ficou em 69,6 µm, contra 68,4 µm no "
        "domínio de 45 × 75 µm, o que confirma que a altura da ponta não era limitada pela largura nem pelo topo.")
    d.fig(FA / "grande_Si3_115ms.png",
          "Al–6Cu–3Si com fechamento eutético, sem escoamento, domínio de 90 × 135 µm (Δx = 0,075 µm, G = 10^{6} K/m, "
          "V = 1 mm/s), aos 60, 80, 100 e 115 ms: α em vermelho, líquido em azul e eutético, (1 − h)ψ, em amarelo. Os "
          "tracejados são as isotermas do início do eutético α + Si (823 K) e do eutético ternário (797 K) no cálculo "
          "de Scheil.", "cusi_eut", largura=16.0)
    d.p("A comparação entre as ligas e os regimes de escoamento aos 115 ms está na Figura {fig:cusi_eut_serie} e na "
        "Tabela {tab:cusi_eut}. Com 2 %p Si, a frente eutética fica a 823 K, 9 K acima do Scheil, e a fração de "
        "eutético é 0,20, contra 0,21. Com 1 %p Si, o eutético começa abaixo de ~800 K, e aos 115 ms a base do domínio "
        "acabou de passar por essa temperatura: há apenas uma faixa fina de eutético junto à base, e o líquido "
        "residual está quase todo em pequenos bolsões entre os braços. Assim, a fração e a temperatura de início do "
        "eutético crescem com o Si, como no Scheil, e a ordem das ligas na ponta se mantém (72,3, 71,3 e 69,6 µm aos "
        "80 ms). Nas três ligas, a convecção natural e a tampa a 3 mm/s mudaram a ponta aos 80 ms em no máximo 0,9 µm "
        "e aos 115 ms em no máximo 1,3 µm, a frente eutética em menos de 0,6 K e a fração de eutético em menos de "
        "0,003: no domínio maior, com as pontas longe do topo, confirma-se que o escoamento não altera nem a "
        "microestrutura dendrítica nem o eutético nessas condições.")
    d.tab(["Aos 80 ms e 115 ms", "Escoamento", "1 %p Si", "2 %p Si", "3 %p Si"],
          [["Ponta aos 80 ms (µm)", "sem", "72,3", "71,3", "69,6"],
           ["", "natural", "73,2", "70,8", "69,3"],
           ["", "tampa 3 mm/s", "72,6", "71,5", "68,8"],
           ["Frente eutética aos 115 ms (K)", "sem", "804", "823", "830"],
           ["", "natural", "804", "823", "831"],
           ["", "tampa 3 mm/s", "804", "823", "831"],
           ["Fração de eutético aos 115 ms", "sem", "—", "0,20", "0,28"],
           ["", "natural", "—", "0,21", "0,28"],
           ["", "tampa 3 mm/s", "—", "0,21", "0,27"],
           ["Fração de eutético (Scheil)", "—", "0,14", "0,21", "0,30"]],
          [4.4, 2.8, 2.4, 2.4, 2.4],
          "Ligas Al–6Cu–xSi com fechamento eutético, domínio de 90 × 135 µm. Frente eutética: linha mais alta em que "
          "mais de 2 % das células têm (1 − h)ψ > 0,3. Fração de eutético: média de (1 − h)ψ de 10 µm acima da base até "
          "5 µm abaixo da frente (—: faixa convertida menor que 5 µm). Scheil: eutético binário mais ternário "
          "(pycalphad, Hallstedt et al., 2015).", "cusi_eut")
    d.fig(FA / "serie_eut_115ms_3x3.png",
          "Al–6Cu–xSi com fechamento eutético aos 115 ms (90 × 135 µm): linhas com 1, 2 e 3 %p Si; colunas sem "
          "escoamento, com convecção natural e com tampa deslizante a 3 mm/s. α em vermelho, líquido em azul "
          "e eutético em amarelo; o tracejado é o início do eutético binário no cálculo de Scheil.",
          "cusi_eut_serie", largura=12.0)
    d.p("O fechamento homogeneizado dá a fração, a posição e a temperatura da frente eutética, mas não a morfologia do "
        "eutético. Com a frente presa à isoterma (V = 1 mm/s), o espaçamento de Jackson–Hunt seria de alguns décimos "
        "de micrômetro, da ordem da largura da interface; além disso, o eutético α + Si é irregular, com o Si facetado, "
        "e, nos canais de 1–3 µm entre os braços, tende a crescer divorciado, com o α do eutético depositando-se sobre "
        "os braços existentes. Resolver essa morfologia exige um modelo multifásico com uma fase por sólido "
        "[@nestler2000; @hotzer2015] e malha ~4 vezes mais fina, viável apenas numa janela de um canal interdendrítico.")

    # ------------------------------------------------------------------ 5.10
    FL = FT / "09_lingotes"
    d.secao("Reprodução do espaçamento dendrítico secundário nos lingotes", "r_ling")
    d.p("O último objetivo foi reproduzir, posição a posição, o espaçamento dendrítico secundário λ_{2} medido no "
        "lingote direcional horizontal da liga Al–3Cu–5Nb–0,1Fe "
        f"{N}: referência completa de Mendes et al. (2023)], nas posições P = 5, 10, 15, 20, 30, 50, 70 e 90 mm da "
        "base. Em cada posição foram usados o gradiente térmico G, a velocidade da isoterma liquidus V_{L}, a taxa de "
        "resfriamento e o tempo local de solidificação t_{SL} experimentais (de 20,2 s a 5 mm a 254,1 s a 90 mm). O Fe "
        "foi desprezado e a liga foi tratada como Al–Cu–Nb, com os dados CALPHAD da Seção {sec:r_ter}.")
    d.subsecao("Protocolo em duas etapas")
    d.p("Simular t_{SL} inteiro com a malha fina do crescimento é inviável (de 10^{6} a 10^{7} passos). Cada posição "
        "foi, por isso, simulada em duas etapas. Na etapa 1 (crescimento), troncos colunares crescem a partir de "
        "sementes com G e V_{L} experimentais até a ponta se afastar da base. Na etapa 2 (resfriamento), uma fatia da "
        "zona pastosa abaixo das pontas é recortada e resfriada à taxa experimental até o fim de t_{SL}. A cada trecho "
        "da etapa 2 a malha é engrossada 1,5 vez, até Δx = 0,675 µm, porque os braços engrossam e a escala a resolver "
        "cresce com o tempo. Na etapa 2 o ruído é nulo, para que o engrossamento dos braços resulte só da difusão e "
        "da capilaridade. Nas posições de 30 a 90 mm, a janela tem 300 µm de largura, cerca de cinco vezes o maior "
        "λ_{2} medido; nas de 5 a 20 mm, onde λ_{2} é menor, a janela é a da primeira série de simulações.")
    d.p("Nas posições mais lentas, a etapa 2 foi dividida em trechos de no máximo 10 s, com reinício a partir da "
        "última saída. Isso foi necessário por uma instabilidade numérica que surgiu entre ~831 e 850 K com "
        "Δx = 0,675 µm: um padrão alternado de Cu na escala da malha que leva a concentrações negativas ou a NaN. "
        "Reiniciar a partir de uma saída anterior ao defeito, regravada com a precisão de saída, contornou a "
        "instabilidade em todos os casos. Reiniciar da mesma saída, sem ruído, repete a mesma conta e o mesmo "
        "defeito; por isso, quando um trecho falha, recua-se uma saída. Todos os campos usados nas medidas foram "
        "verificados quanto a NaN e a Cu < 0. A causa da instabilidade não foi corrigida no código; ela é um ponto em "
        "aberto do esquema ternário com malha grossa.")
    d.subsecao("Medida de λ₂")
    d.p("No fim da etapa 2, quase todo o líquido já se converteu e restam bolsas ricas em Cu entre os braços "
        "(Figura {fig:ling_bracos}). Por isso, λ_{2} foi medido no campo de Cu, como na metalografia: em cada coluna "
        "do domínio, paralela aos troncos, localizam-se os picos de Cu do líquido interdendrítico e calcula-se o "
        "espaçamento entre picos vizinhos; λ_{2} é a mediana desses espaçamentos em todas as colunas. Uma medida "
        "alternativa, pelo espaçamento entre bolsas de líquido (φ < 0,8), foi abandonada: nos t_{SL} longos as bolsas "
        "coalescem e restam poucas (três a 90 mm), o que tornava a medida instável.")
    d.fig(FL / "bracos_Nb_P90.png",
          "Al–3Cu–5Nb–0,1Fe na posição de 90 mm (G = 866 K/m, V_{L} = 0,274 mm/s, t_{SL} = 254,1 s): etapa 1 aos "
          "0,91 s e etapa 2 aos 2,9, 7,3 e 253,2 s (tempo da etapa 2), janela de 300 µm. Sólido em vermelho, "
          "líquido em azul.", "ling_bracos", largura=16.0)
    d.subsecao("Resultados")
    d.tab(["P (mm)", "t_{SL} (s)", "λ_{2} exp. (µm)", "λ_{2} PF (µm)", "Desvio (%)", "MRB–DM (µm)"],
          [["5", "20,2", "21,2", "22,9", "+8,0", "22,3"],
           ["10", "37,1", "27,7", "26,8", "−3,4", "27,7"],
           ["15", "52,9", "32,4", "34,8", "+7,3", "31,5"],
           ["20", "68,0", "36,3", "38,7", "+6,8", "34,5"],
           ["30", "97,1", "42,4", "44,1", "+3,9", "39,1"],
           ["50", "151,8", "51,7", "45,9", "−11,3", "45,9"],
           ["70", "203,9", "59,0", "48,6", "−17,6", "51,1"],
           ["90", "254,1", "65,0", "58,7", "−9,6", "55,3"]],
          [2.0, 2.4, 3.0, 3.0, 2.4, 3.0],
          "Espaçamento dendrítico secundário na liga Al–3Cu–5Nb–0,1Fe: experimental, campo de fases 2D (perfil de "
          "Cu) e previsão do modelo MRB com Γ_{MD} (λ_{2} = 7,61 t_{SL}^{0,358} µm, Seção {sec:mod_md}). Desvio do "
          "campo de fases em relação ao experimental.", "ling_nb")
    d.p("O campo de fases acompanha o experimental em toda a faixa (Tabela {tab:ling_nb} e Figura {fig:ling_sdas}), "
        "com desvio médio absoluto de 8,5 %. De 5 a 30 mm o desvio fica entre −3,4 e +8,0 %, dentro da dispersão das "
        "medidas. De 50 a 90 mm o campo de fases fica abaixo, com o maior desvio a 70 mm (−17,6 %). O ajuste das oito "
        "posições dá λ_{2} = 8,12 t_{SL}^{0,353} µm, praticamente sobre a previsão do modelo MRB com Γ_{MD} "
        "(7,61 t_{SL}^{0,358} µm), da qual difere em 6,6 % em média. O ajuste dos pontos experimentais, "
        "5,59 t_{SL}^{0,443} µm, tem expoente maior, e é essa diferença de expoente que separa as curvas nos t_{SL} "
        "longos.")
    d.fig(FL / "SDAS_tSL_Nb_PF.png",
          "λ_{2} em função de t_{SL} na liga Al–3Cu–5Nb–0,1Fe: pontos experimentais com barras de dispersão, campo de "
          "fases 2D (círculos vermelhos, perfil de Cu) e seu ajuste (pontilhado vermelho), modelo de "
          "[!rappaz1999] e modelo MRB com Γ de primeira e de segunda ordem e com Γ_{MD}.", "ling_sdas", largura=14.0)
    d.p("A concordância entre o campo de fases e o MRB com Γ_{MD} é significativa porque os dois cálculos são "
        "independentes: o campo de fases usa a energia de interface σ e não recebe Γ_{MD} nem Γ(∇T) (Seção "
        "{sec:mod_md}), e chega ao mesmo expoente (0,353 contra 0,358), próximo de 1/3 do engrossamento controlado "
        "pela difusão. A diferença para o experimental nas posições lentas tem candidatos conhecidos: o 2D, em que o "
        "engrossamento pelos braços vizinhos difere do 3D; a janela de 300 µm, que nos t_{SL} longos contém poucas "
        "bolsas e dá dispersão maior (quartis de 50 a 95 µm a 90 mm); o Fe desprezado; e a difusividade do Nb no "
        "líquido, que é um valor assumido (Seção {sec:extmod}). Separar esses efeitos exigiria repetir as posições "
        "lentas com várias realizações do ruído da etapa 1 e com janelas maiores. "
        f"{N}: resultados da liga Al–0,8Si–0,6Mg–0,2Fe, em simulação nas posições de 50 a 90 mm].")

    # ------------------------------------------------------------------ 5.11
    d.secao("Discussão: o 2D pode substituir o 3D?", "r_disc")
    d.tab(["Aspecto", "2D reproduz o 3D?", "Evidência"],
          [["Frente plana e início das células (binária)", "Sim", "Mesma altura até ~15 ms (Figura {fig:tips})"],
           ["Velocidade de ponta colunar (binária)", "Não", "3D 1,84× mais rápido (Tabela {tab:metricas})"],
           ["Espaçamento primário (binária)", "Parecido", "19 × 21 µm; 3D limitado pela caixa"],
           ["Frente plana e campos de soluto (ternária)", "Sim", "Diferença < 1 % até ~120 ms (A) e ~350 ms (B)"],
           ["Início da instabilidade (ternária)", "Sim, qualitativamente", "Mesma escala de ondulação"],
           ["Velocidade de ponta colunar (ternária)", "Não", "3D ~1,6× mais rápido no fim do caso B"],
           ["Balanço de energia", "Sim", "Mesma taxa de ⟨h⟩; T converge aos 75 ms"],
           ["Validade com G = 0 após ~140 ms", "Nenhum dos dois", "Estado pastoso acima de ~4 K"],
           ["Estado pastoso (Al–6Cu–xSi)", "Artefato de λ", "Some com λ = 0,3 µm (Figura {fig:cusi_fina})"],
           ["Efeito do Si × escoamento (Al–6Cu–xSi)", "Si domina", "Ponta muda ≤ 3 % com tampa (Tabela {tab:cusi_80})"],
           ["Eutético final (Al–6Cu–xSi)", "Fração como no Scheil", "0,28 × 0,30 (3 %p Si); frente ~7 K acima (Tabela {tab:cusi_eut})"],
           ["λ_{2} do lingote (Al–3Cu–5Nb–0,1Fe, 2D)", "Sim, como o MRB–DM", "Desvio médio de 8,5 % do experimental (Tabela {tab:ling_nb})"]],
          [5.6, 3.2, 7.2], "Síntese da comparação 2D × 3D.", "sintese")
    d.p("Nas duas ligas o padrão é o mesmo (Tabela {tab:sintese}): o 2D e o 3D coincidem enquanto a frente é plana ou "
        "formada por células rasas e se separam quando as pontas se alongam, com o 3D sempre mais rápido e com camada "
        "de soluto mais fina. Esse comportamento concorda com a teoria de crescimento de pontas [@trivedi1994] e com "
        "as comparações quantitativas da literatura [@karma1998; @choudhury2012], e é obtido aqui sem mudar o modelo, "
        "os parâmetros ou o forçamento entre as dimensões. O código 2D é, portanto, um bom substituto do 3D para a "
        "frente plana, a camada de soluto, o início da instabilidade e o balanço de energia, e serve para estudar "
        "tendências — como o efeito do escoamento — em domínios que o 3D não alcança no hardware disponível. Para "
        "valores absolutos de velocidade de ponta e de espaçamento primário, o 2D precisa ser calibrado contra o 3D "
        "ou apresentado como estimativa. Em todos os casos, a validade dos resultados está condicionada aos limites "
        "do modelo WBM–KKS: super-resfriamento local abaixo de ~4 K com a interface de 0,6 µm — limite que dobra ao "
        "reduzir a interface à metade (Seção {sec:r_cusi}) — e interpretação cautelosa das velocidades "
        "absolutas enquanto não houver antiaprisionamento [@echebarria2004].")
