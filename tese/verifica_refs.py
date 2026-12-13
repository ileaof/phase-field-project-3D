# -*- coding: utf-8 -*-
"""Confere cada referencia candidata no Crossref e grava so as confirmadas (refs_verificadas.json) com os metadados da base.
Criterio: as palavras do titulo devolvido estao (>= 85 %) na consulta, e o sobrenome do 1o autor aparece na consulta
(para entradas com DOI, a consulta e o titulo esperado; o autor nao e exigido).
Uso: python verifica_refs.py"""
import json, re, sys, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from refs_candidatas import C

UA = {"User-Agent": "thesis-reference-check/1.0 (python urllib)"}
OUT = Path(__file__).parent / "refs_verificadas.json"


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"<[^>]+>", " ", s)
    return re.findall(r"[a-z0-9]+", s)


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            if "404" in str(e):
                return None
            time.sleep(2 + 3 * k)
    return None


def confere(item, consulta, com_doi):
    tit = (item.get("title") or [""])[0]
    tw = [w for w in norm(tit) if len(w) > 2]
    qw = set(norm(consulta))
    if not tw:
        return 0.0, tit
    rec = sum(w in qw for w in tw) / len(tw)
    if not com_doi:
        fam = norm((item.get("author") or [{}])[0].get("family", ""))
        if fam and not all(f in qw for f in fam):
            rec *= 0.5
    return rec, tit


ok, falhas = {}, []
for chave, doi, q in C:
    item = None
    if doi:
        r = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        item = r and r.get("message")
        score, tit = confere(item, q, True) if item else (0, "")
        if score < 0.85:
            item = None
    if item is None:
        r = get("https://api.crossref.org/works?rows=5&query.bibliographic=" + urllib.parse.quote(q))
        best = (0, None, "")
        for it in (r or {}).get("message", {}).get("items", []):
            s, t = confere(it, q, False)
            if s > best[0]:
                best = (s, it, t)
        score, item, tit = best
    if item is not None and score >= 0.85:
        a = [{"family": x.get("family", ""), "given": x.get("given", "")} for x in item.get("author", []) if x.get("family")]
        yr = (item.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok[chave] = {"doi": item.get("DOI"), "title": (item.get("title") or [""])[0], "authors": a, "year": yr,
                     "container": (item.get("container-title") or [""])[0], "volume": item.get("volume", ""),
                     "issue": item.get("issue", ""), "page": item.get("page", "") or item.get("article-number", ""),
                     "type": item.get("type", ""), "publisher": item.get("publisher", ""), "score": round(score, 2)}
        print(f"OK   {chave:18s} {score:.2f} {yr} {ok[chave]['title'][:70]}", flush=True)
    else:
        falhas.append(chave)
        print(f"FALHA {chave:18s} {score:.2f} {tit[:70]}", flush=True)
    time.sleep(0.3)

OUT.write_text(json.dumps(ok, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\nconfirmadas: {len(ok)} de {len(C)}; falhas: {falhas}")
