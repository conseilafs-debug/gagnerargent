#!/usr/bin/env python3
# Contrôle du site généré : liens internes, ancres, titres, descriptions, H1, JSON-LD, mots.
import os, re, json, sys, glob
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pages = {}
for f in glob.glob(ROOT + "/**/*.html", recursive=True):
    rel = os.path.relpath(f, ROOT)
    if rel.startswith("tools"): continue
    url = "/" + rel[:-10] if rel.endswith("index.html") else "/" + rel
    url = url if url.endswith("/") or url.endswith(".html") else url + "/"
    if rel == "index.html": url = "/"
    pages[url] = open(f, encoding="utf-8").read()
ids = {u: set(re.findall(r'\sid="([^"]+)"', h)) for u, h in pages.items()}
err, warn = [], []
titles, descs = {}, {}
for u, h in pages.items():
    t = re.search(r"<title>(.*?)</title>", h, re.S).group(1)
    d = re.search(r'<meta name="description" content="(.*?)"', h).group(1)
    titles.setdefault(t, []).append(u); descs.setdefault(d, []).append(u)
    if len(d) > 165: warn.append("description longue (%d) %s" % (len(d), u))
    if len(t) > 70: warn.append("titre long (%d) %s" % (len(t), u))
    n1 = len(re.findall(r"<h1[ >]", h))
    if n1 != 1: err.append("H1 x%d : %s" % (n1, u))
    for need in ('rel="canonical"', 'property="og:title"', 'name="robots"', 'lang="fr"'):
        if need not in h: err.append("manque %s : %s" % (need, u))
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: json.loads(m)
        except Exception as e: err.append("JSON-LD invalide %s %s" % (u, e))
    dup = [i for i in re.findall(r'\sid="([^"]+)"', h)]
    for i in set(dup):
        if dup.count(i) > 1: err.append("id dupliqué %s : %s" % (i, u))
    for href in re.findall(r'href="([^"#?]*)(#[^"]*)?"', h):
        p, a = href
        if not p or p.startswith(("http", "mailto:")): continue
        if p not in pages and not os.path.exists(ROOT + p):
            err.append("lien cassé %s -> %s" % (u, p)); continue
        if a and p in ids and a[1:] not in ids[p]:
            err.append("ancre cassée %s -> %s%s" % (u, p, a))
    for src in re.findall(r'src="(/[^"?]+)', h):
        if not os.path.exists(ROOT + src): err.append("ressource manquante %s -> %s" % (u, src))
for t, us in titles.items():
    if len(us) > 1: err.append("titre dupliqué : %s %s" % (t, us))
for d, us in descs.items():
    if len(us) > 1: err.append("description dupliquée : %s" % us)
print("Pages :", len(pages))
arts = [u for u in pages if u.startswith("/articles/")]
for u in sorted(arts):
    h = pages[u]
    main = re.search(r'<div class="art-main">(.*?)</aside>\s*</div></div>', h, re.S)
    body = re.sub(r"<[^>]+>", " ", h.split('class="art-main"')[1].split('<aside class="art-side"')[0])
    words = len(re.findall(r"\w+", body))
    inl = len(re.findall(r'href="/(?:articles|50-facons|quelle|categories|budget|temps|methodes)[^"]*"', h.split('class="art-main"')[1].split('<aside class="art-side"')[0]))
    h2 = len(re.findall(r"<h2", h)); h3 = len(re.findall(r"<h3", h))
    print("%-62s %5d mots  h2=%d h3=%d liens=%d faq=%s" % (u, words, h2, h3, inl, "oui" if 'id="faq"' in h else "NON"))
    if words < 650: warn.append("article court %s (%d)" % (u, words))
    if inl < 5: warn.append("peu de liens internes %s (%d)" % (u, inl))
for w in warn: print("AVERT :", w)
for e in err: print("ERREUR :", e)
print("Erreurs :", len(err), " Avertissements :", len(warn))
sys.exit(1 if err else 0)
