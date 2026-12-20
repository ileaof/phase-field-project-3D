# -*- coding: utf-8 -*-
"""Elementos pre-textuais, Capitulos I, III e VI, referencias e apendice."""
from tdoc import REFS, ref_abnt, ordem_ref, CITADAS
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

N = "[INFORMAÇÃO NECESSÁRIA"
AUTOR = "WALTER JESUS DA COSTA MARTINS FILHO"
TITULO = "EXTENSÃO DE UM MODELO DE CAMPO DE FASES BIDIMENSIONAL PARA TRÊS DIMENSÕES NA SOLIDIFICAÇÃO DE LIGAS DE ALUMÍNIO"
SUB = "comparação 2D × 3D nas ligas Al–Cu e Al–3Cu–5Nb, desempenho em CPU e GPU e extensões para energia e escoamento"


def _centro(d, txt, bold=False, size=12, antes=0, depois=0):
    d.p(txt, recuo=False, align="c", bold=bold, size=size, antes=antes, depois=depois)


def pretextuais(d):
    # ---------------- capa
    _centro(d, "UNIVERSIDADE FEDERAL DO PARÁ", bold=True)
    _centro(d, "INSTITUTO DE TECNOLOGIA", bold=True)
    _centro(d, f"PROGRAMA DE PÓS-GRADUAÇÃO EM {N}: nome do programa]", bold=True)
    _centro(d, AUTOR, bold=True, antes=90)
    _centro(d, TITULO, bold=True, antes=110)
    _centro(d, SUB[0].upper() + SUB[1:], antes=6)
    _centro(d, "BELÉM – PA", bold=True, antes=150)
    _centro(d, f"{N}: ano da defesa]", bold=True)
    d.quebra()
    # ---------------- folha de rosto
    _centro(d, AUTOR, bold=True)
    _centro(d, TITULO, bold=True, antes=90)
    _centro(d, SUB[0].upper() + SUB[1:], antes=6)
    if not d.dry:
        par = d.doc.add_paragraph(); par.paragraph_format.left_indent = Cm(8); par.paragraph_format.space_before = Pt(60)
        par.paragraph_format.line_spacing = 1.0; par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        par.add_run("Tese apresentada ao Programa de Pós-Graduação em " f"{N}: programa]" ", do Instituto de Tecnologia da "
                    "Universidade Federal do Pará, como requisito parcial para a obtenção do título de Doutor em "
                    f"{N}: área]. Área de concentração: {N}]. Linha de pesquisa: {N}].").font.size = Pt(11)
        par = d.doc.add_paragraph(); par.paragraph_format.left_indent = Cm(8); par.paragraph_format.space_before = Pt(18)
        par.paragraph_format.line_spacing = 1.0
        par.add_run("Orientador: Prof. Dr. Ivaldo Leão Ferreira\nCoorientador: " f"{N}: confirmar coorientação]").font.size = Pt(11)
    _centro(d, "BELÉM – PA", bold=True, antes=120)
    _centro(d, f"{N}: ano]", bold=True)
    d.quebra()
    # ---------------- ficha e aprovacao
    _centro(d, f"{N}: ficha catalográfica elaborada pela biblioteca da UFPA (verso da folha de rosto)]", antes=200)
    d.quebra()
    _centro(d, AUTOR, bold=True)
    _centro(d, TITULO, bold=True, antes=24)
    d.p("Tese apresentada como requisito parcial para a obtenção do título de Doutor em "
        f"{N}: área], aprovada em ___/___/______.", recuo=False, antes=24)
    _centro(d, "BANCA EXAMINADORA", bold=True, antes=24)
    for linha in ["Prof. Dr. Ivaldo Leão Ferreira – Orientador (UFPA)",
                  f"{N}: membro interno]", f"{N}: membro interno]",
                  f"{N}: membro externo]", f"{N}: membro externo]"]:
        _centro(d, "_" * 45, antes=24)
        _centro(d, linha)
    d.quebra()
    # ---------------- dedicatoria e agradecimentos
    d.titulo_nao_numerado("Agradecimentos", nova_pagina=False, sumario=False)
    d.p(f"{N}: agradecimentos do autor, incluindo agências de fomento e números de processo].")
    # ---------------- resumo
    d.titulo_nao_numerado("Resumo", sumario=False)
    d.p("MARTINS FILHO, W. J. C. " + TITULO.capitalize() + ". Orientador: Ivaldo Leão Ferreira. "
        f"{N}: ano]. Tese (Doutorado em {N}]) – Instituto de Tecnologia, Universidade Federal do Pará, Belém, "
        f"{N}: ano].", recuo=False, esp=1.0, depois=12)
    d.p("O método de campo de fases é a ferramenta padrão para simular a formação da microestrutura de solidificação, "
        "mas a maior parte dos estudos com ligas ainda é bidimensional, embora a geometria 2D não seja uma seção do "
        "caso 3D. Esta tese estende para três dimensões um modelo de campo de fases bidimensional existente — energia "
        "livre de Warren–Boettinger com partição do tipo Kim–Kim–Suzuki — e avalia em que condições o 2D reproduz o "
        "3D. O esquema 3D foi formulado com a anisotropia escrita nas componentes da normal, que se reduz exatamente à "
        "forma angular do 2D, atualização de Jacobi, passo de tempo reajustado e ruído sem estado, e implementado num "
        "único fonte executado em CPU com OpenMP e em GPU, com resultados idênticos bit a bit. Na liga Al–1,96 %mol Cu, "
        "as frentes 2D e 3D coincidem até a formação das células; depois, as pontas 3D crescem 1,84 vez mais rápido "
        "(2,61 contra 1,42 mm/s), com camada de soluto mais fina, menor competição e braços nas quatro faces {100}. Uma "
        "auditoria do modelo de partida mostrou que, nas condições originais, o crescimento é sustentado por um ruído "
        "de média positiva; com gradiente térmico e velocidade experimentais, ruído de média zero e interpolação "
        "quíntica, o 2D forma dendritas colunares com espaçamento de 55–60 µm, dentro da faixa experimental. Na liga "
        "não diluída Al–3Cu–5Nb, com coeficientes de partição e liquidus obtidos de CALPHAD, 2D e 3D coincidem na "
        "frente plana e se separam na fase colunar, com o 3D ~1,6 vez mais rápido; acima de ~4 K de super-resfriamento "
        "local o modelo forma um estado pastoso espúrio, que, nas ligas Al–6Cu–xSi, desaparece ao reduzir a largura "
        "da interface de 0,6 para 0,3 µm, revelando braços secundários mais numerosos e irregulares com o aumento do "
        "Si, tendência que a convecção natural e forçada não altera; um fechamento eutético homogeneizado reproduz a fração de eutético do cálculo de Scheil (0,28 × 0,30 com 3 %p Si). No lingote direcional de Al–3Cu–5Nb–0,1Fe, o 2D reproduz o espaçamento dendrítico secundário de 5 a 90 mm com desvio médio de 8,5 %, e o ajuste λ_{2} = 8,12 t_{SL}^{0,353} µm coincide com a previsão do modelo MRB com Γ da dinâmica molecular. O balanço global de energia, a convecção termossolutal "
        "(Stokes–Brinkman) e grãos equiaxiais livres foram acrescentados ao 2D, acelerado 8,8 vezes em GPU com "
        "precisão mista. Conclui-se que o 2D substitui o 3D para frente plana, camada de soluto e início da "
        "instabilidade, mas não para a cinética de pontas colunares, que exige o 3D ou calibração.", recuo=False, esp=1.0)
    d.p("Palavras-chave: campo de fases; solidificação dendrítica; ligas de alumínio; 2D versus 3D; computação em GPU.",
        recuo=False, antes=12, esp=1.0)
    d.titulo_nao_numerado("Abstract", sumario=False)
    d.p("The phase-field method is the standard tool for simulating solidification microstructures, yet most alloy "
        "studies are still two-dimensional, although a 2D geometry is not a section of the 3D case. This thesis extends "
        "an existing two-dimensional phase-field model — Warren–Boettinger free energy with a Kim–Kim–Suzuki-type "
        "partition — to three dimensions and assesses when the 2D model reproduces the 3D one. The 3D scheme uses an "
        "anisotropy written in terms of the components of the normal, which reduces exactly to the angular 2D form, a "
        "Jacobi update, a rescaled time step and a stateless noise, implemented in a single source that runs on CPUs "
        "with OpenMP and on GPUs with bit-identical results. In an Al–1.96 mol% Cu alloy the 2D and 3D fronts coincide "
        "until cells form; afterwards the 3D tips grow 1.84 times faster (2.61 against 1.42 mm/s), with a thinner "
        "solute boundary layer, weaker competition and arms on all four {100} faces. An audit of the original model "
        "showed that, under the original conditions, growth is sustained by a positive-mean noise; with the "
        "experimental thermal gradient and velocity, zero-mean noise and quintic interpolation, the 2D model forms "
        "columnar dendrites with a 55–60 µm spacing, within the experimental range. In the non-dilute Al–3Cu–5Nb alloy, "
        "with partition coefficients and liquidus from CALPHAD, 2D and 3D coincide for the planar front and separate in "
        "the columnar stage, the 3D tip being about 1.6 times faster; above ~4 K of local undercooling the model forms "
        "a spurious mushy state, which in Al–6Cu–xSi alloys disappears when the interface width is halved from 0.6 to "
        "0.3 µm, revealing secondary arms that become more numerous and irregular as Si increases, a trend unaffected by natural or forced convection; a homogenized eutectic closure reproduces the Scheil eutectic fraction (0.28 vs 0.30 with 3 wt% Si). In the directionally solidified Al–3Cu–5Nb–0.1Fe ingot, the 2D model reproduces the secondary dendrite arm spacing from 5 to 90 mm with a mean deviation of 8.5 %, and its fit, λ_{2} = 8.12 t_{SL}^{0.353} µm, matches the prediction of the MRB model with the molecular-dynamics Γ. A global energy balance, thermosolutal convection (Stokes–Brinkman) and free-moving "
        "equiaxed grains were added to the 2D code, which was accelerated 8.8 times on a GPU with mixed precision. The "
        "2D model can replace the 3D one for the planar front, the solute layer and the onset of instability, but not "
        "for columnar tip kinetics, which require 3D simulation or calibration.", recuo=False, esp=1.0)
    d.p("Keywords: phase field; dendritic solidification; aluminium alloys; 2D versus 3D; GPU computing.",
        recuo=False, antes=12, esp=1.0)
    # ---------------- listas e sumario
    d.titulo_nao_numerado("Lista de figuras", sumario=False)
    d.campo('TOC \\h \\z \\t "Legenda Figura;1"', "Atualize este campo no Word (botão direito > Atualizar campo).")
    d.titulo_nao_numerado("Lista de tabelas", sumario=False)
    d.campo('TOC \\h \\z \\t "Legenda Tabela;1"', "Atualize este campo no Word.")
    d.titulo_nao_numerado("Lista de abreviaturas e siglas", sumario=False)
    d.tab(["Sigla", "Significado"],
          [["CALPHAD", "Cálculo de diagramas de fases (CALculation of PHAse Diagrams)"],
           ["CPU / GPU", "Unidade central de processamento / unidade de processamento gráfico"],
           ["FP32 / FP64", "Ponto flutuante de precisão simples / dupla"],
           ["KKS", "Modelo de partição de Kim, Kim e Suzuki"],
           ["MAC", "Malha deslocada (marker-and-cell)"],
           ["OpenMP", "Interface de programação paralela em memória compartilhada"],
           ["TCMP2", "Base de dados termodinâmicos usada para Al–Cu–Nb (Thermo-Calc)"],
           ["WBM", "Modelo de Wheeler, Boettinger e McFadden"],
           ["WSL", "Subsistema Windows para Linux"]], [3.0, 13.0], "Abreviaturas e siglas.", fonte="")
    d.titulo_nao_numerado("Lista de símbolos", sumario=False)
    d.tab(["Símbolo", "Significado", "Unidade"],
          [["φ", "Campo de fase (1 no sólido, 0 no líquido)", "—"],
           ["c, c_{l}, c_{s}", "Fração molar de soluto: média, no líquido, no sólido", "—"],
           ["k", "Coeficiente de partição", "—"],
           ["m_{l}", "Inclinação da liquidus", "K por fração molar"],
           ["T, T_{0}, T_{L}, T_{m}", "Temperatura; inicial; liquidus; fusão do Al", "K"],
           ["Ṫ", "Taxa de resfriamento", "K/s"],
           ["G, V", "Gradiente térmico; velocidade da isoterma", "K/m; m/s"],
           ["ε, ε_{0}", "Coeficiente de energia de gradiente", "(J/m)^{1/2}"],
           ["w", "Altura da barreira de energia", "J/m^{3}"],
           ["σ", "Energia de interface sólido–líquido", "J/m^{2}"],
           ["λ, W", "Largura da interface (definição do modelo; medida)", "m"],
           ["δ", "Intensidade da anisotropia", "—"],
           ["M_{φ}", "Mobilidade da interface", "m^{3}/(J·s)"],
           ["D_{l}, D_{s}", "Difusividade do soluto no líquido e no sólido", "m^{2}/s"],
           ["R, V_{m}", "Constante dos gases; volume molar", "J/(mol·K); m^{3}/mol"],
           ["h(φ), g(φ)", "Funções de interpolação e de poço duplo", "—"],
           ["A, ξ", "Amplitude e termo de ruído", "—"],
           ["ΔS_{v}", "Entropia de fusão por volume", "J/(m^{3}·K)"],
           ["L, c_{p}", "Calor latente e calor específico por volume", "J/m^{3}; J/(m^{3}·K)"],
           ["τ", "Tempo de relaxação térmica", "s"],
           ["q, p, ν", "Velocidade superficial; pressão cinemática; viscosidade cinemática", "m/s; m^{2}/s^{2}; m^{2}/s"],
           ["β_{T}, β_{C}", "Coeficientes de expansão térmica e solutal", "1/K; —"],
           ["Δx, Δt", "Espaçamento da malha; passo de tempo", "m; s"],
           ["λ_{1}", "Espaçamento dendrítico primário", "m"]],
          [3.2, 9.6, 3.2], "Símbolos principais.", fonte="")
    d.titulo_nao_numerado("Sumário", sumario=False)
    d.campo('TOC \\o "1-3" \\h \\z \\u', "Atualize este campo no Word (botão direito > Atualizar campo).")


def cap1(d):
    d.capitulo("Introdução", "intro")
    d.secao("Contextualização")
    d.p("As propriedades de peças fundidas, soldadas ou produzidas por manufatura aditiva dependem da microestrutura "
        "formada na solidificação: o espaçamento entre os braços dendríticos, a segregação do soluto e a fração de "
        "eutético definem a resistência mecânica e a resposta a tratamentos térmicos. Prever essa microestrutura a "
        "partir das condições de processo é um objetivo antigo da metalurgia [@kurz2019; @kurz2021], e o método de "
        "campo de fases tornou-se a ferramenta padrão para isso, porque dispensa o rastreamento explícito da interface "
        "[@boettinger2002; @steinbach2009; @tourret2022].")
    d.p("O custo das simulações é o principal obstáculo: a interface precisa ser resolvida por algumas células, enquanto "
        "o campo de difusão se estende por dezenas de micrômetros. Por isso, a maior parte dos estudos com ligas é "
        "bidimensional, duas a três ordens de grandeza mais barata. Contudo, o resultado 2D não é uma seção do 3D: o "
        "soluto rejeitado por uma ponta 3D escapa em duas direções laterais, o que altera a velocidade, o raio da ponta, "
        "o espaçamento primário e a ramificação lateral [@karma1998; @choudhury2012].")
    d.secao("Problema de pesquisa e lacuna")
    d.p("O grupo de pesquisa dispõe de um código de campo de fases 2D, baseado na energia livre de Warren–Boettinger "
        "com partição do tipo KKS [@bezerra2020], usado em ligas de alumínio. Não se sabe em que medida os resultados "
        "desse código representam o comportamento tridimensional, nem quais das suas propriedades se mantêm quando o "
        "mesmo modelo é resolvido em 3D. A literatura compara 2D e 3D com modelos quantitativos ou códigos "
        "independentes, mas não documenta a extensão de um modelo WBM–KKS existente com prova de equivalência entre os "
        "esquemas, comparação nos mesmos tempos e auditoria das hipóteses do modelo nas condições experimentais "
        "(Seção {sec:rev_sint}).")
    d.secao("Pergunta central e perguntas secundárias")
    d.p("Pergunta central: em que condições o modelo de campo de fases 2D reproduz a solidificação tridimensional das "
        "ligas Al–Cu e Al–3Cu–5Nb, e o que muda quando o mesmo modelo é resolvido em três dimensões?")
    for t in ["Como estender o esquema numérico 2D para 3D de modo que o 3D contenha exatamente o 2D?",
              "Quais grandezas (posição da frente, velocidade da ponta, espaçamento, camada de soluto, morfologia dos "
              "braços) coincidem entre 2D e 3D, e quais divergem?",
              "O modelo de partida descreve fisicamente as condições experimentais, ou depende de forçamentos numéricos?",
              "Como a extensão para liga ternária não diluída, o balanço de energia e o escoamento alteram as conclusões?",
              "Qual é o custo das simulações em série, em CPU multinúcleo e em GPU, e o que limita o desempenho?"]:
        d.item(t)
    d.secao("Objetivos")
    d.p("Objetivo geral: estender para três dimensões um modelo de campo de fases bidimensional para a solidificação de "
        "ligas de alumínio e determinar em que condições o 2D reproduz o 3D. "
        f"{N}: confirmar a redação dos objetivos com o orientador].")
    d.p("Objetivos específicos:", recuo=False)
    for i, t in enumerate(["formular e implementar a extensão 3D do modelo WBM–KKS, em CPU e GPU, e verificar que o "
                           "esquema 3D reproduz o 2D;",
                           "comparar 2D e 3D nos mesmos tempos para a liga Al–Cu, quantificando cinética, espaçamento, "
                           "campo de soluto e morfologia;",
                           "auditar o modelo de partida e corrigir as hipóteses incompatíveis com as condições "
                           "experimentais;",
                           "estender o modelo para a liga não diluída Al–3Cu–5Nb com dados CALPHAD e repetir a "
                           "comparação 2D × 3D;",
                           "acrescentar balanço de energia, convecção termossolutal e grãos livres ao modelo 2D;",
                           "medir o desempenho em série, em CPU multinúcleo e em GPU e identificar o fator limitante;",
                           "reproduzir, posição a posição, o espaçamento dendrítico secundário medido nos lingotes "
                           "direcionais das ligas Al–3Cu–5Nb–0,1Fe e Al–0,8Si–0,6Mg–0,2Fe, com G, V_{L} e t_{SL} "
                           "experimentais, e confrontá-lo com o modelo MRB e com a previsão a partir da dinâmica "
                           "molecular."], 1):
        d.item(t, f"({i}) ")
    d.secao("Hipóteses")
    for t in ["H1: escrita com as componentes da normal, a anisotropia 3D reduz-se exatamente à forma angular 2D, e o "
              "esquema 3D contém o 2D;",
              "H2: 2D e 3D coincidem enquanto a frente é plana e divergem na fase colunar, com o 3D mais rápido, como "
              "prevê a teoria de Ivantsov;",
              "H3: o código 2D, sendo de interface relativamente larga e sem antiaprisionamento, é sensível a "
              "forçamentos numéricos quando a força motriz física é pequena."]:
        d.item(t)
    d.secao("Delimitação, contribuições e organização")
    d.p("A tese trata da solidificação em escala microscópica (domínios de até algumas centenas de micrômetros e tempos "
        "de até ~1 s; na reprodução dos lingotes, até o fim do tempo local de solidificação, ~250 s) das ligas "
        "Al–1,96 %mol Cu, Al–3 %p Cu–5 %p Nb, Al–6 %p Cu–x %p Si e Al–0,8 %p Si–0,6 %p Mg, com temperatura imposta ou "
        "balanço global de energia, em computador de mesa. As contribuições esperadas são: a extensão 2D → 3D "
        "documentada e verificada; a comparação 2D × 3D quantificada nas duas ligas; a auditoria do modelo de "
        "partida; as medições de desempenho em hardware de consumo; e a reprodução, posição a posição, do "
        "espaçamento dendrítico secundário de lingotes direcionais. O Capítulo {cap:rev} revisa a literatura; o Capítulo {cap:met} descreve os "
        "materiais e métodos computacionais; o Capítulo {cap:modelo} apresenta o modelo numérico 2D e a sua extensão "
        "para 3D; o Capítulo {cap:res} apresenta e discute os resultados; e o Capítulo {cap:conc} conclui.")


def cap3(d):
    d.capitulo("Materiais e métodos", "met")
    d.p("A pesquisa é computacional e se organiza em três eixos integrados: (i) desenvolvimento do modelo e da sua "
        "extensão 3D (Capítulo {cap:modelo}); (ii) simulação numérica de casos de verificação, de comparação 2D × 3D e "
        "de extensões físicas; e (iii) confronto com grandezas experimentais de solidificação direcional obtidas pelo "
        "grupo, usadas como condições de contorno (G e V) e como referência de espaçamento. Este capítulo descreve o "
        "ambiente computacional, as ligas, a matriz de casos, as grandezas medidas e os procedimentos de tratamento "
        "dos dados.")
    d.secao("Ambiente computacional")
    d.tab(["Item", "Especificação"],
          [["Computador", "Notebook com Intel Core i7-13650HX (14 núcleos: 6 P + 8 E; 20 threads), "
            f"{N}: memória RAM]"],
           ["GPU", "NVIDIA GeForce RTX 4050 Laptop, 6 GB"],
           ["Sistemas", "Windows 11 e Ubuntu (WSL 2)"],
           ["Compiladores", "gfortran 11.4 (CPU, OpenMP); nvfortran 24.7 (OpenMP target, GPU); Intel Fortran (código 2D original)"],
           ["Termodinâmica", "pycalphad 0.11.1 [@otis2017]; OpenCalphad 6.132; Thermo-Calc, base TCMP2 [@andersson2002]"],
           ["Pós-processamento", "Python (NumPy, Matplotlib); Tecplot 360 para iso-superfícies 3D"]],
          [3.4, 12.6], "Ambiente computacional.")
    d.secao("Ligas e dados de entrada")
    d.tab(["Liga", "Composição", "Dados termodinâmicos", "Códigos"],
          [["Al–Cu (binária)", "Al–1,96 %mol Cu (≈ 4,5 %p); c_{0} = 0,0196",
            "Solução diluída: T_{m} = 933,3 K; m = 640 K; k = 0,14; T_{L} = 920,76 K", "2D e 3D"],
           ["Al–Cu, condições experimentais", "Idem", "G = 9170 K/m; V = 1,19 mm/s " f"{N}: fonte]", "2D"],
           ["Al–3Cu–5Nb (ternária)", "x_{Cu} = 0,013447; x_{Nb} = 0,015329",
            "CALPHAD (TCMP2): T_{L}(x_{0}) = 936,58 K; k_{Cu} = 0,120; k_{Nb} = 2,19", "2D e 3D"],
           ["Al–6Cu–xSi (ternária, x = 1, 2, 3 %p)", "x_{Cu} ≈ 0,0264; x_{Si} = 0,0100–0,0299",
            "CALPHAD (pycalphad, Hallstedt 2015): T_{L} = 911,1–897,6 K; k_{Cu} ≈ 0,11; k_{Si} ≈ 0,11", "2D"],
           ["Al–3Cu–5Nb–0,1Fe (lingote direcional; Fe desprezado)", "x_{Cu} = 0,013447; x_{Nb} = 0,015329",
            "CALPHAD (TCMP2), como acima, mais fechamento eutético pela liquidus do θ (Al–Cu)", "2D (GPU)"],
           ["Al–0,8Si–0,6Mg–0,2Fe (lingote direcional; Fe desprezado)", "x_{Si} = 0,007683; x_{Mg} = 0,006658",
            "CALPHAD (pycalphad): T_{L}(x_{0}) = 925,81 K; k_{Si} = 0,099; k_{Mg} = 0,31; fechamento eutético pelas "
            "liquidus do Si e do Mg_{2}Si", "2D (GPU)"]],
          [3.2, 4.0, 6.4, 2.4], "Ligas simuladas.")
    d.secao("Matriz de casos simulados")
    d.tab(["Grupo", "Casos", "Malha", "Condição", "Objetivo"],
          [["Verificação", "fatia 3D; CPU × GPU; Jacobi × Gauss–Seidel; sem ruído", "até 1200 × 800",
            "condições originais", "(1), (3)"],
           ["Binária 2D × 3D", "2D 75 ms; 3D 85 ms (run6)", "1200 × 800; 340 × 340 × 700", "T_{0} = 922 K; 19,84 K/s", "(2)"],
           ["Desempenho", "série, OpenMP 1–20 threads, GPU", "128^{3}, 256^{3}, 81 M células", "sem gravação", "(6)"],
           ["2D físico", "fis1–fis4", "1200 × 800", "G = 9170 K/m; V = 1,19 mm/s", "(3)"],
           ["Ternária A", "2D e 3D até ~200 ms", "1200 × 800; 170 × 170 × 700", "T_{L} − 3 K; 19,84 K/s", "(4)"],
           ["Ternária B", "cadeias 2D e 3D até 1,25 s; fatia periódica", "100 × 320; 100 × 100 × 320", "G = 100 K/mm; V = 0,2 mm/s", "(4)"],
           ["Energia", "τ de 10^{−15} a 10^{−3} s; 2D × 3D", "300 × 200; 100 × 100 × 200", "balanço global", "(5)"],
           ["Escoamento", "N = 50 e 100; grãos (2 densidades)", "1200 × 800", "g horizontal", "(5)"],
           ["Al–6Cu–xSi", "x = 1, 2, 3; λ = 0,6 e 0,3 µm; sem escoamento, natural e tampa", "600 × 1000",
            "G = 10^{6} K/m; V = 0,5–2 mm/s", "(4), (5)"],
           ["Al–6Cu–xSi com eutético", "x = 1, 2, 3; sem escoamento, natural e tampa; GPU", "1200 × 1800",
            "G = 10^{6} K/m; V = 1 mm/s; até 115 ms", "(4), (5), (6)"],
           ["Reprodução dos lingotes", "Al–3Cu–5Nb–0,1Fe e Al–0,8Si–0,6Mg–0,2Fe; P = 5–90 mm (8 posições por liga); "
            "etapa 1 (crescimento) e etapa 2 (resfriamento até o fim do eutético); posições de 30–90 mm do Nb "
            "refeitas com janela maior", "etapa 1: até 1500 × 1600 (dx 0,15–0,2 µm); etapa 2: malha engrossada até "
            "0,75–2 µm", "G, V_{L} e t_{SL} experimentais de cada posição", "(7)"]],
          [2.6, 4.6, 3.6, 3.4, 1.8], "Casos simulados e objetivos específicos atendidos (numeração do Capítulo I).", "matriz")
    d.secao("Grandezas medidas")
    for t in ["altura da ponta: maior altura com φ ≥ 0,5; altura média: média, nas colunas, da altura da frente φ = 0,5;",
              "velocidade da ponta: diferença finita entre saídas consecutivas;",
              "rugosidade: diferença ponta − média e desvio-padrão da altura da frente;",
              "espaçamento primário: número de máximos locais da frente (máximo numa parede espelho conta 1/2);",
              "indicador de estado pastoso: fração das células com φ > 0,5 que não chegam a φ = 0,9;",
              "composições: Cu e Nb no líquido à frente da ponta e no líquido interdendrítico, em %mol;",
              "espaçamento dendrítico secundário λ_{2}: mediana dos espaçamentos entre picos de Cu consecutivos ao longo das "
              "colunas paralelas aos troncos, no fim da etapa 2 (Seção {sec:r_ling});",
              "desempenho: tempo de parede por passo e nanossegundos por célula e passo, sem gravação de saída."]:
        d.item(t)
    d.secao("Reprodutibilidade, incerteza e tratamento dos dados")
    d.p("Todas as entradas, os scripts de compilação, de execução e de figuras e os registros de execução estão no "
        "repositório do projeto; os dados de saída estão armazenados com cópia de segurança. O ruído por função de "
        "espalhamento sem estado torna os resultados 3D determinísticos e independentes do número de threads. A "
        "principal incerteza das grandezas morfológicas é a realização do ruído: entre a versão 2D original e a "
        "paralela, a ponta oscila ±0,3 µm e a altura média difere ~2 % (Seção {sec:r_verif}). As velocidades são "
        "obtidas por diferenças entre saídas de 7,5 ms (binária) e estão sujeitas à discretização da malha (0,15 µm). "
        "As figuras de cada capítulo foram geradas pelos scripts originais, com versões em português e em inglês "
        f"(Apêndice A). {N}: decidir se a análise estatística com várias sementes de ruído será incluída].")


def cap6(d):
    d.capitulo("Conclusões e trabalhos futuros", "conc")
    d.p("A tese estendeu para três dimensões um modelo de campo de fases 2D para ligas de alumínio e determinou em que "
        "condições o 2D reproduz o 3D. As conclusões, por objetivo específico, são as seguintes.")
    for t in [("(1) ", "A anisotropia escrita com as componentes da normal reduz-se exatamente à forma angular do 2D, e o "
               "esquema 3D é o 2D aplicado a cada plano coordenado mais a parte normal ao plano; uma fatia de um plano "
               "reproduz o 2D, e CPU e GPU dão resultados idênticos bit a bit (H1 confirmada)."),
              ("(2) ", "Na liga Al–Cu, 2D e 3D coincidem até a formação das células; depois, a ponta 3D é 1,84 vez mais "
               "rápida, a camada de soluto à frente da ponta é mais fina, a competição é mais fraca e os braços se "
               "distribuem nas quatro faces {100}; o Cu interdendrítico máximo é o mesmo (H2 confirmada)."),
              ("(3) ", "Nas condições originais, o crescimento é sustentado pelo ruído de média positiva: sem ruído, o "
               "sólido inicial derrete. Com G e V experimentais, ruído de média zero e h quíntico, o 2D forma dendritas "
               "colunares com espaçamento de 55–60 µm, dentro da faixa experimental, ainda limitado pela largura do "
               "domínio (H3 confirmada)."),
              ("(4) ", "Na liga Al–3Cu–5Nb, 2D e 3D coincidem na frente plana e nos campos de Cu e Nb e se separam na fase "
               "colunar (3D ~1,6 vez mais rápido). Acima de ~4 K de super-resfriamento local, o modelo forma um estado "
               "pastoso espúrio, o que restringe os casos sem gradiente a ~140 ms. Nas ligas Al–6Cu–xSi, de grande "
               "intervalo de solidificação, esse estado domina as pontas com a interface de 0,6 µm e desaparece com a "
               "interface de 0,3 µm, que produz dendritas com braços secundários; com o Cu fixo, mais Si torna os braços "
               "mais numerosos e irregulares, tendência coerente com a degeneração observada experimentalmente. A "
               "convecção natural (< 1 µm/s) e a tampa a 3 mm/s alteram a ponta em no máximo 3 % e não mudam essa "
               "tendência, que é, portanto, de origem termodinâmica e difusiva. Com um fechamento eutético "
               "homogeneizado, num domínio de 90 × 135 µm em GPU, a fração final de eutético acompanha a do cálculo de "
               "Scheil (0,28 × 0,30 com 3 %p Si; 0,20 × 0,21 com 2 %p Si), com a frente eutética 7–9 K acima do Scheil "
               "pela liquidus aditiva do modelo, e também não é alterada pelo escoamento."),
              ("(5) ", "O balanço global de energia limita o crescimento pela extração de calor e dá a mesma taxa de "
               "solidificação em 2D e 3D; a forma relativística não altera os resultados para τ físico. A convecção "
               "natural numa cavidade de 180 µm é fraca perante a velocidade de solidificação, e o número de grãos livres "
               "obtido é limitado pela folga mínima da semente no código."),
              ("(6) ", "No hardware de consumo, o núcleo da fase é limitado pela aritmética em precisão dupla; a CPU "
               "multinúcleo supera a GPU nas malhas grandes, e a precisão mista na fase acelera o 2D 8,8 vezes sem "
               "alterar os resultados."),
              ("(7) ", "Na liga Al–3Cu–5Nb–0,1Fe, o espaçamento dendrítico secundário simulado acompanha o experimental "
               "nas oito posições do lingote, de 5 a 90 mm (t_{SL} de 20 a 254 s), com desvio médio de 8,5 %: de 5 a 30 mm "
               "dentro da dispersão experimental e, de 50 a 90 mm, 10–18 % abaixo. O ajuste λ_{2} = 8,12 t_{SL}^{0,353} µm "
               "coincide com a previsão independente do modelo MRB com Γ da dinâmica molecular (7,61 t_{SL}^{0,358} µm). "
               "Nos t_{SL} longos foi preciso dividir o resfriamento em trechos com reinício, por uma instabilidade do "
               "esquema ternário com malha grossa ainda não corrigida "
               f"{N}: completar com a liga Al–0,8Si–0,6Mg–0,2Fe].")]:
        d.item(t[1], t[0])
    d.p("Em síntese, o código 2D substitui o 3D para a frente plana, a camada de soluto, o início da instabilidade e o "
        "balanço de energia, mas não para a cinética das pontas colunares, que exige simulação 3D ou calibração. As "
        "conclusões valem para o modelo WBM–KKS com interface de 0,6 µm, sem antiaprisionamento e com "
        "super-resfriamento local abaixo de ~4 K.")
    d.secao("Trabalhos futuros")
    for t in ["incorporar a corrente de antiaprisionamento e completar a verificação de convergência com a largura da "
              "interface, iniciada com λ = 0,3 µm nas ligas Al–6Cu–xSi, para tornar as velocidades absolutas previsões "
              "quantitativas;",
              "medir λ_{2} e a degeneração dos braços nas ligas Al–6Cu–xSi em domínios mais largos e com mais teores de "
              "Si, e compará-los com as medidas experimentais;",
              "repetir a comparação 2D × 3D da liga ternária com G e V experimentais, janela mais alta e topo reposto "
              "com a composição nominal;",
              "ampliar os domínios 2D em GPU para comparar o espaçamento primário com as medidas experimentais;",
              "tornar a folga da semente um parâmetro e impor escoamento da escala macroscópica nas fronteiras, para "
              "estudar fragmentação e a transição colunar–equiaxial;",
              "confirmar a difusividade do Nb no líquido e avaliar a sensibilidade dos resultados a ela;",
              "corrigir a liquidus aditiva do α perto da calha eutética com uma tabela T_{L}(c_{l,Cu}, c_{l,Si}) do "
              "CALPHAD e calibrar μ para o eutético α + Si;",
              "resolver a morfologia do eutético (acoplado, irregular ou divorciado) com um modelo multifásico numa "
              "janela de um canal interdendrítico, com as condições locais tiradas das simulações homogeneizadas."]:
        d.item(t)


def referencias(d):
    d.titulo_nao_numerado("Referências")
    usadas = sorted(set(CITADAS), key=ordem_ref)
    if d.dry:
        return
    for k in usadas:
        par = d.doc.add_paragraph(); pf = par.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT; pf.line_spacing = 1.0; pf.space_after = Pt(12)
        for txt, neg in ref_abnt(k):
            r = par.add_run(txt); r.bold = neg


def apendice(d):
    d.titulo_nao_numerado("Apêndice A – Figuras em português e em inglês")
    d.p("Todas as figuras de resultados foram geradas pelos scripts originais de análise, sem alterá-los, pelo gerador "
        "figuras\\gera_figuras.py do repositório, que grava cada figura em português (pf_resultados\\figuras_tese) e em "
        "inglês (pf_resultados\\figuras_artigos), com o mesmo nome. A tradução dos textos e do separador decimal está "
        "em figuras\\termos.py. As iso-superfícies renderizadas no Tecplot foram usadas como estão.", align="e")
