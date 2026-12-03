# -*- coding: utf-8 -*-
"""Bibliothèque du générateur : mini-markup, SVG, gabarit HTML."""
import html, re, unicodedata, hashlib, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CFG = dict(
    SITE_NAME="GagnerPlus 2027",
    SLOGAN="Des idées réalistes pour développer vos revenus en 2027",
    SITE_URL=os.environ.get("SITE_URL", "https://gagnerargent.pages.dev").rstrip("/"),
    EMAIL="contact@athena-office.fr",
    DATE="2026-12-03",
    DATE_FR="3 décembre 2026",
)

DISCLAIMER = ("Les informations présentées sur le site sont générales et informatives. Les revenus dépendent notamment "
              "du temps consacré, des compétences, de l'expérience, du marché, du modèle économique et de nombreux "
              "autres facteurs. Aucun revenu n'est garanti.")

ROUTES = {}  # clé -> chemin


def slugify(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def esc(s):
    return html.escape(s, quote=True)


def inline(t):
    t = html.escape(t, quote=False)
    def link(m):
        key, txt = m.group(1), m.group(2)
        if key not in ROUTES:
            raise KeyError("Lien interne inconnu : " + key)
        return '<a href="%s">%s</a>' % (ROUTES[key], txt)
    t = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", link, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return t


def plain(t):
    t = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", t)
    return re.sub(r"\*\*(.+?)\*\*", r"\1", t)


def parse(md, macros=None):
    """Retourne (html, [(id, titre)])."""
    out, toc, lines, i = [], [], md.strip("\n").split("\n"), 0
    macros = macros or {}
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("## "):
            t = ln[3:].strip(); sid = slugify(plain(t)); toc.append((sid, plain(t)))
            out.append('<h2 id="%s">%s</h2>' % (sid, inline(t)))
        elif ln.startswith("### "):
            out.append("<h3>%s</h3>" % inline(ln[4:].strip()))
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append("<li>%s</li>" % inline(lines[i][2:].strip())); i += 1
            out.append("<ul>%s</ul>" % "".join(items)); continue
        elif re.match(r"\d+\. ", ln):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^\d+\. ", "", lines[i]).strip())); i += 1
            out.append("<ol>%s</ol>" % "".join(items)); continue
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not re.match(r"^[-: ]+$", r[0])]
            h = "".join("<th scope=\"col\">%s</th>" % inline(c) for c in head)
            b = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in body)
            out.append('<div class="tbl" role="region" aria-label="Tableau défilant" tabindex="0"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (h, b)); continue
        elif ln.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:]); i += 1
            out.append('<div class="note"><p>%s</p></div>' % inline(" ".join(buf))); continue
        elif ln.startswith("!! "):
            out.append('<div class="warn"><p>%s</p></div>' % inline(ln[3:]))
        elif ln.strip().startswith("{{") and ln.strip().endswith("}}"):
            out.append(macros[ln.strip()[2:-2]]())
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(## |### |- |\d+\. |\||> |!! |\{\{)", lines[i]):
                buf.append(lines[i].strip()); i += 1
            out.append("<p>%s</p>" % inline(" ".join(buf))); continue
        i += 1
    return "\n".join(out), toc


# ---------- SVG ----------
def wrap(text, n, maxl=3):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= n:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines[:maxl]


def flow_svg(steps):
    n = len(steps)
    pad, gap, W = 10, 34, 960
    w = (W - 2 * pad - (n - 1) * gap) / n
    cl = max(8, int(w / 8.6))
    h1 = ['<svg class="fl fl-h" viewBox="0 0 %d 150" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">' % W]
    for k, s in enumerate(steps):
        x = pad + k * (w + gap)
        last = " last" if k == n - 1 else ""
        h1.append('<rect class="bx%s" x="%.1f" y="34" width="%.1f" height="92" rx="14"/>' % (last, x, w))
        h1.append('<circle class="num" cx="%.1f" cy="34" r="15"/><text class="nt" x="%.1f" y="39" text-anchor="middle">%d</text>' % (x + w / 2, x + w / 2, k + 1))
        ls = wrap(s, cl)
        y0 = 80 - (len(ls) - 1) * 10
        for j, l in enumerate(ls):
            h1.append('<text class="tx" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (x + w / 2, y0 + j * 20 + 6, esc(l)))
        if k < n - 1:
            ax = x + w + 5
            h1.append('<path class="arr" d="M%.1f 80 H%.1f"/><path class="arh" d="M%.1f 72 L%.1f 80 L%.1f 88 Z"/>' % (ax, ax + gap - 16, ax + gap - 18, ax + gap - 6, ax + gap - 18))
    h1.append("</svg>")
    bh, bg = 58, 30
    H = n * bh + (n - 1) * bg + 20
    v = ['<svg class="fl fl-v" viewBox="0 0 360 %d" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">' % H]
    for k, s in enumerate(steps):
        y = 10 + k * (bh + bg)
        last = " last" if k == n - 1 else ""
        v.append('<rect class="bx%s" x="10" y="%d" width="340" height="%d" rx="12"/>' % (last, y, bh))
        v.append('<circle class="num" cx="36" cy="%d" r="14"/><text class="nt" x="36" y="%d" text-anchor="middle">%d</text>' % (y + bh / 2, y + bh / 2 + 5, k + 1))
        ls = wrap(s, 30, 2)
        y0 = y + bh / 2 - (len(ls) - 1) * 10
        for j, l in enumerate(ls):
            v.append('<text class="tx" x="64" y="%d">%s</text>' % (y0 + j * 20 + 5, esc(l)))
        if k < n - 1:
            ay = y + bh + 4
            v.append('<path class="arr" d="M180 %d V%d"/><path class="arh" d="M172 %d L180 %d L188 %d Z"/>' % (ay, ay + bg - 14, ay + bg - 16, ay + bg - 5, ay + bg - 16))
    v.append("</svg>")
    return "".join(h1) + "".join(v)


def flow_figure(steps, caption):
    ol = "".join("<li>%s</li>" % esc(s) for s in steps)
    return ('<figure class="viz"><div class="viz-in">%s</div><ol class="sr">%s</ol>'
            '<figcaption>%s</figcaption></figure>') % (flow_svg(steps), ol, esc(caption))


ICONS = {
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/>',
    "home": '<path d="M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6"/>',
    "sprout": '<path d="M12 21v-9M12 12c0-4 3-6 7-6 0 4-3 6-7 6zM12 15c0-3-2-5-6-5 0 3 2 5 6 5z"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3M10 10h4v4h-4z"/>',
    "tools": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18"/>',
    "loop": '<path d="M4 12a8 8 0 0 1 14-5l2 2M20 12a8 8 0 0 1-14 5l-2-2M20 4v5h-5M4 20v-5h5"/>',
    "wallet": '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18M16 15h2"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M12 8v5M12 16v.5"/>',
    "path": '<path d="M4 20c4 0 4-6 8-6s4-6 8-6M4 20h.01M20 8h.01"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2zM4 19V5M9 7h6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
}


def icon(name, cls="ico"):
    return ('<svg class="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>') % (cls, ICONS[name])


def logo():
    return ('<svg class="logo" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect width="40" height="40" rx="10" class="lg-bg"/>'
            '<path class="lg-b" d="M9 30h5v-6H9zM17.5 30h5V19h-5zM26 30h5V12h-5z"/><path class="lg-l" d="M9 17l8-5 6 3 9-8"/></svg>')


def hero_svg():
    return ('<svg class="hero-svg" viewBox="0 0 480 360" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">'
            '<rect class="h-bg" x="0" y="0" width="480" height="360" rx="28"/>'
            '<path class="h-s1" d="M40 300h110v-54H40z"/><path class="h-s2" d="M150 300h110V192H150z"/><path class="h-s3" d="M260 300h110V130H260z"/>'
            '<path class="h-p" d="M40 246c60-10 70-60 110-54s70-62 110-62 60-60 110-62" fill="none"/>'
            '<circle class="h-d" cx="95" cy="226" r="9"/><circle class="h-d" cx="205" cy="172" r="9"/><circle class="h-d2" cx="315" cy="112" r="11"/>'
            '<path class="h-f" d="M315 101V62M315 62h30l-8 9 8 9h-30"/>'
            '<circle class="h-o" cx="410" cy="70" r="26"/><circle class="h-o2" cx="62" cy="90" r="14"/></svg>')


# ---------- Gabarit ----------
NAV = [
    ("Accueil", "/"),
    ("Gagner sur Internet", "/categories/gagner-sur-internet/"),
    ("Revenus complémentaires", "/categories/revenus-complementaires/"),
    ("Créer son activité", "/categories/creer-son-activite/"),
    ("IA & revenus", "/categories/ia-et-revenus/"),
    ("Idées par budget", "/idees-par-budget/"),
    ("Méthodes à éviter", "/methodes-a-eviter/"),
    ("Ressources", "/ressources/"),
    ("À propos", "/a-propos/"),
]

FOOT_CATS = [
    ("Gagner sur Internet", "/categories/gagner-sur-internet/"),
    ("Revenus complémentaires", "/categories/revenus-complementaires/"),
    ("Créer son activité", "/categories/creer-son-activite/"),
    ("IA & revenus", "/categories/ia-et-revenus/"),
    ("Gagner avec ses compétences", "/categories/gagner-avec-ses-competences/"),
    ("Revenus passifs : réalité ou illusion ?", "/categories/revenus-passifs/"),
    ("Idées par budget", "/idees-par-budget/"),
    ("Idées selon le temps disponible", "/idees-selon-le-temps/"),
]

ASSET_VER = {}


def asset(path):
    if path not in ASSET_VER:
        with open(os.path.join(ROOT, path.lstrip("/")), "rb") as f:
            ASSET_VER[path] = hashlib.md5(f.read()).hexdigest()[:8]
    return "%s?v=%s" % (path, ASSET_VER[path])


def ad(slot, cls=""):
    return ('<aside class="ad-slot %s" data-slot="%s" aria-label="Publicité" hidden><span class="ad-l">Publicité</span>'
            '<div class="ad-box"></div></aside>') % (cls, slot)


def disclaimer():
    return ('<aside class="disc" aria-label="Avertissement sur les revenus"><strong>À savoir :</strong> %s</aside>' % esc(DISCLAIMER))


def nl_form(idp="nl", compact=False):
    return ('<form class="nl-form" data-endpoint="NEWSLETTER_ENDPOINT" novalidate>'
            '<label for="%s-mail">Votre adresse e-mail</label>'
            '<div class="nl-row"><input id="%s-mail" name="email" type="email" autocomplete="email" required placeholder="prenom@exemple.fr">'
            '<button class="btn btn-acc" type="submit">Recevoir l\'idée de la semaine</button></div>'
            '<p class="hp" aria-hidden="true"><label>Ne pas remplir <input name="website" tabindex="-1" autocomplete="off"></label></p>'
            '<p class="chk"><input id="%s-ok" name="consent" type="checkbox" required> <label for="%s-ok">J\'accepte de recevoir la newsletter et j\'ai pris connaissance de la '
            '<a href="/politique-confidentialite/">politique de confidentialité</a>. Désinscription possible à tout moment.</label></p>'
            '<p class="form-st" role="status" aria-live="polite"></p></form>') % (idp, idp, idp, idp)


def breadcrumb_html(bc):
    li = []
    for k, (name, url) in enumerate(bc):
        if k == len(bc) - 1:
            li.append('<li aria-current="page">%s</li>' % esc(name))
        else:
            li.append('<li><a href="%s">%s</a></li>' % (url, esc(name)))
    return '<nav class="bc" aria-label="Fil d\'Ariane"><ol>%s</ol></nav>' % "".join(li)


def breadcrumb_ld(bc):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "name": n, "item": CFG["SITE_URL"] + u} for k, (n, u) in enumerate(bc)]}


def ld(obj):
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


PAGES = []  # (path, title, lastmod, priority, noindex)


def page(path, title, desc, body, bc=None, schema=None, noindex=False, og_type="website", home=False, scripts=(), main_cls=""):
    url = CFG["SITE_URL"] + path
    full_title = title if home else "%s | %s" % (title, CFG["SITE_NAME"])
    if len(full_title) > 62:
        full_title = title
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    schema = list(schema or [])
    if bc:
        schema.append(breadcrumb_ld(bc))
    nav = []
    for n, u in NAV:
        cur = (path == u) or (u != "/" and path.startswith(u)) or (u == "/idees-par-budget/" and path.startswith("/budget/"))
        nav.append('<li><a href="%s"%s>%s</a></li>' % (u, ' aria-current="page"' if cur else "", esc(n)))
    head = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<link rel="canonical" href="%(url)s">
<meta name="robots" content="%(robots)s">
<meta name="theme-color" content="#0e4a5a">
<meta property="og:type" content="%(ogt)s">
<meta property="og:site_name" content="%(site)s">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta property="og:image" content="%(site_url)s/assets/og-default.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="%(css)s">
%(ld)s
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
""" % dict(title=esc(full_title), desc=esc(desc), url=url, robots=robots, ogt=og_type, site=esc(CFG["SITE_NAME"]),
           site_url=CFG["SITE_URL"], css=asset("/assets/css/style.css"), ld="\n".join(ld(s) for s in schema))
    if home:
        head = head.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<meta name="google-site-verification" content="8Eum5sM8CKG_pU2vkQdgZWC1FIMhZrVIEEI3VE8otf8" />\n', 1)
    header = """<header class="hd">
<div class="wrap hd-top">
<a class="brand" href="/" aria-label="%(site)s — accueil">%(logo)s<span>%(site)s</span></a>
<a class="btn btn-acc hd-cta" href="/quelle-methode/">Trouver une idée adaptée</a>
<button class="nav-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
</div>
<nav class="nav" id="nav" aria-label="Navigation principale"><div class="wrap"><ul>%(nav)s</ul></div></nav>
</header>
<main id="contenu" class="%(mc)s">
""" % dict(site=esc(CFG["SITE_NAME"]), logo=logo(), nav="".join(nav), mc=main_cls)
    fcats = "".join('<li><a href="%s">%s</a></li>' % (u, esc(n)) for n, u in FOOT_CATS)
    fnav = "".join('<li><a href="%s">%s</a></li>' % (u, esc(n)) for n, u in NAV[1:] if u not in [c[1] for c in FOOT_CATS])
    footer = """</main>
<footer class="ft">
<div class="wrap ft-grid">
<div><a class="brand brand-f" href="/">%(logo)s<span>%(site)s</span></a><p>%(slogan)s</p>
<p class="small">Site éditorial indépendant. Aucun revenu n'est garanti. À ce jour, le site ne contient aucun lien affilié.</p></div>
<div><h2 class="ft-h">Navigation</h2><ul><li><a href="/">Accueil</a></li><li><a href="/50-facons/">50 façons de gagner de l'argent</a></li><li><a href="/quelle-methode/">Quelle méthode choisir ?</a></li>%(fnav)s<li><a href="/contact/">Contact</a></li></ul></div>
<div><h2 class="ft-h">Catégories</h2><ul>%(fcats)s</ul></div>
<div><h2 class="ft-h">Newsletter</h2><p class="small">1 idée de revenu par semaine, concrète et sans promesse irréaliste.</p>%(nl)s</div>
</div>
<div class="wrap ft-legal"><ul>
<li><a href="/mentions-legales/">Mentions légales</a></li><li><a href="/politique-confidentialite/">Politique de confidentialité</a></li><li><a href="/cookies/">Cookies</a></li><li><a href="/contact/">Contact</a></li><li><button type="button" class="linklike" data-cc-open>Gérer mes cookies</button></li></ul>
<p>© <span data-year>2027</span> — %(site)s</p></div>
</footer>
%(cc)s
<script src="%(cfg)s"></script>
<script src="%(js)s" defer></script>
%(scripts)s
</body>
</html>
""" % dict(logo=logo(), site=esc(CFG["SITE_NAME"]), slogan=esc(CFG["SLOGAN"]), fnav=fnav, fcats=fcats,
           nl=nl_form("ft"), cc=CONSENT_HTML, cfg=asset("/assets/js/config.js"), js=asset("/assets/js/main.js"),
           scripts="".join('<script src="%s" defer></script>' % asset(s) for s in scripts))
    html_out = head + header + body + footer
    if path.endswith(".html"):
        fp = os.path.join(ROOT, path.lstrip("/"))
    else:
        fp = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        f.write(html_out)
    PAGES.append((path, full_title, CFG["DATE"], noindex))


CONSENT_HTML = """<div class="cc" id="cc" role="dialog" aria-modal="false" aria-labelledby="cc-t" hidden>
<div class="cc-in">
<h2 id="cc-t">Vos choix sur les cookies</h2>
<p>Ce site utilise uniquement des cookies et stockages <strong>strictement nécessaires</strong> à son fonctionnement (par exemple pour mémoriser ce choix). Les statistiques et la publicité sont désactivées par défaut et ne seront activées que si vous les acceptez. <a href="/cookies/">En savoir plus</a></p>
<div class="cc-opts" hidden>
<label><input type="checkbox" checked disabled> Nécessaires <small>(toujours actifs)</small></label>
<label><input type="checkbox" id="cc-stats"> Statistiques de fréquentation</label>
<label><input type="checkbox" id="cc-ads"> Publicité</label>
</div>
<div class="cc-btns">
<button type="button" class="btn" id="cc-refuse">Tout refuser</button>
<button type="button" class="btn" id="cc-custom">Personnaliser</button>
<button type="button" class="btn btn-save" id="cc-save" hidden>Enregistrer mes choix</button>
<button type="button" class="btn btn-acc" id="cc-accept">Tout accepter</button>
</div></div></div>"""
