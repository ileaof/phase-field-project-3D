# -*- coding: utf-8 -*-
"""Secoes de teoria acrescentadas em dez/2026:
  rev_tne(d)   Cap. II  - termodinamica fora do equilibrio aplicada a solidificacao (Onsager, campo de fases como
                          termodinamica irreversivel, aprisionamento de soluto, conducao hiperbolica, nucleacao com o
                          tensor do campo termico, modelos de SDAS RB e MRB)
  rev_md(d)    Cap. II  - dinamica molecular da interface solido-liquido
  mod_md(d)    Cap. IV  - acoplamento DM -> tensor do campo termico -> SDAS (MRB) e papel no confronto com o campo de fases
  apendice_b(d)          - deducoes completas
Equacoes do tensor do campo termico e do MRB transcritas do manuscrito CMT R1 (Ferreira, 2026, Eqs. 1-8 e 5a).
Toda referencia citada esta em refs_verificadas.json (Crossref). O artigo do CMT (DOI 10.1007/s00161-026-01554-5) e
Mendes et al. (2023) ainda nao estao no Crossref e aparecem como [INFORMACAO NECESSARIA]."""

CMT = ("[INFORMAÇÃO NECESSÁRIA: citar Ferreira (2026), Continuum Mechanics and Thermodynamics, "
       "DOI 10.1007/s00161-026-01554-5, quando estiver indexado no Crossref]")
MENDES = "[INFORMAÇÃO NECESSÁRIA: referência completa de Mendes et al. (2023), Al–3Cu–5Nb–0,1Fe]"


# ====================================================================== Cap. II
def rev_tne(d):
    d.secao("Termodinâmica fora do equilíbrio aplicada à solidificação", "rev_tne")
    d.p("A solidificação é um processo irreversível: a interface só avança se o sistema estiver fora do equilíbrio, e "
        "toda a microestrutura — dendritas, espaçamentos, microssegregação — é o registro de como a energia livre foi "
        "dissipada. A termodinâmica dos processos irreversíveis fornece a linguagem comum aos modelos desta tese: a "
        "produção de entropia define quais pares de fluxos e forças são admissíveis, as relações de Onsager dão a "
        "forma linear das leis de transporte, e as extensões fora do equilíbrio local tratam os casos em que a "
        "interface ou o fluxo de calor não acompanham instantaneamente as forças. Esta seção reúne essas ideias e "
        "termina nos dois resultados usados diretamente na comparação com os experimentos: a nucleação descrita pelo "
        "tensor do campo térmico e os modelos de espaçamento dendrítico secundário.")

    # --------------------------------------------------------------
    d.subsecao("Produção de entropia e relações de Onsager")
    d.p("Num meio contínuo em equilíbrio local, a entropia por unidade de massa s obedece a um balanço com um termo de "
        "fluxo e um termo de fonte:")
    d.eq(r"\rho\frac{\mathrm{d}s}{\mathrm{d}t}=-\nabla\cdot\mathbf{J}_{s}+\sigma_{s},\qquad\sigma_{s}\geq0", "tne_bal")
    d.p("em que ρ é a massa específica, J_{s} o fluxo de entropia e σ_{s} a produção de entropia por unidade de volume, "
        "que a segunda lei exige não negativa. Combinando a relação de Gibbs T ds = du − Σ_{k} μ_{k} dc_{k} com os "
        "balanços de energia interna e de massa (dedução no Apêndice B), obtém-se, na ausência de reações químicas e "
        "de dissipação viscosa,")
    d.eq(r"\sigma_{s}=\mathbf{J}_{q}\cdot\nabla\left(\frac{1}{T}\right)-\sum_{k}\mathbf{J}_{k}\cdot\nabla\left(\frac{\mu_{k}}{T}\right)", "tne_sig")
    d.p("isto é, uma soma de produtos de fluxos (calor J_{q} e massa J_{k}) por forças termodinâmicas (gradientes de "
        "1/T e de μ_{k}/T). Perto do equilíbrio, os fluxos são funções lineares das forças, J_{i} = Σ_{j} L_{ij} X_{j}, "
        "e Onsager mostrou, a partir da reversibilidade microscópica, que a matriz de "
        "coeficientes fenomenológicos é simétrica [@onsager1931a; @onsager1931b]:")
    d.eq(r"\mathbf{J}_{i}=\sum_{j}L_{ij}\,\mathbf{X}_{j},\qquad L_{ij}=L_{ji}", "tne_ons")
    d.p("A positividade de σ_{s} exige, além disso, que a matriz L seja semidefinida positiva. As leis de Fourier e de "
        "Fick são os casos diagonais da Equação ({eq:tne_ons}):")
    d.eq(r"\mathbf{J}_{q}=-\frac{L_{qq}}{T^{2}}\nabla T=-k\nabla T,\qquad"
         r"\mathbf{J}_{k}=-\frac{L_{kk}}{T}\frac{\partial\mu_{k}}{\partial c_{k}}\nabla c_{k}=-D_{k}\nabla c_{k}", "tne_fou")
    d.p("com a condutividade térmica k = L_{qq}/T^{2} e a difusividade D_{k} = (L_{kk}/T) ∂μ_{k}/∂c_{k}. Os termos "
        "cruzados L_{qk} (efeitos Soret e Dufour) são permitidos pela simetria, mas são desprezados nos modelos de "
        "solidificação, porque o acoplamento termodifusivo é pequeno diante da difusão química nas ligas metálicas. "
        "Longe do equilíbrio, a resposta deixa de ser linear e o sistema pode organizar-se em estruturas dissipativas, "
        "padrões que se mantêm porque dissipam energia continuamente [@prigogine1978]; a dendrita é um exemplo desse "
        "tipo de estrutura, cuja forma é selecionada pela dinâmica de não equilíbrio e não por um mínimo de energia.")

    # --------------------------------------------------------------
    d.subsecao("O campo de fases como termodinâmica irreversível")
    d.p("O método de campo de fases é uma aplicação direta dessas ideias. [!penrose1990] e [!wang1993] escreveram as "
        "equações de evolução a partir de um funcional de entropia, com a energia conservada, de modo que a produção "
        "de entropia é positiva por construção; a revisão de [!sekerka2004] mostra como o mesmo raciocínio leva das "
        "formulações de interface nítida às de interface difusa, e [!wang2015] discute os princípios termodinâmicos "
        "para ligas. Na versão isotérmica, a energia livre F[φ, c] decresce se o campo de fase não conservado evolui "
        "segundo a equação de Allen–Cahn e a concentração conservada segundo a de Cahn–Hilliard:")
    d.eq(r"\frac{\partial\varphi}{\partial t}=-M_{\varphi}\frac{\delta F}{\delta\varphi},\qquad"
         r"\frac{\partial c}{\partial t}=\nabla\cdot\left(M_{c}\nabla\frac{\delta F}{\delta c}\right)", "tne_grad")
    d.p("Com fluxo nulo na fronteira, a taxa de variação de F é (Apêndice B)")
    d.eq(r"\frac{\mathrm{d}F}{\mathrm{d}t}=-\int_{V}\left[M_{\varphi}\left(\frac{\delta F}{\delta\varphi}\right)^{2}"
         r"+M_{c}\left|\nabla\frac{\delta F}{\delta c}\right|^{2}\right]\mathrm{d}V\leq0", "tne_lyap")
    d.p("A Equação ({eq:tne_lyap}) é a forma integral da segunda lei para o sistema isotérmico: −dF/dt é a energia "
        "dissipada por unidade de tempo, e as mobilidades M_{φ} e M_{c} desempenham o papel dos coeficientes de "
        "Onsager. As equações do modelo desta tese (Capítulo {cap:modelo}) têm exatamente essa estrutura: a força "
        "motriz química da equação de fase é −δF/δφ, e o fluxo de soluto é proporcional ao gradiente do potencial de "
        "difusão.")

    # --------------------------------------------------------------
    d.subsecao("Desvios do equilíbrio local na interface")
    d.p("Os modelos de solidificação admitem, em geral, equilíbrio local na interface: as composições do sólido e do "
        "líquido em contato são as do diagrama de fases à temperatura da interface. Essa hipótese falha quando a "
        "interface avança tão depressa que o soluto não tem tempo de se redistribuir. [!aziz1982] propôs que o "
        "coeficiente de partição dependa da velocidade V da interface através de uma velocidade difusiva V_{D} "
        "(da ordem de D_{i}/a_{0}, com D_{i} a difusividade na interface e a_{0} a distância interatômica):")
    d.eq(r"k(V)=\frac{k_{\mathrm{e}}+V/V_{D}}{1+V/V_{D}}", "tne_aziz")
    d.p("de modo que k → k_{e} para V ≪ V_{D} (equilíbrio local) e k → 1 para V ≫ V_{D} (aprisionamento completo do "
        "soluto). O modelo de crescimento contínuo de [!aziz1988] estende o raciocínio à temperatura da interface, que "
        "passa a incluir uma inclinação da liquidus dependente da velocidade e um super-resfriamento cinético; o modelo "
        "KGT [@kgt1986] usa esses resultados para a ponta dendrítica em solidificação rápida, e o aprisionamento foi "
        "incorporado ao campo de fases por [!wheeler1993trap] e discutido em condições de manufatura aditiva por "
        "[!pinomaa2020]. Nas condições desta tese, com V de 0,3 a 1,4 mm/s e V_{D} da ordem de m/s, V/V_{D} ≈ 10^{−3}: "
        "o equilíbrio local na interface é uma boa aproximação, e os coeficientes de partição podem ser tomados do "
        "diagrama de fases.")

    # --------------------------------------------------------------
    d.subsecao("Condução de calor hiperbólica e relativística")
    d.p("A lei de Fourier, combinada com o balanço de energia, dá uma equação parabólica em que uma perturbação térmica "
        "se propaga com velocidade infinita. A termodinâmica irreversível estendida [@jou1988] resolve esse paradoxo "
        "tomando os próprios fluxos como variáveis de estado; o resultado mais simples é a equação de Maxwell–Cattaneo, "
        "em que o fluxo de calor relaxa para o valor de Fourier com um tempo τ:")
    d.eq(r"\tau\frac{\partial\mathbf{q}}{\partial t}+\mathbf{q}=-k\nabla T", "tne_mc")
    d.p("Combinada com o balanço de energia ρc_{p} ∂T/∂t = −∇·q, a Equação ({eq:tne_mc}) dá a equação do telégrafo "
        "(Apêndice B)")
    d.eq(r"\tau\frac{\partial^{2}T}{\partial t^{2}}+\frac{\partial T}{\partial t}=\alpha\nabla^{2}T,\qquad"
         r"c_{\mathrm{t}}=\sqrt{\alpha/\tau}", "tne_hip")
    d.p("com difusividade térmica α = k/(ρc_{p}) e velocidade finita de propagação c_{t}. A revisão de [!joseph1989] "
        "reúne as formulações e os experimentos com ondas de calor, e [!ali2005] derivaram uma forma relativística da "
        "condução que respeita a causalidade. O mesmo raciocínio aplicado ao soluto dá modelos de transporte fora do "
        "equilíbrio local [@sobolev1997], em que a difusão também tem velocidade finita; [!galenko1997] mostraram que, "
        "nesse caso, o aprisionamento do soluto se torna completo a uma velocidade finita da interface. Para metais, τ "
        "é da ordem de picossegundos, muito menor que os tempos de solidificação desta tese (de 10^{−4} a 10^{2} s); "
        "por isso a forma hiperbólica, implementada como opção no modelo (Seção {sec:extmod}), reproduz o resultado de "
        "Fourier nas condições experimentais. Ela passa a importar em processos muito rápidos, como a atomização ou a "
        "fusão a laser.")

    # --------------------------------------------------------------
    d.subsecao("Nucleação e o tensor do campo térmico")
    d.p("Na teoria clássica de nucleação [@turnbull1950], a variação de energia livre para formar um núcleo esférico "
        "de raio r é a soma de um termo de volume, negativo abaixo da temperatura de fusão, e de um termo de "
        "superfície, positivo:")
    d.eq(r"\Delta G(r)=\frac{4}{3}\pi r^{3}\,\Delta G_{V}+4\pi r^{2}\,\gamma_{SL},\qquad"
         r"r^{*}=-\frac{2\gamma_{SL}}{\Delta G_{V}}", "tne_cnt")
    d.p("Com ΔG_{V} = ΔS_{V} ΔT, em que ΔS_{V} é a entropia de fusão por volume (negativa na solidificação) e ΔT o "
        "super-resfriamento, o raio crítico satisfaz a relação de Gibbs–Thomson ΔT r^{*} = 2Γ, com o coeficiente de "
        "Gibbs–Thomson Γ = γ_{SL}/|ΔS_{V}|. Em todos os modelos de microestrutura citados até aqui, Γ é uma constante "
        "do material.")
    d.p("Numa série de trabalhos, Ferreira e colaboradores reformularam a nucleação em termos de variáveis "
        "termodinâmicas primitivas, sem supor Γ constante [@ferreira2023; @ferreira2024; @ferreira2026]. A primeira lei, "
        "δQ − δW = dE, define um campo térmico cujo gradiente desloca o equilíbrio sólido–líquido; a energia livre do "
        "núcleo, com ângulo de contato θ, passa a ser")
    d.eq(r"\Delta G=\left(\frac{1}{3}\pi r^{3}\,\Delta S_{V}\,\Delta T+\pi r^{2}\gamma_{SL}\right)f(\theta)"
         r"=\left(\frac{1}{3}\pi r^{3}\,\Delta G_{V}+\pi r^{2}\,\Delta G_{S}\right)f(\theta)", "tft_G")
    d.p("com f(θ) = 2 − 3cos θ + cos^{3}θ (f = 4 no núcleo homogêneo, θ = π) e ΔG_{S} ≡ γ_{SL}. A diferença em relação "
        "à teoria clássica é que ΔS_{V}, ΔT, γ_{SL} e f dependem do raio por meio do campo térmico. A condição de "
        "estacionariedade ∂ΔG/∂r = 0 leva, então, a uma equação quadrática no raio (dedução no Apêndice B):")
    d.eq(r"\left[\left(\frac{\partial\Delta S_{V}}{\partial r}\Delta T+\Delta S_{V}\frac{\partial\Delta T}{\partial r}\right)f"
         r"+\Delta S_{V}\Delta T\frac{\partial f}{\partial r}\right]r_{C}^{2}"
         r"+3\left[\left(\Delta S_{V}\Delta T+\frac{\partial\gamma_{SL}}{\partial r}\right)f+\gamma_{SL}\frac{\partial f}{\partial r}\right]r_{C}"
         r"+6\gamma_{SL}f=0", "tft_quad")
    d.p("cujas soluções de segunda e de primeira ordem são")
    d.eq(r"r_{C}^{2nd}=-\frac{3}{2}\,\frac{\Delta G_{V}+\frac{\partial\Delta G_{S}}{\partial r}+\Delta G_{C}}{\frac{\partial\Delta G_{V}}{\partial r}},"
         r"\qquad r_{C}^{1st}=-\frac{2\,\Delta G_{S}}{\Delta G_{V}+\frac{\partial\Delta G_{S}}{\partial r}+\Delta G_{C}}", "tft_r")
    d.p("em que ΔG_{C} = γ_{SL}(∂f/∂r)/f é a energia livre configuracional. A teoria clássica é recuperada por r_{C}^{1st} "
        "quando ∂ΔG_{S}/∂r = ΔG_{C} = 0. Os coeficientes de Gibbs–Thomson correspondentes deixam de ser constantes do "
        "material e passam a ser escritos como um tensor do campo térmico, contração da área A criada (ou deformada) "
        "normal ao campo com o gradiente do campo térmico:")
    d.eq(r"\Gamma^{2nd}=-\frac{3}{4}\,\frac{\Delta G_{V}+\frac{\partial\Delta G_{S}}{\partial r}+\Delta G_{C}}{\frac{\partial\Delta S_{V}}{\partial r}}"
         r"=\mathbf{A}\cdot\nabla T,\qquad"
         r"\Gamma^{1st}=-\frac{\Delta G_{S}}{\Delta S_{V}+\frac{\partial\Delta S_{S}}{\partial r}+\Delta S_{C}}", "tft_Gamma")
    d.p("com as entropias definidas por ΔS_{i} = ΔG_{i}/ΔT. As duas formas satisfazem a relação de Gibbs–Thomson")
    d.eq(r"\Gamma=\frac{1}{2}\,\Delta T\,r_{C}", "tft_GT")
    d.p("com r_{C} = r_{C}^{1st} ou r_{C}^{2nd}. O gradiente do campo térmico é obtido da primeira lei, desprezados os "
        "termos cruzados [@ferreira2026]:")
    d.eq(r"\nabla T\cong\nabla\left[\left(\frac{\partial T}{\partial E}\right)E\right]+\nabla\left[\left(\frac{\partial T}{\delta W}\right)W\right]", "tft_campo")
    d.p("em que E é a energia interna total e W o trabalho. Num experimento de solidificação transitória, o gradiente "
        "na isoterma liquidus é estimado por G = Ṫ/V_{L}, com Ṫ a taxa de resfriamento e V_{L} a velocidade da isoterma. "
        "A energia de interface segue a descrição de tensão superficial de Gurtin e Murdoch [@gurtin1975; @gurtin1978], em que a "
        "interface tem tensão residual σ_{0} e coeficientes de Lamé de superfície μ_{0} e λ_{0}; é por meio deles que "
        "γ_{SL} cresce com a curvatura na solução contínua.")
    d.p("Duas observações delimitam o uso dessa formulação na tese. Primeiro, Γ(∇T) descreve o equilíbrio do núcleo: "
        "ele entra nesta tese apenas pelo modelo de espaçamento dendrítico secundário descrito a seguir, e não como "
        "coeficiente de capilaridade do crescimento no modelo de campo de fases, cuja energia de interface é a do "
        "Capítulo {cap:modelo}. Segundo, a solução contínua foi obtida com raios críticos de micrômetros e gradientes "
        "de 10^{2} a 10^{4} K/m; a extensão à escala atômica é o objeto da dinâmica molecular discutida na Seção "
        "{sec:rev_md}.")

    # --------------------------------------------------------------
    d.subsecao("Modelos de espaçamento dendrítico secundário")
    d.p("Os braços dendríticos secundários engrossam durante todo o tempo local de solidificação t_{SL}: os braços "
        "finos, de maior curvatura, dissolvem-se em favor dos grossos, e o espaçamento médio cresce como t_{SL}^{1/3}, "
        "como no engrossamento controlado por difusão [@mortensen1991]. [!rappaz1999] (modelo RB) generalizaram a lei "
        "para ligas multicomponentes com difusividades diferentes no líquido; a forma modificada por "
        "[!ferreira2018] (modelo MRB), para n solutos, é")
    d.eq(r"\lambda_{2}=5.5\left(M\,t_{SL}\right)^{1/3}", "mrb")
    d.p("com o parâmetro de engrossamento")
    d.eq(r"M=-\frac{\Gamma\,\hat{\beta}}{\sum_{j=1}^{n}\frac{m_{j}(1-k_{ef,j})(c_{f,j}-c_{0,j})}{D_{L,j}}}"
         r"\ln\left(\frac{\sum_{j=1}^{n}m_{j}(1-k_{ef,j})\,c_{f,j}/D_{L,j}}{\sum_{j=1}^{n}m_{j}(1-k_{ef,j})\,c_{0,j}/D_{L,j}}\right)", "mrb_M")
    d.p("em que m_{j} é a inclinação da liquidus, c_{0,j} e c_{f,j} as concentrações inicial e final do líquido, D_{L,j} a "
        "difusividade no líquido e k_{ef,j} um coeficiente de partição efetivo, que depende da velocidade de "
        "crescimento pelo comprimento médio de difusão. O parâmetro de retrodifusão ponderado β̂ = Σ_{j} w_{j} β_{j}, "
        "com w_{j} = c_{0,j}/Σ_{i} c_{0,i}, vem de")
    d.eq(r"\beta_{j}=\frac{2\,\chi_{j}\,Fo_{j}}{2\,Fo_{j}+\chi_{j}},\qquad"
         r"\chi_{j}=\frac{4\,Fo_{j}\,k_{0,j}}{4\,Fo_{j}\,k_{0,j}+1},\qquad"
         r"Fo_{j}=\frac{D_{S,j}\,t_{SL}}{(\lambda_{2}/2)^{2}}", "mrb_beta")
    d.p("com Fo_{j} o número de Fourier da difusão no sólido e D_{S,j} a difusividade no sólido (o símbolo χ_{j} "
        "substitui aqui o γ_{j} do trabalho original, para não confundi-lo com a energia de interface). Como Fo_{j} "
        "depende de λ_{2}, as Equações ({eq:mrb}) a ({eq:mrb_beta}) são resolvidas iterativamente. O limite β = 1 "
        "corresponde à regra da alavanca (difusão infinita no sólido), β = 0 à equação de Scheil e 0 < β < 1 à "
        "retrodifusão finita, na linha dos parâmetros de [!clyne1981] e de [!voller2001]. O modelo RB original é "
        "recuperado com β̂ = 1 e k_{ef,j} = k_{0,j}. Em ligas de alumínio, o RB com coeficientes de equilíbrio "
        "superestima o espaçamento medido, e o MRB, com Γ dado pela Equação ({eq:tft_Gamma}), reproduz os dados de "
        "solidificação transitória horizontal das ligas Al–0,8Si–0,6Mg–0,2Fe [@marques2025] e Al–3Cu–5Nb–0,1Fe "
        + MENDES + ".")
    d.p("Síntese crítica. A termodinâmica irreversível garante a consistência das equações de campo de fases e "
        "justifica, nas velocidades desta tese, o equilíbrio local na interface e a condução de Fourier; as formas "
        "hiperbólica e de aprisionamento de soluto ficam como opções para processos rápidos. Na nucleação, a "
        "formulação do tensor do campo térmico substitui a constante Γ por uma grandeza que depende do gradiente, e o "
        "modelo MRB leva essa grandeza ao espaçamento dendrítico secundário. Esse modelo é a referência analítica "
        "contra a qual os espaçamentos medidos diretamente nas simulações de campo de fases são comparados no "
        "Capítulo {cap:res}.", recuo=True)


def rev_md(d):
    d.secao("Dinâmica molecular da interface sólido–líquido", "rev_md")
    d.p("As grandezas de interface que os modelos contínuos tomam como dados — energia de interface, sua anisotropia, "
        "coeficiente cinético, coeficiente de Gibbs–Thomson — são difíceis de medir experimentalmente nos metais. A "
        "dinâmica molecular (DM) as calcula a partir das interações entre átomos, e a ligação entre essa escala e o "
        "campo de fases é um dos temas centrais da modelagem de solidificação [@asta2009; @karma2016]. Esta seção "
        "resume o método e as técnicas usadas para a interface sólido–líquido e para a nucleação.")

    # --------------------------------------------------------------
    d.subsecao("Equações de movimento, integração e ensembles")
    d.p("Na DM clássica [@alder1959], cada átomo i, de massa m_{i}, obedece à segunda lei de Newton com a força dada "
        "pelo gradiente da energia potencial U do sistema:")
    d.eq(r"m_{i}\frac{\mathrm{d}^{2}\mathbf{r}_{i}}{\mathrm{d}t^{2}}=-\nabla_{i}U(\mathbf{r}_{1},\ldots,\mathbf{r}_{N})", "md_newton")
    d.p("As equações são integradas pelo algoritmo de Verlet [@verlet1967], em geral na forma de velocidades "
        "[@swope1982]:")
    d.eq(r"\mathbf{r}_{i}(t+\Delta t)=\mathbf{r}_{i}(t)+\mathbf{v}_{i}(t)\Delta t+\frac{\mathbf{F}_{i}(t)}{2m_{i}}\Delta t^{2},\qquad"
         r"\mathbf{v}_{i}(t+\Delta t)=\mathbf{v}_{i}(t)+\frac{\mathbf{F}_{i}(t)+\mathbf{F}_{i}(t+\Delta t)}{2m_{i}}\Delta t", "md_vv")
    d.p("que é simplético e conserva bem a energia com passos de 1 a 2 fs nos metais. A temperatura é definida pela "
        "energia cinética,")
    d.eq(r"\frac{3}{2}Nk_{B}T=\sum_{i=1}^{N}\frac{1}{2}m_{i}|\mathbf{v}_{i}|^{2}", "md_T")
    d.p("e é controlada por termostatos determinísticos, como o de Nosé–Hoover [@nose1984; @hoover1985], que geram o "
        "ensemble canônico; acoplados a um barostato, dão o ensemble isotérmico–isobárico (NPT). Os códigos LAMMPS "
        "[@thompson2022] e GPUMD [@fan2022] executam essas integrações em GPU, e o PLUMED [@tribello2014] acrescenta "
        "variáveis coletivas e vieses. As escalas acessíveis — de 10^{4} a 10^{6} átomos e de 0,1 a 10 ns — "
        "determinam o que a DM pode dizer sobre a solidificação: núcleos de alguns nanômetros, super-resfriamentos de "
        "dezenas a centenas de kelvin e gradientes de temperatura de 10^{9} K/m.")

    # --------------------------------------------------------------
    d.subsecao("Potenciais interatômicos")
    d.p("Nos metais, a interação não é aditiva aos pares, porque a energia de ligação depende da densidade eletrônica "
        "local. O método do átomo embutido (EAM) de [!daw1984] e o potencial de [!finnis1984] escrevem a energia como")
    d.eq(r"U=\sum_{i}F_{i}\left(\bar{\rho}_{i}\right)+\frac{1}{2}\sum_{i}\sum_{j\neq i}\phi_{ij}(r_{ij}),\qquad"
         r"\bar{\rho}_{i}=\sum_{j\neq i}\rho_{j}(r_{ij})", "md_eam")
    d.p("em que F_{i} é a energia de embutimento, função da densidade eletrônica ρ̄_{i} criada pelos vizinhos, e φ_{ij} "
        "é uma repulsão de pares. As funções são ajustadas a propriedades do sólido e do líquido; para o Al, o "
        "potencial de [!mendelev2008] foi construído para reproduzir a fusão e o líquido, e o potencial Ni–Al–Nb de "
        "[!borovikov2024] mantém estável a fase D0_{22} do Al_{3}Nb. Os potenciais de aprendizado de máquina "
        "substituem as funções analíticas por redes neurais treinadas em cálculos de primeiros princípios; o "
        "potencial de neuroevolução (NEP) [@fan2021] e sua versão universal NEP89 [@liang2025] cobrem ligas "
        "multicomponentes com custo próximo ao do EAM. Antes de qualquer cálculo de interface, o potencial precisa "
        "reproduzir a temperatura de fusão (por coexistência sólido–líquido), o calor latente e as massas específicas "
        "das duas fases, porque a entropia de fusão ΔS_{V} = −ΔH_{m}ρ_{S}/T_{m} entra diretamente em Γ.")

    # --------------------------------------------------------------
    d.subsecao("Energia de interface pelo método das flutuações capilares")
    d.p("No método das flutuações capilares [@hoyt2001; @morris2002; @hoyt2003], simula-se uma faixa fina de sólido em "
        "coexistência com o líquido e mede-se a altura h(x) da interface. A energia de uma interface ondulada é "
        "proporcional à rigidez γ̃ = γ + ∂^{2}γ/∂θ^{2}, e o teorema da equipartição dá, para cada modo de número de "
        "onda k (Apêndice B),")
    d.eq(r"\left\langle|A(k)|^{2}\right\rangle=\frac{k_{B}T}{L\,W\,\tilde{\gamma}\,k^{2}}", "md_cfm")
    d.p("em que A(k) é a amplitude de Fourier de h, L o comprimento e W a espessura da faixa. Medindo γ̃ em várias "
        "orientações, obtém-se γ e sua anisotropia pela expansão em harmônicos cúbicos")
    d.eq(r"\gamma(\mathbf{n})=\gamma_{0}\left[1+\varepsilon_{1}\left(\sum_{i}n_{i}^{4}-\frac{3}{5}\right)"
         r"+\varepsilon_{2}\left(3\sum_{i}n_{i}^{4}+66\,n_{x}^{2}n_{y}^{2}n_{z}^{2}-\frac{17}{7}\right)\right]", "md_aniso")
    d.p("que é a mesma forma da anisotropia usada nos modelos de campo de fases em 3D. Para separar sólido e líquido, "
        "usam-se parâmetros de ordem locais: os invariantes de orientação de ligação de [!steinhardt1983], o critério "
        "de vizinhos conectados de [!tenwolde1996] e a análise de vizinhos comuns de [!honeycutt1987].")

    # --------------------------------------------------------------
    d.subsecao("Nucleação por semeadura e gradientes impostos")
    d.p("A nucleação espontânea é rara nas escalas da DM, salvo a super-resfriamentos muito grandes. Na técnica de "
        "semeadura [@bai2006; @espinosa2016], um núcleo cristalino de raio conhecido é inserido no líquido, e procura-se "
        "a temperatura T^{*} em que ele nem cresce nem se funde; o par (r_{C}, ΔT = T_{m} − T^{*}) fornece diretamente "
        "Γ = ΔT r_{C}/2 e, com a entropia de fusão, γ_{SL} = Γ|ΔS_{V}|. A revisão de [!sosso2016] discute as hipóteses "
        "dessa técnica e os problemas em aberto. Gradientes de temperatura são impostos por dinâmica molecular fora do "
        "equilíbrio (NEMD), com termostatos locais ou troca de momento entre regiões quente e fria [@mullerplathe1997]. "
        "A redistribuição de soluto, que a DM direta não alcança porque a difusão no sólido é lenta demais, pode ser "
        "imposta por Monte Carlo semigrande-canônico acoplado à DM [@sadigh2012], que equilibra a composição das fases "
        "e corresponde ao limite de difusão infinita.")
    d.p("A difusividade no líquido é obtida do deslocamento quadrático médio pela relação de Einstein,")
    d.eq(r"D=\lim_{t\to\infty}\frac{\left\langle|\mathbf{r}_{i}(t)-\mathbf{r}_{i}(0)|^{2}\right\rangle}{6t}", "md_msd")
    d.p("e a tensão superficial da interface, com os coeficientes de Lamé de superfície de [!gurtin1975], é obtida do "
        "excesso de tensão na interface sob pequenas deformações ε_{αα} e ε_{ββ} no plano:")
    d.eq(r"\Sigma_{\alpha\alpha}=\sigma_{0}+\left(2\mu_{0}+\lambda_{0}-3\sigma_{0}\right)\varepsilon_{\alpha\alpha}"
         r"+\left(\lambda_{0}-\sigma_{0}\right)\varepsilon_{\beta\beta}", "md_gm")
    d.p("Síntese crítica. A DM dá as grandezas de interface com resolução atômica, mas em escalas de tempo e de "
        "tamanho muito distantes das da solidificação: nanômetros contra micrômetros, nanossegundos contra segundos e "
        "gradientes 10^{5} a 10^{7} vezes maiores que os experimentais. Uma grandeza só pode ser levada da DM ao "
        "contínuo se for invariante entre essas escalas; a hipótese explorada no Capítulo {cap:modelo} é que o tensor "
        "do campo térmico Γ = A·∇T tem essa propriedade, enquanto r_{C}, ΔT e ∇T, separadamente, não têm. A "
        "redistribuição de soluto e a difusão no sólido, inacessíveis à DM direta, continuam a vir do modelo "
        "contínuo.", recuo=True)


# ====================================================================== Cap. IV
def mod_md(d):
    d.secao("Acoplamento entre a dinâmica molecular, o tensor do campo térmico e o espaçamento dendrítico", "mod_md")
    d.p("As simulações de campo de fases desta tese medem o espaçamento dendrítico secundário λ_{2} diretamente na "
        "microestrutura simulada (Capítulo {cap:res}). Para interpretar esses valores, eles são comparados com os dados "
        "experimentais e com duas previsões analíticas do modelo MRB (Equações ({eq:mrb}) a ({eq:mrb_beta})): uma com "
        "o tensor do campo térmico da solução contínua, Γ^{1st} ou Γ^{2nd} (Equação ({eq:tft_Gamma})), e outra com o "
        "coeficiente obtido por dinâmica molecular. Esta seção descreve como esta última é construída " + CMT + ".")
    d.p("O coeficiente atomístico Γ_{MD} foi obtido por semeadura em Al puro (potencial EAM de Borovikov), com núcleos de "
        "1,4 a 2,9 nm: nessa faixa, ΔT r_{C}/2 é constante dentro de 3 %, Γ_{MD} = (1,22 ± 0,03) × 10^{−7} m·K, e a "
        "energia de interface equivalente (0,104 a 0,111 J/m^{2}) coincide com a obtida pelas flutuações capilares. "
        "Como o núcleo atomístico não tem soluto e vive menos de 0,1 ns, ele não contém a redistribuição de soluto que "
        "o modelo MRB descreve por β̂. O tensor efetivo da liga é, por isso, escrito como")
    d.eq(r"\Gamma_{ef}=\Gamma_{MD}\,\hat{\beta}\left(\Gamma_{ef}\right)^{-1/3}", "gef")
    d.p("com o expoente −1/3 dado pela própria formulação, e não ajustado. Como β̂ depende de λ_{2} pelos números de "
        "Fourier, a Equação ({eq:gef}) é resolvida em conjunto com as Equações ({eq:mrb}) a ({eq:mrb_beta}), ponto a "
        "ponto em t_{SL}:")
    for t in ["arbitra-se λ_{2} e calculam-se Fo_{j}, χ_{j} e β_{j} pela Equação ({eq:mrb_beta}), e β̂ pela média "
              "ponderada pelas concentrações iniciais;",
              "calcula-se Γ_{ef} pela Equação ({eq:gef}) e, com ele no lugar de Γ, o parâmetro M da Equação ({eq:mrb_M});",
              "atualiza-se λ_{2} = 5,5 (M t_{SL})^{1/3} e repete-se até a convergência."]:
        d.item(t)
    d.p("Na liga Al–3Cu–5Nb–0,1Fe, a difusividade do Cu no líquido obtida por DM substitui a lei de Arrhenius da "
        "literatura; os demais dados de difusão, de partição e de cinética são os da solução contínua, de modo que a "
        "comparação isola o efeito de Γ. Com esse procedimento, refeito nesta tese com as funções do repositório de "
        "DM, a previsão é λ_{2} = 7,61 t_{SL}^{0,358} µm para Al–3Cu–5Nb–0,1Fe e λ_{2} = 5,32 t_{SL}^{0,369} µm para "
        "Al–0,8Si–0,6Mg–0,2Fe, com Γ_{ef} de 2,3 a 2,8 × 10^{−7} m·K e de 3,3 a 4,2 × 10^{−7} m·K, respectivamente, "
        "dentro da faixa experimental em todos os pontos medidos.")
    d.p("Cabem duas distinções. A primeira é de papel: Γ_{MD} e Γ(∇T) entram apenas na previsão analítica do MRB; o "
        "modelo de campo de fases usa a energia de interface σ das Equações ({eq:eps0}) e não recebe Γ(∇T) como "
        "capilaridade de crescimento, porque o tensor descreve o equilíbrio do núcleo e não a interface em "
        "crescimento. Os espaçamentos do campo de fases são, portanto, uma estimativa independente, que resulta da "
        "dinâmica de engrossamento resolvida na simulação. A segunda é de notação: o Γ desta seção é o coeficiente de "
        "Gibbs–Thomson, em m·K, e não deve ser confundido com a mobilidade de soluto Γ(φ, c) da Equação ({eq:CH}).")


# ====================================================================== Apendice B
def apendice_b(d):
    d.titulo_nao_numerado("Apêndice B – Deduções das equações de termodinâmica fora do equilíbrio e de nucleação")
    d.cap = "B"; d.cnt = {"fig": 0, "tab": 0, "eq": 0}; d.sec = 0
    d.p("Este apêndice reúne as deduções das Seções {sec:rev_tne} e {sec:rev_md} que foram omitidas do texto. As "
        "equações são numeradas B.n.", align="e")

    d.p("B.1 Produção de entropia.", recuo=False, bold=True)
    d.p("Em equilíbrio local, a relação de Gibbs por unidade de massa, escrita para as derivadas materiais, é")
    d.eq(r"\rho\frac{\mathrm{d}s}{\mathrm{d}t}=\frac{1}{T}\rho\frac{\mathrm{d}u}{\mathrm{d}t}-\sum_{k}\frac{\mu_{k}}{T}\rho\frac{\mathrm{d}c_{k}}{\mathrm{d}t}")
    d.p("Sem trabalho viscoso nem reações, os balanços de energia interna e de massa são ρ du/dt = −∇·J_{q} e "
        "ρ dc_{k}/dt = −∇·J_{k}. Substituindo e usando ∇·(aJ) = a∇·J + J·∇a:")
    d.eq(r"\rho\frac{\mathrm{d}s}{\mathrm{d}t}=-\nabla\cdot\left(\frac{\mathbf{J}_{q}}{T}-\sum_{k}\frac{\mu_{k}\mathbf{J}_{k}}{T}\right)"
         r"+\mathbf{J}_{q}\cdot\nabla\frac{1}{T}-\sum_{k}\mathbf{J}_{k}\cdot\nabla\frac{\mu_{k}}{T}")
    d.p("O primeiro termo é o divergente do fluxo de entropia J_{s} = (J_{q} − Σ_{k} μ_{k}J_{k})/T, e o restante é a "
        "produção de entropia da Equação ({eq:tne_sig}). Com J_{q} = L_{qq}∇(1/T) = −(L_{qq}/T^{2})∇T e "
        "J_{k} = −L_{kk}∇(μ_{k}/T) a T uniforme, obtêm-se as leis de Fourier e de Fick da Equação ({eq:tne_fou}).")

    d.p("B.2 Decréscimo da energia livre no campo de fases.", recuo=False, bold=True)
    d.p("Derivando F[φ, c] no tempo e usando a Equação ({eq:tne_grad}):")
    d.eq(r"\frac{\mathrm{d}F}{\mathrm{d}t}=\int_{V}\left(\frac{\delta F}{\delta\varphi}\frac{\partial\varphi}{\partial t}"
         r"+\frac{\delta F}{\delta c}\frac{\partial c}{\partial t}\right)\mathrm{d}V"
         r"=-\int_{V}M_{\varphi}\left(\frac{\delta F}{\delta\varphi}\right)^{2}\mathrm{d}V"
         r"+\int_{V}\frac{\delta F}{\delta c}\,\nabla\cdot\left(M_{c}\nabla\frac{\delta F}{\delta c}\right)\mathrm{d}V")
    d.p("Integrando o último termo por partes, com fluxo nulo na fronteira (n·M_{c}∇δF/δc = 0), ele se torna "
        "−∫ M_{c}|∇δF/δc|^{2} dV, o que dá a Equação ({eq:tne_lyap}). Como M_{φ} ≥ 0 e M_{c} ≥ 0, dF/dt ≤ 0.")

    d.p("B.3 Equação do telégrafo.", recuo=False, bold=True)
    d.p("Aplicando τ∂/∂t ao balanço de energia ρc_{p} ∂T/∂t = −∇·q e somando o próprio balanço:")
    d.eq(r"\rho c_{p}\left(\tau\frac{\partial^{2}T}{\partial t^{2}}+\frac{\partial T}{\partial t}\right)"
         r"=-\nabla\cdot\left(\tau\frac{\partial\mathbf{q}}{\partial t}+\mathbf{q}\right)=\nabla\cdot\left(k\nabla T\right)")
    d.p("em que a última igualdade usa a Equação ({eq:tne_mc}). Com k constante e α = k/(ρc_{p}), resulta a Equação "
        "({eq:tne_hip}). Para τ → 0, recupera-se a equação de difusão de Fourier.")

    d.p("B.4 Estacionariedade da energia livre do núcleo.", recuo=False, bold=True)
    d.p("Derivando a Equação ({eq:tft_G}) em r, com ΔS_{V}, ΔT, γ_{SL} e f funções do raio:")
    d.eq(r"\frac{\partial\Delta G}{\partial r}=\pi r^{2}\Delta S_{V}\Delta T f"
         r"+\frac{\pi r^{3}}{3}\left[\left(\frac{\partial\Delta S_{V}}{\partial r}\Delta T+\Delta S_{V}\frac{\partial\Delta T}{\partial r}\right)f"
         r"+\Delta S_{V}\Delta T\frac{\partial f}{\partial r}\right]"
         r"+2\pi r\gamma_{SL}f+\pi r^{2}\left(\frac{\partial\gamma_{SL}}{\partial r}f+\gamma_{SL}\frac{\partial f}{\partial r}\right)")
    d.p("Igualando a zero e multiplicando por 3/(πr), obtém-se a Equação ({eq:tft_quad}). Dividindo-a por f e usando "
        "ΔG_{V} = ΔS_{V}ΔT, ΔG_{S} = γ_{SL} e ΔG_{C} = γ_{SL}(∂f/∂r)/f, ela assume a forma a r_{C}^{2} + b r_{C} + c = 0, com")
    d.eq(r"a=\frac{\partial\Delta G_{V}}{\partial r}+\Delta G_{V}\frac{1}{f}\frac{\partial f}{\partial r},\qquad"
         r"b=3\left(\Delta G_{V}+\frac{\partial\Delta G_{S}}{\partial r}+\Delta G_{C}\right),\qquad c=6\,\Delta G_{S}")
    d.p("A solução de primeira ordem é a raiz da equação linearizada (termo quadrático desprezado), r_{C}^{1st} = −c/b, "
        "que é a segunda expressão da Equação ({eq:tft_r}). A solução de segunda ordem da Equação ({eq:tft_r}) é "
        "r_{C}^{2nd} = −b/(2a), a raiz dupla da quadrática, com a = ∂ΔG_{V}/∂r; comparando com a expressão de a acima, "
        "isso corresponde a desprezar ΔG_{V}(∂f/∂r)/f diante de ∂ΔG_{V}/∂r, o que é exato no núcleo homogêneo "
        "(f = 4, ∂f/∂r = 0). No limite da teoria clássica (∂ΔG_{S}/∂r = ΔG_{C} = 0), r_{C}^{1st} = −2ΔG_{S}/ΔG_{V}, que é o "
        "raio crítico da Equação ({eq:tne_cnt}).")
    d.p("Os coeficientes da Equação ({eq:tft_Gamma}) seguem de Γ = ΔT r_{C}/2 (Equação ({eq:tft_GT})). Para a primeira "
        "ordem, dividindo numerador e denominador de r_{C}^{1st} por ΔT e usando ΔS_{i} = ΔG_{i}/ΔT,")
    d.eq(r"\Gamma^{1st}=\frac{\Delta T}{2}\,r_{C}^{1st}=-\frac{\Delta G_{S}}{\Delta S_{V}+\frac{\partial\Delta S_{S}}{\partial r}+\Delta S_{C}}")
    d.p("e, para a segunda ordem, com ∂ΔG_{V}/∂r = ΔT ∂ΔS_{V}/∂r (isto é, com ΔT tomado como o super-resfriamento do "
        "núcleo crítico ao derivar em r),")
    d.eq(r"\Gamma^{2nd}=\frac{\Delta T}{2}\,r_{C}^{2nd}=-\frac{3}{4}\,\frac{\Delta G_{V}+\frac{\partial\Delta G_{S}}{\partial r}+\Delta G_{C}}{\frac{\partial\Delta S_{V}}{\partial r}}")

    d.p("B.5 Espectro das flutuações capilares.", recuo=False, bold=True)
    d.p("Para uma interface de altura h(x) numa faixa de comprimento L e espessura W, a energia em excesso, até a "
        "segunda ordem na inclinação, é")
    d.eq(r"\Delta E=\frac{\tilde{\gamma}\,W}{2}\int_{0}^{L}\left(\frac{\partial h}{\partial x}\right)^{2}\mathrm{d}x"
         r"=\frac{\tilde{\gamma}\,L\,W}{2}\sum_{k}k^{2}|A(k)|^{2}")
    d.p("com h(x) = Σ_{k} A(k) e^{ikx}. Cada modo é um grau de liberdade quadrático; pela equipartição, "
        "⟨(γ̃LW/2) k^{2}|A(k)|^{2}⟩ = k_{B}T/2, o que dá a Equação ({eq:md_cfm}).")
