# -*- coding: utf-8 -*-
"""Capitulo IV - Modelo numerico: formulacao 2D (WBM + KKS) e extensao para 3D, com as extensoes do modelo
(ternaria CALPHAD, gradiente congelado e referencial movel, energia, escoamento, graos)."""
from pathlib import Path
FT = Path(r"C:\Users\ileao\pf_resultados\figuras_tese")


from cap_teoria import mod_md

def cap4(d):
    d.capitulo("Modelo numérico", "modelo")
    d.p("Este capítulo apresenta o modelo de campo de fases resolvido na tese. A Seção {sec:hip} lista as hipóteses e o "
        "domínio de aplicação; a Seção {sec:form2d} formula o modelo bidimensional de partida; a Seção {sec:disc2d} "
        "descreve a sua discretização no código 2D original; a Seção {sec:ext3d} apresenta a extensão para três "
        "dimensões e demonstra que o esquema 3D contém o 2D; a Seção {sec:extmod} reúne as extensões de física "
        "introduzidas ao longo do trabalho; e as Seções {sec:verif} e {sec:limites} tratam da verificação da "
        "implementação e das limitações do modelo.")

    # ------------------------------------------------------------------ 4.1
    d.secao("Hipóteses e domínio de aplicação", "hip")
    d.p("O modelo descreve a solidificação de uma liga em escala microscópica (domínios de dezenas a centenas de "
        "micrômetros, tempos de milissegundos a cerca de um segundo), com as seguintes hipóteses:")
    for t in ["o sólido e o líquido têm o mesmo volume molar, e não há contração de solidificação;",
              "a liga binária é uma solução ideal diluída, com diagrama de fases linearizado (inclinação da liquidus e "
              "coeficiente de partição constantes); na liga ternária, o coeficiente de partição e a liquidus são "
              "tabelados em função da composição do líquido;",
              "a temperatura é imposta (uniforme com resfriamento constante, ou gradiente congelado); o balanço de "
              "energia, quando usado, é global (Seção {sec:extmod});",
              "a energia de interface tem anisotropia cúbica de quatro dobras, e a cinética de interface é isotrópica;",
              "o líquido está em repouso, exceto nas simulações com escoamento, em que se adota Stokes–Brinkman sem "
              "inércia convectiva;",
              "não há nucleação, exceto no módulo de grãos livres; a solidificação parte de uma camada sólida plana na "
              "base do domínio."]:
        d.item(t)

    # ------------------------------------------------------------------ 4.2
    d.secao("Formulação do modelo bidimensional", "form2d")
    d.p("O modelo segue a energia livre de [!warren1995] para uma liga binária ideal, com a concentração dividida em "
        "uma parte sólida e uma parte líquida como no modelo KKS [@kim1999]. O campo de fase φ vale 1 no sólido e 0 "
        "no líquido, e c é a fração molar de soluto (Cu). A energia livre do sistema é")
    d.eq(r"F=\int_{V}\left[\frac{\varepsilon^{2}(\mathbf{n})}{2}|\nabla\varphi|^{2}+w\,g(\varphi)+f_{c}(\varphi,c,T)\right]\mathrm{d}V", "F")
    d.p("em que ε é o coeficiente de energia de gradiente, dependente da normal à interface n = ∇φ/|∇φ|, w é a altura "
        "da barreira de energia entre as fases, f_{c} é a densidade de energia livre química e T é a temperatura. A "
        "função de poço duplo g e a função de interpolação h são")
    d.eq(r"g(\varphi)=\varphi^{2}(1-\varphi)^{2},\qquad h(\varphi)=\varphi^{2}(3-2\varphi)", "gh")
    d.p("No código original, h é a interpolação cúbica da Equação ({eq:gh}); a forma quíntica, h = φ^{3}(10 − 15φ + 6φ^{2}), "
        "com h′ = 30φ^{2}(1 − φ)^{2}, foi incorporada como opção (Seção {sec:extmod}). Na mistura sólido–líquido, a "
        "concentração local é c = h c_{s} + (1 − h) c_{l}, e as concentrações das fases mantêm a razão constante "
        "c_{s} = k c_{l}, em que k é o coeficiente de partição. Logo,")
    d.eq(r"c_{\mathrm{l}}=\frac{c}{k\,h(\varphi)+1-h(\varphi)},\qquad c_{\mathrm{s}}=\frac{k\,c}{k\,h(\varphi)+1-h(\varphi)}", "cl")
    d.p("As composições de equilíbrio à temperatura T vêm do diagrama de fases linearizado, com inclinação da liquidus "
        "m_{l} e temperatura de fusão do Al puro T_{m}:")
    d.eq(r"c_{\mathrm{l}}^{\mathrm{e}}=\frac{T_{\mathrm{m}}-T}{m_{\mathrm{l}}},\qquad c_{\mathrm{s}}^{\mathrm{e}}=k\,c_{\mathrm{l}}^{\mathrm{e}}", "ceq")
    d.p("O campo de fase obedece à equação de Allen–Cahn [@allen1979]:")
    d.eq(r"\frac{\partial\varphi}{\partial t}=M_{\varphi}\left[\nabla\cdot\left(\varepsilon^{2}(\mathbf{n})\nabla\varphi\right)"
         r"+\mathcal{A}(\varphi)-w\,g^{\prime}(\varphi)+\frac{RT}{V_{\mathrm{m}}}h^{\prime}(\varphi)\,"
         r"\ln\frac{(1-c_{\mathrm{s}}^{\mathrm{e}})(1-c_{\mathrm{l}})}{(1-c_{\mathrm{l}}^{\mathrm{e}})(1-c_{\mathrm{s}})}\right]", "AC")
    d.p("em que M_{φ} é a mobilidade da interface, 𝒜 reúne os termos de derivadas cruzadas que vêm da dependência de ε "
        "com a normal (Seções {sec:disc2d} e {sec:ext3d}), R é a constante dos gases e V_{m} o volume molar. O termo "
        "logarítmico é a força motriz química da solução ideal. O soluto obedece a uma equação conservativa com a "
        "mobilidade ponderada pela fase:")
    d.eq(r"\frac{\partial c}{\partial t}=\nabla\cdot\left[\Gamma(\varphi,c)\,\nabla\ln\frac{c_{\mathrm{l}}}{1-c_{\mathrm{l}}}\right],\qquad"
         r"\Gamma=D(\varphi)\left[(1-h)\,c_{\mathrm{l}}(1-c_{\mathrm{l}})+h\,c_{\mathrm{s}}(1-c_{\mathrm{s}})\right]", "CH")
    d.p("com D = D_{l} para φ ≤ 0,95 e D = D_{s} no sólido. O gradiente de ln[c_{l}/(1 − c_{l})] é o gradiente do "
        "potencial de difusão da solução ideal, de modo que a Equação ({eq:CH}) se reduz à lei de Fick em cada fase.")
    d.p("O coeficiente de gradiente ε_{0} e a altura da barreira w são obtidos da energia de interface σ e da largura "
        "da interface λ = 4Δx [@warren1995], com um fator de escala a:")
    d.eq(r"\varepsilon_{0}^{2}=\frac{6\,a\,\sigma\,\lambda}{2.2},\qquad w=\frac{6.6\,a\,\sigma}{\lambda}", "eps0")
    d.p("Como a energia de interface do modelo de poço duplo é ε_{0}√w/(3√2), a Equação ({eq:eps0}) dá aσ = 0,186 J/m^{2}: "
        "o fator a = 2 do código original dobra a energia de interface de 0,093 J/m^{2}. A mobilidade da interface é "
        "calculada a cada passo pela relação de interface fina do código original, que soma um termo cinético "
        "(coeficiente β) e um termo de difusão do soluto:")
    d.eq(r"\frac{1}{M_{\varphi}}=\frac{\varepsilon_{0}^{2}}{\sigma}\left[\frac{\beta RT(1-k)}{V_{\mathrm{m}}m_{\mathrm{l}}}"
         r"+\frac{\varepsilon_{0}\,\zeta}{D_{\mathrm{l}}\sqrt{2w}}\right]", "M")
    d.p("com", recuo=False)
    d.eq(r"\zeta=\frac{RT}{V_{\mathrm{m}}}\left(c_{\mathrm{l}}^{\mathrm{e}}-c_{\mathrm{s}}^{\mathrm{e}}\right)^{2}\int_{0}^{1}"
         r"\frac{h(1-h)}{\left[(1-h)c_{\mathrm{l}}^{\mathrm{e}}(1-c_{\mathrm{l}}^{\mathrm{e}})+h\,c_{\mathrm{s}}^{\mathrm{e}}(1-c_{\mathrm{s}}^{\mathrm{e}})\right]\varphi(1-\varphi)}\,\mathrm{d}\varphi", "zeta")
    d.p("integrada numericamente entre φ = 0,1 e 0,9; o resultado é multiplicado por a. No modelo original a temperatura "
        "é uniforme e decresce linearmente, T(t) = T_{0} − Ṫt, limite de temperatura congelada para gradiente térmico "
        "muito pequeno; na escala do domínio, o calor difunde cerca de 10^{4} vezes mais rápido que o soluto. Um ruído "
        "atua apenas na interface:")
    d.eq(r"\xi=A\,r\,16\,\varphi^{2}(1-\varphi)^{2},\qquad r\in[0,1)", "noise")
    d.p("em que r é um número aleatório uniforme sorteado para cada célula e passo. Como r tem média positiva, ξ é ao "
        "mesmo tempo uma flutuação e uma força motriz adicional — propriedade cuja consequência é avaliada no Capítulo "
        "{cap:res}. Na versão corrigida, r é substituído por 2r − 1 (média zero). A Tabela {tab:par} lista os "
        "parâmetros da liga binária.")
    d.tab(["Grandeza", "Símbolo", "Valor"],
          [["Temperatura de fusão do Al", "T_{m}", "933,3 K"],
           ["Temperatura inicial", "T_{0}", "922 K (liquidus do modelo T_{L} = 920,76 K)"],
           ["Taxa de resfriamento", "Ṫ", "19,84 K/s"],
           ["Composição da liga", "c_{0}", "0,0196 (fração molar de Cu; ≈ 4,5 %p)"],
           ["Coeficiente de partição", "k", "0,14"],
           ["Inclinação da liquidus", "m_{l}", "640 K por fração molar"],
           ["Volume molar", "V_{m}", "1,13 × 10^{−5} m^{3}/mol"],
           ["Energia de interface sólido–líquido", "σ", "0,093 J/m^{2}"],
           ["Difusividade no líquido / no sólido", "D_{l} / D_{s}", "3 × 10^{−9} / 3 × 10^{−13} m^{2}/s"],
           ["Espaçamento da malha", "Δx = Δy = Δz", "0,15 µm"],
           ["Largura da interface", "λ", "4Δx = 0,6 µm"],
           ["Fator de escala", "a", "2"],
           ["Coeficiente de gradiente; barreira", "ε_{0}; w", "5,57 × 10^{−4} (J/m)^{1/2}; 2,01 × 10^{6} J/m^{3}"],
           ["Coeficiente cinético", "β", "1"],
           ["Intensidade e simetria da anisotropia", "δ; j", "0,03; 4 (cúbica)"],
           ["Amplitude do ruído", "A", "0,03 (2D); 0,02 (3D, Eq. {eq:Ascale})"],
           ["Passo de tempo", "Δt", "1,5 µs (2D); 1,0 µs (3D)"]],
          [6.2, 3.0, 6.8], "Parâmetros materiais, do modelo e numéricos da liga binária Al–Cu.", "par")

    # ------------------------------------------------------------------ 4.3
    d.secao("Discretização do modelo no código 2D original", "disc2d")
    d.p("O código 2D usa diferenças finitas de segunda ordem numa malha cartesiana uniforme e integração explícita "
        "(Euler progressivo) no tempo. A forma de fluxo do termo de gradiente da Equação ({eq:AC}) é avaliada nas "
        "quatro faces da célula; em cada face, o gradiente é calculado no nó vizinho. Na face leste da célula P = (i, j),")
    d.eq(r"{(\varphi_{x})}_{\mathrm{E}}=\frac{\varphi_{i+2,j}-\varphi_{i,j}}{2\Delta x},\quad"
         r"{(\varphi_{y})}_{\mathrm{E}}=\frac{\varphi_{i+1,j+1}-\varphi_{i+1,j-1}}{2\Delta y},\quad"
         r"\theta_{\mathrm{E}}=\arctan\frac{{(\varphi_{y})}_{\mathrm{E}}}{{(\varphi_{x})}_{\mathrm{E}}}", "grad2d")
    d.p("de modo que o estêncil da fase tem 13 pontos (Figura {fig:stencil}a). A anisotropia é escrita, como em "
        "[!kobayashi1993], em função do ângulo do gradiente:")
    d.eq(r"\varepsilon(\theta)=\varepsilon_{0}\left[1+\delta\cos\left[j(\theta-\theta_{0})\right]\right]", "eps2d")
    d.p("e o divergente do fluxo, com os termos cruzados, fica")
    d.eq(r"\nabla\cdot\left(\varepsilon^{2}\nabla\varphi\right)+\mathcal{A}_{\mathrm{2D}}="
         r"\nabla\cdot\left(\varepsilon^{2}\nabla\varphi\right)"
         r"-\frac{\partial}{\partial x}\left(\varepsilon\varepsilon^{\prime}\frac{\partial\varphi}{\partial y}\right)"
         r"+\frac{\partial}{\partial y}\left(\varepsilon\varepsilon^{\prime}\frac{\partial\varphi}{\partial x}\right)", "A2d")
    d.p("com ε′ = dε/dθ avaliado nas quatro faces (um arco tangente e duas funções trigonométricas por face). O código "
        "monta a atualização como uma soma ponderada sobre as células do estêncil compacto:")
    d.eq(r"\varphi_{\mathrm{P}}^{n+1}=M_{\varphi}\Delta t\left[\sum_{\mathrm{nb}}a_{\mathrm{nb}}\,\varphi_{\mathrm{nb}}+a_{\mathrm{P}}\,\varphi_{\mathrm{P}}+G_{\mathrm{P}}\right]+\xi_{\mathrm{P}},\quad"
         r"a_{\mathrm{P}}=\frac{1}{M_{\varphi}\Delta t}-\frac{\varepsilon_{\mathrm{E}}^{2}+\varepsilon_{\mathrm{W}}^{2}}{\Delta x^{2}}"
         r"-\frac{\varepsilon_{\mathrm{N}}^{2}+\varepsilon_{\mathrm{S}}^{2}}{\Delta y^{2}}", "upd2d")
    d.p("em que G_{P} é o termo volumétrico (poço duplo e força motriz química) da Equação ({eq:AC}). O soluto usa o "
        "estêncil de 5 pontos com média harmônica de Γ nas faces, que conserva o soluto até o arredondamento:")
    d.eq(r"\Gamma_{i+1/2}=\frac{2\,\Gamma_{i}\Gamma_{i+1}}{\Gamma_{i}+\Gamma_{i+1}},\qquad"
         r"c_{i}^{n+1}=c_{i}^{n}+\frac{\Delta t}{\Delta x^{2}}\sum_{f}\Gamma_{f}\,"
         r"\left(\mu_{\mathrm{nb}(f)}-\mu_{i}\right),\quad \mu=\ln\frac{c_{\mathrm{l}}}{1-c_{\mathrm{l}}}", "cdisc")
    d.p("A condição de fluxo nulo é imposta copiando as primeiras camadas internas em duas camadas fantasmas. A difusão "
        "explícita é estável para")
    d.eq(r"\frac{D_{\mathrm{l}}\,\Delta t}{\Delta x^{2}}\le\frac{1}{2d}", "stab")
    d.p("em d dimensões, isto é, 1/4 em 2D e 1/6 em 3D. O código 2D usa Δt = Δx^{2}/(5D_{l}) = 1,5 µs, a 80 % do limite. "
        "Quatro características da implementação 2D importam para a extensão:")
    d.item(" o novo valor de φ é gravado no mesmo arranjo, dentro do laço (j externo, i interno). Os vizinhos de índice "
           "menor já estão no nível n+1 quando a célula é atualizada (Figura {fig:stencil}a): o esquema é um passo de "
           "Euler avaliado com ordenação de Gauss–Seidel, assimétrico e com dependência entre iterações, o que impede "
           "a paralelização sem mudar o resultado;", "Ordem de atualização:")
    d.item(" a atualização de φ está dentro de um laço sobre dois índices de grão (N = 1, 2), resquício de uma versão "
           "com dois núcleos de orientações diferentes. Como as orientações são iguais, φ avança duas vezes por passo "
           "e c uma vez: a mobilidade efetiva da fase é 2M_{φ};", "Duas varreduras por passo:")
    d.item(" o ângulo do gradiente exige 12 funções transcendentais por célula e varredura;", "Anisotropia angular:")
    d.item(" o número r vem do gerador sequencial do compilador, cujo estado avança a cada chamada; a sequência "
           "atribuída a cada célula depende da ordem do laço.", "Ruído sequencial:")
    d.fig(FT / "01_binario_2d3d" / "fig1_stencils.png",
          "Esquema numérico. (a) Estêncil de 13 pontos do código 2D e estado de cada vizinho na atualização no lugar "
          "(Gauss–Seidel): seis vizinhos já estão no nível n+1. (b) Estêncil de 25 pontos do código 3D, todos lidos no "
          "nível n (Jacobi). (c) Sequência de operações de um passo de tempo do 3D; as duas varreduras da fase vêm do "
          "código 2D.", "stencil", largura=15.5)

    # ------------------------------------------------------------------ 4.4
    d.secao("Extensão do modelo para três dimensões", "ext3d")
    d.p("O código 3D mantém o modelo das Equações ({eq:F}) a ({eq:noise}), a discretização com gradiente no nó vizinho e "
        "as duas varreduras da fase por passo (Figura {fig:stencil}c). Quatro mudanças foram necessárias.")
    d.subsecao("Anisotropia escrita com as componentes da normal")
    d.p("Em 3D, um único ângulo não descreve a orientação da interface. A anisotropia cúbica é escrita com as "
        "componentes da normal [@karma1998]:")
    d.eq(r"\varepsilon(\mathbf{n})=\varepsilon_{0}\left[1+\delta\left(4\sum_{i=1}^{3}n_{i}^{4}-3\right)\right]", "eps3d")
    d.p("e os termos cruzados passam a ser, para cada par de eixos (x, y), (y, z) e (z, x),")
    d.eq(r"\mathcal{A}_{\mathrm{3D}}=\sum_{(p,q)}\left[\frac{\partial}{\partial p}\left(\varepsilon\,\varepsilon_{pq}\,"
         r"\frac{\partial\varphi}{\partial q}\right)-\frac{\partial}{\partial q}\left(\varepsilon\,\varepsilon_{pq}\,"
         r"\frac{\partial\varphi}{\partial p}\right)\right],\qquad"
         r"\varepsilon_{pq}=16\,\varepsilon_{0}\delta\,\frac{\varphi_{p}\varphi_{q}\left(\varphi_{p}^{2}-\varphi_{q}^{2}\right)}"
         r"{|\nabla\varphi|^{4}}", "A3d")
    d.p("Num plano que contém dois eixos cúbicos, n = (cos θ, sen θ, 0) e 4(cos^{4}θ + sen^{4}θ) − 3 = cos 4θ: a "
        "Equação ({eq:eps3d}) reduz-se exatamente à ({eq:eps2d}) com j = 4 e θ_{0} = 0. Do mesmo modo, com φ_{z} = 0, "
        "φ_{x}φ_{y}(φ_{x}^{2} − φ_{y}^{2})/|∇φ|^{4} = ¼ sen 4θ, e o produto calculado nas faces satisfaz")
    d.eq(r"X_{f}=\varepsilon_{f}\,\varepsilon_{xy,f}\overset{\varphi_{z}=0}{=}4\varepsilon_{0}\delta\,"
         r"\varepsilon_{f}\sin4\theta_{f}=-\varepsilon_{f}\,\varepsilon^{\prime}(\theta_{f})", "link")
    d.p("de modo que a Equação ({eq:A3d}) recupera a ({eq:A2d}). A forma 3D usa apenas produtos e uma divisão por face, "
        "sem funções transcendentais. Na face leste, com Q_{E} = (φ_{x}^{2} + φ_{y}^{2} + φ_{z}^{2})_{E} e "
        "S_{E} = (φ_{x}^{4} + φ_{y}^{4} + φ_{z}^{4})_{E},")
    d.eq(r"\varepsilon_{\mathrm{E}}=\varepsilon_{0}\left[1+\delta\left(\frac{4S_{\mathrm{E}}}{Q_{\mathrm{E}}^{2}}-3\right)\right]", "epsE")
    d.subsecao("Atualização de Jacobi e forma discreta 3D")
    d.p("Os núcleos de cálculo 3D leem apenas os arranjos antigos e escrevem apenas os novos (atualização de Jacobi, com "
        "dois arranjos). Cada célula é independente das demais dentro de uma varredura, e os laços podem ser "
        "distribuídos entre threads de CPU ou de GPU sem mudar a aritmética. O passo é escrito na forma de incremento:")
    d.eq(r"\varphi_{\mathrm{P}}^{*}=\varphi_{\mathrm{P}}^{n}+M_{\varphi}\Delta t\left[L_{\mathrm{P}}+C_{xy}+C_{yz}+C_{zx}+G_{\mathrm{P}}\right]+\xi_{\mathrm{P}}", "upd3d")
    d.p("com o laplaciano anisotrópico", recuo=False)
    d.eq(r"L_{\mathrm{P}}=\sum_{d\in\{x,y,z\}}\frac{\varepsilon_{d+}^{2}\left(\varphi_{d+}-\varphi_{\mathrm{P}}\right)"
         r"+\varepsilon_{d-}^{2}\left(\varphi_{d-}-\varphi_{\mathrm{P}}\right)}{\Delta d^{2}}", "LP")
    d.p("e o termo cruzado no plano xy, com X_{f} = ε_{f}ε_{xy,f} calculado em cada face,")
    d.eq(r"C_{xy}=\frac{1}{4\Delta x\Delta y}\left[\varphi_{\mathrm{NE}}\left(X_{\mathrm{E}}-X_{\mathrm{N}}\right)+\varphi_{\mathrm{SE}}\left(X_{\mathrm{S}}-X_{\mathrm{E}}\right)"
         r"+\varphi_{\mathrm{NW}}\left(X_{\mathrm{N}}-X_{\mathrm{W}}\right)+\varphi_{\mathrm{SW}}\left(X_{\mathrm{W}}-X_{\mathrm{S}}\right)"
         r"+\left(\varphi_{\mathrm{N}}-\varphi_{\mathrm{S}}\right)\left(X_{\mathrm{E}}-X_{\mathrm{W}}\right)+\left(\varphi_{\mathrm{E}}-\varphi_{\mathrm{W}}\right)\left(X_{\mathrm{S}}-X_{\mathrm{N}}\right)\right]", "Cxy")
    d.p("C_{yz} e C_{zx} seguem pela permutação cíclica x → y → z → x. Com a Equação ({eq:link}), cada coeficiente da "
        "atualização 2D ({eq:upd2d}) é reproduzido, vizinho a vizinho, pela parte xy da atualização 3D ({eq:upd3d}). O "
        "esquema 3D é, portanto, o esquema 2D aplicado a cada um dos três planos coordenados, mais a parte z do "
        "laplaciano anisotrópico. Segue-se que uma fatia com um único plano interno resolve o problema 2D com o "
        "código 3D — propriedade usada na verificação (Seção {sec:verif}). O soluto estende-se da mesma forma: o "
        "estêncil de 7 pontos acrescenta os fluxos nas faces superior e inferior ao de 5 pontos.")
    d.subsecao("Passo de tempo e ruído sem estado")
    d.p("Para manter a margem de 80 % em relação ao limite 3D da Equação ({eq:stab}), Δt = Δx^{2}/(7,5D_{l}) = 1,0 µs; o "
        "mesmo tempo físico exige 1,5 vez mais passos que em 2D. O gerador sequencial foi substituído por uma função "
        "de espalhamento sem estado [@salmon2011], r = H(i, j, k, n, s), função pura dos índices da célula, do número "
        "do passo n e de uma constante s que separa os sorteios da fase e do soluto. O ruído deixa de depender da "
        "ordem de visita das células, e os resultados em série, com várias threads e em GPU são idênticos. Como o "
        "ruído é somado uma vez por passo e tem média positiva, a sua amplitude é escalada linearmente com o passo,")
    d.eq(r"A_{\mathrm{3D}}=A_{\mathrm{2D}}\,\frac{\Delta t_{\mathrm{3D}}}{\Delta t_{\mathrm{2D}}}", "Ascale")
    d.p("de modo que a força motriz adicional por segundo de tempo simulado seja a mesma do 2D (A = 0,02 em 3D). Um "
        "ruído de média zero seria escalado com √Δt.")
    d.subsecao("Implementação paralela")
    d.p("O corpo de cada núcleo (fase, soluto, temperatura) é escrito uma única vez, num arquivo de inclusão, e "
        "inserido num laço de CPU com a diretiva OpenMP parallel do e num laço de GPU com target teams distribute "
        "parallel do [@dagum1998]. Todas as variáveis temporárias são privadas, e a cláusula default(none) obriga a "
        "declarar o compartilhamento de cada variável. Os dois caminhos executam as mesmas operações na mesma ordem e "
        "produzem campos idênticos bit a bit. Os arranjos 3D (φ, c e T, antigos e novos, e o incremento de φ) são "
        "copiados para a GPU uma única vez e voltam ao hospedeiro apenas nos instantes de gravação; a memória é de "
        "56 bytes por célula. A mobilidade M_{φ}(T) é um escalar calculado no hospedeiro e passado por valor. A "
        "Tabela {tab:dif} resume as diferenças entre os dois algoritmos.")
    d.tab(["Aspecto", "Código 2D original", "Código 3D"],
          [["Ordem de atualização da fase", "No lugar (Gauss–Seidel)", "Dois arranjos (Jacobi)"],
           ["Anisotropia", "Ângulo do gradiente, Eq. ({eq:eps2d})", "Componentes da normal, Eq. ({eq:eps3d})"],
           ["Funções transcendentais por célula", "12 por varredura", "nenhuma (1 logaritmo na força motriz)"],
           ["Estêncil da fase / do soluto", "13 / 5 pontos", "25 / 7 pontos"],
           ["Passo de tempo", "Δx^{2}/(5D_{l}) = 1,5 µs", "Δx^{2}/(7,5D_{l}) = 1,0 µs"],
           ["Ruído", "Gerador sequencial; A = 0,03", "Hash sem estado; A = 0,02 (Eq. {eq:Ascale})"],
           ["Paralelização", "Nenhuma (série)", "OpenMP na CPU e OpenMP target na GPU, mesmo fonte"]],
          [4.8, 5.4, 5.8], "Diferenças entre os algoritmos de solução 2D e 3D.", "dif")
    d.p("Sobre a mesma base, a versão 2D revisada (Capítulo {cap:res}) adotou o esquema de Jacobi com OpenMP e, depois, a "
        "transferência para GPU. Nesta última, uma variante calcula o incremento da fase em precisão simples e o soma "
        "ao valor em precisão dupla; o soluto permanece em precisão dupla para conservar a massa. A forma de "
        "incremento evita o cancelamento que ocorreria se φ fosse reconstruído a partir dos coeficientes da Equação "
        "({eq:upd2d}).")

    # ------------------------------------------------------------------ 4.5
    d.secao("Extensões do modelo", "extmod")
    d.subsecao("Liga ternária não diluída Al–3Cu–5Nb")
    d.p("Para a liga ternária, o diagrama não é linearizado em composição. Para cada soluto i (Cu e Nb), o coeficiente "
        "de partição k_{i}(c_{l,i}) e a temperatura liquidus T_{L}(c_{l,Cu}, c_{l,Nb}) são interpolados em tabelas "
        "obtidas de cálculos CALPHAD (base TCMP2) em função da composição local do líquido, em fração molar. A "
        "partição KKS e a equação da fase ficam")
    d.eq(r"c_{i}=c_{\mathrm{l},i}\left[1+\left(k_{i}(c_{\mathrm{l},i})-1\right)h(\varphi)\right],\qquad c_{\mathrm{s},i}=k_{i}(c_{\mathrm{l},i})\,c_{\mathrm{l},i}", "kks3")
    d.eq(r"\frac{\partial\varphi}{\partial t}=M_{\varphi}\left[\nabla\cdot\left(\varepsilon^{2}\nabla\varphi\right)+\mathcal{A}-w\,g^{\prime}(\varphi)"
         r"+h^{\prime}(\varphi)\,\Delta S_{v}\left(T_{L}(c_{\mathrm{l},\mathrm{Cu}},c_{\mathrm{l},\mathrm{Nb}})-T\right)\right]", "AC3")
    d.p("em que ΔS_{v} = 9,05 × 10^{5} J/(m^{3}·K) é a entropia de fusão por unidade de volume. A força motriz é "
        "linearizada apenas em temperatura, em torno da liquidus local, como no esquema de [!eiken2006]. Cada soluto "
        "obedece a")
    d.eq(r"\frac{\partial c_{i}}{\partial t}=\nabla\cdot\left[D_{\mathrm{l},i}(1-h)\,\nabla c_{\mathrm{l},i}+D_{\mathrm{s},i}\,h\,\nabla c_{\mathrm{s},i}\right]", "sol3")
    d.p("e a mobilidade generaliza a Equação ({eq:M}) somando as contribuições dos solutos:")
    d.eq(r"\frac{1}{M_{\varphi}}=\frac{\varepsilon^{2}}{\sigma}\left[\beta\,\Delta S_{v}+\frac{\varepsilon}{\sqrt{2w}}\sum_{i}\frac{\zeta_{i}}{D_{\mathrm{l},i}}\right],\qquad"
         r"\zeta_{i}=\Delta S_{v}\,m_{i}(k_{i}-1)\,c_{i}^{0}\int_{0}^{1}\frac{h(1-h)}{\left[(1-h)+h\,k_{i}\right]\varphi(1-\varphi)}\,\mathrm{d}\varphi", "M3")
    d.p("Os dados da liga são x_{Cu} = 0,013447 e x_{Nb} = 0,015329 (Al–3 %p Cu–5 %p Nb), k_{Cu} = 0,120, k_{Nb} = 2,19, "
        "m_{Cu} = −351 K e m_{Nb} = +697 K por fração molar, T_{L}(x_{0}) = 936,58 K. A superfície liquidus é a soma de "
        "duas seções do TCMP2 (extrapolação multibinária), o que dá 931,0 K para o Al puro, contra 933,47 K; a "
        "difusividade do Nb no líquido, 2 × 10^{−9} m^{2}/s, é um valor assumido [INFORMAÇÃO NECESSÁRIA: fonte ou "
        "medida de D_{l,Nb}].")
    d.subsecao("Gradiente térmico congelado e referencial móvel")
    d.p("Para a solidificação direcional, a temperatura é imposta como um campo congelado que se desloca com a "
        "velocidade da isoterma V:")
    d.eq(r"T(z,t)=T_{0}+G\left(z+z_{\mathrm{off}}-V\,t\right)", "Tdir")
    d.p("em que G é o gradiente térmico e z_{off} o deslocamento acumulado do referencial. No código binário, a cada "
        "100 passos localiza-se a linha mais alta com φ > 0,5; se ela passar de 60 % da altura do domínio, os campos "
        "(e, com escoamento, as velocidades e as pressões) são deslocados para baixo até deixá-la em 40 %, o topo "
        "recebe líquido (φ = 0, c = c_{0}) e z_{off} é acumulado. No código ternário e no 3D não há deslocamento "
        "durante a execução: a temperatura é T = T_{0} − GVt + Gz, e o referencial avança em reinícios encadeados, nos "
        "quais as linhas da base são descartadas, o topo recebe líquido com a composição da última linha (ou a "
        "nominal, c_{i} = c_{i}^{0}) e T_{0} é corrigido de GΔz. Na reprodução dos lingotes posição a posição não se "
        "usa referencial móvel: a etapa de crescimento tem altura suficiente para a ponta, e a etapa de resfriamento "
        "recorta uma fatia da zona pastosa.")
    d.subsecao("Balanço global de energia e forma relativística")
    d.p("Como o número de Lewis α/D_{l} é da ordem de 10^{4} e o comprimento térmico α/V (~16 mm) é muito maior que o "
        "domínio (~0,1 mm), a temperatura é praticamente uniforme no domínio. A energia entra, por isso, como um "
        "balanço global:")
    d.eq(r"c_{p}\frac{\mathrm{d}T}{\mathrm{d}t}=-c_{p}\,\dot{T}_{\mathrm{ext}}+L\,\frac{\mathrm{d}\langle h\rangle}{\mathrm{d}t},\qquad"
         r"c_{p}=c_{p,\mathrm{l}}+\left(c_{p,\mathrm{s}}-c_{p,\mathrm{l}}\right)\langle h\rangle", "energia")
    d.p("em que L = 0,891 × 10^{9} J/m^{3} é o calor latente por volume (L/c_{p,l} = 339,26 K) e ⟨h⟩ é a média de h(φ) no "
        "domínio. A opção relativística substitui a Equação ({eq:energia}) pela equação de onda τT̈ + Ṫ = F, com "
        "F = −Ṫ_{ext} + (L/c_{p}) d⟨h⟩/dt [@ali2005], resolvida exatamente em cada passo com F constante:")
    d.eq(r"T^{n+1}=T^{n}+F\,\Delta t+\left(\dot{T}^{n}-F\right)\tau\left(1-e^{-\Delta t/\tau}\right),\qquad"
         r"\dot{T}^{n+1}=F+\left(\dot{T}^{n}-F\right)e^{-\Delta t/\tau}", "onda")
    d.p("O esquema é estável para qualquer τ e recupera o caso de Fourier quando τ → 0.")
    d.subsecao("Escoamento termossolutal (Stokes–Brinkman)")
    d.p("Para a convecção natural no 2D, adota-se a velocidade superficial q = f_{l}u, com ∇·q = 0, e a formulação de "
        "Stokes–Brinkman transiente, sem inércia convectiva, resolvida a cada N passos da fase com Δt_{f} = NΔt "
        "[@beckermann1999]:")
    d.eq(r"\frac{\mathbf{q}^{n+1}-\mathbf{q}^{n}}{\Delta t_{f}}=-\nabla p+\nu\nabla^{2}\mathbf{q}^{n+1}-\frac{\nu H\varphi^{2}}{W^{2}}\mathbf{q}^{n+1}"
         r"+\frac{f_{\mathrm{l}}\mathbf{F}_{b}}{\rho_{0}},\qquad"
         r"\mathbf{F}_{b}=-\rho_{0}\left[\beta_{T}\left(T-T_{\mathrm{ref}}\right)+\beta_{C}\left(w_{\mathrm{l}}-w_{0}\right)\right]\mathbf{g}", "stokes")
    d.p("O termo −νHφ^{2}q/W^{2} anula a velocidade no sólido; H = 60 foi calibrado para que a parede efetiva fique em "
        "φ = 0,5, com a largura medida da interface W = 1,66 µm. No empuxo, β_{T} = 1,17 × 10^{−4} 1/K, "
        "β_{C} = −0,90 por fração mássica de Cu, ν = 5,417 × 10^{−7} m^{2}/s e ρ_{0} = 2400 kg/m^{3} "
        "[INFORMAÇÃO NECESSÁRIA: fontes de ρ_{0}, μ e β_{C}]. O sistema é resolvido numa malha deslocada pelo método "
        "de projeção incremental [@chorin1968]: Helmholtz para q* com o arrasto implícito, Poisson de coeficiente "
        "variável ∇·(β∇ψ) = ∇·q*, com β = 1/(1/Δt_{f} + νHφ^{2}/W^{2}), e correção q = q* − β∇ψ; os sistemas lineares "
        "são resolvidos por gradiente conjugado precondicionado por multigrid. A pressão hidrostática do empuxo é "
        "separada (∇^{2}p_{b} = ∇·F_{b}) para que um campo estratificado estável dê q = 0. O soluto recebe o termo "
        "advectivo conservativo −∇·(q c_{l}).")
    d.subsecao("Fechamento eutético homogeneizado (Al–Cu–Si)")
    d.p("Nas ligas Al–6Cu–xSi, o líquido interdendrítico chega às calhas eutéticas α + Si e α + Al_{2}Cu e ao eutético "
        "ternário. As lamelas ou placas do eutético têm espaçamento de ordem 0,1–1 µm, comparável à malha e à largura "
        "da interface, e não são resolvidas. Em vez de um campo de fase por fase sólida, como nos modelos multifásicos "
        "de eutético [@karma1994; @nestler2000; @plapp2002], usa-se um segundo campo ψ, a fração do líquido local que já "
        "se transformou em eutético. A força motriz é o super-resfriamento em relação à liquidus da segunda fase na "
        "composição local do líquido:")
    d.eq(r"\Delta T_{e}=T_{2}(c_{\mathrm{l},\mathrm{Cu}},c_{\mathrm{l},\mathrm{Si}})-T,\qquad"
         r"T_{2}=\max\left(T_{\mathrm{Si}},T_{\theta}\right),\qquad V_{e}=\mu\,\Delta T_{e}^{2}", "eut_dT")
    d.p("em que T_{Si} e T_{θ} são as temperaturas em que a força motriz para precipitar Si (diamante) ou Al_{2}Cu (θ) "
        "do líquido se anula, tabeladas numa grade de 19 × 26 composições a partir da base Al–Cu–Si de Hallstedt et "
        "al. (2015) com o pycalphad. Essas tabelas reproduzem o início do eutético binário do cálculo de Scheil em 1 K. "
        "A velocidade da frente V_{e} segue a relação de extremo de Jackson–Hunt, com μ = 1,21 × 10^{−4} m/(s·K^{2}) "
        "[INFORMAÇÃO NECESSÁRIA: fonte de λ^{2}V e K_{1} usados em μ; o valor é o do eutético α + Al_{2}Cu, adotado "
        "também para α + Si]. A frente de ψ é propagada pela equação de rastreamento de interface de Sun e Beckermann "
        "[@sun2007], sem o movimento por curvatura:")
    d.eq(r"\frac{\partial\psi}{\partial t}=(1-\varphi)\left[\frac{V_{e}\,\psi(1-\psi)}{\delta}+\Gamma\left(\nabla^{2}\psi"
         r"-\frac{\psi(1-\psi)(1-2\psi)}{\delta^{2}}-|\nabla\psi|\,\nabla\cdot\frac{\nabla\psi}{|\nabla\psi|}\right)\right]", "eut_psi")
    d.p("com δ = Δx, Γ = 0,1 Δx^{2}/Δt e V_{e} limitada a 0,25 Δx/Δt. O fator (1 − φ) restringe o avanço ao líquido, "
        "e a retirada do termo de curvatura elimina o raio crítico artificial que dissolveria núcleos pequenos. A "
        "nucleação faz ψ = 1 nas células com φ < 0,5 e ΔT_{e} ≥ ΔT_{n} = 2 K. No eutético, o líquido se transforma "
        "com a composição que tem (K_{e} = 1), as difusividades passam às do sólido, a fase α fica congelada (o "
        "incremento de φ é multiplicado por 1 − ψ) e, no escoamento, a fração sólida é φ + (1 − φ)ψ. O tipo de eutético "
        "(binário ou ternário) não é distinguido pelo modelo; ele pode ser identificado depois pela composição "
        "congelada.")
    d.subsecao("Grãos equiaxiais livres")
    d.p("O módulo de grãos acrescenta nucleação explícita do tipo gaussiano [@simmons2000]: cada célula de líquido "
        "recebe um sítio com probabilidade n_{s}ΔxΔy, com super-resfriamento crítico ΔT_{N} sorteado de uma "
        "distribuição normal. O sítio nucleia quando")
    d.eq(r"T_{L}(c_{\mathrm{l}})-T\ \ge\ \Delta T_{N}", "nucl")
    d.p("e a semente é um disco de raio r_{0} com o perfil tanh da interface e soluto KKS conservado. Grãos que se tocam "
        "formam um corpo rígido; corpos livres movem-se pelo método do domínio fictício, com empuxo da mistura e "
        "contraste de densidade β_{s} = (ρ_{s} − ρ_{l})/ρ_{0}, e são transladados por células inteiras de forma "
        "conservativa. Para evitar sobreposição de perfis, uma semente só é colocada se não houver sólido nem outro "
        "grão num quadrado de meia-largura r_{0} + 6W — restrição cuja consequência é discutida no Capítulo {cap:res}.")

    # ------------------------------------------------------------------ 4.6
    mod_md(d)   # acoplamento DM -> tensor do campo termico -> SDAS (cap_teoria.py)

    d.secao("Verificação da implementação", "verif")
    d.p("A implementação foi verificada antes de qualquer comparação física, com os testes da Tabela {tab:verif}.")
    d.tab(["Teste", "Critério", "Resultado"],
          [["Fatia 3D com um plano interno × código 2D", "Mesma frente e mesma morfologia", "Reproduz o caso 2D"],
           ["CPU (série e OpenMP) × GPU, 3D", "Campos idênticos", "Idênticos bit a bit"],
           ["Conservação do soluto (3D, ternário)", "Massa total constante", "Conservação exata (arredondamento)"],
           ["Equilíbrio isotérmico ternário 1 K abaixo de T_{L}", "c_{s}/c_{l} = k_{i}; T_{L}(c_{l}) = T",
            "0,120 (Cu) e 2,22 (Nb); T_{L} = 935,60 K para T = 935,58 K"],
           ["Opções desligadas (k_calphad, energia, ternário, escoamento)", "Resultado idêntico ao código base",
            "Idêntico bit a bit"],
           ["2D Jacobi + OpenMP × 2D original", "Frente e Cu estatisticamente iguais", "Ponta igual até ~8 ms; média ~2 % abaixo"],
           ["GPU FP64 e FP32 × CPU (2D, 0,2 s)", "Ponta, altura, espaçamento", "FP64 idêntico; FP32 ≤ 0,02 µm na ponta"],
           ["Escoamento: fendas térmica e solutal", "Perfil cúbico analítico", "Erro de 0,48 %"],
           ["Escoamento: estratificação estável", "q = 0", "|q| ~ 10^{−19} m/s"],
           ["Eutético desligado × código sem o módulo (2D ternário)", "Resultado idêntico", "Idêntico bit a bit"],
           ["Ternário 2D: GPU (fase FP32) × CPU (Jacobi, FP64)", "Campos após 400 passos com escoamento",
            "|Δφ| ≤ 4 × 10^{−8}; |Δc| ≤ 2 × 10^{−9}"],
           ["Eutético: GPU × CPU (Al–6Cu–3Si, 4 ms)", "Fração e posição da frente eutética",
            "0,0430 × 0,0432; 20,3 × 20,4 µm"]],
          [5.6, 4.6, 5.8], "Testes de verificação da implementação.", "verif")

    # ------------------------------------------------------------------ 4.7
    d.secao("Limitações do modelo", "limites")
    for t in ["a largura da interface (0,6 µm) é duas ordens de grandeza maior que o comprimento capilar, e o modelo não "
              "tem corrente de antiaprisionamento [@karma2001; @echebarria2004]; os resultados não são independentes "
              "da largura da interface;",
              "com λ = 0,6 µm e w ≈ 2 × 10^{6} J/m^{3}, super-resfriamentos locais acima de ~4 K tornam o estado "
              "homogêneo φ ≈ 0,5 mais estável que uma interface nítida (estado pastoso espúrio); com h cúbico, o "
              "líquido é instável já acima de ~0,7 K;",
              "nas condições originais (T_{0} acima da liquidus e ruído de média positiva), o crescimento é sustentado "
              "pelo ruído, e as velocidades absolutas não são previsões para a liga real;",
              "a temperatura é imposta ou global; efeitos do campo térmico local [@song2018] não são representados;",
              "os domínios 3D comportam poucas dendritas, e o espaçamento primário 3D é limitado pela largura da caixa;",
              "o eutético é homogeneizado: o modelo dá a fração, a posição e a temperatura da frente eutética, mas não "
              "a morfologia (lamelar, irregular ou divorciada) nem o espaçamento interno."]:
        d.item(t)
