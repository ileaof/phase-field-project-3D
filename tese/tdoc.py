# -*- coding: utf-8 -*-
"""Base do documento da tese (UFPA/ABNT): estilos, numeracao por capitulo, equacoes OMML, citacoes autor-data e
referencias NBR 6023 a partir de refs_verificadas.json (metadados do Crossref).

Marcacoes no texto:
  [@a; @b]   citacao entre parenteses (AUTOR, ano; AUTOR et al., ano)
  [!a]       citacao narrativa: Autor (ano), Autor e Autor (ano), Autor et al. (ano)
  {fig:x} {tab:x} {eq:x} {cap:x}   numero do elemento (4.2) -- resolvido em duas passadas
  *texto*    italico;   _{..} subscrito;   ^{..} sobrescrito
"""
import html, json, re, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.path.insert(0, r"C:\Users\ileao\pf_resultados\artigo2d3d")
from omml import latex_to_omml  # noqa: E402

AQUI = Path(__file__).parent
REFS = json.loads((AQUI / "refs_verificadas.json").read_text(encoding="utf-8"))
ROMANOS = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
FONTE = "Times New Roman"


# ============================================================== referencias (ABNT)
def _limpa(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(s or ""))).strip()


def _iniciais(given):
    partes = []
    for p in re.split(r"\s+", given.strip()):
        if not p:
            continue
        sub = [s for s in p.split("-") if s]
        partes.append("-".join(s[0].upper() + "." for s in sub))
    return " ".join(partes)


def _sobrenomes(r):
    return [_limpa(a["family"]) for a in r["authors"]] or ["[S. a.]"]


def _rotulos():
    """Sufixo a/b para mesmo rotulo de autoria e mesmo ano (ABNT 10520)."""
    base = {}
    for k, r in REFS.items():
        f = _sobrenomes(r)
        rot = f[0] if len(f) == 1 else (f"{f[0]}; {f[1]}" if len(f) == 2 else
                                        (f"{f[0]}; {f[1]}; {f[2]}" if len(f) == 3 else f"{f[0]} et al."))
        base.setdefault((rot.upper(), r["year"]), []).append(k)
    suf = {}
    for (_, _), ks in base.items():
        if len(ks) > 1:
            for i, k in enumerate(sorted(ks, key=lambda k: _limpa(REFS[k]["title"]))):
                suf[k] = "abcdefgh"[i]
    return suf


SUF = _rotulos()
CITADAS = []


def ano(k):
    return f"{REFS[k]['year']}{SUF.get(k, '')}"


def cit_par(k):
    f = [s.upper() for s in _sobrenomes(REFS[k])]
    if len(f) <= 3:
        return f"{'; '.join(f)}, {ano(k)}"
    return f"{f[0]} et al., {ano(k)}"


def cit_nar(k):
    f = _sobrenomes(REFS[k])
    if len(f) == 1:
        a = f[0]
    elif len(f) == 2:
        a = f"{f[0]} e {f[1]}"
    elif len(f) == 3:
        a = f"{f[0]}, {f[1]} e {f[2]}"
    else:
        a = f"{f[0]} et al."
    return f"{a} ({ano(k)})"


def ref_abnt(k):
    """Devolve lista de (texto, negrito) da referencia NBR 6023:2018."""
    r = REFS[k]
    aut = "; ".join(f"{_limpa(a['family']).upper()}, {_iniciais(_limpa(a['given']))}".rstrip(", ")
                    for a in r["authors"]) or "[S. a.]"
    aut = aut.rstrip(".")
    tit = _limpa(r["title"]).rstrip(".")
    cont = _limpa(r["container"])
    pg = r["page"] or ""
    pg = f"p. {pg}" if "-" in pg else (pg if pg else "")
    doi = f" DOI: https://doi.org/{r['doi']}." if r.get("doi") else ""
    if r["type"] == "proceedings-article":
        resto = [f"In: {cont}. ", ""]
        tail = f"[S. l.]: {_limpa(r['publisher'])}, {r['year']}." + (f" {pg}." if pg else "") + doi
        return [(f"{aut}. {tit}. In: ", False), (cont, True), (". " + tail, False)]
    if r["type"] in ("book", "monograph"):
        return [(f"{aut}. ", False), (tit, True), (f". [S. l.]: {_limpa(r['publisher'])}, {r['year']}.{doi}", False)]
    partes = []
    if r["volume"]:
        partes.append(f"v. {r['volume']}")
    if r["issue"]:
        partes.append(f"n. {r['issue']}")
    if pg:
        partes.append(pg)
    partes.append(str(r["year"]))
    return [(f"{aut}. {tit}. ", False), (cont, True), (", " + ", ".join(partes) + "." + doi, False)]


def ordem_ref(k):
    a = REFS[k]["authors"]
    return (_limpa(a[0]["family"]).upper() if a else "", str(REFS[k]["year"]), _limpa(REFS[k]["title"]))


# ============================================================== documento
class Tese:
    def __init__(self, dry):
        self.dry = dry
        self.cap = 0
        self.cnt = {"fig": 0, "tab": 0, "eq": 0}
        self.lab = {}           # rotulo -> numero (preenchido na 1a passada)
        self.doc = None if dry else self._novo()

    # ---------------------------------------------------------- estilos
    def _novo(self):
        d = Document()
        s = d.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.left_margin = s.top_margin = Cm(3.0)
        s.right_margin = s.bottom_margin = Cm(2.0)
        n = d.styles["Normal"]
        n.font.name = FONTE; n.font.size = Pt(12)
        n.element.rPr.rFonts.set(qn("w:eastAsia"), FONTE)
        pf = n.paragraph_format; pf.line_spacing = 1.5; pf.space_after = Pt(0); pf.space_before = Pt(0)
        for nome, tam, antes, depois in (("Heading 1", 12, 0, 18), ("Heading 2", 12, 12, 6), ("Heading 3", 12, 12, 6)):
            st = d.styles[nome]
            st.font.name = FONTE; st.font.size = Pt(tam); st.font.bold = True; st.font.italic = False
            st.font.color.rgb = RGBColor(0, 0, 0)
            rpr = st.element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); rpr.append(rf)
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(a), FONTE)
            for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):   # a fonte do tema sobrepunha a Times
                rf.attrib.pop(qn("w:" + a), None)
            p = st.paragraph_format
            p.space_before = Pt(antes); p.space_after = Pt(depois); p.keep_with_next = True; p.line_spacing = 1.5
            if nome == "Heading 1":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for nome in ("Legenda Figura", "Legenda Tabela"):
            st = d.styles.add_style(nome, 1)
            st.base_style = d.styles["Normal"]
            st.font.size = Pt(10)
            st.paragraph_format.line_spacing = 1.0
            st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return d

    # ---------------------------------------------------------- texto
    def resolve(self, txt):
        def lab(m):
            k = m.group(0)[1:-1]
            if k not in self.lab:
                if self.dry:
                    return "?"
                raise KeyError("rotulo sem destino: " + k)
            return self.lab[k]
        txt = re.sub(r"\{(fig|tab|eq|cap|sec):[A-Za-z0-9_\-]+\}", lab, txt)

        def par(m):
            ks = [x.strip().lstrip("@") for x in m.group(1).split(";")]
            for k in ks:
                if k not in REFS:
                    raise KeyError("referencia inexistente: " + k)
                CITADAS.append(k)
            return "(" + "; ".join(cit_par(k) for k in ks) + ")"
        txt = re.sub(r"\[(@[^\]]+)\]", par, txt)

        def nar(m):
            k = m.group(1)
            if k not in REFS:
                raise KeyError("referencia inexistente: " + k)
            CITADAS.append(k)
            return cit_nar(k)
        return re.sub(r"\[!([A-Za-z0-9_]+)\]", nar, txt)

    def runs(self, p, txt, size=None, bold=False, italic=False):
        txt = self.resolve(txt)
        for tok in re.split(r"(\*[^*]+\*|_\{[^}]*\}|\^\{[^}]*\})", txt):
            if not tok:
                continue
            r = None
            if tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                r = p.add_run(tok[1:-1]); r.italic = True
            elif tok.startswith("_{"):
                r = p.add_run(tok[2:-1]); r.font.subscript = True
            elif tok.startswith("^{"):
                r = p.add_run(tok[2:-1]); r.font.superscript = True
            else:
                r = p.add_run(tok)
            if italic:
                r.italic = True
            if bold:
                r.bold = True
            if size:
                r.font.size = Pt(size)
        return p

    def p(self, txt, recuo=True, align="j", size=None, bold=False, italic=False, antes=0, depois=0, esp=None):
        if self.dry:
            self.resolve(txt); return
        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.first_line_indent = Cm(1.25) if recuo else None
        pf.alignment = {"j": WD_ALIGN_PARAGRAPH.JUSTIFY, "c": WD_ALIGN_PARAGRAPH.CENTER,
                        "e": WD_ALIGN_PARAGRAPH.LEFT, "d": WD_ALIGN_PARAGRAPH.RIGHT}[align]
        pf.space_before = Pt(antes); pf.space_after = Pt(depois)
        if esp:
            pf.line_spacing = esp
        self.runs(par, txt, size=size, bold=bold, italic=italic)
        return par

    def item(self, txt, rotulo=None):
        if self.dry:
            self.resolve(txt); return
        par = self.doc.add_paragraph(style="List Bullet")
        par.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for r in par.style.font, :
            pass
        if rotulo:
            self.runs(par, rotulo, bold=True)
        self.runs(par, txt)

    def quebra(self):
        if not self.dry:
            self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---------------------------------------------------------- titulos
    def capitulo(self, titulo, rotulo=None):
        self.cap += 1
        self.cnt = {"fig": 0, "tab": 0, "eq": 0}
        self.sec = 0
        if rotulo:
            self.lab["cap:" + rotulo] = ROMANOS[self.cap]
        if self.dry:
            return
        h = self.doc.add_heading(f"CAPÍTULO {ROMANOS[self.cap]} – {titulo.upper()}", level=1)
        h.paragraph_format.page_break_before = self.cap > 1

    def titulo_nao_numerado(self, titulo, nova_pagina=True, sumario=True):
        if self.dry:
            return
        if sumario:
            h = self.doc.add_heading(titulo.upper(), level=1)
        else:
            h = self.doc.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = h.add_run(titulo.upper()); r.bold = True
            h.paragraph_format.space_after = Pt(18); h.paragraph_format.first_line_indent = None
        h.paragraph_format.page_break_before = nova_pagina

    def secao(self, titulo, rotulo=None):
        self.sec += 1; self.sub = 0
        num = f"{self.cap}.{self.sec}"
        if rotulo:
            self.lab["sec:" + rotulo] = num
        if not self.dry:
            self.doc.add_heading(f"{num} {titulo}", level=2)

    def subsecao(self, titulo):
        self.sub += 1
        if not self.dry:
            self.doc.add_heading(f"{self.cap}.{self.sec}.{self.sub} {titulo}", level=3)

    # ---------------------------------------------------------- equacoes
    def eq(self, tex, rotulo=None):
        self.cnt["eq"] += 1
        num = f"{self.cap}.{self.cnt['eq']}"
        if rotulo:
            self.lab["eq:" + rotulo] = num
        if self.dry:
            return
        tex = tex.replace(r"\qquad", r"\ \ \ \ \ ").replace(r"\quad", r"\ \ ")
        tb = self.doc.add_table(rows=1, cols=2)
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        b = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "nil"); b.append(e)
        tb._tbl.tblPr.append(b)
        c0, c1 = tb.rows[0].cells
        c0.width, c1.width = Cm(14.5), Cm(1.5)
        for c in (c0, c1):
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            pf = c.paragraphs[0].paragraph_format
            pf.space_before, pf.space_after, pf.line_spacing = Pt(4), Pt(4), 1.0
            pf.first_line_indent = None
        para = OxmlElement("m:oMathPara")
        ppr = OxmlElement("m:oMathParaPr"); jc = OxmlElement("m:jc"); jc.set(qn("m:val"), "center")
        ppr.append(jc); para.append(ppr); para.append(latex_to_omml(tex))
        c0.paragraphs[0]._p.append(para)
        c1.paragraphs[0].add_run(f"({num})")
        c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # ---------------------------------------------------------- figuras e tabelas
    def fig(self, png, legenda, rotulo=None, largura=15.5, fonte="Fonte: o autor."):
        self.cnt["fig"] += 1
        num = f"{self.cap}.{self.cnt['fig']}"
        if rotulo:
            self.lab["fig:" + rotulo] = num
        if self.dry:
            self.resolve(legenda); return
        cap = self.doc.add_paragraph(style="Legenda Figura")
        cap.paragraph_format.keep_with_next = True; cap.paragraph_format.space_before = Pt(6)
        r = cap.add_run(f"Figura {num} – "); r.bold = True
        self.runs(cap, legenda)
        pic = self.doc.add_paragraph(); pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.keep_with_next = True; pic.paragraph_format.first_line_indent = None
        if Path(png).exists():
            pic.add_run().add_picture(str(png), width=Cm(largura))
        else:
            rr = pic.add_run(f"[FIGURA NÃO ENCONTRADA: {png}]"); rr.font.color.rgb = RGBColor(0xC0, 0, 0)
        f = self.doc.add_paragraph(); f.paragraph_format.space_after = Pt(12)
        rr = f.add_run(fonte); rr.font.size = Pt(10)

    def tab(self, cab, linhas, larg, legenda, rotulo=None, fonte="Fonte: o autor.", size=10):
        semnum = self.cap == 0          # tabelas pre-textuais (siglas, simbolos): sem numero nem legenda
        if not semnum:
            self.cnt["tab"] += 1
        num = f"{self.cap}.{self.cnt['tab']}"
        if rotulo:
            self.lab["tab:" + rotulo] = num
        if self.dry:
            self.resolve(legenda)
            for ln in linhas:
                for v in ln:
                    self.resolve(str(v))
            return
        if not semnum:
            cap = self.doc.add_paragraph(style="Legenda Tabela")
            cap.paragraph_format.keep_with_next = True; cap.paragraph_format.space_before = Pt(6)
            cap.paragraph_format.space_after = Pt(3)
            r = cap.add_run(f"Tabela {num} – "); r.bold = True
            self.runs(cap, legenda)
        t = self.doc.add_table(rows=1, cols=len(cab)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(cab):
            c = t.rows[0].cells[i]; c.text = ""
            pp = c.paragraphs[0]; pp.paragraph_format.first_line_indent = None; pp.paragraph_format.line_spacing = 1.0
            self.runs(pp, h, size=size, bold=True)
            sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "E7E6E6")
            c._tc.get_or_add_tcPr().append(sh)
        for ln in linhas:
            cells = t.add_row().cells
            for i, v in enumerate(ln):
                cells[i].text = ""
                pp = cells[i].paragraphs[0]; pp.paragraph_format.first_line_indent = None; pp.paragraph_format.line_spacing = 1.0
                self.runs(pp, str(v), size=size)
        for k, row in enumerate(t.rows):
            trpr = row._tr.get_or_add_trPr()
            trpr.append(OxmlElement("w:cantSplit"))
            if k == 0:
                trpr.append(OxmlElement("w:tblHeader"))
            for i, w in enumerate(larg):
                row.cells[i].width = Cm(w)
        f = self.doc.add_paragraph(); f.paragraph_format.space_after = Pt(12); f.paragraph_format.space_before = Pt(3)
        rr = f.add_run(fonte); rr.font.size = Pt(10)

    # ---------------------------------------------------------- campos (sumario, listas, paginas)
    def campo(self, instr, aviso):
        if self.dry:
            return
        par = self.doc.add_paragraph(); par.paragraph_format.first_line_indent = None
        r = par.add_run()
        f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
        it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
        f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t"); t.text = aviso
        f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
        for e in (f1, it, f2, t, f3):
            r._r.append(e)

    def numera_paginas(self, secao, formato):
        """Rodape centralizado com o numero; formato 'lowerRoman' ou 'decimal' (reinicia em 1)."""
        pg = OxmlElement("w:pgNumType"); pg.set(qn("w:fmt"), formato); pg.set(qn("w:start"), "1")
        secao._sectPr.append(pg)
        secao.footer.is_linked_to_previous = False
        fp = secao.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for x in list(fp.runs):
            x._r.getparent().remove(x._r)
        r = fp.add_run()
        for tag, val in (("begin", None), ("instr", "PAGE"), ("separate", None), ("end", None)):
            if tag == "instr":
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = val
            else:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
            r._r.append(e)
        r.font.size = Pt(10)

    def nova_secao_doc(self):
        if self.dry:
            return None
        return self.doc.add_section(WD_SECTION.NEW_PAGE)
