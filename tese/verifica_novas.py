# -*- coding: utf-8 -*-
"""Confere no Crossref so as candidatas que ainda nao estao em refs_verificadas.json (mesmo criterio de verifica_refs.py)
e acrescenta as confirmadas, sem tocar nas ja verificadas. Uso: python verifica_novas.py"""
import json, sys, time, urllib.parse
from pathlib import Path
AQUI = Path(__file__).parent
src = (AQUI / "verifica_refs.py").read_text(encoding="utf-8").split("ok, falhas = {}, []")[0]
exec(src)
ok = json.loads(OUT.read_text(encoding="utf-8")); falhas = []
for chave, doi, q in C:
    if chave in ok:
        continue
    item = None; score = 0; tit = ""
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
print(f"\nconfirmadas: {len(ok)}; falhas: {falhas}")
