# -*- coding: utf-8 -*-
"""Relatorio geral (Word, portugues) de tudo o que foi feito com o campo de fases 2D e 3D: modelo e codigos,
depuracao do 3D, comparacoes 2D x 3D (binaria e ternaria), CALPHAD/eutetico, balanco de energia, 2D revisado
(auditoria, aceleracao, fisica, GPU), escoamento e graos livres, e o ponto em que paramos. Figuras comentadas.

Figuras: pf_resultados\\figuras_tese\\<grupo>\\ (versao pt, geradas por gera_figuras.py; as versoes en para os
artigos ficam em pf_resultados\\figuras_artigos\\ com os mesmos nomes).
Saida: C:\\Users\\ileao\\pf_resultados\\relatorio_tese\\Relatorio_PhaseField_2D_3D.docx
Uso: python figuras\\build_relatorio_geral.py"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

RES = Path(r"C:\Users\ileao\pf_resultados")
FT = RES / "figuras_tese"; FA = RES / "figuras_artigos"
OUTD = RES / "relatorio_tese"; OUTD.mkdir(exist_ok=True)
OUT = OUTD / "Relatorio_PhaseField_2D_3D.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)

st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
for nome, tam in (("Title", 20), ("Heading 1", 15), ("Heading 2", 12.5), ("Heading 3", 11.5)):
    s = doc.styles[nome]; s.font.name = "Calibri"; s.font.size = Pt(tam); s.font.bold = True
    s.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    rpr = s.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Calibri")
    s.paragraph_format.space_before = Pt(14 if nome == "Heading 1" else (10 if nome != "Title" else 0))
    s.paragraph_format.space_after = Pt(6)
    s.paragraph_format.keep_with_next = True


def par(txt, bold_prefix=None, italic=False, size=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
        if size: r.font.size = Pt(size)
    r = p.add_run(txt); r.italic = italic
    if size: r.font.size = Pt(size)
    if align is not None: p.alignment = align
    return p


def item(txt, bold_prefix=None, nivel=1):
    p = doc.add_paragraph(style="List Bullet" if nivel == 1 else "List Bullet 2")
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(txt)
    return p


def h1(t): doc.add_heading(t, level=1)
def h2(t): doc.add_heading(t, level=2)


nfig = [0]
LISTA = []   # (n, grupo, arquivo, legenda curta)


def figura(grupo, nome, legenda, comentario=(), largura=16.5, curta=None):
    """Insere a figura pt; legenda abaixo; depois os comentarios (lista de (rotulo, texto))."""
    png = FT / grupo / nome
    nfig[0] += 1; n = nfig[0]
    if png.exists():
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(png), width=Cm(largura))
    else:
        p = par(f"[figura não encontrada: {grupo}\\{nome}]"); p.runs[0].font.color.rgb = RGBColor(0xC0, 0, 0)
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = c.add_run(f"Figura {n}. "); r.bold = True; r.font.size = Pt(9.5)
    r = c.add_run(legenda); r.font.size = Pt(9.5)
    c.paragraph_format.space_after = Pt(8)
    for rot, txt in comentario:
        item(txt, rot + ": " if rot else None)
    LISTA.append((n, grupo, nome, curta or legenda.split(".")[0]))
    return n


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
        trpr.append(OxmlElement("w:cantSplit"))
        if k == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for i, w in enumerate(larg):
            row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return ntab[0]


def sumario():
    p = doc.add_paragraph()
    r = p.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = 'TOC \\o "1-2" \\h \\z \\u'
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = "Sumário: no Word, clique com o botão direito aqui e escolha \"Atualizar campo\"."
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2, t, f3):
        r._r.append(e)


# ================================================================== capa
doc.add_paragraph("Campo de fases 2D e 3D na solidificação de ligas de alumínio", style="Title")
par("Relatório de trabalho para a tese: o que foi feito, as comparações 2D × 3D, as figuras comentadas e o ponto em "
    "que paramos", italic=True, align=None)
par("01/12/2026", size=10, align=None)
par("Este documento reúne em um só lugar todo o trabalho feito com os códigos de campo de fases 2D e 3D desde outubro de "
    "2026. Ele parte dos dois textos já escritos (o artigo 2D × 3D da liga binária, em inglês, e o relatório de comparação "
    "2D × 3D da liga ternária, de 29/11/2026) e acrescenta o que veio depois: o balanço de energia, a revisão completa do "
    "código 2D binário (auditoria, aceleração em CPU e GPU, correções de física), o escoamento termossolutal e os grãos "
    "livres. Cada figura vem com legenda e comentários. As figuras estão em português; a mesma figura, gerada pelo mesmo "
    "script e com os mesmos dados, existe em inglês para os artigos (Apêndice A).")
sumario()

# ================================================================== resumo
h1("Resumo dos resultados")
for b, t in [
    ("Códigos. ", "O modelo de Warren–Boettinger–McFadden (WBM) com partição KKS do código 2D original foi portado para 3D "
     "(OpenMP na CPU e OpenMP target na GPU, um único fonte, resultados idênticos bit a bit). O 3D contém o 2D: uma fatia de um "
     "plano reproduz o código 2D."),
    ("Binária Al-1,96 %mol Cu, 2D × 3D. ", "As frentes coincidem enquanto são planas (até ~15 ms); depois as pontas 3D crescem "
     "1,84 vez mais rápido (2,61 contra 1,42 mm/s), com camada de soluto mais fina, menos competição e braços nos quatro lados. "
     "Ressalva central: nas condições originais o crescimento é sustentado pelo ruído de média positiva, porque o líquido está "
     "acima da liquidus do modelo até ~63 ms."),
    ("Ternária Al-3Cu-5Nb (CALPHAD, não diluída). ", "2D e 3D coincidem na frente plana e no início da instabilidade (caso A até "
     "~120 ms; caso B direcional até ~350 ms) e se separam na fase colunar, com o 3D sempre mais rápido (~1,6× no fim do caso B). "
     "Acima de ~4 K de super-resfriamento local o modelo forma um estado pastoso espúrio (φ ≈ 0,5)."),
    ("Energia. ", "Com o balanço global, o calor latente limita o crescimento; a forma relativística (onda) é idêntica a Fourier "
     "para τ físico (≤ 10⁻¹² s)."),
    ("2D binário revisado. ", "A auditoria mostrou que, sem ruído, o sólido inicial do 2D original derrete. Com as correções "
     "aprovadas (G e V do experimento, ruído de média zero, h quíntico) o 2D forma dendritas colunares fisicamente sustentadas "
     "(λ1 ≈ 55–60 µm em 1 s). O código ficou ~6× mais rápido na CPU e 8,8× mais na GPU (fase em FP32)."),
    ("Escoamento e grãos. ", "Stokes–Brinkman acoplado, conservativo e validado; na cavidade fechada de 180 µm a convecção natural "
     "(~10–30 µm/s) é fraca perante V = 1,19 mm/s. O modelo de grãos livres funciona, mas no regime colunar (G/V alto) quase não "
     "há nucleação; com densidade de liga refinada, o número de grãos fica limitado pela folga mínima da semente no código."),
]:
    item(t, b)

# ================================================================== 1. codigos e modelo
h1("1. Modelo e códigos")
par("Os dois códigos resolvem o mesmo modelo: o campo de fase φ (1 no sólido, 0 no líquido) segue a equação de Allen–Cahn "
    "com a energia livre de Warren e Boettinger para uma solução ideal; a concentração é dividida em partes sólida e líquida "
    "com razão constante c_s = k·c_l (KKS); o soluto segue uma equação conservativa com mobilidade ponderada pela fase. A "
    "anisotropia é cúbica (4 vezes no plano). A temperatura é imposta (uniforme com resfriamento constante, ou congelada "
    "T = T0 + G(z − Vt)); o balanço de energia é uma opção acrescentada depois (Capítulo 6).")
tabela(["Código", "Onde está", "Para que serve"],
       [["2D original (serial)", "Visual Studio 2022\\Projects\\PhaseFieldAlCu (não alterado)",
         "Base da tese (Bezerra et al., Mater. Res. 2020); Gauss–Seidel, 2 varreduras da fase por passo"],
        ["3D (OpenMP + GPU)", "phasefield\\source (ramo main; tag v1-binario-3d)",
         "Porte do 2D; Jacobi, anisotropia vetorial, hash sem estado para o ruído"],
        ["3D ternário", "ramo ternario (e energia)", "Al-3Cu-5Nb não diluída: tabelas CALPHAD k(c_l) e T_L(c_l)"],
        ["2D ternário", "casos2D\\casoT", "Mesmo modelo ternário em 2D, com reinício em referencial móvel"],
        ["2D com energia", "casos2D\\casoE", "Balanço global de energia e ruído de média zero"],
        ["2D binário revisado", "casos2D\\escoamento_bin (source_rapido, _par, _fis, _gpu, _esc, _flu)",
         "Aceleração, física corrigida, GPU, escoamento e grãos livres"],
        ["Pacote quantitativo", "ramo eutetico", "k(T) CALPHAD, calor latente, anti-aprisionamento, campo eutético"]],
       [3.4, 6.2, 7.0], "Códigos e ramos do repositório.")
tabela(["Grandeza", "Valor"],
       [["Liga binária", "Al-1,96 %mol Cu (≈ Al-4,5 %p Cu), c0 = 0,0196"],
        ["Fusão do Al, inclinação, partição", "T_f = 933,3 K; m = 640 K por fração molar; k = 0,14"],
        ["Liquidus do modelo", "920,76 K"],
        ["Energia de interface", "σ = 0,093 J/m² (×2 com ajuste = 2 no original: 0,186 J/m²)"],
        ["Largura da interface", "λ = 4Δx = 0,6 µm"],
        ["Malha e passo", "Δx = 0,15 µm; Δt = Δx²/(5D_l) = 1,5 µs (2D) e Δx²/(7,5D_l) = 1,0 µs (3D)"],
        ["Difusividade no líquido", "D_l = 3·10⁻⁹ m²/s"],
        ["Resfriamento original", "T = 922 K − 19,84 K/s · t (uniforme, G = 0)"]],
       [5.5, 11.0], "Parâmetros principais da liga binária (artigo 2D × 3D).")
figura("01_binario_2d3d", "fig1_stencils.png",
       "Esquema numérico. (a) Estêncil de 13 pontos do código 2D e o estado de cada vizinho na atualização no lugar "
       "(Gauss–Seidel): seis vizinhos já estão no nível n+1. (b) Estêncil de 25 pontos do 3D, todos lidos do nível n (Jacobi). "
       "(c) Sequência de um passo de tempo do 3D; as duas varreduras da fase vêm do código 2D.",
       [("Por que o 3D mudou o algoritmo", "a atualização no lugar do 2D tem dependência entre células e não paraleliza; o Jacobi "
         "lê só o array velho, e cada célula pode ir para uma thread ou para a GPU sem mudar a aritmética."),
        ("As quatro mudanças do porte", "Jacobi em vez de Gauss–Seidel; anisotropia escrita com as componentes da normal (sem "
         "atan, sen e cos; reduz-se exatamente à forma angular num plano {100}); Δt 1,5 vez menor para manter 80 % do limite de "
         "estabilidade em 3D; ruído por hash sem estado, com a amplitude reescalada para a mesma força por segundo."),
        ("Consequência prática", "o caminho CPU e o caminho GPU dão campos idênticos bit a bit, o que permitiu validar a GPU "
         "contra a CPU sem ambiguidade.")], largura=16.0, curta="Esquema numérico 2D e 3D")

# ================================================================== 2. historico do 3D
h1("2. Primeiras dendritas 3D (outubro e novembro de 2026)")
par("O 3D inicialmente produzia só células ou uma esfera crescente. A depuração (outubro de 2026) encontrou e corrigiu: (i) ruído "
    "da fase com média positiva, que agia como força motriz isotrópica (~90 % do crescimento da semente); (ii) formato de "
    "saída e14.7, que gravava |x| < 10⁻⁹⁹ sem o \"E\" e fazia o Tecplot ver \"sólido em toda parte\"; (iii) h(φ) quíntico; "
    "(iv) extremos fixos do trapézio na mobilidade. Mesmo assim, com semente isolada, o WBM 3D deu um octaedro arredondado sem "
    "braços: o comprimento de Mullins–Sekerka (~0,3 µm) é menor que a largura da interface (0,6 µm).")
par("Duas saídas foram exploradas. Um solver quantitativo à parte (Karma/EFKP, com anti-aprisionamento) formou uma dendrita "
    "3D com ponta estacionária e braços secundários (Figura 2); é um caminho lateral, não o modelo da tese. No modelo da tese, "
    "o caminho que funcionou foi reproduzir em 3D exatamente as condições do 2D original (frente plana na base, 922 K, "
    "19,84 K/s, ruído original, h cúbico): o run6 (340 × 340 × 700, ~3 dias na GPU, com dois deslocamentos de referencial "
    "móvel) formou dendritas colunares com braços (Figuras 3 e 4).")
figura("00_historico", "karma3d_dendrita.png",
       "Dendrita 3D do solver quantitativo de Karma (modelo isotérmico de liga com anti-aprisionamento, λ = 4, ε4 = 0,02, "
       "Ω = 0,55, octante 200³). Render do Tecplot.",
       [("Resultado", "ponta estacionária (~0,42 W/τ0), braços secundários com espaçamento ~13 W e razão eixo/diagonal 1,93."),
        ("Papel na tese", "mostra que a falta de braços no WBM 3D com semente isolada vem da resolução da interface, não de "
         "erro de código. O modelo da tese continua sendo o WBM.")], largura=9.0, curta="Dendrita 3D do solver de Karma")
figura("00_historico", "run6_fase_serie.png",
       "Run6: 3D com as condições do 2D original, iso-superfície φ = 0,5 de 7,5 a 85 ms (Tecplot; rótulos com ponto decimal "
       "do Tecplot).",
       [("Evolução", "a frente plana se ondula (7,5 ms), vira um campo de pequenas cúpulas (15 ms) e células alongadas em ogiva "
         "(22,5–30 ms); a partir de 45 ms aparecem ondulações laterais e, em 52,5 ms, braços secundários nítidos."),
        ("Referencial móvel", "as pontas chegaram ao topo da caixa (105 µm) em 52,5 ms; o run continuou com o domínio "
         "deslocado (450 e depois 300 camadas). A ponta real chegou a 185,7 µm em 85 ms (~2,7 µm/ms)."),
        ("Superfície", "lisa, com braços regulares nas quatro faces {100} dos troncos — o aspecto procurado para comparar "
         "com o artigo de referência.")], largura=15.5, curta="Run6: iso-superfície da fase, 7,5–85 ms")
figura("00_historico", "run6_Cu_serie.png",
       "Run6: campo de Cu nas paredes da caixa nos mesmos tempos (Tecplot).",
       [("Soluto", "o Cu rejeitado se acumula entre os troncos e numa camada à frente das pontas; os troncos ficam pobres em "
         "Cu (k = 0,14)."),
        ("Uso", "estas séries são as imagens 3D da tese e do pôster da B-MRS; as versões finais, lado a lado com o 2D, estão "
         "no Capítulo 3.")], largura=15.5, curta="Run6: Cu nas paredes")

# ================================================================== 3. binaria 2D x 3D
h1("3. Liga binária: comparação 2D × 3D (artigo)")
par("O artigo (formato Computational Materials Science, versão de submissão editada à mão em OneDrive\\Documentos\\Paper "
    "Nucleation) compara o código 2D original e o 3D nas mesmas condições: frente plana fina na base, T0 = 922 K (1,24 K acima "
    "da liquidus do modelo), 19,84 K/s; 2D com 1200 × 800 células (180 × 120 µm), 3D com 340 × 340 × 700 (51 × 51 × 105 µm).")
figura("01_binario_2d3d", "fig2_morph_early.png",
       "Binária, 7,5, 15 e 30 ms. Esquerda: Cu no 2D (180 µm). Centro: corte x–z do 3D pela ponta mais alta (51 µm). Direita: "
       "iso-superfície φ = 0,5 do 3D. Mesma escala de Cu nos dois cortes.",
       [("Início igual", "em 7,5 ms as duas frentes são planas e estão na mesma altura (7,2 µm no 2D; 7,0 µm no 3D); em 15 ms "
         "as duas viram células (instabilidade de Mullins–Sekerka)."),
        ("Divergência", "entre 15 e 30 ms as células 3D crescem muito mais: em 30 ms a ponta 3D está em 43 µm e a 2D em 27 µm; "
         "as células 3D já são colunas em ogiva, enquanto o 2D ainda é um arranjo denso de células curtas com sulcos profundos.")],
       curta="Binária 2D × 3D, 7,5–30 ms")
figura("01_binario_2d3d", "fig3_morph_late.png",
       "Binária, 45, 60 e 75 ms, janela de 120 µm. A partir de 60 ms o corte 3D começa em z = 67,5 µm (referencial móvel); "
       "as áreas brancas ficam fora da caixa 3D.",
       [("Três diferenças", "(1) as pontas 3D estão muito à frente: 158 contra 87 µm em 75 ms; (2) a competição é mais forte no "
         "2D: três dendritas lideram e as outras ficam 20–25 µm atrás, enquanto no 3D 8 de 9 pontas ficam a menos de 20 µm da "
         "mais alta; (3) os braços do 2D são saliências irregulares no plano, os do 3D são regulares nas quatro faces {100}."),
        ("Soluto", "o Cu interdendrítico chega a 4,0 %mol nos dois; à frente da ponta o líquido é mais rico no 2D (3,2 %mol) "
         "que no 3D (2,5 %mol), porque a ponta 3D rejeita soluto em duas direções laterais.")],
       curta="Binária 2D × 3D, 45–75 ms")
figura("01_binario_2d3d", "fig4_tips.png",
       "Binária. (a) Altura da ponta mais alta; (b) velocidade da ponta; (c) mapa de altura da frente 3D em 75 ms, visto de "
       "cima (os máximos locais são os troncos primários).",
       [("Cinética", "as curvas coincidem até 15 ms — o 3D, com outra ordem de atualização, outra anisotropia, outro Δt e outro "
         "gerador de ruído, reproduz o estágio plano e celular do 2D. Depois de 45 ms a velocidade média é 2,61 mm/s no 3D e "
         "1,42 mm/s no 2D (razão 1,84)."),
        ("Espaçamento", "8,5 pontas em 180 µm no 2D (λ1 ≈ 21 µm) e 7 pontas em 51 × 51 µm² no 3D (λ1 ≈ 19 µm, limitado pela "
         "largura da caixa)."),
        ("Interpretação", "pela solução de Ivantsov, para a mesma supersaturação um paraboloide tem Péclet maior que uma "
         "parábola: ponta mais rápida e camada de soluto mais fina. Uma razão ~2 é o que se espera da literatura 2D × 3D.")],
       largura=16.0, curta="Binária: ponta, velocidade e mapa de altura 3D")
tabela(["Grandeza", "2D", "3D", "3D/2D"],
       [["Ponta mais alta em 30 / 52,5 / 75 ms (µm)", "27 / 54 / 87", "43 / 99 / 158", "1,59 / 1,82 / 1,82"],
        ["Velocidade média da ponta, 45–75 ms (mm/s)", "1,42", "2,61", "1,84"],
        ["Espaçamento primário λ1 em 75 ms (µm)", "21", "19", "0,91"],
        ["Pontas a menos de 20 µm da mais alta", "5 de 9", "8 de 9", "—"],
        ["Cu no líquido à frente da ponta, 75 ms (%mol)", "3,22", "2,53", "0,78"],
        ["Cu interdendrítico máximo, 75 ms (%mol)", "4,01", "4,02", "1,00"]],
       [7.6, 3.0, 3.0, 3.0], "Métricas de crescimento da liga binária (artigo).")
figura("01_binario_2d3d", "fig5_perf.png",
       "Desempenho. (a) Aceleração do 3D com OpenMP em relação a 1 thread; a linha vertical marca os 14 núcleos físicos. (b) "
       "Custo por célula e passo de cada código e dispositivo. (c) Divisão do passo de tempo em 256³ células.",
       [("CPU × GPU no notebook", "o 3D serial custa 152–159 ns por célula e passo, menos que o 2D (204 ns), porque não usa "
         "funções transcendentais. Com 14 threads a aceleração é 4,9 (256³); a GPU (RTX 4050 Laptop) dá 3,9. Na malha de "
         "produção (81 milhões de células) a CPU (2,60 s por passo) vence a GPU (3,31 s)."),
        ("Onde vai o tempo", "as duas varreduras da fase levam ~80 % do passo na GPU, e o kernel da fase roda a ~1 % da banda de "
         "memória: está limitado pela aritmética em FP64, que esta GPU executa a 1/64 da taxa de FP32. Isso motivou a "
         "precisão mista do Capítulo 7."),
        ("Ajuste pendente", "no painel (c) a legenda cobre o rótulo de 0,55 s da barra OpenMP (o mesmo acontece na figura do "
         "artigo); vale mover a legenda antes da versão final.")], largura=16.5, curta="Desempenho serial, OpenMP e GPU")
par("Limitação, declarada no artigo: com a liquidus linear do modelo, o líquido uniformemente resfriado só cruza a liquidus "
    "em ~63 ms. O crescimento nos dois códigos é sustentado pelo ruído de média positiva. A comparação 2D × 3D é de geometria "
    "sob o mesmo forçamento, não de cinética absoluta. O Capítulo 7 mostra o teste decisivo (sem ruído, o sólido derrete).",
    "Ressalva. ")

# ================================================================== 4. CALPHAD e eutetico
h1("4. Dados termodinâmicos e o pacote quantitativo")
par("O coeficiente de partição constante do modelo (k = 0,14) foi comparado com o CALPHAD (pycalphad com a base de Hallstedt "
    "2015 e a COST507; OpenCalphad) para Al-4,5 %p Cu: T_L = 921,5–922 K, T_E = 820,8 K, eutético de Scheil ≈ 10,2–10,4 %p.")
figura("02_calphad", "k_T_Al4.5Cu.png",
       "(a) Coeficiente de partição k(T) do CALPHAD (Hallstedt e COST507) e o valor constante do modelo; (b) efeito no caminho "
       "de solidificação de Scheil da Al-4,5 %p Cu.",
       [("k varia com T", "k ≈ 0,103 junto à liquidus e 0,140 no eutético: o valor do modelo (0,14) é o valor de T_E, não o da "
         "faixa de crescimento primário. As médias ficam em 0,105–0,114."),
        ("Efeito", "com k = 0,14 e liquidus linear, o Scheil dá 7,8 % de eutético; o CALPHAD dá 8,5 %. Um k efetivo de 0,112 "
         "reproduz a fração eutética."),
        ("O que foi feito", "uma opção k_calphad (ajustes cúbicos de k e m em T) foi implementada no ramo eutetico; com a opção "
         "desligada o código é idêntico ao anterior.")], largura=16.0, curta="k(T) CALPHAD × modelo")
figura("02_calphad", "eutetico_E6_fases.png",
       "Teste do campo eutético (ramo eutetico), fatia fina, resfriamento rápido: α primário φ, fração eutética (1 − φ)ψ e Cu "
       "num corte, em 47 ms (T = 819,4 K) e 65 ms (T = 683,3 K).",
       [("Modelo", "o eutético entra como um segundo campo homogeneizado ψ, com cinética de Jackson–Hunt (V = μ(T_E − T)², "
         "μ = 1,21·10⁻⁴ m/(s·K²) calibrado com λ²V medido no Al-Al2Cu)."),
        ("Resultado", "o eutético se forma no último líquido interdendrítico, enriquecido em Cu: 2,3 % do volume em 47 ms e "
         "7,3 % em 65 ms, quando o líquido restante cai a 0,4 %."),
        ("Estado", "pacote quantitativo (k(T), calor latente, anti-aprisionamento, eutético) fica separado no ramo eutetico, "
         "aguardando decisão; não entra no modelo da tese sem aprovação.")], largura=16.5, curta="Campo eutético (ramo eutetico)")

# ================================================================== 5. ternaria
h1("5. Liga ternária Al-3Cu-5Nb: comparação 2D × 3D")
par("A liga da tese (Al-3 %p Cu-5 %p Nb) foi resolvida sem linearizar o diagrama: k_i(c_l) e T_L(c_l) vêm de tabelas CALPHAD "
    "(Thermo-Calc TCMP2). O Cu (k = 0,120) se acumula no líquido à frente da interface; o Nb (k = 2,19) concentra-se no sólido "
    "e empobrece o líquido junto à interface. Como as inclinações de liquidus têm sinais opostos (m_Cu = −351 K, m_Nb = +697 K), "
    "os dois efeitos se somam no super-resfriamento constitucional. D_l,Nb = 2·10⁻⁹ m²/s é um valor assumido.")
tabela(["Parâmetro", "Caso A: sem gradiente", "Caso B: direcional"],
       [["Temperatura", "T = T0 − 19,84·t (uniforme)", "T = T0 − 20·t + G·z, G = 100 K/mm (V = 0,2 mm/s)"],
        ["T0", "933,58 K = T_L(x0) − 3 K", "933,78 K (liquidus 28 µm acima da base)"],
        ["Malha 2D / 3D", "1200 × 800 / 170 × 170 × 700", "100 × 320 / 100 × 100 × 320 (15 µm de largura)"],
        ["Ruído, h(φ)", "média zero (0,01); quíntico", "média zero (0,01); quíntico"],
        ["Tempo simulado", "2D até 197,5 ms; 3D até 165 ms", "2D e 3D até 1,25 s (trechos de 100 ms, referencial móvel)"]],
       [3.2, 6.0, 7.4], "Condições das comparações 2D × 3D da liga ternária.")
h2("5.1 Caso A: resfriamento uniforme")
figura("03_ternario_casoA", "fig2_ternario_inicio.png",
       "Caso A, 7,5, 15 e 30 ms. Esquerda: Cu no 2D (domínio inteiro, 180 µm). Centro: corte x–z do 3D pela ponta mais alta. "
       "Direita: iso-superfície φ = 0,5 do 3D. Linha branca: φ = 0,5.",
       [("Frente plana", "a frente sobe plana e ganha uma ondulação fina; nos dois códigos o padrão tem a mesma escala (poucos "
         "µm) e a mesma amplitude."),
        ("Soluto", "camada enriquecida em Cu à frente da interface; sólido pobre em Cu (~0,2 %mol).")],
       curta="Ternária, caso A, 7,5–30 ms")
figura("03_ternario_casoA", "fig3_ternario_tarde.png",
       "Mesmo arranjo da figura anterior para 45, 52,5 e 60 ms.",
       [("Instabilidade", "a ondulação cresce com comprimento de onda de poucos micrômetros nos dois códigos; o 3D mostra "
         "células incipientes de ~4–5 µm sem direção preferencial.")], curta="Ternária, caso A, 45–60 ms")
figura("03_ternario_casoA", "fig_morfologia_ternario.png",
       "Recorte de 25,5 µm do 2D (mesma largura do 3D) lado a lado com o corte 3D, para Cu e Nb, em 7,5, 30 e 52,5 ms.",
       [("Equivalência", "os campos de Cu e Nb do 2D e do corte 3D são praticamente indistinguíveis: com a frente quase plana a "
         "difusão é perpendicular à frente, igual em 2D e 3D."),
        ("Nb", "o sólido fica rico em Nb (~2,7–2,9 %mol) e o líquido junto à interface empobrece (~1,2 %mol), o inverso do Cu.")],
       curta="Ternária, caso A: Cu e Nb, recorte 2D × corte 3D")
figura("03_ternario_casoA", "fig_crescimento_ternario.png",
       "Caso A. (a) Altura da ponta e altura média; (b) velocidade média da frente; (c) rugosidade (ponta − média e "
       "desvio-padrão); (d) mapa de altura da frente 3D em 165 ms.",
       [("Até ~120 ms", "a altura média coincide em 0,01 µm e a velocidade (~0,05 mm/s) é a mesma nos dois códigos; a "
         "rugosidade cresce um pouco mais depressa no 3D a partir de ~50 ms."),
        ("Depois", "o salto do 3D em ~140–150 ms é o surto pastoso descrito adiante (Figura de crescimento longo), não "
         "crescimento físico.")], curta="Ternária, caso A: cinética da frente")
figura("03_ternario_casoA", "fig_ternario_colunar_Cu.png",
       "Fase colunar, Cu. Pares de tempos 3D/2D: 142,5/145, 150/152,5, 157,5/160 e 165/167,5 ms. Esquerda: 2D. Centro: corte "
       "x–z do 3D pela ponta mais alta. Direita: iso-superfície 3D de um recorte de 39 µm de altura.",
       [("2D", "células de ~5–8 µm; algumas se adiantam e chegam a ~31 µm em 167,5 ms; o Cu se acumula nos sulcos."),
        ("3D", "células mais largas (~8–13 µm) e muito mais rápidas: a ponta passa de 25 µm (142,5 ms) para mais de 55 µm "
         "(157,5 ms)."),
        ("Atenção", "a partir de 150 ms o interior das colunas 3D aparece salpicado de pontos com φ ≈ 0,5: não é sólido, é o "
         "estado pastoso espúrio do modelo.")], curta="Ternária, caso A: fase colunar, Cu")
figura("03_ternario_casoA", "fig_ternario_colunar_Nb.png",
       "Mesmo arranjo da figura anterior para o Nb.",
       [("Nb", "os troncos são ricos em Nb nos dois códigos; o empobrecimento do líquido entre as células é mais forte no 2D, "
         "onde as células são mais estreitas.")], curta="Ternária, caso A: fase colunar, Nb")
figura("03_ternario_casoA", "fig_crescimento_longo.png",
       "Caso A, 7,5 a ~200 ms. (a) Altura da ponta (triângulos: a ponta atingiu o topo da região extraída); (b) velocidade da "
       "ponta (escala log); (c) indicador de estado pastoso: fração das células com φ > 0,5 que não chegam a φ = 0,9.",
       [("Até ~120 ms", "as curvas 2D e 3D se sobrepõem (altura, velocidade e indicador)."),
        ("Limite do modelo", "com G = 0 e resfriamento uniforme, o líquido longe da frente fica cada vez mais super-resfriado "
         "(3 K no início, ~5,4 K em 120 ms, ~6 K em 150 ms). Acima de ~4 K, o WBM/KKS com λ = 0,6 µm deixa de dar sólido limpo: "
         "o estado φ ≈ 0,5 invade o líquido. O 3D chega lá em 150 ms; o 2D ~30 ms depois. As velocidades > 1 mm/s depois disso "
         "não têm significado físico."),
        ("Janela válida", "o caso A vale até ~140 ms.")], largura=16.0, curta="Ternária, caso A: crescimento longo e estado pastoso")
h2("5.2 Caso B: solidificação direcional (G = 100 K/mm, V = 0,2 mm/s)")
figura("04_ternario_casoB", "compara_cadeia.png",
       "Caso B, cadeias de reinícios até 0,95 s com referencial móvel. Em cima: φ no 2D e no corte central do 3D em 0,35, 0,65 e "
       "0,95 s. Embaixo: altura da ponta e média; rugosidade; número de células com 0,1 < φ < 0,9 por coluna. Os dentes de serra "
       "vêm dos deslocamentos do referencial.",
       [("Até ~0,35 s", "frente plana até ~0,30 s e altura e rugosidade iguais nos dois códigos; a instabilidade começa em "
         "~90–100 ms nos dois."),
        ("0,35–0,45 s", "o 3D tem um surto (ponta 21 → 52 µm, ~38 células intermediárias por coluna); o 2D, um surto menor e "
         "mais tarde."),
        ("Regime colunar", "sobra uma célula por domínio (15 µm só comporta uma); o 3D é mais largo e avança mais depressa.")],
       curta="Ternária, caso B: cadeias 2D × 3D")
figura("04_ternario_casoB", "fig_casoB_2d3d.png",
       "Caso B em 0,45, 0,85 e 1,25 s (uma linha por tempo). Da esquerda para a direita: Cu no 2D; Cu no corte 3D pela ponta mais "
       "alta; Nb no 2D; Nb no corte 3D; frente 3D (φ = 0,5) colorida pelo Cu no líquido junto à interface. z é a altura real.",
       [("Pontas", "52 contra 30 µm em 0,45 s, 100 contra 77 µm em 0,85 s e 158 contra 114 µm em 1,25 s. Entre 0,85 e 1,25 s a "
         "ponta 3D avança a ~0,15 mm/s e a 2D a ~0,09 mm/s (razão ~1,6), ambas abaixo da isoterma (0,2 mm/s)."),
        ("Forma", "a ponta 3D é um paraboloide de seção quase quadrada (braços nas diagonais), mais larga e mais longa que a 2D."),
        ("Soluto", "o líquido à frente da ponta é mais rico em Cu no 2D (3,7 e 5,1 %mol) que no 3D (3,0 e 3,8 %mol): a célula 2D "
         "acumula mais Cu, baixa a liquidus local e fica para trás — o mesmo mecanismo da binária."),
        ("Sem estado pastoso", "com G > 0 o super-resfriamento fica limitado e a interface permanece limpa. É a comparação "
         "2D × 3D fisicamente mais confiável da liga ternária.")], largura=16.5, curta="Ternária, caso B: Cu, Nb e frente 3D")
figura("04_ternario_casoB", "ponta_isoterma_topo.png",
       "Caso B, cadeia 2D até 1,25 s: posição real da ponta; super-resfriamento da ponta em relação à liquidus nominal "
       "T_L(x0); Cu no topo da janela do referencial móvel (linha pontilhada: composição nominal, 1,34 %mol).",
       [("O que a figura verifica", "se o líquido que entra pelo topo a cada deslocamento tem a composição nominal. Não tem: o Cu "
         "no topo sobe continuamente até ~4,3 %mol, e o super-resfriamento da ponta em relação à liquidus nominal sobe de ~3 "
         "para ~16 K — o líquido enriquecido tem liquidus local mais baixa, e a ponta acompanha essa liquidus, não a nominal."),
        ("Conclusão", "o soluto rejeitado se acumula na janela de 48 µm, curta perante o comprimento de difusão (D_Cu/V ≈ 15 µm "
         "e o perfil se estende por vários D/V). Isso freia as duas pontas e explica, ao menos em parte, por que nenhuma chega "
         "a 0,2 mm/s. Para resultados finais: janela mais alta ou topo reposto com a composição nominal (opção já implementada no "
         "ramo energia, linha 46).")], largura=14.0, curta="Caso B: ponta × isoterma e Cu no topo da janela")
figura("04_ternario_casoB", "slab_per_c8.png",
       "Fatia 3D periódica (600 × 6 × 400; 90 × 60 µm), último trecho da cadeia (tempos locais 75–100 ms, ~0,9–0,95 s reais): "
       "Cu e Nb, posição da ponta e perfis médios em x.",
       [("Contorno periódico", "com paredes periódicas (em vez de espelho) formam-se três dendritas com ramos laterais e "
         "interface limpa."),
        ("Cinética", "a ponta avança de forma constante no trecho; houve dois surtos anteriores de alcance da isoterma "
         "(~0,9 mm/s em ~430 ms e ~0,33 mm/s em ~850 ms), depois a ponta volta a ~0,2 mm/s."),
        ("Perfis", "o Cu médio cresce até a frente e cai no sólido; o Nb faz o inverso.")], largura=16.5,
       curta="Fatia periódica ternária, trecho c8")
tabela(["Aspecto", "2D reproduz o 3D?", "Comentário"],
       [["Binária: frente plana e início das células", "Sim", "Mesma altura até ~15 ms"],
        ["Binária: velocidade de ponta colunar", "Não", "3D 1,84× mais rápido"],
        ["Binária: espaçamento primário", "Parecido", "19 µm (3D) contra 21 µm (2D); 3D limitado pela caixa"],
        ["Ternária: frente plana, velocidade média", "Sim", "Diferença < 1 % até ~120 ms (A) e ~350 ms (B)"],
        ["Ternária: campos de Cu e Nb na frente plana", "Sim", "Camada de Cu e empobrecimento de Nb iguais"],
        ["Ternária: início da instabilidade", "Sim, qualitativamente", "Mesma escala de ondulação"],
        ["Ternária: velocidade de ponta colunar", "Não", "3D ~1,6× mais rápido no fim do caso B"],
        ["Ternária: validade com G = 0 após ~140 ms", "Nenhum dos dois", "Super-resfriamento > ~4 K gera estado pastoso"]],
       [6.0, 3.2, 7.4], "Síntese da comparação 2D × 3D.")
par("Nas duas ligas o padrão é o mesmo: 2D e 3D coincidem enquanto a frente é plana ou de células rasas e se separam quando as "
    "pontas se alongam, com o 3D sempre mais rápido. O código 2D é um bom substituto do 3D para a frente plana, a camada de "
    "soluto e o início da instabilidade, e serve para estudar tendências (por exemplo, o efeito do escoamento). Para valores "
    "absolutos de velocidade de ponta e de espaçamento primário, o 2D precisa ser calibrado contra o 3D.", "Síntese. ")

# ================================================================== 6. energia
h1("6. Balanço de energia")
par("As rotinas de temperatura dos dois códigos não funcionavam (o laplaciano usava TP no centro e a fase usava TP imposto). "
    "Como o número de Lewis é ~10⁴ e o comprimento térmico (~16 mm) é muito maior que o domínio (~0,1 mm), a temperatura é "
    "praticamente uniforme: a energia entra como um balanço global, c_p dT/dt = −c_p Ṫ_ext + L d⟨h⟩/dt (decisão: \"ficamos "
    "com 1 balanço global\"). Há também a opção relativística (equação de onda τT̈ + Ṫ = F, resolvida exatamente em cada passo).")
figura("05_energia", "demo_tau.png",
       "Demonstração do tempo de relaxação τ (2D 300 × 200, 75 ms, semente fixa, ruído original): (a) temperatura média do "
       "domínio com Fourier e com a equação de onda para vários τ; (b) diferença |T_onda − T_Fourier| ao longo do tempo; (c) "
       "maior desvio de T e desvio final de ⟨h⟩ em função de τ, com as faixas de τ de elétrons e fônons.",
       [("Resultado", "para τ = 10⁻¹⁵ e 10⁻¹² s o resultado é idêntico bit a bit ao de Fourier; a diferença só aparece para "
         "τ ≥ 10⁻⁶ s (6·10⁻³ K) e chega a 2,4 K com τ = 10⁻³ s."),
        ("Conclusão", "com τ físico (elétrons ~10⁻¹⁵–10⁻¹⁴ s, fônons ~10⁻¹²–10⁻¹¹ s) a forma relativística não muda nada nesta "
         "escala; só importaria em processos de ps a ns (recalescência rápida no atomizador, laser ultrarrápido).")],
       largura=15.0, curta="Equação de onda × Fourier (τ)")
tabela(["τ (s)", "máx |T_onda − T_Fourier|", "|Δ⟨h⟩| final"],
       [["10⁻¹⁵, 10⁻¹²", "0 (idêntico bit a bit)", "0"], ["10⁻⁹", "1·10⁻⁵ K", "0"], ["10⁻⁶", "6·10⁻³ K", "3·10⁻⁶"],
        ["10⁻⁵", "0,026 K", "~10⁻⁷"], ["10⁻⁴", "0,88 K", "1·10⁻⁵"], ["10⁻³", "2,4 K", "8·10⁻⁵"]],
       [4.0, 6.0, 4.0], "Efeito do tempo de relaxação τ.")
figura("05_energia", "d2_en_sem.png",
       "2D 1200 × 800, ruído original de média positiva. Em cima: temperatura imposta (sem energia). Embaixo: balanço global de "
       "energia. Cu (fração mássica) em 15, 30, 45, 60 e 75 ms.",
       [("Sem energia", "o crescimento não conserva energia: remover o calor latente de f_s = 0,34 em 75 ms exigiria extrair "
         "calor a ~1450 K/s, e não a 19,84 K/s."),
        ("Com energia", "o calor latente liberado no início aquece o domínio para ~926 K e a frente fica plana junto à base."),
        ("Ressalva", "T fica ~5,6 K acima da liquidus e o sólido não refunde: é de novo o ruído de média positiva agindo como "
         "força motriz. Isso motivou a comparação com ruído de média zero (próxima figura).")], largura=16.5,
       curta="2D com e sem energia (ruído original)")
figura("05_energia", "comp_final.png",
       "2D (300 × 200) e 3D (100 × 100 × 200) com ruído de média zero, com e sem balanço de energia: temperatura, fração sólida, "
       "altura da frente e cortes de Cu em 45 ms.",
       [("Sem energia", "a semente derrete nos dois casos: T fica acima da liquidus até ~55 ms e o modelo não nucleia."),
        ("Com energia", "a fusão inicial absorve calor latente e leva T à liquidus em ~1 ms; a semente sobrevive. Depois ⟨h⟩ cresce "
         "a Ṫ·c_p/L ≈ 0,059 s⁻¹, imposto pela extração de calor, igual no 2D e no 3D."),
        ("2D × 3D", "o 3D fica até ~0,2 K mais super-resfriado entre 10 e 50 ms (hipótese não verificada: curvatura dupla); "
         "em 75 ms os dois convergem em T e em ⟨h⟩.")], largura=16.5, curta="2D × 3D com e sem energia, ruído de média zero")
figura("05_energia", "3d_en_75ms.png",
       "3D com energia, 75 ms: altura da frente (φ = 0,5) vista de cima e em perspectiva (z exagerado).",
       [("Morfologia", "só uma parte da camada inicial sobreviveu à fusão do início; o sólido forma uma placa em cruz sobre a "
         "base, com 1–1,75 µm de altura e superfície rugosa (ruído)."),
        ("Leitura", "com o calor latente contabilizado e o líquido perto da liquidus, 75 ms é pouco tempo para formar "
         "estrutura; o próximo passo seria rodar alguns décimos de segundo.")], largura=15.0, curta="3D com energia, 75 ms")

# ================================================================== 7. 2D binario revisado
h1("7. Código 2D binário revisado: auditoria, aceleração, física e GPU")
par("Para chegar ao escoamento (o 3D com escoamento não cabe no hardware disponível), o 2D binário foi copiado para "
    "casos2D\\escoamento_bin, auditado e acelerado. O original não foi alterado. Ordem definida: (1) algoritmo mais rápido, "
    "(2) escoamento, (3) se der certo, levar ao 3D.")
h2("7.1 Auditoria do 2D original")
tabela(["#", "Onde", "Problema", "Efeito"],
       [["1", "ruído da fase", "ran·AAA·16φ²(1−φ)² com ran ∈ [0,1): média +0,015 por varredura em φ = 0,5; a força "
         "termodinâmica nesse ponto é ~0,006", "o ruído empurra a frente"],
        ["2", "T0 = 922 K", "liquidus do código 920,76 K; o líquido só fica abaixo dela aos ~62 ms", "frente cresce acima da liquidus"],
        ["3", "ajuste = 2", "σ efetivo 0,186 J/m² e M0 também ×2", "Γ dobra"],
        ["4", "Do N = 1,2", "duas atualizações da fase por Δt, mesma orientação", "mobilidade 2× (4× com ajuste)"],
        ["5", "TP fixo no código", "T uniforme, G = 0", "não é o regime direcional do experimento"],
        ["6", "auxiliar", "extremos fixos do trapézio (54,39 e 234,07)", "M0 ~1,5 % menor (desprezível)"],
        ["7", "temperatura, TX, equilíbrio local", "código morto (TX chegava a estourar o array)", "nenhum"]],
       [0.7, 3.0, 8.2, 4.7], "Achados da auditoria do 2D original.")
tabela(["Passo", "φ máximo"], [["1000", "0,126"], ["2000", "1·10⁻⁴"], ["4000", "5·10⁻¹⁴"]], [4.0, 4.0],
       "Teste decisivo: original sem ruído (AAA = 0), 300 × 400, 15 ms. O sólido inicial derrete por completo; com ruído a "
       "frente sobe de 2,8 para 8,9 µm no mesmo intervalo.")
par("Conclusão: o crescimento no 2D original (e nas dendritas do artigo binário) é sustentado pelo ruído de média positiva, "
    "porque o líquido começa acima da liquidus. As correções são mudanças de modelo e foram feitas só nas cópias, com aprovação.")
h2("7.2 Aceleração")
tabela(["Versão", "Tempo (1000 passos, 1200 × 800)", "Ganho", "Comparação com o original"],
       [["original (-O2)", "230 s", "1×", "—"],
        ["etapa A: mesmas contas, mais baratas (-O3)", "169 s", "1,36×", "idêntico nos 7 dígitos"],
        ["etapa B: Jacobi + OpenMP, 1 thread", "130 s", "1,8×", "frente média 2,807 × 2,821 µm (outro ruído)"],
        ["etapa B, 8 threads", "~37 s", "~6×", "igual ao de 1 thread (determinístico)"],
        ["etapa D: GPU FP64 (fis3, 0,2 s)", "5,6 ms/passo", "4,5× sobre 8 threads", "idêntico em todos os dígitos gravados"],
        ["etapa D: GPU, fase em FP32", "2,9 ms/passo", "8,8× sobre 8 threads", "|Δφ| ≈ 3,5·10⁻⁶, sem crescer"]],
       [5.6, 3.6, 2.8, 4.6], "Etapas de aceleração do 2D binário.")
figura("06_binario_2d", "valida_15ms_frente.png",
       "Validação da etapa B (Jacobi + OpenMP) contra o original (Gauss–Seidel), 300 × 400, 15 ms: altura da frente (ponta e "
       "média) e Cu máximo no líquido.",
       [("Ponta", "idêntica até ~8 ms; depois oscila ±0,3 µm (2 células), com ondulações em posições diferentes por causa do "
         "ruído."),
        ("Altura média", "a paralela fica ~2 % abaixo (−0,19 µm em 13,5 ms) e o Cu máximo ~0,05 %mol abaixo. Causa provável: a "
         "atualização no lugar usa vizinhos já avançados e acelera um pouco a frente.")], largura=14.0,
       curta="Validação Jacobi × Gauss–Seidel: frente")
figura("06_binario_2d", "valida_15ms_Cu.png",
       "Mapas de Cu do original e da versão paralela em 4,5 e 10,5 ms.",
       [("Morfologia", "igual: frente plana ondulada e a mesma camada de Cu à frente da interface.")], largura=14.0,
       curta="Validação Jacobi × Gauss–Seidel: Cu")
h2("7.3 Física corrigida (aprovada em 28/11/2026)")
par("A versão source_fis acrescenta, por uma linha opcional do entrada.dat (sem ela, comportamento original): temperatura "
    "congelada T = T0 + G(y − Vt), ruído de média zero, número de varreduras configurável, ajuste = 1, h(φ) quíntico e "
    "referencial móvel. Os runs usam G = 9170 K/m e V = 1,19 mm/s (G e V_L do experimento Al-3Cu-0,5Mg em P = 10 mm).")
tabela(["Run", "Configuração", "Resultado"],
       [["fis1", "frente na liquidus, 30 ms, h cúbico", "frente fica na base (super-resfriamento só ~0,3 K): comportamento físico"],
        ["fis2", "frente em T_L − 3 K, 0,2 s, h cúbico", "líquido instável: \"fase\" φ ≈ 0,3 a ~1,5 mm/s, espuma em vez de dendritas"],
        ["fis3", "igual ao fis2 com h quíntico", "físico: frente plana 2,2 → 11 µm, células a ~100 ms (~9–10 µm), ponta 26 µm em 0,2 s"],
        ["fis4", "igual ao fis3 até 1,0 s", "dendritas colunares com braços; 3 troncos em 180 µm (λ1 ≈ 55–60 µm); ponta 0,53 → 0,73 mm/s"]],
       [1.4, 5.2, 10.0], "Runs com a física corrigida (1200 × 800, 180 × 120 µm).")
figura("06_binario_2d", "fis3_frente.png",
       "fis3 (G = 9170 K/m, V = 1,19 mm/s, ruído de média zero, h quíntico, 0,2 s): ponta e altura média da frente comparadas com "
       "a isoterma liquidus.",
       [("Comportamento físico", "o líquido é estável e a frente sobe plana; a desestabilização em células (~100 ms) vem só do "
         "super-resfriamento constitucional, sem o empurrão do ruído."),
        ("Atraso", "a frente fica muito atrás da isoterma liquidus: o transiente inicial é longo para V = 1,19 mm/s.")],
       largura=11.0, curta="fis3: frente × isoterma")
figura("06_binario_2d", "fis3_Cu.png", "fis3: mapas de Cu em vários tempos.",
       [("Células", "espaçamento inicial ~9–10 µm, a mesma escala das células do 3D ternário.")], largura=16.5,
       curta="fis3: Cu")
figura("06_binario_2d", "fis4_frente.png",
       "fis4 (como fis3, até 1,0 s): ponta (φ = 0,5), altura média e isoterma liquidus, já corrigidas pelo deslocamento do "
       "referencial móvel.",
       [("Cinética", "a ponta chega a 474 µm em 1,0 s; a velocidade sobe de 0,53 mm/s (450 ms) para 0,73 mm/s (1,0 s), ainda "
         "acelerando para V = 1,19 mm/s."),
        ("Não estacionário", "o atraso da ponta em relação à isoterma é ~1,05 mm (~9,6 K) e ainda cresce.")], largura=11.0,
       curta="fis4: frente × isoterma")
figura("06_binario_2d", "fis4_Cu.png",
       "fis4: Cu em 40, 240, 440, 640 e 840 ms (a base de cada janela está indicada no título).",
       [("Morfologia", "frente plana (40 ms) → células finas (240 ms) → dendritas colunares com braços secundários (440 ms em "
         "diante); a competição elimina as menores e restam 3 troncos em 180 µm."),
        ("Comparação com o experimento", "λ1 ≈ 55–60 µm está dentro da faixa experimental (13–128 µm), mas com só 3 troncos o "
         "espaçamento é limitado pela largura do domínio; a estimativa de Hunt/Kurz–Fisher é ~150 µm.")], largura=16.5,
       curta="fis4: dendritas colunares")
figura("06_binario_2d", "valida_gpu_fis3.png",
       "Validação da GPU no fis3 completo (0,2 s, 133 220 passos): ponta, altura média, desvio da altura e espaçamento "
       "dominante na CPU (fis3), na GPU em FP64 (fis3_gpu) e na GPU com a fase em FP32 (fis3_gpu32); mapas de Cu em 200 ms.",
       [("Igualdade", "as três curvas se sobrepõem; a versão FP32 difere em ≤ 0,02 µm na ponta, e os mapas de Cu são iguais "
         "célula a célula."),
        ("Ganho", "3384 s (CPU, 8 threads) → 752 s (GPU FP64) → 383 s (GPU FP32). Na FP32 o soluto (FP64) passa a ser o maior "
         "custo; o fis4 (1 s) cairia de 3,3 h para ~25 min.")], largura=16.5, curta="Validação da GPU (FP64 e FP32)")

# ================================================================== 8. escoamento
h1("8. Escoamento termossolutal e grãos livres")
h2("8.1 Stokes–Brinkman acoplado")
par("Os experimentos (Al-3Cu-5Nb e Al-3Cu-0,5Mg) são de solidificação direcional horizontal: a gravidade é perpendicular ao "
    "crescimento e sempre há convecção. Modelo aprovado: Stokes–Brinkman transiente com Euler implícito, inércia convectiva "
    "desprezada (Re ~ 0,01), amortecimento −νHφ²q/W² na interface (H = 60, W = 1,66 µm), empuxo −[β_TΔT + β_CΔw]g "
    "(β_T = 1,17·10⁻⁴, β_Cu = −0,90 por fração mássica) e advecção conservativa de c_l. Malha MAC, projeção incremental, "
    "gradiente conjugado com multigrid. Testes isolados: fendas térmica e solutal a 0,48 % da solução analítica; "
    "estratificação estável com |q| ~ 10⁻¹⁹.")
figura("07_escoamento", "esc_h100.png",
       "Primeiro run acoplado (esc_h100: fis3 com gravidade horizontal, N = 100): Cu em 200 ms sem e com escoamento (vetores de "
       "q) e conservação do soluto nos dois runs.",
       [("Circulação", "a camada densa rica em Cu acima das células escoa no sentido de g a ~10 µm/s; o líquido leve volta por "
         "cima; entre as células a velocidade é ~100 vezes menor."),
        ("Conservação", "o Cu médio é igual ao do run sem escoamento em 6 dígitos; a deriva de ~1 % é a mesma nos dois e vem do "
         "contorno do campo de fase, não do escoamento."),
        ("Efeito", "pequeno em 0,2 s (ponta +0,08 µm): na cavidade fechada de 180 µm a convecção natural é fraca perante "
         "V = 1,19 mm/s (Pe ≈ 0,5 na escala do domínio). No lingote o escoamento vem da escala macroscópica.")],
       largura=15.0, curta="Escoamento acoplado (esc_h100)")
h2("8.2 Grãos equiaxiais livres (source_flu)")
par("O módulo de grãos acrescenta: nucleação gaussiana (sítios com super-resfriamento crítico sorteado), sementes com perfil "
    "tanh e soluto KKS conservado, fragmentação de braços com pescoço refundido, corpos rígidos (união de grãos que se tocam), "
    "movimento por domínio fictício (empuxo da mistura, β_s = 0,07: o grão afunda) e translação conservativa do grão. Os dois "
    "runs abaixo usam a configuração do fis3 com a gravidade ao longo da frente (domínio girado: crescimento para a direita).")
figura("07_escoamento", "flu_a.png",
       "flu_a: densidade de sítios 10⁹ /m², ΔT_N = 3,5 ± 0,5 K, r0 = 2,5 µm. Em cima: φ em 5, 70, 135 e 200 ms; embaixo: Cu e "
       "velocidade; à direita: afundamento e diâmetro equivalente do grão.",
       [("Nucleação", "só 16 sítios no domínio inteiro (um a cada ~32 µm, liga sem refinador) e só 1 nucleou, antes de 70 ms."),
        ("Grão", "o grão vira uma dendrita equiaxial com braços, chega a ~37 µm de diâmetro em 200 ms, desce ~2,5 µm e depois é "
         "levado de volta pela circulação (uma célula de convecção, até ~29 µm/s)."),
        ("Frente colunar", "à esquerda, a frente avança como células; o grão livre não a bloqueia nesse tempo.")],
       largura=16.5, curta="Grãos livres: flu_a (liga sem refinador)")
figura("07_escoamento", "flu_refin.png",
       "flu_refin (teste A, 01/12/2026): densidade 10¹¹ /m² (liga refinada), ΔT_N = 1,0 ± 0,3 K, r0 = 1,5 µm. Mesmo arranjo da "
       "figura anterior, em 10, 50, 100 e 200 ms.",
       [("Nucleação", "2126 sítios, 38 grãos, todos nos primeiros 10 ms (todo o líquido inicial já está super-resfriado acima "
         "de ~1 K); depois nenhuma nucleação até 200 ms."),
        ("Rede quase regular", "os grãos ficam a ~25 µm uns dos outros. É a assinatura da folga mínima do código: uma semente só "
         "é colocada se não houver sólido nem outro grão num quadrado de meia-largura R0 + 6W ≈ 11,5 µm. Cabem ~40 desses "
         "quadrados no domínio; o número de grãos é fixado pela folga, não pela física."),
        ("Depois", "os grãos crescem de ~7 para 12–18 µm e enriquecem o líquido (Cu de ~2 para 2,7–3 %mol), o que apaga o "
         "super-resfriamento; a frente colunar quase não avança (fica em x ≈ 3 µm): a solidificação virou equiaxial."),
        ("Escoamento", "~13–15 µm/s contornando os grãos; afundamento de 1–5 µm em 200 ms.")], largura=16.5,
       curta="Grãos livres: flu_refin (liga refinada)")
par("Por que não aparecem \"muitos núcleos pequenos\": (1) com 10⁹ /m² há poucos sítios; (2) com G = 9170 K/m e V = 1,19 mm/s o "
    "super-resfriamento à frente das células fica numa camada de ~2D/V ≈ 5 µm, onde a folga do código proíbe sementes, e mais "
    "longe o gradiente aquece o líquido — pelo critério de Hunt o regime é colunar; (3) a convecção de µm/s numa cavidade de "
    "180 µm não fragmenta braços. No lingote, os grãos pequenos vêm de fragmentos arrastados pela convecção macroscópica, de "
    "núcleos da parede fria e de refinador — nenhum deles existe numa caixa fechada de 180 µm.", "Leitura. ")

# ================================================================== 9. onde paramos
h1("9. Onde paramos e próximos passos")
h2("9.1 Estado em 01/12/2026")
for b, t in [
    ("Artigo 2D × 3D (binária). ", "Pronto e editado à mão na pasta de submissão. Pendências: texto dos auxílios dos coautores da "
     "UFF e a frase de IA no padrão Elsevier; legenda da Figura 5(c) cobre um rótulo."),
    ("Ternária. ", "Comparações 2D × 3D dos casos A e B feitas (Capítulo 5). Contorno periódico e topo com composição nominal "
     "implementados e verificados (ramo energia, sem commit dos últimos arquivos). O 3D periódico grande (dir3p) foi abandonado "
     "por estado pastoso espúrio na partida."),
    ("Energia. ", "Implementada no 2D (casoE) e no 3D; comparação 2D × 3D com ruído de média zero concluída (Capítulo 6). Commit "
     "84f9b3e no ramo energia, sem push."),
    ("2D binário. ", "Etapas A (rápido), B (OpenMP), C (física) e D (GPU, FP32) concluídas e validadas; fis4 dá dendritas "
     "colunares fisicamente sustentadas."),
    ("Escoamento. ", "Stokes–Brinkman acoplado e validado; grãos livres implementados (source_flu). Teste A (liga refinada) "
     "rodado hoje: o número de grãos é limitado pela folga da semente."),
    ("Dados. ", "Backup completo em D:\\Backup_phasefield_2026-11-18 (atualizado em 01/12/2026). O disco C: está com pouco espaço "
     "livre (~26 GB); nada foi apagado."),
]:
    item(t, b)
h2("9.2 Decisões pendentes")
for b, t in [
    ("Teste A2 (grãos). ", "Tornar a folga da semente (hoje R0 + 6W) um parâmetro opcional, com padrão igual ao atual, e rodar "
     "com ~1W para permitir nucleação dentro da camada de soluto. Precisa de aprovação (mudança no source_flu)."),
    ("Escoamento macroscópico. ", "Impor no topo ou nas laterais uma velocidade ou cisalhamento vindos da escala do lingote; é o "
     "único caminho realista para fragmentação no 2D."),
    ("Regime CET. ", "G menor ou V maior e domínio mais alto para comparar com o critério de Hunt."),
    ("Ternária com G e V experimentais. ", "Repetir o par 2D × 3D com G ≈ 3294 K/m, ruído de média zero, h quíntico e janela "
     "mais alta ou topo nominal."),
    ("Dados a confirmar. ", "D_l,Nb = 2·10⁻⁹ m²/s (assumido); liquidus aditiva 10–15 K acima do Scheil do TCMP2 depois de "
     "f_s ≈ 0,5; Al3Nb não modelado."),
    ("Repositório. ", "Vários arquivos sem commit nos ramos energia/ternario e nas pastas casos2D; commit e push só quando "
     "pedido."),
    ("Espaço em disco. ", "Depois de conferir o backup: apagar os testes descartáveis do WSL (flu_frag, flu_reg, flu_le, flu_b) "
     "e compactar o ext4.vhdx."),
]:
    item(t, b)
h2("9.3 Ordem de trabalho combinada")
for t in ["(0) Conferir a reposição do líquido no referencial móvel e rodar a ternária 2D/3D com G e V experimentais.",
          "(1) Aceleração do 2D em GPU — feita.",
          "(2) Convecção natural no 2D binário (feita), validação e depois ternária; escoamento forçado depois (atomizador).",
          "(3) Eutético como etapa multifásica separada (ramo eutetico).",
          "(4) 3D com escoamento: opcional, pequeno ou em cluster."]:
    item(t)

# ================================================================== apendices
h1("Apêndice A. Figuras em português e em inglês")
par("Todas as figuras deste documento foram geradas pelos scripts originais, sem alterá-los, pelo gerador "
    "figuras\\gera_figuras.py do repositório. Ele grava cada figura duas vezes: em português em "
    "pf_resultados\\figuras_tese\\<grupo>\\ (usadas aqui) e em inglês em pf_resultados\\figuras_artigos\\<grupo>\\, com o mesmo "
    "nome. A tradução dos textos (títulos, eixos, legendas e ticks) e do separador decimal fica em figuras\\termos.py. As "
    "figuras do Tecplot (run6, Karma) não têm script e foram copiadas como estão.", align=None)
tabela(["Fig.", "Grupo", "Arquivo", "Conteúdo"],
       [[str(n), g, a, c] for n, g, a, c in LISTA], [1.1, 3.6, 5.2, 6.7], "Figuras do documento.")
h1("Apêndice B. Onde estão os dados e os scripts")
tabela(["O quê", "Onde"],
       [["Runs 3D binários (run6, 6b, 6c)", "WSL Ubuntu: ~/pf3d_default, _b, _c"],
        ["Runs ternários 3D e fatias", "WSL: ~/pf_ter (dir_3d_c*, dir_slab*, dend5_3d*)"],
        ["Runs ternários 2D", "WSL: ~/pf_t2d (t2d_dir_c*, dend5_2d*)"],
        ["Energia", "WSL: ~/pf_en (tau2d, comp, d2_*); cópias em pf_resultados\\energia"],
        ["2D binário revisado, escoamento, grãos", "WSL: ~/pf_esc_bin (val_*, fis*, esc_*, flu_*)"],
        ["Caches das figuras 3D", "pf_resultados\\artigo2d3d\\data, pf_resultados\\ternario\\artigo\\data*"],
        ["Artigo 2D × 3D", "pf_resultados\\artigo2d3d (build_article.py); submissão em OneDrive\\Documentos\\Paper Nucleation"],
        ["Relatório ternário anterior", "pf_resultados\\ternario\\artigo\\Comparacao_2D_3D_ternario.docx"],
        ["Backup", "D:\\Backup_phasefield_2026-11-18 (pf_resultados, repositório, home do WSL)"],
        ["Este documento", "pf_resultados\\relatorio_tese (gerado por figuras\\build_relatorio_geral.py)"]],
       [6.0, 10.6], "Localização dos dados.")

doc.save(OUT)
print(OUT, "figuras:", nfig[0], "tabelas:", ntab[0])
