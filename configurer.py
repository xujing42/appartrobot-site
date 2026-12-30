"""Remplit le site avec ton nom de domaine et tes liens affiliés.

Usage : python3 configurer.py
Lit config.json, puis met à jour les fichiers du dossier site/ :
- boutons « Voir le prix du jour » : affichés seulement quand un lien affilié est renseigné ;
- balise canonical sur chaque page, sitemap.xml et robots.txt quand le domaine est renseigné ;
- liens internes : « page.html » devient « /page », l'adresse finale servie par Cloudflare (sans redirection) ;
- bloc « À lire aussi » en bas de chaque guide (guides listés dans index.html) ;
- habillage commun : en-tête, pied de page, dessin (site/img/, créé par dessins.py), sommaire ;
- données structurées (JSON-LD) pour Google. La date de première publication est gardée dans config.json (« publies »).
Le script peut être relancé autant de fois que nécessaire.
"""
import hashlib
import html as html_lib
import json
import re
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
SITE = ICI / "site"
config = json.loads((ICI / "config.json").read_text(encoding="utf-8"))
domaine = config.get("domaine", "").strip().rstrip("/")
liens = {k: v.strip() for k, v in config.get("liens_affilies", {}).items()}

if domaine and not domaine.startswith("https://"):
    domaine = "https://" + domaine.removeprefix("http://")

BOUTON = re.compile(r'<a class="btn( pending)?" data-aff="([^"]+)" href="[^"]*"')
CANONICAL = re.compile(r'\n<link rel="canonical" href="[^"]*">')

# 404.html : page d'erreur, ni canonical ni sitemap
pages = sorted(p for p in SITE.glob("*.html") if p.name != "404.html")

LIEN = re.compile(r'href="/?([a-z0-9-]+)\.html(#[^"]*)?"')
CARTE = re.compile(r'<a class="card" href="/?([a-z0-9-]+?)(?:\.html)?">\s*(?:<img[^>]*>\s*)?<strong>(.*?)</strong>', re.S)
A_LIRE = re.compile(r'\n  <!-- a-lire-aussi -->.*?<!-- /a-lire-aussi -->', re.S)
JSONLD = re.compile(r'\n<script type="application/ld\+json">.*?</script>', re.S)
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
guides = CARTE.findall((SITE / "index.html").read_text(encoding="utf-8"))
publies = config.setdefault("publies", {})


def lien_final(m):
    return f'href="/{"" if m.group(1) == "index" else m.group(1)}{m.group(2) or ""}"'


def date_maj(texte):
    """« Mis à jour le 23 décembre 2026 » -> 2026-12-23, ou rien."""
    m = re.search(r"Mis à jour le (\d{1,2})(?:er)? (\w+) (\d{4})", texte)
    if not m or m.group(2) not in MOIS:
        return ""
    return f"{m.group(3)}-{MOIS.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}"


def a_lire(slug):
    """Jusqu'à 4 autres guides : les voisins dans la liste de l'accueil."""
    noms = [g[0] for g in guides]
    i = noms.index(slug)
    autres = sorted((g for g in guides if g[0] != slug), key=lambda g: abs(noms.index(g[0]) - i))[:4]
    items = "\n".join(f'    <li><a href="/{s}">{t}</a></li>' for s, t in autres)
    return ("\n  <!-- a-lire-aussi -->\n  <h2>À lire aussi</h2>\n  <ul>\n" + items
            + "\n  </ul>\n  <!-- /a-lire-aussi -->")


def donnees(page, texte):
    """Balise JSON-LD de la page : Article + fil d'Ariane, ou WebSite pour l'accueil."""
    org = {"@type": "Organization", "name": "AppartRobot", "url": domaine + "/"}
    if page.name == "index.html":
        d = {"@context": "https://schema.org", "@type": "WebSite", "name": "AppartRobot",
             "url": domaine + "/", "inLanguage": "fr"}
    elif page.stem in [g[0] for g in guides]:
        h1 = html_lib.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", texte, re.S).group(1))).replace("\u00a0", " ").strip()
        desc = re.search(r'<meta name="description" content="([^"]*)"', texte)
        maj = date_maj(texte)
        publie = publies.setdefault(page.stem, maj)
        url = f"{domaine}/{page.stem}"
        d = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "headline": h1, "description": html_lib.unescape(desc.group(1)) if desc else "",
             "datePublished": publie, "dateModified": maj, "inLanguage": "fr", "mainEntityOfPage": url,
             "author": {**org, "url": domaine + "/methode"}, "publisher": org},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Guides", "item": domaine + "/"},
                {"@type": "ListItem", "position": 2, "name": h1, "item": url}]}]}
    else:
        return ""
    return '\n<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + "</script>"


ENTETE = '''<header class="site-header">
  <div class="inner">
    <a class="brand" href="/"><img src="/img/icone.svg" alt="" width="32" height="32">AppartRobot</a>
    <nav>
      <a href="/#guides">Guides</a>
      <a href="/methode">Ma méthode</a>
    </nav>
  </div>
</header>'''
PIED = '''<footer class="site-footer">
  <div class="inner">
    <p>Certains liens de ce site sont affiliés : si tu achètes en passant par eux, je peux recevoir une commission du marchand. Tu paies le même prix.</p>
    <nav>
      <a href="/methode">Ma méthode</a>
      <a href="/mentions-legales">Mentions légales</a>
    </nav>
  </div>
</footer>'''
TETE_LIENS = ('<!-- habillage --><link rel="icon" href="/img/icone.svg" type="image/svg+xml">'
              '<link rel="preload" href="/fonts/bricolage.woff2" as="font" type="font/woff2" crossorigin>'
              '<meta property="og:site_name" content="AppartRobot"><meta property="og:title" content="{titre}">'
              '<meta property="og:image" content="{domaine}/img/partage.png"><meta name="twitter:card" content="summary_large_image"><!-- /habillage -->')


def dessin(slug):
    return slug if (SITE / "img" / f"{slug}.svg").exists() else "defaut"


def ancre(texte):
    t = html_lib.unescape(re.sub(r"<[^>]+>", "", texte)).lower()
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60].strip("-")


def habiller(page, html):
    """En-tête, pied, dessins et sommaire communs. Rien à écrire à la main dans les guides."""
    slug, guide = page.stem, page.stem in [g[0] for g in guides]
    html = re.sub(r'<header class="site-header">.*?</header>', lambda m: ENTETE, html, flags=re.S)
    html = re.sub(r'<footer class="site-footer">.*?</footer>', lambda m: PIED, html, flags=re.S)
    html = re.sub(r"\n<!-- habillage -->.*?<!-- /habillage -->", "", html, flags=re.S)
    titre = re.search(r"<title>(.*?)</title>", html, re.S).group(1).replace('"', "&quot;")
    html = html.replace("\n</head>", "\n" + TETE_LIENS.format(titre=titre, domaine=domaine) + "\n</head>", 1)
    if slug == "index":
        return re.sub(r'(<a class="card" href="/([a-z0-9-]+)">)\s*(?:<img[^>]*>\s*)?<strong>',
                      lambda m: f'{m.group(1)}\n      <img src="/img/{dessin(m.group(2))}.svg" alt="" width="860" height="440" loading="lazy">\n      <strong>', html)
    html = re.sub(r"<main[^>]*>", f'<main class="{"guide" if guide else "page"}">', html)
    if not guide:
        return html
    html = re.sub(r"\n<!-- tete -->.*?<!-- /tete -->", "", html, flags=re.S)
    d = dessin(slug)
    html = html.replace("\n<article>", f'\n<!-- tete --><figure class="tete"><picture><source media="(max-width: 700px)" srcset="/img/{d}.svg">'
                        f'<img src="/img/{d}-large.svg" alt="" width="1800" height="360"></picture></figure><!-- /tete -->\n<article>', 1)
    html = re.sub(r"<h2(?: id=\"[^\"]*\")?>(.*?)</h2>", lambda m: f'<h2 id="{ancre(m.group(1))}">{m.group(1)}</h2>', html, flags=re.S)
    html = re.sub(r"\n  <!-- sommaire -->.*?<!-- /sommaire -->", "", html, flags=re.S)
    points = [(a, t) for a, t in re.findall(r'<h2 id="([^"]*)">(.*?)</h2>', html, re.S) if t not in ("Sources", "À lire aussi")]
    som = ('\n  <!-- sommaire --><nav class="sommaire" aria-label="Dans ce guide"><div><b>Dans ce guide</b><ul>'
           + "".join(f'<li><a href="#{a}">{re.sub(r"<[^>]+>", "", t)}</a></li>' for a, t in points) + "</ul></div></nav><!-- /sommaire -->")
    return re.sub(r'(<div class="answer">.*?</div>)', lambda m: m.group(1) + som, html, count=1, flags=re.S)


def espaces(html):
    """Espaces insécables avant : ; ? ! » et les unités, pour ne jamais commencer une ligne par « : »."""
    debut, corps = html.split("<body>", 1)
    bouts = re.split(r"(<script.*?</script>|<svg.*?</svg>|<[^>]+>)", corps, flags=re.S)
    for i in range(0, len(bouts), 2):
        t = re.sub(r" ([:;?!»€])", "\u00a0\\1", bouts[i])
        bouts[i] = re.sub(r"« ", "«\u00a0", re.sub(r"(\d) (cm|mm|Pa|ml|g)\b", "\\1\u00a0\\2", t))
    return debut + "<body>" + "".join(bouts)


def sans_version(html):
    return re.sub(r"\?v=[0-9a-f]{8}", "", html)


def avec_version(html):
    """Ajoute ?v=… aux fichiers du site : les visiteurs reçoivent tout de suite la nouvelle version."""
    def v(m):
        f = SITE / m.group(2).lstrip("/")
        return f'{m.group(1)}/{m.group(2).lstrip("/")}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"' if f.exists() else m.group(0)
    return re.sub(r'((?:href|src|srcset)=")(/?(?:style\.css|accueil\.js|img/[a-z0-9-]+\.svg))"', v, html)


manquants = set()

for page in pages:
    html = sans_version(page.read_text(encoding="utf-8")).replace('href="/style.css"', 'href="style.css"')

    def remplacer(m):
        cle = m.group(2)
        url = liens.get(cle, "")
        if url:
            return f'<a class="btn" data-aff="{cle}" href="{url}"'
        manquants.add(cle)
        return f'<a class="btn pending" data-aff="{cle}" href="#"'

    html = BOUTON.sub(remplacer, html)

    html = CANONICAL.sub("", html)
    if domaine:
        chemin = "/" if page.name == "index.html" else "/" + page.stem
        html = html.replace(
            '<link rel="stylesheet" href="style.css">',
            f'<link rel="canonical" href="{domaine}{chemin}">\n<link rel="stylesheet" href="style.css">',
            1,
        )
    html = LIEN.sub(lien_final, html)
    html = A_LIRE.sub("", html)
    if page.stem in [g[0] for g in guides] and len(guides) > 1:
        html = html.replace("\n</article>", a_lire(page.stem) + "\n</article>", 1)
    html = JSONLD.sub("", html)
    if domaine:
        html = html.replace("\n</head>", donnees(page, html) + "\n</head>", 1)
    html = avec_version(espaces(habiller(page, html)))
    page.write_text(html, encoding="utf-8")

erreur = SITE / "404.html"
erreur.write_text(avec_version(habiller(erreur, sans_version(erreur.read_text(encoding="utf-8")))), encoding="utf-8")

(ICI / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

for page in [*pages, SITE / "404.html"]:
    for cible in re.findall(r'href="/([a-z0-9-]*)(?:#[^"]*)?"', page.read_text(encoding="utf-8")):
        if cible and not (SITE / f"{cible}.html").exists():
            print(f"LIEN CASSÉ dans {page.name} : /{cible}")
manquants_accueil = [p.stem for p in pages if p.stem not in [g[0] for g in guides]
                     and p.stem not in ("index", "methode", "mentions-legales")]
if manquants_accueil:
    print("Guides absents de la liste de index.html :", ", ".join(manquants_accueil))

if domaine:
    def derniere_maj(page):
        d = date_maj(page.read_text(encoding="utf-8"))
        return f"<lastmod>{d}</lastmod>" if d else ""

    urls = []
    for page in pages:
        if page.name == "mentions-legales.html":
            continue
        chemin = "/" if page.name == "index.html" else "/" + page.stem
        urls.append(f"  <url><loc>{domaine}{chemin}</loc>{derniere_maj(page)}</url>")
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n",
        encoding="utf-8",
    )
    (SITE / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {domaine}/sitemap.xml\n", encoding="utf-8"
    )
    print(f"Domaine : {domaine} (canonical, sitemap.xml et robots.txt à jour)")
else:
    print("Domaine vide : pas de canonical ni de sitemap pour l'instant.")

if manquants:
    print("Boutons encore masqués (lien affilié manquant) : " + ", ".join(sorted(manquants)))
else:
    print("Tous les boutons affiliés sont actifs.")
