# -*- coding: utf-8 -*-
"""Gera cada figura em portugues (tese) e em ingles (artigos) sem alterar os scripts originais.

Como funciona: Figure.savefig e substituido por uma versao que, para cada idioma,
  1. troca o texto de todos os objetos Text da figura (titulos, eixos, legendas, anotacoes, colorbars)
     pela traducao da tabela TERMOS (frases inteiras primeiro, depois termos menores);
  2. troca o separador decimal (pt: 7,5 ; en: 7.5) nos textos e nos rotulos dos ticks;
  3. grava em <saida_pt>/<grupo>/<nome> e <saida_en>/<grupo>/<nome>.
O caminho pedido pelo script e ignorado: os arquivos originais nao sao sobrescritos.
Os rotulos de ticks passam pela traducao em Formatter.format_ticks.

Com IDIOMA_LOG=<arquivo>, grava (grupo, nome, texto original, pt, en) de cada texto, para revisar o que
ficou sem traducao.
"""
import os, re, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.figure as _mfig
import matplotlib.text as _mtext
import matplotlib.ticker as _mtick
from termos import TERMOS   # lista de pares (pt, en)

_LETRA = "A-Za-zÀ-ÖØ-öø-ÿµ"


def _compila(pares):
    pares = sorted(pares, key=lambda p: -len(p[0]))
    out = []
    for a, b in pares:
        pre = r"(?<![%s])" % _LETRA if re.match("[%s]" % _LETRA, a[0]) else ""
        pos = r"(?![%s])" % _LETRA if re.match("[%s]" % _LETRA, a[-1]) else ""
        out.append((re.compile(pre + re.escape(a) + pos, re.IGNORECASE), b))
    return out


_PT2EN = _compila([(p, e) for p, e in TERMOS if p and e and p != e])
_EN2PT = _compila([(e, p) for p, e in TERMOS if p and e and p != e])


def _caso(modelo, novo):
    # mantem a caixa da primeira letra do trecho original
    # so capitaliza se o original comeca com uma palavra capitalizada ("Temperatura"), nao com um simbolo ("T imposta")
    if modelo[:1].isupper() and modelo[1:2].islower() and novo[:1].islower():
        return novo[:1].upper() + novo[1:]
    if modelo[:1].islower() and novo[:1].isupper() and not modelo[:2].isupper() and not novo[:2].isupper():
        return novo[:1].lower() + novo[1:]
    return novo


def _aplica(s, regras):
    for rx, novo in regras:
        s = rx.sub(lambda m, n=novo: _caso(m.group(0), n), s)
    return s


def traduz(s, lang):
    if not s or lang is None:
        return s
    if lang == "en":
        s = _aplica(s, _PT2EN)
        s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    else:
        s = _aplica(s, _EN2PT)
        s = re.sub(r"(?<=\d)\.(?=\d)", ",", s)
    return s


# ----------------------------------------------------------------------------------------------
_estado = {"lang": None, "grupo": "geral", "out": {}, "log": None, "gravados": []}

_orig_format_ticks = _mtick.Formatter.format_ticks


def _format_ticks(self, values):
    r = _orig_format_ticks(self, values)
    lang = _estado["lang"]
    if not lang:
        return r
    log = _estado["log"]
    if log and lang == "pt":
        with open(log, "a", encoding="utf-8") as fh:
            for x in r:
                if re.search("[%s]{2}" % _LETRA, x):
                    fh.write(json.dumps({"grupo": _estado["grupo"], "fig": "(tick)", "orig": x,
                                         "pt": traduz(x, "pt"), "en": traduz(x, "en")}, ensure_ascii=False) + "\n")
    return [traduz(x, lang) for x in r]


_orig_savefig = _mfig.Figure.savefig


def _savefig(self, fname, *a, **k):
    nome = os.path.basename(str(fname))
    textos = [t for t in self.findobj(_mtext.Text) if t.get_text()]
    orig = {t: t.get_text() for t in textos}
    log = _estado["log"]
    for lang in ("pt", "en"):
        _estado["lang"] = lang
        for t, s in orig.items():
            t.set_text(traduz(s, lang))
        d = os.path.join(_estado["out"][lang], _estado["grupo"])
        os.makedirs(d, exist_ok=True)
        dest = os.path.join(d, nome)
        _orig_savefig(self, dest, *a, **k)
        _estado["gravados"].append(dest)
    _estado["lang"] = None
    if log:
        with open(log, "a", encoding="utf-8") as fh:
            vistos = set()
            for t, s in orig.items():
                if s in vistos:
                    continue
                vistos.add(s)
                fh.write(json.dumps({"grupo": _estado["grupo"], "fig": nome, "orig": s,
                                     "pt": traduz(s, "pt"), "en": traduz(s, "en")}, ensure_ascii=False) + "\n")
    for t, s in orig.items():
        t.set_text(s)


def instala(out_pt, out_en, log=None):
    _estado["out"] = {"pt": out_pt, "en": out_en}
    _estado["log"] = log
    _mtick.Formatter.format_ticks = _format_ticks
    _mfig.Figure.savefig = _savefig


def grupo(g):
    _estado["grupo"] = g


def gravados():
    return _estado["gravados"]
