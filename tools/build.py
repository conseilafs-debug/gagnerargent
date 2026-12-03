#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Générateur du site GagnerPlus (HTML statique).
Usage : python3 tools/build.py [URL_DU_SITE]
Exemple : python3 tools/build.py https://mon-domaine.fr
Aucune dépendance externe (Pillow facultatif pour l'image de partage)."""
import sys, os, json, math, re, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "content"))
if len(sys.argv) > 1:
    os.environ["SITE_URL"] = sys.argv[1]

import lib
from lib import *
import methods as MD
import pages_extra as PX
import articles_a, articles_b, articles_c
ARTICLES = articles_a.ARTICLES
METHODS = MD.load()
MBY = {m["id"]: m for m in METHODS}
ABY = {a["slug"]: a for a in ARTICLES}
assert len(ARTICLES) == 20, len(ARTICLES)
SITE, EMAIL = CFG["SITE_NAME"], CFG["EMAIL"]

CATNAME = {c["slug"]: c["name"] for c in PX.CATS}
CATNAME["methodes-a-eviter"] = "Méthodes à éviter"
def cat_url(s): return "/methodes-a-eviter/" if s == "methodes-a-eviter" else "/categories/%s/" % s

# ---------- Routes ----------
R = lib.ROUTES
R.update({"pillar": "/50-facons/", "quiz": "/quelle-methode/", "eviter": "/methodes-a-eviter/", "ressources": "/ressources/",
          "newsletter": "/newsletter/", "a-propos": "/a-propos/", "contact": "/contact/", "mentions-legales": "/mentions-legales/",
          "politique-confidentialite": "/politique-confidentialite/", "cookies": "/cookies/"})
for a in ARTICLES: R[a["slug"]] = "/articles/%s/" % a["slug"]
for c in PX.CATS: R["cat-" + c["slug"]] = "/categories/%s/" % c["slug"]
for b in PX.BUDGETS: R["budget-" + b["slug"]] = "/budget/%s/" % b["slug"]
for t in PX.TIMES: R["temps-" + t["slug"]] = "/temps/%s/" % t["slug"]

# ---------- Données JS ----------
def write_methods_js():
    keep = ("id", "name", "fam", "mode", "costMin", "costTxt", "diff", "hrs", "tier", "skills", "learn", "solo", "home", "art", "desc")
    data = [{k: m[k] for k in keep} for m in METHODS]
    with open(os.path.join(ROOT, "assets/js/methods-data.js"), "w", encoding="utf-8") as f:
        f.write("/* Généré par tools/build.py — ne pas modifier à la main */\nwindow.GP_METHODS=%s;\nwindow.GP_SKILLS=%s;\n" % (
            json.dumps(data, ensure_ascii=False, separators=(",", ":")), json.dumps(MD.SKILLS, ensure_ascii=False, separators=(",", ":"))))

# ---------- Composants ----------
def minutes(md): return max(2, math.ceil(len(re.findall(r"\w+", md)) / 200))

def card_art(slug):
    a = ABY[slug]
    return ('<a class="card" href="%s"><span class="chip">%s</span><h3>%s</h3><p>%s</p><span class="more">Lire l\'article →</span></a>'
            % (R[slug], esc(CATNAME[a["cat"]]), esc(a["h1"]), esc(a["desc"])))

def cards(slugs, cols="g3"):
    return '<div class="grid %s">%s</div>' % (cols, "".join(card_art(s) for s in slugs))

def mtable(ms, limit=None):
    if limit: ms = ms[:limit]
    rows = "".join('<tr><td><a href="/50-facons/#%s">%s</a></td><td>%s</td><td>environ %d h</td><td>%s</td></tr>' % (
        m["id"], esc(m["name"]), esc(m["costTxt"]), m["hrs"], esc(MD.TIER[m["tier"]])) for m in ms)
    return ('<div class="tbl" role="region" aria-label="Tableau défilant" tabindex="0"><table><thead><tr><th scope="col">Méthode</th>'
            '<th scope="col">Coût de départ (estimation)</th><th scope="col">Temps conseillé / semaine</th><th scope="col">Potentiel indicatif</th></tr></thead><tbody>%s</tbody></table></div>' % rows)

def ideas_macro():
    out = []
    for fk, fname in MD.FAMILIES.items():
        ms = [m for m in METHODS if m["fam"] == fk]
        out.append("<h3>%s</h3><ul>%s</ul>" % (esc(fname), "".join(
            '<li><a href="/50-facons/#%s">%s</a> <span class="meta">— %s</span></li>' % (m["id"], esc(m["name"]), esc(m["costTxt"])) for m in ms)))
    return "\n".join(out)

def cc_button(): return '<p><button type="button" class="btn btn-pri" data-cc-open>Gérer mes cookies</button></p>'
MACROS = {"ideas": ideas_macro, "cc-button": cc_button}

def sub(t): return t.replace("{SITE}", SITE).replace("{EMAIL}", EMAIL).replace("{DATE_FR}", CFG["DATE_FR"])

def page_head(h1, lead=None, bc=None):
    return '%s<div class="page-h"><h1>%s</h1>%s</div>' % (breadcrumb_html(bc) if bc else "", esc(h1), '<p class="lead">%s</p>' % esc(lead) if lead else "")

def simple_page(path, title, desc, h1, md, bc, lead=None, extra_after="", noindex=False, show_disc=False, scripts=()):
    html, _ = parse(sub(md), MACROS)
    body = '<div class="wrap">%s<div class="prose">%s%s</div>%s</div>' % (page_head(h1, lead, bc), html, disclaimer() if show_disc else "", extra_after)
    page(path, title, desc, body, bc=bc, noindex=noindex, scripts=scripts)

def nl_section(idp):
    return ('<section class="sec"><div class="wrap"><div class="nl-block"><h2>Recevoir une idée par semaine</h2>'
            '<p>Une idée de revenu concrète, ses limites et une première étape. Sans promesse de richesse.</p>%s</div></div></section>' % nl_form(idp))

# ---------- Articles ----------
def build_article(a):
    md = a["body"].strip("\n")
    first = md.find("\n## ")
    intro_md, rest_md = (md[:first], md[first + 1:]) if first > -1 else (md, "")
    intro_html, _ = parse(intro_md, MACROS)
    parts = re.split(r"(?m)^(?=## )", rest_md)
    parts = [p for p in parts if p.strip()]
    toc, secs = [], []
    for p in parts:
        h, t = parse(p, MACROS); toc += t; secs.append(h)
    faq_html = "".join("<h3>%s</h3><p>%s</p>" % (esc(q), esc(an)) for q, an in a["faq"])
    toc += [("faq", "Questions fréquentes"), ("conclusion", "Conclusion")]
    toc_html = '<nav class="toc" aria-label="Sommaire"><p class="toc-t">Sommaire</p><ol>%s</ol></nav>' % "".join('<li><a href="#%s">%s</a></li>' % (i, esc(t)) for i, t in toc)
    body_secs = []
    for k, h in enumerate(secs):
        body_secs.append(h)
        if k == 1: body_secs.append(ad("article-mid"))
    transp = ('<aside class="transp" aria-labelledby="tr-t"><h2 id="tr-t">À savoir : estimations et évolutions</h2><p>Les montants, délais et niveaux de difficulté indiqués sont des '
              'estimations générales : ils dépendent du marché, de votre situation et peuvent évoluer. Les informations fiscales, juridiques ou réglementaires sont données à titre général '
              'et peuvent changer ; vérifiez-les sur les sites officiels avant toute décision.%s Dernière vérification éditoriale : %s.</p></aside>' % (
              (" " + esc(a["transp"])) if a.get("transp") else "", CFG["DATE_FR"]))
    bc = [("Accueil", "/"), (CATNAME[a["cat"]], cat_url(a["cat"])), (a["h1"], R[a["slug"]])]
    full_md = md + " ".join(q + an for q, an in a["faq"]) + a["concl"]
    mins = minutes(full_md)
    main = ('<div class="art-main"><div class="page-h">%(h1)s<p class="meta">Publié le %(d)s · Lecture : %(m)d min</p></div>'
            '%(intro)s%(disc)s%(toc)s%(flow)s%(ad1)s%(secs)s<section class="faq" aria-labelledby="faq"><h2 id="faq">Questions fréquentes</h2>%(faq)s</section>'
            '<h2 id="conclusion">Conclusion</h2><p>%(concl)s</p>%(related)s%(transp)s</div>') % dict(
        h1="<h1>%s</h1>" % esc(a["h1"]), d=CFG["DATE_FR"], m=mins, intro=intro_html, disc=disclaimer(), toc=toc_html,
        flow=flow_figure(a["steps"], a["flowcap"]), ad1=ad("article-top"), secs="\n".join(body_secs), faq=faq_html, concl=esc(a["concl"]),
        related='<h2>À lire aussi</h2>' + cards(a["related"][:4], "g2"), transp=transp)
    side = ('<aside class="art-side" aria-label="Compléments">%s%s<div class="side-box"><strong>1 idée de revenu par semaine</strong><p style="margin:.3rem 0 0">Une piste concrète, sans promesse irréaliste.</p>%s</div></aside>'
            % (toc_html, ad("sidebar"), nl_form("sd")))
    body = '<div class="wrap">%s<div class="art-grid">%s%s</div></div>' % (breadcrumb_html(bc), main, side)
    url = CFG["SITE_URL"] + R[a["slug"]]
    schema = [
        {"@context": "https://schema.org", "@type": "Article", "headline": a["h1"], "description": a["desc"], "inLanguage": "fr-FR",
         "datePublished": CFG["DATE"], "dateModified": CFG["DATE"], "mainEntityOfPage": url,
         "image": CFG["SITE_URL"] + "/assets/og-default.png",
         "author": {"@type": "Organization", "name": SITE, "url": CFG["SITE_URL"] + "/"},
         "publisher": {"@type": "Organization", "name": SITE, "url": CFG["SITE_URL"] + "/"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": an}} for q, an in a["faq"]]},
    ]
    page(R[a["slug"]], a["title"], a["desc"], body, bc=bc, schema=schema, og_type="article")

# ---------- Catégories ----------
CAT_FLOW = {
    "gagner-sur-internet": ["Compétence", "Offre en ligne", "Visibilité", "Client", "Avis réel"],
    "revenus-complementaires": ["Temps libre", "Petite activité", "Test", "Premiers revenus", "Régularité"],
    "creer-son-activite": ["Niche", "Offre", "Premiers clients", "Tarifs", "Structure"],
    "ia-et-revenus": ["Tâche répétitive", "Outil testé", "Relecture humaine", "Service amélioré"],
    "gagner-avec-ses-competences": ["Inventaire", "Compétence choisie", "Offre claire", "Mission test"],
    "revenus-passifs": ["Travail initial", "Mise en ligne", "Entretien", "Revenus variables"],
}
ALSO = {
    "gagner-sur-internet": ["vendre-ses-competences-sur-internet", "arnaques-a-eviter", "plusieurs-sources-de-revenus"],
    "revenus-complementaires": ["gagner-de-l-argent-en-2027", "arnaques-a-eviter"],
    "creer-son-activite": ["gagner-de-l-argent-avec-ses-competences", "gagner-de-l-argent-sur-internet"],
    "ia-et-revenus": ["creer-un-site-qui-rapporte", "devenir-freelance", "erreurs-des-debutants"],
    "gagner-avec-ses-competences": ["trouver-ses-premiers-clients", "50-idees-revenu-complementaire"],
    "revenus-passifs": ["creer-un-site-qui-rapporte", "plusieurs-sources-de-revenus", "arnaques-a-eviter"],
}

def cat_methods(c):
    if c["mode"] == "ids": return [MBY[i] for i in c["ids"]]
    f = {"gagner-sur-internet": lambda m: m["mode"] == "web" and m["fam"] in ("services", "contenu"),
         "revenus-complementaires": lambda m: m["tier"] <= 2 and m["hrs"] <= 8,
         "creer-son-activite": lambda m: m["tier"] == 3,
         "ia-et-revenus": lambda m: m["fam"] == "ia"}[c["slug"]]
    ms = [m for m in METHODS if f(m)]
    return sorted(ms, key=lambda m: (-m["tier"], m["costMin"], m["name"]))

def build_category(c):
    intro, _ = parse(c["intro"], MACROS)
    bc = [("Accueil", "/"), (c["name"], R["cat-" + c["slug"]])]
    arts = [a["slug"] for a in ARTICLES if a["cat"] == c["slug"]]
    also = [s for s in ALSO.get(c["slug"], []) if s not in arts]
    if c["mode"] == "skills":
        blocks = []
        for k, label in MD.SKILLS.items():
            ms = [m for m in METHODS if k in m["skills"]]
            if not ms: continue
            blocks.append("<h3>%s</h3><ul>%s</ul>" % (esc(label), "".join(
                '<li><a href="/50-facons/#%s">%s</a> <span class="meta">— %s</span></li>' % (m["id"], esc(m["name"]), esc(MD.TIER[m["tier"]])) for m in ms[:8])))
        mhtml = "<h2>Méthodes selon votre compétence</h2>" + "".join(blocks)
    else:
        ms = cat_methods(c)
        lim = 14
        mhtml = "<h2>Méthodes concernées</h2><p>Sélection de notre catalogue (valeurs indicatives, aucun revenu garanti).</p>" + mtable(ms, lim)
        if len(ms) > lim: mhtml += '<p><a href="/50-facons/">Voir toutes les méthodes (%d dans cette sélection, 50 au total) →</a></p>' % len(ms)
    also_html = ("<h2>À lire aussi</h2>" + cards(also, "g3")) if also else ""
    body = ('<div class="wrap">%s<div class="page-h"><h1>%s</h1></div><div class="prose">%s%s%s</div>'
            '<h2>Articles de cette catégorie</h2>%s%s<div class="prose wide">%s</div></div>%s') % (
        breadcrumb_html(bc), esc(c["h1"]), intro, flow_figure(CAT_FLOW[c["slug"]], "Le chemin type dans cette catégorie."), disclaimer(),
        cards(arts, "g2"), also_html, mhtml, nl_section("c" + c["slug"][:3]))
    page(R["cat-" + c["slug"]], c["name"], c["desc"], body, bc=bc)

# ---------- Budgets / temps ----------
def build_budget_hub():
    bc = [("Accueil", "/"), ("Idées par budget", "/idees-par-budget/")]
    rows = "".join('<a class="bud" href="%s">%s<small>%s</small></a>' % (R["budget-" + b["slug"]], b["name"], esc(b["desc"].split("?")[0][:48] + "…")) for b in PX.BUDGETS)
    intro = parse("""
Votre budget de départ conditionne ce qui est réaliste. Ces pages expliquent, pour chaque niveau, **ce que l'on peut raisonnablement tester**, où dépenser en priorité et ce qu'il vaut mieux éviter. Plus le budget augmente, plus le risque financier augmente aussi : une dépense ne remplace jamais la validation d'une demande.

## Choisissez votre niveau

""")[0]
    tbl = parse("""
## Ce qui change selon le budget

| Budget | Ce qui devient possible | Ce qu'il faut garder en tête |
|---|---|---|
| 0 € | Services, vente d'objets, contenus gratuits | Le temps est le seul capital |
| 50 € | Petit outil, fournitures | Ne pas acheter avant la demande |
| 100 € | Matériel de base, test de visibilité | Une dépense, une question à tester |
| 500 € | Premier matériel, petit stock, site soigné | Garder une réserve |
| 1 000 € | Démarrage plus structuré | Valider la demande avant l'achat principal |
| 5 000 € | Activité plus structurée | Étaler et garder des garde-fous |

Les montants sont des repères, pas des promesses : aucun budget ne garantit un revenu.
""")[0]
    body = '<div class="wrap">%s<div class="prose">%s</div><div class="budget-row">%s</div><div class="prose" style="margin-top:2rem">%s%s</div></div>%s' % (
        page_head("Idées par budget : gagner de l'argent selon ce que vous pouvez investir", None, bc), intro, rows, tbl, disclaimer(), nl_section("bh"))
    page("/idees-par-budget/", "Gagner de l'argent selon son budget : 0 € à 5 000 €",
         "Que faire avec 0 €, 50 €, 100 €, 500 €, 1 000 € ou 5 000 € ? Ce qui est réaliste à chaque niveau, sans promesse de revenus.", body, bc=bc)

def build_budget(b):
    bc = [("Accueil", "/"), ("Idées par budget", "/idees-par-budget/"), (b["name"], R["budget-" + b["slug"]])]
    prev = max([x["amount"] for x in PX.BUDGETS if x["amount"] < b["amount"]] or [-1])
    if b.get("ids"):
        ms = [MBY[i] for i in b["ids"]]; head = "Pistes où ce budget peut avoir du sens"
    elif b["amount"] == 0:
        ms = [m for m in METHODS if m["costMin"] == 0]; head = "Méthodes sans dépense obligatoire (%d)" % len([m for m in METHODS if m["costMin"] == 0])
    else:
        ms = [m for m in METHODS if prev < m["costMin"] <= b["amount"]]; head = "Pistes qui deviennent accessibles à ce niveau"
    html, _ = parse(sub(b["text"]), MACROS)
    extra = ""
    if ms:
        extra = "<h2>%s</h2>%s" % (head, mtable(ms)) + ('<p>Toutes les méthodes accessibles à un budget inférieur le restent.</p>' if b["amount"] > 0 and not b.get("ids") else "")
    nav_b = "".join('<a class="bud" href="%s"%s>%s</a>' % (R["budget-" + x["slug"]], ' aria-current="page"' if x is b else "", x["name"]) for x in PX.BUDGETS)
    body = '<div class="wrap">%s<div class="prose">%s%s</div><div class="prose wide">%s</div><h2>Autres budgets</h2><div class="budget-row">%s</div></div>%s' % (
        page_head(b["h1"], None, bc), html, disclaimer(), extra, nav_b, nl_section("b" + str(b["amount"])[:3]))
    page(R["budget-" + b["slug"]], b["h1"], b["desc"], body, bc=bc)

def build_time_hub():
    bc = [("Accueil", "/"), ("Idées selon le temps disponible", "/idees-selon-le-temps/")]
    cards_ = "".join('<a class="card" href="%s"><h3>%s</h3><p>%s</p><span class="more">Voir les pistes →</span></a>' % (R["temps-" + t["slug"]], esc(t["h1"]), esc(t["desc"])) for t in PX.TIMES)
    intro = parse("""
Le temps disponible est souvent le vrai facteur limitant. Une heure par jour ne permet pas les mêmes choix qu'un week-end entier ou qu'un temps plein. Ces pages indiquent, pour chaque situation, les pistes cohérentes et les précautions à prendre.

Les durées affichées dans nos fiches sont des **estimations** du temps hebdomadaire conseillé pour progresser, et non des durées garanties pour obtenir un résultat.
""")[0]
    body = '<div class="wrap">%s<div class="prose">%s</div><div class="grid g3">%s</div><div class="prose">%s</div></div>%s' % (
        page_head("Idées selon le temps disponible", None, bc), intro, cards_, disclaimer(), nl_section("th"))
    page("/idees-selon-le-temps/", "Gagner de l'argent selon son temps disponible",
         "1 heure par jour, 2 heures, le week-end, depuis chez soi ou avec un emploi : les pistes adaptées à votre temps, sans promesse de revenus.", body, bc=bc)

def build_time(t):
    bc = [("Accueil", "/"), ("Idées selon le temps disponible", "/idees-selon-le-temps/"), (t["name"], R["temps-" + t["slug"]])]
    ms = [m for m in METHODS if m["home"]] if t.get("home") else [m for m in METHODS if m["hrs"] <= t["maxh"]]
    ms.sort(key=lambda m: (-m["tier"], m["hrs"], m["name"]))
    html, _ = parse(sub(t["text"]), MACROS)
    others = "".join('<li><a href="%s">%s</a></li>' % (R["temps-" + x["slug"]], esc(x["h1"])) for x in PX.TIMES if x is not t)
    body = '<div class="wrap">%s<div class="prose">%s%s</div><div class="prose wide"><h2>Méthodes compatibles (%d)</h2>%s<h2>Autres situations</h2><ul>%s</ul></div></div>%s' % (
        page_head(t["h1"], None, bc), html, disclaimer(), len(ms), mtable(ms), others, nl_section("t" + t["slug"][:3]))
    page(R["temps-" + t["slug"]], t["h1"], t["desc"], body, bc=bc)

# ---------- Pilier : 50 façons ----------
def build_pillar():
    bc = [("Accueil", "/"), ("50 façons de gagner de l'argent en 2027", "/50-facons/")]
    intro, _ = parse("""
Voici un catalogue de **50 méthodes** pour gagner un complément de revenus ou construire une activité. Chaque fiche indique la description, le coût de départ, la difficulté, le temps nécessaire, le potentiel, le niveau de compétence, les avantages et les inconvénients.

Ces fiches sont **informatives**. Les coûts, les temps et les potentiels sont des estimations générales qui varient fortement selon les personnes, les marchés et les périodes. Aucune méthode ne garantit un revenu. Pour une recommandation adaptée, utilisez l'outil [[quiz|« Quelle méthode est faite pour vous ? »]].

## Trois paliers de potentiel

Nous classons chaque méthode selon le palier le plus élevé qu'elle peut raisonnablement atteindre, **sans garantie** :
""", MACROS)
    stairs = ('<div class="stairs"><div class="s1"><b>Palier 1</b><span>Quelques dizaines d\'euros possibles : un petit coup de pouce, souvent ponctuel.</span></div>'
              '<div class="s2"><b>Palier 2</b><span>Complément de revenus régulier possible : demande de la régularité et des clients.</span></div>'
              '<div class="s3"><b>Palier 3</b><span>Activité professionnelle possible : exige compétences, offre claire et plusieurs mois d\'efforts.</span></div></div>')
    note = parse("""
> Lecture des colonnes : le **coût de départ** est le budget indicatif pour démarrer ; la **difficulté** reflète l'apprentissage et la complexité ; le **temps** est une estimation hebdomadaire pour progresser ; le **potentiel** est un palier, jamais un revenu promis.

## Tableau récapitulatif
""")[0]
    summary = mtable(METHODS)
    flt = '<div class="filters" role="group" aria-label="Filtrer les méthodes"><button type="button" data-f="all" aria-pressed="true">Toutes (50)</button>'
    for fk, fn in MD.FAMILIES.items():
        flt += '<button type="button" data-f="%s" aria-pressed="false">%s</button>' % (fk, esc(fn))
    flt += '<button type="button" data-f="web" aria-pressed="false">100 % en ligne</button><button type="button" data-f="local" aria-pressed="false">Activité locale</button></div><p class="meta" id="f-count" aria-live="polite"></p>'
    n, cards_html = 0, []
    niv = {1: "Débutant accepté", 2: "Quelques bases à acquérir", 3: "Compétences solides ou apprentissage soutenu"}
    for fk, fn in MD.FAMILIES.items():
        for m in [x for x in METHODS if x["fam"] == fk]:
            n += 1
            sk = ", ".join(MD.SKILLS[s].lower() for s in m["skills"] if s in MD.SKILLS) or "aucune compétence particulière"
            links = []
            if m["art"]: links.append('<a href="%s">Lire l\'article associé</a>' % R[m["art"]])
            links.append('<a href="/quelle-methode/">Tester avec l\'outil de choix</a>')
            cards_html.append(
                '<article class="meth" id="%(id)s" data-fam="%(fam)s" data-mode="%(mode)s"><span class="chip t%(t)d">%(tl)s</span><h3>%(n)d. %(name)s</h3><p>%(desc)s</p><dl>'
                '<div><dt>Coût de départ (estimation)</dt><dd>%(cost)s</dd></div><div><dt>Difficulté</dt><dd>%(diff)s</dd></div>'
                '<div><dt>Temps conseillé</dt><dd>environ %(h)d h par semaine</dd></div><div><dt>Potentiel indicatif</dt><dd>%(tl)s (aucune garantie)</dd></div>'
                '<div><dt>Niveau de compétence</dt><dd>%(niv)s</dd></div><div><dt>Compétences utiles</dt><dd>%(sk)s</dd></div>'
                '<div><dt>Avantage</dt><dd class="pros">%(pros)s</dd></div><div><dt>Inconvénient</dt><dd class="cons">%(cons)s</dd></div></dl>'
                '<p class="meta">%(links)s</p></article>' % dict(id=m["id"], fam=m["fam"], mode=m["mode"], t=m["tier"], tl=esc(MD.TIER[m["tier"]]), n=n, name=esc(m["name"]),
                desc=esc(m["desc"]), cost=esc(m["costTxt"]), diff=MD.DIFF[m["diff"]], h=m["hrs"], niv=niv[m["diff"]], sk=esc(sk),
                pros=esc(m["pros"]), cons=esc(m["cons"]), links=" · ".join(links)))
    after = parse("""
## Et maintenant ?

1. Retenez **trois** méthodes qui correspondent à votre temps et à vos compétences.
2. Testez-en **une** pendant deux à quatre semaines avec un budget limité.
3. Mesurez ce qui se passe, puis ajustez.

Lectures utiles : [[gagner-de-l-argent-en-2027|comment gagner de l'argent en 2027]], [[50-idees-revenu-complementaire|50 idées de revenu complémentaire]], [[erreurs-des-debutants|les erreurs des débutants]] et [[eviter|les méthodes à éviter]].
""")[0]
    body = '<div class="wrap">%s<div class="prose">%s</div>%s<div class="prose">%s</div><div class="prose wide">%s%s%s</div><div class="prose">%s</div></div>%s' % (
        page_head("50 façons de gagner de l'argent en 2027", "Un catalogue honnête : coûts, temps, avantages, inconvénients et limites de chaque méthode.", bc),
        intro, stairs, disclaimer(), note, summary, flt + "<h2>Les 50 fiches détaillées</h2>" + "".join(cards_html), after, nl_section("pl"))
    page("/50-facons/", "50 façons de gagner de l'argent en 2027",
         "50 méthodes pour gagner de l'argent en 2027 : coût de départ, difficulté, temps, potentiel, avantages et inconvénients de chaque piste.", body, bc=bc,
         schema=[{"@context": "https://schema.org", "@type": "Article", "headline": "50 façons de gagner de l'argent en 2027", "inLanguage": "fr-FR",
                  "description": "Catalogue de 50 méthodes pour gagner de l'argent, avec avantages et inconvénients.", "datePublished": CFG["DATE"], "dateModified": CFG["DATE"],
                  "mainEntityOfPage": CFG["SITE_URL"] + "/50-facons/", "image": CFG["SITE_URL"] + "/assets/og-default.png",
                  "author": {"@type": "Organization", "name": SITE}, "publisher": {"@type": "Organization", "name": SITE}}])

# ---------- Outil ----------
def radios(name, opts, default):
    out = []
    for v, lab in opts:
        out.append('<label><input type="radio" name="%s" value="%s"%s><span>%s</span></label>' % (name, v, " checked" if str(v) == str(default) else "", esc(lab)))
    return '<div class="opts">%s</div>' % "".join(out)

def build_quiz():
    bc = [("Accueil", "/"), ("Quelle méthode choisir ?", "/quelle-methode/")]
    fs = lambda leg, inner: '<fieldset><legend>%s</legend>%s</fieldset>' % (leg, inner)
    q = "".join([
        fs("1. Quel est votre budget de départ ?", radios("budget", [(0, "0 €"), (50, "50 €"), (100, "100 €"), (500, "500 €"), (1000, "1 000 €"), (5000, "5 000 € ou plus")], 0)),
        fs("2. Combien de temps pouvez-vous y consacrer ?", radios("hours", [(3, "1 à 3 h par semaine"), (5, "Environ 5 h"), (10, "Environ 10 h"), (20, "20 h ou plus"), (35, "Temps plein")], 5)),
        fs("3. Préférez-vous Internet ou une activité locale ?", radios("mode", [("both", "Peu importe"), ("web", "Internet"), ("local", "Activité locale")], "both")),
        fs("4. Souhaitez-vous travailler seul(e) ?", radios("solo", [("any", "Peu importe"), ("yes", "Oui, seul(e)")], "any")),
        fs("5. Quelles compétences possédez-vous ? (plusieurs choix possibles)", '<div class="opts">%s</div>' % "".join(
            '<label><input type="checkbox" name="skills" value="%s"><span>%s</span></label>' % (k, esc(v)) for k, v in MD.SKILLS.items())),
        fs("6. Quel revenu supplémentaire recherchez-vous ?", radios("goal", [(1, "Quelques dizaines d'euros"), (2, "Un complément régulier"), (3, "Une vraie activité professionnelle")], 2)),
        fs("7. Êtes-vous prêt(e) à apprendre une nouvelle compétence ?", radios("learn", [("yes", "Oui"), ("little", "Un peu"), ("no", "Non, je veux utiliser ce que je sais déjà")], "yes")),
        fs("8. Souhaitez-vous travailler depuis chez vous ?", radios("home", [("any", "Peu importe"), ("yes", "Oui, depuis chez moi")], "any")),
    ])
    intro = parse("""
Répondez à huit questions : l'outil vous propose des **pistes à explorer** parmi nos 50 méthodes, classées selon votre budget, votre temps, vos compétences et votre objectif. Il fonctionne dans votre navigateur ; vos réponses ne sont pas envoyées.

Cet outil est **purement informatif**. Il ne garantit aucun résultat financier et ne remplace ni un conseil personnalisé, ni les vérifications légales et fiscales propres à votre situation.
""")[0]
    body = ('<div class="wrap">%s<div class="prose">%s</div><form class="quiz" id="quiz" aria-label="Questionnaire : quelle méthode est faite pour vous ?">%s'
            '<button class="btn btn-acc" type="submit">Voir les pistes adaptées</button></form>'
            '<div class="results prose" id="quiz-results" aria-live="polite"></div><div class="prose">%s</div></div>%s') % (
        page_head("Quelle méthode est faite pour vous ?", "Un outil gratuit pour trouver des pistes adaptées à votre situation.", bc), intro, q, disclaimer(), nl_section("qz"))
    page("/quelle-methode/", "Quelle méthode pour gagner de l'argent est faite pour vous ?",
         "Outil gratuit : selon votre budget, votre temps, vos compétences et votre objectif, trouvez des pistes de revenus adaptées parmi 50 méthodes.", body,
         bc=bc, scripts=("/assets/js/methods-data.js", "/assets/js/quiz.js"))

# ---------- Accueil ----------
def build_home():
    sit = [("Je pars de 0 €", "Pistes sans dépense obligatoire", R["budget-0-euro"], "wallet"),
           ("J'ai quelques heures par semaine", "Ce qui est compatible avec peu de temps", R["temps-1-heure-par-jour"], "clock"),
           ("Je veux travailler depuis chez moi", "Services, cours, création, administratif", R["temps-depuis-chez-soi"], "home"),
           ("Je veux devenir indépendant", "Freelance : étapes et précautions", R["devenir-freelance"], "sprout"),
           ("Je veux utiliser l'IA", "Usages réalistes, limites et risques", R["cat-ia-et-revenus"], "chip"),
           ("Je veux créer un revenu complémentaire", "Idées, méthode de test et pièges", R["cat-revenus-complementaires"], "tools")]
    sit_html = "".join('<a class="card" href="%s">%s<h3>%s</h3><p>%s</p></a>' % (u, icon(i), esc(t), esc(d)) for t, d, u, i in sit)
    cats = [(c["name"], c["h1"], R["cat-" + c["slug"]], c["icon"], c["desc"]) for c in PX.CATS] + [
        ("Idées par budget", "", "/idees-par-budget/", "wallet", "De 0 € à 5 000 € : ce qui est réaliste à chaque niveau."),
        ("Idées selon le temps", "", "/idees-selon-le-temps/", "clock", "1 heure par jour, week-end, depuis chez soi, avec un emploi.")]
    cat_html = "".join('<a class="card" href="%s">%s<h3>%s</h3><p>%s</p></a>' % (u, icon(i), esc(n), esc(d)) for n, _, u, i, d in cats)
    acc = ["gagner-de-l-argent-en-2027", "commencer-avec-0-euro", "gagner-de-l-argent-depuis-chez-soi", "devenir-freelance", "utiliser-l-ia-pour-developper-une-activite", "quelle-activite-lancer-moins-de-500-euros"]
    bud = "".join('<a class="bud" href="%s">%s<small>%s</small></a>' % (R["budget-" + b["slug"]], lbl, sm) for b, lbl, sm in [
        (PX.BUDGETS[0], "0 €", "démarrer sans dépenser"), (PX.BUDGETS[1], "50 €", "petit test"), (PX.BUDGETS[2], "100 €", "matériel de base"),
        (PX.BUDGETS[3], "500 €", "premier équipement"), (PX.BUDGETS[4], "1 000 €+", "démarrage structuré")])
    body = """<section class="hero"><div class="wrap hero-in"><div><h1>Comment gagner de l'argent en 2027 ?</h1>
<p class="lead">Des méthodes concrètes pour développer vos revenus, créer une activité et exploiter les opportunités du numérique.</p>
<p class="meta">Réaliste, pédagogique, sans promesse de richesse rapide.</p>
<div class="btns"><a class="btn btn-acc" href="/50-facons/">Explorer les méthodes</a><a class="btn" href="/quelle-methode/">Trouver une idée adaptée</a></div></div>%(hero)s</div></section>
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Quelle est votre situation ?</h2><p>Choisissez le point de départ qui vous ressemble.</p></div><div class="grid g3">%(sit)s</div></div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Les grandes façons de gagner de l'argent</h2><p>Huit entrées pour explorer le sujet, des plus concrètes aux plus pédagogiques.</p></div><div class="grid g4">%(cats)s</div></div></section>
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Les méthodes les plus accessibles</h2><p>Nos articles de départ, pour comprendre avant de choisir.</p></div>%(acc)s<p style="margin-top:1.2rem"><a href="/50-facons/">Voir les 50 méthodes détaillées →</a></p></div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Commencer selon son budget</h2><p>Plus le budget augmente, plus le risque financier augmente aussi : testez avant d'investir.</p></div><div class="budget-row">%(bud)s</div></div></section>
<section class="sec"><div class="wrap"><div class="sec-h"><h2>Trois paliers pour garder les pieds sur terre</h2><p>Toutes les méthodes ne mènent pas au même résultat. Nous les classons honnêtement, sans garantie.</p></div>
<div class="stairs"><div class="s1"><b>Palier 1</b><span>Quelques dizaines d'euros possibles</span></div><div class="s2"><b>Palier 2</b><span>Complément de revenus régulier possible</span></div><div class="s3"><b>Palier 3</b><span>Activité professionnelle possible</span></div></div>%(disc)s</div></section>
<section class="sec alt"><div class="wrap"><div class="sec-h"><h2>Attention aux fausses promesses</h2><p>Plus un sujet attire, plus il attire les arnaques.</p></div>
<div class="grid g2"><div class="warn"><p><strong>Signaux d'alerte :</strong> « revenu garanti », « méthode secrète », « devenez riche en 30 jours », une urgence, un paiement demandé pour commencer à travailler, des captures d'écran de gains.</p></div>
<div class="note"><p><strong>Les bons réflexes :</strong> vérifier qui est derrière l'offre, ne jamais payer pour accéder à un travail, prendre le temps de réfléchir, comparer des sources indépendantes.</p></div></div>
<div class="btns"><a class="btn btn-pri" href="/methodes-a-eviter/">Les méthodes à éviter</a><a class="btn" href="/articles/arnaques-a-eviter/">Les arnaques à éviter en 2027</a></div></div></section>
%(nl)s""" % dict(hero=hero_svg(), sit=sit_html, cats=cat_html, acc=cards(acc, "g3"), bud=bud, disc=disclaimer(), nl=nl_section("hm"))
    org = {"@context": "https://schema.org", "@type": "Organization", "name": SITE, "url": CFG["SITE_URL"] + "/", "email": EMAIL}
    ws = {"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": CFG["SITE_URL"] + "/", "inLanguage": "fr-FR", "description": CFG["SLOGAN"]}
    page("/", "Comment gagner de l'argent en 2027 ? Méthodes réalistes",
         "Des méthodes réalistes pour créer un complément de revenus, développer une activité ou travailler autrement en 2027. Sans promesse de richesse rapide.",
         body, schema=[org, ws], home=True)

# ---------- Pages diverses ----------
def build_misc():
    bc = lambda n, p: [("Accueil", "/"), (n, p)]
    simple_page("/methodes-a-eviter/", "Les méthodes à éviter pour gagner de l'argent",
                "Promesses de richesse rapide, systèmes pyramidaux, faux emplois, faux trading, formations hors de prix : les pièges à éviter et les bons réflexes.",
                "Les méthodes à éviter pour gagner de l'argent", PX.EVITER_MD, bc("Méthodes à éviter", "/methodes-a-eviter/"),
                lead="Reconnaître les pièges avant d'y perdre du temps ou de l'argent.", show_disc=True)
    simple_page("/ressources/", "Ressources", "Ressources à venir : guides, checklists, modèles et mini-formations. Aucun produit n'est en vente à ce jour.",
                "Ressources", PX.RESSOURCES_MD, bc("Ressources", "/ressources/"), lead="Guides, modèles et outils : ce qui est envisagé, et ce qui existe réellement aujourd'hui.")
    nl_md, _ = parse(sub(PX.NEWSLETTER_MD), MACROS)
    nb = bc("Newsletter", "/newsletter/")
    body = ('<div class="wrap">%s<div class="prose"><p class="lead" style="font-size:1.15rem">Recevez 1 idée de revenu par semaine.</p>%s</div><div class="nl-block" style="max-width:46rem;margin:1.5rem 0"><h2>Inscription</h2>%s'
            '<p class="form-st nl-pending" style="color:#ffdca3">L\'envoi des newsletters sera activé prochainement : cette inscription n\'est pas encore connectée.</p></div></div>') % (
        page_head("Newsletter : 1 idée de revenu par semaine", None, nb), nl_md, nl_form("nlp"))
    page("/newsletter/", "Newsletter : 1 idée de revenu par semaine", "Chaque semaine, une idée de revenu concrète et honnête : pour qui, quel coût, quelles limites, quelle première étape.", body, bc=nb)
    simple_page("/a-propos/", "À propos", "Notre philosophie : des informations concrètes, aucune promesse irréaliste, des avantages et des limites présentés honnêtement.",
                "À propos de %s" % SITE, PX.APROPOS_MD, bc("À propos", "/a-propos/"), lead="Un média éditorial indépendant sur les revenus réalistes.")
    simple_page("/mentions-legales/", "Mentions légales", "Mentions légales : éditeur, directeur de la publication et hébergeur du site.",
                "Mentions légales", PX.MENTIONS_MD, bc("Mentions légales", "/mentions-legales/"))
    simple_page("/politique-confidentialite/", "Politique de confidentialité", "Quelles données personnelles sont traitées (contact, newsletter, hébergement) et comment exercer vos droits.",
                "Politique de confidentialité", PX.PRIVACY_MD, bc("Politique de confidentialité", "/politique-confidentialite/"))
    simple_page("/cookies/", "Politique relative aux cookies", "Quels cookies et traceurs le site utilise, et comment gérer vos choix (nécessaires, statistiques, publicité).",
                "Politique relative aux cookies", PX.COOKIES_MD, bc("Cookies", "/cookies/"))
    cb = bc("Contact", "/contact/")
    form = ('<form class="quiz" id="contact-form" data-endpoint="CONTACT_ENDPOINT" novalidate aria-label="Formulaire de contact">'
            '<div class="field"><label for="c-name">Nom</label><input id="c-name" name="name" type="text" autocomplete="name" required></div>'
            '<div class="field"><label for="c-mail">Adresse e-mail</label><input id="c-mail" name="email" type="email" autocomplete="email" required></div>'
            '<div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message" required></textarea></div>'
            '<p class="hp" aria-hidden="true"><label>Ne pas remplir <input name="website" tabindex="-1" autocomplete="off"></label></p>'
            '<p class="chk"><input id="c-ok" name="consent" type="checkbox" required> <label for="c-ok">J\'accepte que mes données soient utilisées pour répondre à ma demande, conformément à la '
            '<a href="/politique-confidentialite/">politique de confidentialité</a>.</label></p>'
            '<button class="btn btn-acc" type="submit">Envoyer</button><p class="form-st" role="status" aria-live="polite"></p>'
            '<p class="form-st err ct-pending">Ce formulaire n\'est pas encore connecté à un service d\'envoi : écrivez-nous directement à %s.</p></form>') % EMAIL
    body = ('<div class="wrap">%s<div class="prose"><p>Une question, une remarque, une erreur à signaler ? Écrivez-nous à <strong><a href="mailto:%s">%s</a></strong> ou utilisez le formulaire ci-dessous.</p>'
            '<p>Nous ne donnons pas de conseil personnalisé juridique, fiscal ou financier.</p></div>%s</div>') % (page_head("Contact", None, cb), EMAIL, EMAIL, '<div class="prose">%s</div>' % form)
    page("/contact/", "Contact", "Contactez l'éditeur du site par e-mail ou via le formulaire.", body, bc=cb)
    body404 = ('<div class="wrap"><div class="page-h"><h1>Page introuvable</h1><p class="lead">Cette page n\'existe pas ou a été déplacée.</p></div><div class="prose"><ul>'
               '<li><a href="/">Retour à l\'accueil</a></li><li><a href="/50-facons/">Les 50 façons de gagner de l\'argent</a></li><li><a href="/quelle-methode/">Trouver une idée adaptée</a></li></ul></div></div>')
    page("/404.html", "Page introuvable", "Page introuvable.", body404, noindex=True)

# ---------- Fichiers techniques ----------
def write_tech():
    pr = lambda p: 1.0 if p == "/" else 0.9 if p in ("/50-facons/", "/quelle-methode/") else 0.8 if p.startswith(("/categories/", "/idees-")) else 0.7 if p.startswith("/articles/") else 0.5
    urls = [p for p in lib.PAGES if not p[3] and p[0] != "/404.html"]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, _, d, _ in sorted(urls, key=lambda x: -pr(x[0])):
        sm.append("<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%.1f</priority></url>" % (CFG["SITE_URL"], p, d, pr(p)))
    sm.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write("User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % CFG["SITE_URL"])
    open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="10" fill="#0e4a5a"/><path d="M9 30h5v-6H9zM17.5 30h5V19h-5zM26 30h5V12h-5z" fill="#fff"/>'
        '<path d="M9 17l8-5 6 3 9-8" fill="none" stroke="#f2a541" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
    open(os.path.join(ROOT, "_headers"), "w", encoding="utf-8").write(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n\n"
        "/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n\n/favicon.svg\n  Cache-Control: public, max-age=86400\n")
    # image de partage
    try:
        from PIL import Image, ImageDraw, ImageFont
        W, H = 1200, 630
        im = Image.new("RGB", (W, H), "#0e4a5a"); d = ImageDraw.Draw(im)
        def font(sz, bold=True):
            for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                      "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"):
                if os.path.exists(p): return ImageFont.truetype(p, sz)
            return ImageFont.load_default()
        for i, h in enumerate((150, 250, 360)):
            x = 760 + i * 130; d.rectangle([x, 520 - h, x + 110, 520], fill=("#4f8f9b", "#2d6b7b", "#093540")[i])
        d.line([(770, 400), (880, 330), (1010, 270), (1120, 130)], fill="#f2a541", width=10, joint="curve")
        d.text((70, 150), SITE, font=font(78), fill="white")
        y = 270
        for l in wrap(CFG["SLOGAN"], 30, 4):
            d.text((70, y), l, font=font(40, False), fill="#dcebed"); y += 56
        d.rectangle([70, 520, 330, 526], fill="#f2a541")
        im.save(os.path.join(ROOT, "assets/og-default.png"), optimize=True)
    except Exception as e:
        print("Image de partage non générée :", e)

def main():
    write_methods_js()
    for a in ARTICLES: build_article(a)
    for c in PX.CATS: build_category(c)
    build_budget_hub()
    for b in PX.BUDGETS: build_budget(b)
    build_time_hub()
    for t in PX.TIMES: build_time(t)
    build_pillar(); build_quiz(); build_home(); build_misc()
    write_tech()
    print("OK : %d pages générées" % len(lib.PAGES))
    for p, t, _, ni in lib.PAGES:
        if len(t) > 68: print("  titre long (%d) : %s" % (len(t), p))

if __name__ == "__main__":
    main()
