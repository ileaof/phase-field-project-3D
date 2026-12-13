# -*- coding: utf-8 -*-
"""Documento Word (material de trabalho, para discussao com o doutorando): comparacao 2D x 3D na liga ternaria
Al-3Cu-5Nb, no formato das figuras do artigo binario. So graficos e comentarios, nao e texto de artigo.
Saida: C:\\Users\\ileao\\pf_resultados\\ternario\\artigo\\Comparacao_2D_3D_ternario.docx
Uso: python build_relatorio_2d3d.py"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

T = Path(r"C:\Users\ileao\pf_resultados\ternario"); FIG = T / "artigo" / "fig"
OUT = T / "artigo" / "Comparacao_2D_3D_ternario.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for m in ("left_margin", "right_margin"):
    setattr(sec, m, Cm(2.2))
sec.top_margin = sec.bottom_margin = Cm(2.0)

st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for nome, tam in (("Title", 18), ("Heading 1", 14), ("Heading 2", 12)):
    s = doc.styles[nome]; s.font.name = "Calibri"; s.font.size = Pt(tam); s.font.bold = True
    s.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Calibri")
    s.paragraph_format.space_before = Pt(12 if nome != "Title" else 0); s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True

def par(txt, bold_prefix=None, italic=False, size=None, align=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
        if size: r.font.size = Pt(size)
    r = p.add_run(txt); r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    return p

def item(txt, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(txt)
    return p

nfig = [0]
def figura(png, legenda, largura=16.5):
    nfig[0] += 1
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(png), width=Cm(largura))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = c.add_run(f"Figura {nfig[0]}. "); r.bold = True; r.font.size = Pt(9.5)
    r = c.add_run(legenda); r.font.size = Pt(9.5)
    c.paragraph_format.space_after = Pt(10)
    return nfig[0]

ntab = [0]
def tabela(cab, linhas, larg, titulo):
    ntab[0] += 1
    c = doc.add_paragraph(); c.paragraph_format.keep_with_next = True
    r = c.add_run(f"Tabela {ntab[0]}. "); r.bold = True; r.font.size = Pt(9.5)
    r = c.add_run(titulo); r.font.size = Pt(9.5)
    t = doc.add_table(rows=1, cols=len(cab)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(cab):
        cel = t.rows[0].cells[i]; cel.text = ""
        rr = cel.paragraphs[0].add_run(h); rr.bold = True; rr.font.size = Pt(9)
        sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "DCE6F0")
        cel._tc.get_or_add_tcPr().append(sh)
    for ln in linhas:
        cells = t.add_row().cells
        for i, v in enumerate(ln):
            cells[i].text = ""; rr = cells[i].paragraphs[0].add_run(str(v)); rr.font.size = Pt(9)
    for k, row in enumerate(t.rows):
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))  # linha nao quebra entre paginas
        if k == 0:
            trpr.append(OxmlElement("w:tblHeader"))  # cabecalho repete na pagina seguinte
        for i, w in enumerate(larg):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return ntab[0]

# ------------------------------------------------------------------ capa
doc.add_paragraph("Comparação 2D × 3D: ligas binária Al-Cu e ternária Al-3Cu-5Nb", style="Title")
par("Gráficos e comentários para discussão da tese (material de trabalho, não é texto de artigo)", italic=True)
par("29/11/2026", size=10)
par("Este documento reúne, no mesmo formato de figuras, as comparações 2D × 3D já calculadas para a liga binária Al-Cu "
    "(as figuras do artigo, aqui com rótulos em português) e para a liga ternária Al-3Cu-5Nb. O objetivo é discutir o que "
    "os resultados mostram, até onde o código 2D reproduz o 3D e quais são os limites do modelo nestas condições.")

# ------------------------------------------------------------------ 1. ligas
doc.add_heading("1. Ligas calculadas", level=1)
tabela(["Liga", "Composição", "Dados termodinâmicos", "Códigos", "Onde estão os resultados"],
       [["Binária Al-Cu", "Al-1,96 %mol Cu (≈ Al-4,5 %p Cu); c0 = 0,0196",
         "Solução diluída: T_f = 933,3 K, m = 640 K por fração molar, k = 0,14; liquidus do modelo 920,76 K",
         "2D e 3D (WBM)", "Artigo 2D × 3D (CMS) e Seção 3 deste documento"],
        ["Binária Al-Cu, condições do experimento", "Al-1,96 %mol Cu",
         "Mesmos dados; G = 9170 K/m e V = 1,19 mm/s (Al-3Cu-0,5Mg, P = 10 mm)",
         "Só 2D (cópia corrigida)", "casos2D/escoamento_bin (fora deste documento)"],
        ["Ternária Al-Cu-Nb", "Al-3 %p Cu-5 %p Nb; x_Cu = 0,013447, x_Nb = 0,015329",
         "CALPHAD (Thermo-Calc TCMP2), não diluída: T_L(x0) = 936,58 K; m_Cu = −351 K, m_Nb = +697 K; "
         "k_Cu = 0,120, k_Nb = 2,19", "2D (casoT) e 3D (ramo ternario)", "Seções 4 e 5 deste documento"]],
       [2.6, 3.4, 5.2, 2.2, 3.2], "Ligas simuladas com o modelo de campo de fases WBM.")
par("Na liga ternária o Cu se comporta como na binária (k < 1: é rejeitado pelo sólido e se acumula no líquido à frente da "
    "interface). O Nb faz o oposto (k = 2,19 > 1): concentra-se no sólido e empobrece o líquido junto à interface. Os dois "
    "solutos têm inclinações de liquidus com sinais opostos, portanto os dois efeitos se somam no super-resfriamento "
    "constitucional: o enriquecimento em Cu abaixa a liquidus e o empobrecimento em Nb também.")

# ------------------------------------------------------------------ 2. modelo e condicoes
doc.add_heading("2. Modelo e condições das simulações", level=1)
par("Os dois códigos resolvem o mesmo modelo: equação de fase de Warren–Boettinger–McFadden com partição KKS entre sólido e "
    "líquido, uma equação de difusão para cada soluto e temperatura imposta (não há equação de energia). Na versão ternária, "
    "k_i e T_L vêm de tabelas CALPHAD em função da composição local do líquido, sem linearização em concentração. "
    "A difusividade do Nb no líquido (2·10⁻⁹ m²/s) é um valor assumido e ainda precisa ser confirmado.")
tabela(["Parâmetro", "Binária (artigo, run6)", "Ternária, caso A: sem gradiente", "Ternária, caso B: direcional"],
       [["Temperatura", "T = T0 − 19,84·t (uniforme, G = 0)", "T = T0 − 19,84·t (uniforme, G = 0)",
         "T = T0 − 20·t + G·z, G = 100 K/mm (V da isoterma = 0,2 mm/s)"],
        ["T0", "922 K = T_L + 1,24 K (acima da liquidus do modelo, 920,76 K)", "933,58 K = T_L(x0) − 3 K",
         "933,78 K (liquidus 28 µm acima da base)"],
        ["Malha 2D", "1200 × 800 (180 × 120 µm)", "1200 × 800 (180 × 120 µm)", "100 × 320 (15 × 48 µm)"],
        ["Malha 3D", "340 × 340 × 700 (51 × 51 × 105 µm)", "170 × 170 × 700 (25,5 × 25,5 × 105 µm)", "100 × 100 × 320 (15 × 15 × 48 µm)"],
        ["Δx, Δt", "0,15 µm; 1,5 µs (2D), 1,0 µs (3D)", "0,15 µm; 1,5 µs", "0,15 µm; 1 µs"],
        ["Condição inicial", "frente plana na base", "frente plana na base", "frente plana na base"],
        ["Ruído", "média positiva, amplitude 0,03 (2D) e 0,02 (3D)", "média zero, amplitude 0,01", "média zero, amplitude 0,01"],
        ["h(φ)", "cúbico", "quíntico", "quíntico"],
        ["Continuação", "3D com referencial móvel em 52,5 e 75 ms",
         "reinícios encadeados com referencial móvel (2D a partir de 85 ms; 3D a partir de 52,5 ms)",
         "reinícios encadeados de 100 ms com referencial móvel"],
        ["Tempo simulado", "2D e 3D até 75 ms", "2D até 197,5 ms; 3D até 165 ms", "2D e 3D até 1,25 s"]],
       [2.6, 4.4, 4.8, 4.8], "Condições das comparações 2D × 3D (binária e ternária).")
par("Atenção às diferenças entre a binária e a ternária: a binária usa as condições originais do artigo (T0 acima da "
    "liquidus, ruído de média positiva, h cúbico); a ternária usa ruído de média zero, h quíntico e T0 abaixo da liquidus. "
    "Por isso os tempos e velocidades das duas ligas não devem ser comparados diretamente; a comparação que importa é a "
    "do 2D com o 3D dentro de cada liga.")
par("No caso A as saídas da cadeia 2D caem 2,5 ms defasadas das da cadeia 3D (os reinícios foram feitos em instantes "
    "diferentes). Por isso as figuras da fase colunar comparam pares de tempos próximos, indicados em cada painel.")

# ------------------------------------------------------------------ 3. caso A
FB = FIG / "binario_pt"  # Figs. 2-4 do artigo com rotulos em portugues (fig_binario_pt.py)
doc.add_heading("3. Liga binária Al-1,96 %mol Cu: referência do artigo", level=1)
par("Estas são as figuras do artigo 2D × 3D, refeitas com rótulos em português e com os mesmos dados. Servem de referência "
    "para ler as figuras da liga ternária, que seguem o mesmo arranjo.")
b1 = figura(FB / "fig2_morph_early.png",
            "Binária, 7,5, 15 e 30 ms. Esquerda: Cu no 2D (180 µm). Centro: corte x-z do 3D pela ponta mais alta (51 µm). "
            "Direita: iso-superfície φ = 0,5 do 3D. Mesma escala de Cu nos dois cortes.")
b2 = figura(FB / "fig3_morph_late.png",
            "Binária, 45, 60 e 75 ms, janela de 120 µm. A partir de 60 ms o corte 3D começa em z = 67,5 µm por causa do "
            "referencial móvel; as áreas brancas ficam fora da caixa 3D.", largura=15.0)
b3 = figura(FB / "fig4_tips.png",
            "Binária. (a) Altura da ponta mais alta; (b) velocidade da ponta; (c) mapa de altura da frente 3D em 75 ms "
            "(cruzes: troncos primários).")
tabela(["Grandeza", "2D", "3D", "3D/2D"],
       [["Ponta mais alta em 30 / 52,5 / 75 ms (µm)", "27 / 54 / 87", "43 / 99 / 158", "1,59 / 1,82 / 1,82"],
        ["Velocidade média da ponta, 45–75 ms (mm/s)", "1,42", "2,61", "1,84"],
        ["Pontas em 75 ms", "8,5 em 180 µm", "7 em 51 × 51 µm²", "—"],
        ["Espaçamento primário λ1 em 75 ms (µm)", "21", "19", "0,91"],
        ["Pontas a menos de 20 µm da mais alta", "5 de 9", "8 de 9", "—"],
        ["Cu no líquido à frente da ponta mais alta, 75 ms (%mol)", "3,22", "2,53", "0,78"],
        ["Cu interdendrítico máximo, 75 ms (%mol)", "4,01", "4,02", "1,00"],
        ["Braços secundários", "saliências no plano", "nas quatro faces {100}", "—"]],
       [7.2, 3.2, 3.6, 2.6], "Métricas de crescimento da liga binária (artigo).")
item(f" até 7,5 ms as duas frentes são planas e estão na mesma altura (7,2 µm no 2D, 7,0 µm no 3D); em 15 ms viram "
     f"células nos dois códigos (Figura {b1}).", bold_prefix="Início igual:")
item(" entre 15 e 30 ms as células 3D crescem muito mais rápido. De 45 ms em diante os dois códigos formam dendritas "
     f"colunares com braços secundários, mas a ponta 3D está bem à frente: 158 contra 87 µm em 75 ms (Figuras {b2} e {b3}).",
     bold_prefix="Divergência:")
item(" a velocidade média da ponta é 1,84× maior no 3D (2,61 contra 1,42 mm/s). Os espaçamentos primários são parecidos "
     "(19 contra 21 µm), mas o do 3D é limitado pela largura da caixa.", bold_prefix="Cinética:")
item(" no 2D três dendritas lideram e as outras ficam 20–25 µm atrás; no 3D os troncos ficam em alturas parecidas. Os "
     "braços secundários do 2D são saliências irregulares no plano; os do 3D são regulares, nas quatro faces {100}.",
     bold_prefix="Competição e braços:")
item(" o Cu interdendrítico chega ao mesmo valor (4,0 %mol) nos dois códigos; à frente da ponta o líquido é menos "
     "enriquecido no 3D, porque a ponta 3D rejeita soluto para os lados.", bold_prefix="Soluto:")
item(" T0 está acima da liquidus do modelo até ~63 ms, de modo que o crescimento é sustentado em grande parte pelo ruído de "
     "média positiva. A comparação vale para a geometria sob o mesmo forçamento, não para a cinética absoluta.",
     bold_prefix="Limitação:")

doc.add_heading("4. Liga ternária, caso A: resfriamento uniforme, sem gradiente", level=1)
doc.add_heading("4.1 Frente plana e início da instabilidade (7,5 a 60 ms)", level=2)
f1 = figura(FIG / "fig2_ternario_inicio.png",
            "Início do crescimento, 7,5, 15 e 30 ms. Esquerda: Cu no 2D (domínio inteiro, 180 µm). Centro: corte x-z do 3D "
            "pela ponta mais alta. Direita: iso-superfície φ = 0,5 do 3D (Tecplot). Linha branca: φ = 0,5.")
f2 = figura(FIG / "fig3_ternario_tarde.png",
            "Mesmo arranjo da Figura " + str(f1) + " para 45, 52,5 e 60 ms. A frente ondula com comprimento de onda de poucos micrômetros "
            "nos dois códigos.")
f3 = figura(FIG / "fig_morfologia_ternario.png",
            "Recorte de 25,5 µm do 2D (mesma largura do 3D) lado a lado com o corte 3D, para Cu e Nb, em 7,5, 30 e 60 ms.")
par("Comentários:", bold_prefix=None).runs[0].bold = True
item(f"A frente sobe plana e ganha uma ondulação fina, que cresce com o tempo. Nos dois códigos o padrão tem a mesma escala "
     f"(poucos micrômetros) e a mesma amplitude (Figuras {f1} a {f3}).")
item(" O Cu (k < 1) forma uma camada enriquecida à frente da interface; o sólido fica pobre em Cu (~0,2 %mol).",
     bold_prefix="Cu:")
item(" o sólido fica rico em Nb (~2,7–2,9 %mol) e o líquido junto à interface empobrece (~1,2 %mol), o inverso do Cu.",
     bold_prefix="Nb:")
item(" Nesta fase os campos de soluto do 2D e do corte 3D são praticamente indistinguíveis (Figura "
     f"{f3}). Isso é esperado: com a frente quase plana, a difusão é essencialmente perpendicular à frente, igual em 2D e 3D.",
     bold_prefix="Equivalência:")

doc.add_heading("4.2 Cinética da frente até 85 ms", level=2)
f4 = figura(FIG / "fig_crescimento_ternario.png",
            "(a) Altura da ponta e altura média da frente; (b) velocidade média da frente; (c) rugosidade (ponta − média e "
            "desvio-padrão da altura); (d) mapa de altura da frente 3D em 60 ms.")
tabela(["t (ms)", "Ponta 2D (µm)", "Ponta 3D (µm)", "Média 2D (µm)", "Média 3D (µm)"],
       [["7,5", "1,89", "1,95", "1,71", "1,72"], ["30", "3,33", "3,32", "3,04", "3,04"],
        ["60", "5,02", "5,10", "4,52", "4,53"]],
       [2.4, 3.0, 3.0, 3.0, 3.0], "Altura da frente no início do crescimento (caso A).")
item(" a altura média coincide em 0,01 µm e a velocidade média (~0,05 mm/s) é a mesma nos dois códigos.",
     bold_prefix="Velocidade:")
item(" a amplitude da ondulação cresce um pouco mais depressa no 3D a partir de ~50 ms. O mapa de altura 3D (Figura "
     f"{f4}d) mostra células incipientes de ~4–5 µm, sem direção preferencial.", bold_prefix="Rugosidade:")

doc.add_heading("4.3 Fase colunar (127,5 a 167,5 ms)", level=2)
f5 = figura(FIG / "fig_ternario_colunar_Cu.png",
            "Fase colunar, Cu. Pares de tempos 3D/2D: 142,5/145, 150/152,5, 157,5/160 e 165/167,5 ms. Esquerda: 2D, domínio "
            "inteiro. Centro: corte x-z do 3D pela ponta mais alta (escala horizontal ampliada ~2× em relação ao 2D). "
            "Direita: iso-superfície 3D de um recorte de 39 µm de altura; a partir de 157,5 ms as colunas passam do topo do "
            "recorte, por isso aparecem com o topo plano. Linha branca: φ = 0,5.", largura=15.5)
f6 = figura(FIG / "fig_ternario_colunar_Nb.png", "Mesmo arranjo da Figura " + str(nfig[0]) + " para o Nb.", largura=15.5)
item(" a frente ondulada vira células de ~5–8 µm de espaçamento. Algumas células se adiantam (x ≈ 16, 80 e 110 µm) e "
     "chegam a ~31 µm em 167,5 ms. O Cu se acumula nos sulcos entre células.", bold_prefix="2D:")
item(" as células são mais largas (~8–13 µm) e muito mais rápidas: a ponta passa de 25 µm (142,5 ms) para mais de 55 µm "
     "(157,5 ms). O tronco é rico em Nb, como no 2D.", bold_prefix="3D:")
item(f" a partir de 150 ms o interior das colunas 3D aparece salpicado de pontos com φ ≈ 0,5 (pontos brancos nas Figuras "
     f"{f5} e {f6}). Não é sólido: é uma mistura difusa sólido-líquido (\"mush\" do modelo). No 2D o mesmo aparece nas "
     "pontas mais avançadas a partir de ~160 ms.", bold_prefix="Atenção:")

doc.add_heading("4.4 Crescimento de longa duração e limite do modelo", level=2)
f7 = figura(FIG / "fig_crescimento_longo.png",
            "Caso A, 7,5 a ~200 ms. (a) Altura da ponta; triângulos: a ponta atingiu o topo da região extraída. (b) Velocidade "
            "da ponta (escala log). (c) Indicador de mush: fração das células com φ > 0,5 que não chegam a φ = 0,9. Os valores "
            "de 10–50 % no início vêm da interface difusa sobre uma camada sólida ainda fina; o salto para ~100 % indica "
            "colunas inteiras em estado de mush. 2D: domínio inteiro; 3D: corte pela ponta mais alta.")
tabela(["t 3D / 2D (ms)", "Ponta 3D (µm)", "Ponta 2D (µm)", "Mush 3D (%)", "Mush 2D (%)"],
       [["120 / 122,5", "10,3", "9,9", "11", "11"],
        ["127,5 / 130", "12,2", "10,8", "14", "11"],
        ["135 / 137,5", "16,0", "12,0", "18", "14"],
        ["142,5 / 145", "25,0", "13,5", "31", "14"],
        ["150 / 152,5", "40,1", "16,1", "100", "15"],
        ["165 / 167,5", "> 55", "30,9", "100", "49"],
        ["— / 182,5", "—", "65,3", "—", "100"]],
       [3.0, 3.0, 3.0, 3.0, 3.0], "Ponta e indicador de mush na fase colunar (caso A).")
item(" até ~120 ms as curvas 2D e 3D se sobrepõem (altura, velocidade e indicador de mush).",
     bold_prefix="Equivalência:")
item(" a partir de ~125 ms a ponta 3D acelera antes e mais forte que a 2D. Uma parte é física: a ponta 3D rejeita soluto "
     "em duas direções laterais e, com o mesmo super-resfriamento, cresce mais rápido que a 2D (na binária, Seção 3, a razão "
     "foi 1,84×).", bold_prefix="Divergência:")
item(" a outra parte é numérica. Com G = 0 e resfriamento uniforme, o líquido longe da frente fica cada vez mais "
     "super-resfriado: 3 K no início, ~5,4 K em 120 ms e ~6 K em 150 ms. Acima de ~4 K de super-resfriamento local, o modelo "
     "WBM/KKS com esta largura de interface (λ = 0,6 µm) deixa de dar um sólido limpo e forma um estado φ ≈ 0,5 que invade o "
     "líquido. O 3D chega lá primeiro (150 ms) porque suas pontas avançam mais; o 2D, ~30 ms depois. Depois disso as "
     "velocidades (> 1 mm/s) não têm significado físico.", bold_prefix="Limite do modelo:")
item(" o 3D tem 25,5 µm de largura e comporta só 2 a 3 colunas; o 2D tem 180 µm e dezenas de células competindo.",
     bold_prefix="Domínio:")

# ------------------------------------------------------------------ 4. caso B
doc.add_heading("5. Liga ternária, caso B: solidificação direcional (G = 100 K/mm, V = 0,2 mm/s)", level=1)
f8 = figura(FIG.parent.parent / "compara_cadeia.png",
            "Caso B, até 1,05 s, com referencial móvel. Em cima: φ no 2D e no corte central do 3D em 0,35, 0,65 e 0,95 s. "
            "Embaixo: altura da ponta e média; rugosidade (desvio-padrão da altura); número de células com 0,1 < φ < 0,9 por "
            "coluna (largura da interface). Os dentes de serra vêm dos deslocamentos do referencial móvel.")
fB = figura(FIG / "fig_casoB_2d3d.png",
            "Caso B em 0,45, 0,85 e 1,25 s (uma linha por tempo). Da esquerda para a direita: Cu no 2D; Cu no corte x-z do 3D "
            "pela ponta mais alta; Nb no 2D; Nb no corte 3D; frente 3D (φ = 0,5) colorida pelo Cu no líquido junto à "
            "interface. z é a altura real (janela do referencial móvel + deslocamento acumulado); as janelas 2D e 3D "
            "são diferentes porque as pontas estão em alturas diferentes. Cu e Nb com a mesma escala de cores no 2D e no 3D. "
            "Linha branca: φ = 0,5.", largura=16.5)
item(" frente plana até ~300 ms; 2D e 3D coincidem em altura e rugosidade (Figura " + str(f8) + ").",
     bold_prefix="Até ~350 ms:")
item(" a frente desestabiliza e, nos dois códigos, sobra uma única célula/dendrita colunar, porque o domínio (15 µm) "
     "só comporta uma. A ponta 3D dá um salto em ~420–460 ms; a 2D não.", bold_prefix="Instabilidade:")
item(" depois de ~600 ms sobra uma célula colunar em cada código (Figura " + str(fB) + "). A ponta 3D fica cada vez mais "
     "à frente: 52 contra 30 µm em 0,45 s, 100 contra 77 µm em 0,85 s e 158 contra 114 µm em 1,25 s. Entre 0,85 e 1,25 s a "
     "ponta 3D avança a ~0,15 mm/s e a 2D a ~0,09 mm/s (razão ~1,6), ambas abaixo da velocidade da isoterma (0,2 mm/s): "
     "nenhuma das duas chegou ao regime estacionário.", bold_prefix="Regime colunar:")
item(" a ponta 3D é um paraboloide de seção quase quadrada (braços nas diagonais do domínio), mais larga e mais longa "
     "que a 2D. Em 0,45 s o 3D ainda tem duas células competindo; o 2D já tem duas pontas baixas.", bold_prefix="Forma:")
item(" o sólido é pobre em Cu (0,3–0,5 %mol) e rico em Nb nos dois códigos, mas o tronco 3D tem mais Nb (1,8 e 1,6 %mol "
     "em 0,85 e 1,25 s) que o 2D (1,5 e 1,3 %mol). O líquido logo à frente da ponta é mais rico em Cu no 2D (3,7 e 5,1 %mol) "
     "que no 3D (3,0 e 3,8 %mol): a célula 2D só rejeita soluto para os lados em uma direção, acumula mais Cu, baixa o "
     "liquidus local e fica para trás. É o mesmo mecanismo que torna a ponta 2D mais lenta na binária.", bold_prefix="Soluto:")
item(" o líquido no topo da janela já está bem acima da composição nominal (1,34 %mol Cu): em 1,25 s, 4,3 %mol no 2D e "
     "3,4 %mol no 3D. O soluto rejeitado se acumula na janela do referencial móvel (48 µm de altura), que é curta para "
     "o comprimento de difusão D_Cu/V ≈ 15 µm (o perfil de soluto se estende por vários D/V). Isso desacelera as duas pontas e explica, ao menos em "
     "parte, por que nenhuma chega a 0,2 mm/s. Para resultados finais, a janela deve ser mais alta ou o líquido que entra "
     "pelo topo deve ter a composição nominal; vale verificar como o código repõe o líquido no deslocamento.",
     bold_prefix="Ressalva:")
item(" com G > 0 o super-resfriamento fica limitado e a interface permanece limpa (10–25 células de interface por coluna, "
     "sem mush). Este caso é a comparação 2D × 3D fisicamente mais confiável que temos para a liga ternária.",
     bold_prefix="Sem mush:")

# ------------------------------------------------------------------ 5. sintese
doc.add_heading("6. Síntese: o 2D equivale ao 3D?", level=1)
tabela(["Aspecto", "2D reproduz o 3D?", "Comentário"],
       [["B: frente plana e início das células", "Sim", "Mesma altura até ~15 ms"],
        ["B: velocidade de ponta colunar", "Não", "3D 1,84× mais rápido (2,61 contra 1,42 mm/s)"],
        ["B: espaçamento primário", "Parecido", "19 µm (3D) contra 21 µm (2D); 3D limitado pela caixa"],
        ["T: frente plana, velocidade média", "Sim", "Diferença < 1 % até ~120 ms (caso A) e ~350 ms (caso B)"],
        ["T: campos de Cu e Nb na frente plana", "Sim", "Camada de Cu e empobrecimento de Nb iguais"],
        ["T: início da instabilidade", "Sim, qualitativamente", "Mesma escala de ondulação; 3D cresce um pouco antes"],
        ["T: velocidade de ponta na fase colunar", "Não", "3D mais rápido: ~1,6× no fim do caso B (0,85–1,25 s); no caso A a diferença é inflada pelo mush"],
        ["T: espaçamento de células", "Não diretamente", "2D ~5–8 µm contra 3D ~8–13 µm (caso A); 3D limitado pela largura do domínio"],
        ["T: validade com G = 0 após ~140 ms", "Nenhum dos dois", "Super-resfriamento > ~4 K gera mush nos dois códigos"]],
       [4.6, 3.4, 8.6], "Resumo da comparação 2D × 3D (B = binária, T = ternária).")
par("Nas duas ligas o padrão é o mesmo: 2D e 3D coincidem enquanto a frente é plana ou de células rasas, e se "
    "separam quando as pontas se alongam, com o 3D sempre mais rápido. Em resumo: o código 2D é um bom substituto do 3D para a frente plana, a camada de soluto e o início da instabilidade, "
    "e serve para estudar tendências (por exemplo, o efeito do escoamento). Para valores absolutos de velocidade de ponta e "
    "de espaçamento primário, o 2D precisa ser calibrado contra o 3D ou apresentado como estimativa.")

# ------------------------------------------------------------------ 6. discussao
doc.add_heading("7. Pontos para discutir", level=1)
item(" O caso A só é válido até ~140 ms. Vale a pena mostrar a fase colunar na tese, ou só até 142,5 ms, com o mush "
     "explicado como limite do modelo?", bold_prefix="Janela válida.")
item(" Repetir o par 2D × 3D com G e V experimentais (Al-3Cu-5Nb: G ≈ 3294 K/m), ruído de média zero e h quíntico. Com G > 0 "
     "não deve haver mush, e a diferença que sobrar será só a física 2D × 3D.", bold_prefix="Condições experimentais.")
item(" O λ1 experimental (13–128 µm) não cabe nos domínios atuais (3D de 25,5 µm; 2D de 180 µm só comporta poucos troncos). "
     "Comparar espaçamento exige domínios maiores, o que depende da aceleração do código 2D (GPU).", bold_prefix="Domínio.")
item(" D_l,Nb = 2·10⁻⁹ m²/s foi assumido; a sensibilidade dos resultados a esse valor ainda não foi testada.",
     bold_prefix="Difusividade do Nb.")
item(" Os 3D ternários ainda têm superfície rugosa (ruído). Antes de usar em figura final, confirmar superfície lisa.",
     bold_prefix="Qualidade das figuras 3D.")

doc.add_heading("Arquivos", level=2)
par("Figuras e dados: C:\\Users\\ileao\\pf_resultados\\ternario\\artigo\\ (fig\\, data\\, data_alto\\, data_base\\). "
    "Scripts no repositório, pasta ternario\\: fig_artigo_ternario.py, fig_paper_ternario_alto.py, cache3d_alto.py, "
    "extrai2d_artigo.py, fig_crescimento_longo.py, compara_cadeia.py, fig_casoB.py e este build_relatorio_2d3d.py.", size=9.5)

doc.save(OUT); print(OUT)
