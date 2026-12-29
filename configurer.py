"""Remplit le site avec ton nom de domaine et tes liens affiliés.

Usage : python3 configurer.py
Lit config.json, puis met à jour les fichiers du dossier site/ :
- boutons « Voir le prix du jour » : affichés seulement quand un lien affilié est renseigné ;
- balise canonical sur chaque page, sitemap.xml et robots.txt quand le domaine est renseigné ;
- liens internes : « page.html » devient « /page », l'adresse finale servie par Cloudflare (sans redirection) ;
- bloc « À lire aussi » en bas de chaque guide (guides listés dans index.html) ;
- données structurées (JSON-LD) pour Google. La date de première publication est gardée dans config.json (« publies »).
Le script peut être relancé autant de fois que nécessaire.
"""
import html as html_lib
import json
import re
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
CARTE = re.compile(r'<a class="card" href="/?([a-z0-9-]+?)(?:\.html)?">\s*<strong>(.*?)</strong>', re.S)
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
        h1 = html_lib.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", texte, re.S).group(1))).strip()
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

manquants = set()

for page in pages:
    html = page.read_text(encoding="utf-8")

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
    page.write_text(html, encoding="utf-8")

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
