# -*- coding: utf-8 -*-
"""Capitulo II - Revisao bibliografica (campo de fases aplicado a solidificacao). Todas as referencias citadas
estao em refs_verificadas.json (confirmadas no Crossref)."""

from cap_teoria import rev_tne, rev_md


def cap2(d):
    d.capitulo("Revisão bibliográfica", "rev")
    d.p("Este capítulo reúne a literatura que fundamenta a tese e a organiza por problemas, e não por autores. "
        "Parte-se da teoria clássica da solidificação, que define as grandezas que um modelo de microestrutura deve "
        "reproduzir; passa-se à origem e à evolução do método de campo de fases; discutem-se as formulações para ligas, "
        "os modelos multicomponentes acoplados a bases termodinâmicas, a anisotropia e o papel da dimensionalidade, a "
        "solidificação direcional e a nucleação, a convecção e os métodos numéricos de alto desempenho. Cada seção "
        "termina com uma síntese crítica, e o capítulo se encerra com o posicionamento desta tese em relação às lacunas "
        "identificadas.")

    # ------------------------------------------------------------------ 2.1
    d.secao("Solidificação de ligas e formação da microestrutura dendrítica", "rev_solid")
    d.p("A forma da interface sólido–líquido durante a solidificação de uma liga resulta da competição entre a difusão "
        "do soluto rejeitado, que desestabiliza a interface, e a energia de interface, que a estabiliza. A análise de "
        "estabilidade linear de Mullins e Sekerka mostrou primeiro que uma partícula esférica que cresce por difusão se "
        "torna instável acima de um raio crítico [@mullins1963] e, em seguida, que uma interface plana numa liga binária "
        "diluída se desestabiliza quando o gradiente de composição à frente da interface supera o efeito combinado do "
        "gradiente térmico e da capilaridade [@mullins1964]. Esse resultado generaliza o critério de super-resfriamento "
        "constitucional e introduz o comprimento de onda característico da instabilidade, que depende da velocidade, do "
        "coeficiente de difusão e da energia de interface. A revisão de [!langer1980] consolidou a interpretação da "
        "solidificação como problema de formação de padrões, com a seleção do estado de crescimento controlada pela "
        "capilaridade e por sua anisotropia.")
    d.p("Para a ponta dendrítica, a solução de Ivantsov fornece a relação entre o número de Péclet da ponta e a "
        "supersaturação, mas não seleciona isoladamente o raio e a velocidade. Os experimentos de [!glicksman1976] com "
        "substâncias transparentes mostraram que a hipótese de crescimento à velocidade máxima não descrevia os dados, "
        "o que motivou o critério de estabilidade marginal [@langer1980; @trivedi1994] e a sua aplicação a ligas. "
        "[!kurz1981] usaram esse critério para relacionar o raio da ponta ao espaçamento primário em crescimento "
        "direcional; [!lipton1984] estenderam a análise ao crescimento livre de dendritas em ligas super-resfriadas "
        "(modelo LGK), e [!kgt1986] incluíram os efeitos de alta velocidade no modelo KGT, ainda hoje usado como "
        "referência para a temperatura da ponta em solidificação direcional. [!hunt1984] formulou o critério da "
        "transição colunar–equiaxial a partir da nucleação à frente das dendritas colunares, e [!hunt1996] passaram "
        "a prever espaçamentos celulares e dendríticos por simulação numérica de arranjos de células. As revisões de "
        "[!trivedi1994] e a série histórica de [!kurz2019] e [!kurz2021] mostram como essas teorias foram sendo "
        "confrontadas com experimentos e com simulações de campo de fases, e o artigo de perspectiva de [!asta2009] "
        "aponta a ligação entre propriedades de interface obtidas em escala atômica e a seleção de microestrutura.")
    d.p("Na escala do grão, os autômatos celulares acoplados a elementos finitos [@rappaz1993; @gandin1994] tornaram "
        "possível simular a estrutura de grãos em peças inteiras, com cinética de crescimento da ponta prescrita por "
        "modelos analíticos. Essa abordagem não resolve a forma da interface: ela depende de leis de crescimento que o "
        "campo de fases, ao contrário, procura obter diretamente.")
    d.p("Síntese crítica. As teorias analíticas fornecem as escalas (comprimento de difusão D/V, comprimento capilar, "
        "comprimento de onda de Mullins–Sekerka) e as relações entre raio da ponta, velocidade e espaçamento, mas "
        "dependem de hipóteses de estado estacionário, de geometria parabólica ou paraboloidal e de critérios de "
        "seleção externos. Os transientes, a competição entre dendritas e a forma dos braços secundários exigem "
        "simulação direta da interface — o espaço ocupado pelo método de campo de fases. Para esta tese, essas teorias "
        "são o termo de comparação dos resultados: em particular, a diferença entre a ponta parabólica (2D) e a "
        "paraboloidal (3D) prevista pela solução de Ivantsov é a referência para interpretar a razão entre as "
        "velocidades de ponta calculadas em 2D e em 3D.", recuo=True)

    # ------------------------------------------------------------------ 2.2
    d.secao("Origens e fundamentos do método de campo de fases", "rev_orig")
    d.p("O método de campo de fases descreve a interface como uma região de largura finita, na qual uma variável de "
        "ordem φ passa continuamente de um valor no sólido a outro no líquido. A ideia remonta à energia livre de "
        "sistemas não uniformes de [!cahn1958], que acrescenta um termo proporcional ao quadrado do gradiente de "
        "composição, e à cinética de parâmetro de ordem não conservado de [!allen1979]. [!collins1985] e "
        "[!caginalp1986] aplicaram essa descrição ao crescimento limitado por difusão e analisaram o limite em que a "
        "largura da interface tende a zero, no qual o modelo recupera o problema de Stefan com a condição de "
        "Gibbs–Thomson. [!penrose1990] e [!wang1993] deram ao modelo uma formulação termodinamicamente consistente, "
        "derivando as equações de um funcional de entropia, e [!mcfadden1993] estenderam a análise assintótica a "
        "interfaces anisotrópicas.")
    d.p("As primeiras simulações de dendritas por campo de fases foram feitas por [!kobayashi1993], que introduziu a "
        "anisotropia por meio da dependência do coeficiente de gradiente com o ângulo da normal à interface e um termo "
        "de ruído na interface para provocar a ramificação lateral; [!wheeler1993dend] obtiveram dendritas de "
        "substâncias puras e discutiram a convergência com a largura da interface. A forma angular de Kobayashi é "
        "exatamente a usada no código 2D de partida desta tese (Capítulo {cap:modelo}).")
    d.p("O amadurecimento do método está registrado em várias revisões. [!boettinger2002] e [!chen2002] revisaram, "
        "respectivamente, a solidificação e a evolução microestrutural em geral; [!emmerich2008] e [!singer2008] "
        "discutiram a física de matéria condensada e os sistemas multifásicos; [!moelans2008] apresentaram uma "
        "introdução didática às formulações; [!steinbach2009] organizou os modelos em materiais; [!qin2010] e "
        "[!takaki2014] trataram da aplicação metalúrgica e do crescimento dendrítico; [!karma2016] discutiram a "
        "ligação entre escalas atomística e contínua; e [!tourret2022] avaliaram as aplicações recentes e os desafios "
        "em aberto, entre eles o custo das simulações tridimensionais e o acoplamento com escoamento.")
    d.p("Síntese crítica. O campo de fases substitui o rastreamento explícito da interface por uma equação de evolução "
        "para φ, o que torna trivial lidar com mudanças de topologia, mas introduz uma escala artificial — a largura "
        "da interface — que precisa ser muito menor que as escalas físicas, ou tratada de forma a não afetar o "
        "resultado. Essa tensão entre largura de interface e custo computacional atravessa toda a literatura revisada "
        "a seguir e é central na interpretação dos resultados desta tese.")

    # ------------------------------------------------------------------ 2.3
    d.secao("Modelos de campo de fases para ligas binárias", "rev_bin")
    d.p("O primeiro modelo para ligas binárias foi o de Wheeler, Boettinger e McFadden (WBM), que interpola a energia "
        "livre das fases sólida e líquida pelo campo de fase e acopla a equação de φ a uma equação de difusão do "
        "soluto [@wheeler1992]. O mesmo grupo mostrou que o modelo reproduz o aprisionamento de soluto em altas "
        "velocidades [@wheeler1993trap], e [!warren1995] o aplicaram à previsão do crescimento dendrítico e da "
        "microssegregação numa liga Ni–Cu. No modelo WBM, a energia de interface depende da composição, e a largura "
        "da interface precisa ser pequena para que o potencial químico não introduza um excesso espúrio na interface.")
    d.p("[!kim1999] resolveram esse problema (modelo KKS) definindo, em cada ponto da interface, uma composição do "
        "sólido e outra do líquido, ligadas pela igualdade do potencial químico. A energia de interface fica "
        "desacoplada da energia química, e a largura da interface pode ser escolhida com maior liberdade; para uma "
        "liga diluída, a condição de igual potencial reduz-se a uma razão constante entre as composições, c_{s} = "
        "k c_{l}. [!suzuki2002] mostraram a aplicação do modelo ao crescimento dendrítico de ligas. O código 2D que "
        "serve de ponto de partida desta tese combina a energia livre de Warren–Boettinger com a partição KKS; o "
        "grupo de pesquisa o aplicou a ligas multicomponentes Al–Cu–Si [@bezerra2020], e trabalhos anteriores do mesmo "
        "grupo trataram da solidificação de metais puros [@ferreira2006] e do uso de domínio computacional adaptativo "
        "[@ferreira2011].")
    d.p("A questão quantitativa — em que condições o resultado não depende da largura da interface — foi resolvida pela "
        "análise de interface fina. [!karma1996] mostraram que, escolhendo a mobilidade da interface de forma "
        "adequada, os efeitos de interface finita podem ser eliminados em primeira ordem, o que permite interfaces "
        "muito mais largas que o comprimento capilar; com isso, [!karma1998] calcularam dendritas quantitativas em 2D "
        "e 3D e mostraram que a velocidade da ponta 3D é maior que a 2D sob o mesmo super-resfriamento. [!almgren1999] "
        "estendeu a assintótica a condutividades diferentes, e [!elder2001] discutiram os limites de interface "
        "abrupta de diversos modelos. Para ligas, a difusão desigual nas fases gera aprisionamento espúrio de soluto "
        "na interface difusa; [!karma2001] introduziu a corrente de antiaprisionamento, e [!echebarria2004] "
        "apresentaram a análise completa do modelo quantitativo de liga diluída, aplicada à solidificação direcional.")
    d.p("A partir daí, o modelo quantitativo foi estendido ao acoplamento de calor e soluto [@ramirez2004], usado para "
        "testar as teorias de crescimento livre de dendritas em ligas [@ramirez2005], generalizado a ligas "
        "multicomponentes com termodinâmica arbitrária [@kim2007] e a difusão no sólido e em várias espécies "
        "[@ohno2009; @ohno2012], com formulação variacional e análise de precisão para difusão nas duas fases "
        "[@ohno2016]. As formulações de grande potencial [@plapp2011; @choudhury2012gp] unificaram a derivação dos "
        "modelos de liga a partir de um único funcional, e [!sun2007] mostraram que a equação de campo de fases pode "
        "ser usada apenas para rastrear uma interface abrupta, removendo o efeito de curvatura — ideia utilizada nesta "
        "tese no campo eutético homogeneizado.")
    d.p("Síntese crítica. Há, portanto, duas famílias de modelos de liga em uso: os modelos do tipo WBM–KKS, com "
        "interface relativamente estreita, sem antiaprisionamento e mobilidade obtida da relação de interface fina "
        "original, e os modelos quantitativos, que admitem interfaces largas graças à corrente de antiaprisionamento "
        "e à escolha da mobilidade. O código desta tese pertence à primeira família. Isso tem uma consequência direta, "
        "verificada nos resultados: com largura de interface de 0,6 µm, o comprimento de onda de Mullins–Sekerka em "
        "certas condições é comparável à largura da interface, e o modelo passa a responder também a forçamentos "
        "numéricos, como um ruído de média não nula. A literatura quantitativa indica o caminho para eliminar essa "
        "dependência, mas a extensão 2D → 3D de um modelo WBM–KKS existente, com as suas propriedades preservadas e "
        "verificadas, não foi documentada.")

    # ------------------------------------------------------------------ 2.4
    d.secao("Ligas multicomponentes, sistemas multifásicos e acoplamento termodinâmico", "rev_multi")
    d.p("Ligas comerciais e a liga desta tese (Al–3Cu–5Nb) envolvem mais de um soluto e, em geral, mais de uma fase "
        "sólida. O conceito multifásico de [!steinbach1996] introduziu um campo de fase por grão ou fase, com "
        "interações aos pares; [!tiaden1998] integraram a difusão do soluto ao modelo multifásico, e [!steinbach1999] "
        "reformularam-no com campos de interface. [!nestler2005] trataram a solidificação de ligas multicomponentes, e "
        "[!nestler2011] revisaram o tema. O acoplamento com bases de dados CALPHAD, indispensável para ligas não "
        "diluídas, foi viabilizado pelo esquema de extrapolação de [!eiken2006], no qual as condições de equilíbrio "
        "local são linearizadas em torno de pontos calculados periodicamente; esse esquema foi aplicado à solidificação "
        "equiaxial de ligas técnicas [@bottger2006] e generalizado por extrapolação multiternária [@bottger2015]. As "
        "ferramentas de termodinâmica computacional usadas para gerar esses dados incluem o Thermo-Calc "
        "[@andersson2002] e, em código aberto, o pycalphad [@otis2017].")
    d.p("Na solidificação eutética, [!karma1994] propôs um modelo de campo de fases para o crescimento eutético, e "
        "[!nestler2000] simularam estruturas eutéticas e peritéticas com um modelo multifásico. [!plapp2002] "
        "estudaram a formação de colônias eutéticas, [!folch2005] formularam um modelo quantitativo de crescimento "
        "bifásico, e simulações em larga escala de eutéticos ternários direcionais [@hotzer2015] mostraram o alcance "
        "dos códigos paralelos atuais.")
    d.p("Síntese crítica. Os modelos multifásicos e multicomponentes são maduros, mas, em geral, dependem de "
        "linearização das condições de equilíbrio ou de acoplamento a bibliotecas termodinâmicas comerciais. Uma "
        "alternativa mais simples, adotada nesta tese para Al–3Cu–5Nb, é tabelar o coeficiente de partição e a "
        "temperatura liquidus em função da composição local do líquido a partir de cálculos CALPHAD, sem linearizar em "
        "composição; a dificuldade é que a superfície liquidus de um ternário precisa ser reconstruída a partir de "
        "seções, o que introduz um erro que deve ser avaliado (Capítulo {cap:modelo}).")

    # ------------------------------------------------------------------ 2.5
    d.secao("Anisotropia, morfologia tridimensional e o papel da dimensionalidade", "rev_aniso")
    d.p("A anisotropia da energia de interface — e, em menor grau, da cinética — determina a direção de crescimento "
        "das dendritas e a seleção do raio da ponta. [!hoyt2001] propuseram um método de dinâmica molecular para "
        "calcular a anisotropia da energia de interface sólido–líquido, e [!bragard2002] ligaram simulações "
        "atomísticas e de campo de fases para dendritas em líquidos muito super-resfriados. [!haxhimali2006] "
        "mostraram, combinando campo de fases e experimentos, que a orientação das dendritas pode mudar continuamente "
        "de ⟨100⟩ para ⟨110⟩ quando os coeficientes de anisotropia variam com a composição — resultado confirmado "
        "por tomografia de raios X e simulações em ligas Al–Zn [@friedli2013; @dantzig2013]. [!karma2000] analisaram a "
        "morfologia tridimensional da ponta a baixo super-resfriamento e mostraram que ela se afasta de um "
        "paraboloide de revolução.")
    d.p("A comparação entre simulações 2D e 3D é o ponto mais próximo da questão desta tese. [!karma1998] obtiveram "
        "velocidades de ponta 3D maiores que as 2D para o mesmo super-resfriamento, coerentes com a solução de "
        "Ivantsov. [!choudhury2012] compararam campo de fases e autômato celular em Al–Cu e registraram diferenças "
        "na espessura dos troncos e na geometria dos braços secundários; [!zaeem2012] fizeram comparação análoga "
        "para cristais hexagonais. Em experimentos com amostras finas de Al–Cu, a imagem in situ por raios X "
        "combinada a simulações de campo de fases [@clarke2017] mostrou que a seleção de microestrutura em amostras "
        "finas difere da tridimensional, o que reforça que a geometria 2D não é uma seção do caso 3D.")
    d.p("Síntese crítica. A literatura estabelece qualitativamente que a ponta 3D é mais rápida e que os braços "
        "secundários se distribuem nas faces {100}, mas as comparações publicadas usam, em geral, códigos "
        "independentes ou modelos quantitativos. Não se encontrou uma comparação em que o mesmo modelo WBM–KKS, com "
        "os mesmos parâmetros e o mesmo forçamento, seja resolvido por um código 2D e por sua extensão 3D, com "
        "quantificação da razão de velocidades, da camada de soluto e da competição entre pontas — lacuna que esta "
        "tese preenche.")

    # ------------------------------------------------------------------ 2.6
    d.secao("Solidificação direcional, competição de grãos, nucleação e transição colunar–equiaxial", "rev_dir")
    d.p("Em solidificação direcional, o gradiente térmico G e a velocidade V controlam a passagem de frente plana a "
        "células e dendritas. [!plapp2007] apresentou simulações 3D de campo de fases da solidificação direcional; "
        "[!echebarria2010] estudaram o início da ramificação lateral; [!bergeon2013] confrontaram experimentos em "
        "amostras volumosas com simulações para padrões celulares oscilatórios em 3D; e [!ghmadh2014] analisaram "
        "estruturas inclinadas em amostras finas. [!song2018] mostraram que os efeitos do campo térmico alteram a "
        "dinâmica da interface e a seleção da microestrutura, o que questiona a aproximação de temperatura congelada "
        "em certas condições.")
    d.p("A competição entre grãos colunares e a seleção do espaçamento primário exigem domínios grandes. [!tourret2015] "
        "estudaram a competição entre grãos colunares por campo de fases; [!takaki2013] e [!takaki2016] usaram "
        "simulações de altíssima escala em GPU para mostrar seleções inesperadas de dendritas e a organização do "
        "arranjo de braços primários, e [!takaki2016b] estudaram em 2D o crescimento competitivo de grãos em ligas "
        "policristalinas. Para alcançar escalas ainda maiores, [!tourret2013] e [!tourret2016] propuseram o modelo "
        "de rede de agulhas dendríticas, que substitui a interface difusa por uma representação reduzida dos braços.")
    d.p("A nucleação e a formação de grãos equiaxiais exigem descrever a orientação cristalina. [!kobayashi2000] "
        "propuseram um modelo contínuo de contornos de grão com um campo de orientação, estendido à solidificação "
        "policristalina por [!warren2003]; [!granasy2004nm] identificaram um mecanismo geral de crescimento "
        "policristalino, e [!granasy2004jpcm] revisaram a modelagem correspondente. A nucleação pode ser introduzida "
        "de forma explícita, com eventos de nucleação sorteados [@simmons2000], ou descrita pela própria teoria de "
        "campo de fases, como revisado por [!granasy2019]; simulações atomísticas de bilhões de átomos "
        "[@shibuta2017] mostraram heterogeneidade mesmo na nucleação homogênea. [!badillo2006] simularam a transição "
        "colunar–equiaxial por campo de fases, com nucleação à frente das dendritas colunares.")
    d.p("Síntese crítica. A seleção do espaçamento primário e a transição colunar–equiaxial dependem de domínios muito "
        "maiores que os comportados por um único computador em 3D. Para as condições experimentais desta tese "
        "(G ≈ 3,3–9,2 K/mm e V ~ 1 mm/s), a estimativa de Hunt e Kurz–Fisher dá espaçamentos da ordem de 100 µm, o "
        "que exige domínios de algumas centenas de micrômetros — viáveis em 2D na GPU, mas não em 3D no hardware "
        "disponível. Essa restrição orienta a estratégia da tese: validar o 3D contra o 2D em domínios pequenos e "
        "usar o 2D acelerado para as escalas maiores.")

    # ------------------------------------------------------------------ 2.7
    d.secao("Convecção no líquido e grãos em movimento", "rev_conv")
    d.p("O escoamento do líquido transporta soluto e calor e altera a forma e a velocidade das dendritas. "
        "[!beckermann1999] introduziram o acoplamento entre campo de fases e as equações de Navier–Stokes com um termo "
        "de arrasto distribuído na interface difusa, que anula a velocidade no sólido; [!anderson2000] derivaram um "
        "modelo termodinamicamente consistente com convecção, e [!nestler2000mono] o aplicaram a ligas monotéticas. "
        "[!tong2001] simularam dendritas em escoamento forçado, mostrando o crescimento preferencial do braço voltado "
        "contra o escoamento; [!jeong2001] e [!lu2005] fizeram o mesmo em 3D, e o segundo trabalho quantificou o "
        "efeito da convecção no crescimento livre. [!steinbach2009conv] estudou a formação de padrões com empuxo "
        "solutal em crescimento confinado.")
    d.p("O método de Boltzmann em rede tornou o acoplamento mais barato e paralelizável [@medvedev2005]. [!rojas2015] "
        "desenvolveram um método campo de fases–Boltzmann em rede para o movimento e o crescimento de uma dendrita em "
        "escoamento, e o grupo de Takaki estudou a convecção natural [@takaki2017], o escoamento forçado com várias "
        "GPU [@sakane2017] e dendritas equiaxiais inclinadas [@sakane2018]. Para a solução das equações de "
        "Navier–Stokes incompressíveis em malha fixa, o método de projeção de [!chorin1968] continua a ser a base dos "
        "esquemas de passo fracionado.")
    d.p("Síntese crítica. A maior parte dos estudos de convecção trata dendritas isoladas em escoamento imposto. A "
        "convecção natural numa célula direcional horizontal, em que a gravidade é perpendicular ao crescimento — "
        "caso dos experimentos que esta tese procura representar —, e o movimento de grãos livres nessa condição são "
        "menos explorados. A literatura também mostra que o efeito da convecção depende da escala: numa cavidade "
        "microscópica fechada, a velocidade de convecção natural é pequena, e o escoamento relevante vem da escala "
        "macroscópica, o que precisa ser representado por condições de contorno.")

    # ------------------------------------------------------------------ 2.8
    d.secao("Métodos numéricos e computação de alto desempenho", "rev_hpc")
    d.p("O custo do campo de fases vem da necessidade de resolver a interface com algumas células enquanto o campo de "
        "difusão se estende por dezenas de micrômetros. As malhas adaptativas foram a primeira resposta: [!provatas1998] "
        "e [!provatas1999] mostraram ganhos de ordens de grandeza com refinamento adaptativo; [!plapp2000] combinaram "
        "diferenças finitas e caminhantes aleatórios para o campo de difusão distante; [!rosam2008] usaram esquema "
        "implícito com multigrid e malha adaptativa; e [!greenwood2018] apresentaram simulações 3D quantitativas com "
        "refinamento adaptativo de nova geração. Em paralelo, [!george2002] desenvolveram um simulador 3D paralelo.")
    d.p("As unidades de processamento gráfico passaram a ser a principal via de aceleração. [!yamanaka2011] mostraram "
        "a aceleração em GPU da solidificação dendrítica de uma liga binária; [!shimokawabe2011] chegaram à escala de "
        "petaflops no supercomputador TSUBAME 2.0; e [!takaki2013] exploraram simulações de altíssima escala. Do lado "
        "das CPU, simulações massivamente paralelas de eutéticos ternários [@bauer2015] e o arcabouço Pace3D "
        "[@hotzer2018] mostram o desempenho alcançável em supercomputadores. Para memória compartilhada, o padrão "
        "OpenMP [@dagum1998] permite paralelizar laços e, desde a versão 4, transferir regiões para aceleradores. O "
        "modelo roofline [@williams2009] relaciona a intensidade aritmética de um núcleo de cálculo com a banda de "
        "memória e o desempenho de ponto flutuante, e os geradores de números aleatórios baseados em contador "
        "[@salmon2011] tornam o ruído independente da ordem de execução — propriedade necessária para resultados "
        "reprodutíveis em execução paralela.")
    d.p("Síntese crítica. Os ganhos de uma a duas ordens de grandeza relatados para GPU foram obtidos em placas de "
        "centro de dados, com alta taxa de precisão dupla, ou em precisão simples. Em placas de consumo, a precisão "
        "dupla é executada a uma fração pequena da simples, e o ganho de portar um código de campo de fases depende "
        "de onde está o gargalo — memória ou aritmética. Essa questão, raramente discutida com medições, é tratada "
        "nesta tese com o mesmo código executado em série, com OpenMP e em GPU.")

    # ------------------------------------------------------------------ 2.9
    d.secao("Fronteiras de aplicação: solidificação rápida, manufatura aditiva e transporte de calor", "rev_front")
    d.p("A solidificação rápida, típica da manufatura aditiva e da atomização, leva o método aos limites de validade "
        "das hipóteses de equilíbrio local. [!keller2017] combinaram elementos finitos, campo de fases e CALPHAD para "
        "a manufatura aditiva de superligas de níquel; [!ghosh2017] estudaram espaçamento primário e microssegregação "
        "de dendritas celulares em ligas Ni–Nb depositadas por laser; e [!pinomaa2020] revisaram o aprisionamento de "
        "soluto em solidificação rápida, retomando o modelo KGT [@kgt1986]. Quando a escala de tempo se aproxima do "
        "tempo de relaxação térmica, a lei de Fourier deixa de valer, e formulações hiperbólicas, como a condução "
        "relativística de [!ali2005], passam a ser consideradas. Na escala atômica, o modelo de cristal de campo de "
        "fases [@elder2002] incorpora elasticidade e defeitos, ao custo de resolver a periodicidade da rede.")

    # ------------------------------------------------------------------ 2.10
    # ------------------------------------------------------------------ teoria fora do equilibrio e DM (cap_teoria.py)
    rev_tne(d)
    rev_md(d)

    d.secao("Síntese da revisão e posicionamento da tese", "rev_sint")
    d.p("A Tabela {tab:lacunas} resume as lacunas identificadas e a forma como esta tese as trata.")
    d.tab(["Tema", "Estado da literatura", "Lacuna", "Contribuição desta tese"],
          [["Extensão 2D → 3D", "Modelos 2D e 3D desenvolvidos em geral de forma independente",
            "Extensão documentada de um modelo WBM–KKS existente, com prova de que o 3D contém o 2D",
            "Formulação vetorial da anisotropia que se reduz exatamente à angular; verificação por fatia de um plano"],
           ["Comparação 2D × 3D", "Razão de velocidades e diferenças morfológicas qualitativas",
            "Mesmo modelo, mesmos parâmetros e mesmo forçamento nas duas dimensões",
            "Razão 3D/2D de velocidade, camada de soluto, competição e braços (binária e ternária)"],
           ["Ligas não diluídas", "CALPHAD acoplado por linearização ou bibliotecas comerciais",
            "Acoplamento simples, sem linearização em composição, para Al–Cu–Nb",
            "Tabelas k_{i}(c_{l}) e T_{L}(c_{l}) do TCMP2 no 2D e no 3D"],
           ["Validade do modelo WBM–KKS", "Modelos quantitativos com antiaprisionamento",
            "Limites do modelo não quantitativo em condições reais",
            "Auditoria: papel do ruído, limite de super-resfriamento (~4 K) e correções aprovadas"],
           ["Desempenho", "Ganhos em GPU de centro de dados", "Medição em hardware de consumo",
            "Mesmo fonte em CPU e GPU, bit a bit; FP64 × precisão mista"],
           ["Convecção e grãos", "Dendritas isoladas em escoamento imposto",
            "Célula direcional horizontal e grãos livres", "Stokes–Brinkman acoplado e grãos livres em 2D"],
           ["Espaçamento dendrítico secundário", "Correlações empíricas λ_{2} = A t_{SL}^{n} e modelos analíticos "
            "de engrossamento (RB, MRB)", "Campo de fases alimentado pelas condições térmicas medidas em cada posição "
            "do lingote", "Reprodução posição a posição (5–90 mm) de λ_{2} nas ligas Al–3Cu–5Nb–0,1Fe e "
            "Al–0,8Si–0,6Mg–0,2Fe, com G, V_{L} e t_{SL} experimentais"],
           ["Escalas atomística e mesoscópica", "Propriedades da interface obtidas por dinâmica molecular e usadas "
            "isoladamente", "Ligação entre a dinâmica molecular, o tensor do campo térmico e o espaçamento",
            "Γ_{ef} autoconsistente a partir da dinâmica molecular, confrontado com o experimento e com o campo de "
            "fases (Seção {sec:mod_md})"]],
          [2.6, 4.2, 4.4, 4.8], "Lacunas identificadas na literatura e contribuição pretendida.", "lacunas")
    d.p("Como modelo conceitual, a tese parte de um modelo de campo de fases WBM–KKS em 2D, já usado pelo grupo, e "
        "pergunta o que muda quando o mesmo modelo é resolvido em 3D, em que condições o 2D pode substituir o 3D e "
        "quais são os limites do próprio modelo nas condições experimentais das ligas estudadas. As respostas são "
        "procuradas por verificação numérica rigorosa (o 3D deve conter o 2D), por comparação em tempos iguais e por "
        "auditoria das hipóteses do modelo, antes de acrescentar física nova (energia, liga ternária e escoamento).")
