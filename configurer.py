"""Remplit le site avec ton nom de domaine et tes liens affiliés.

Usage : python3 configurer.py
Lit config.json, puis met à jour les fichiers du dossier site/ :
- boutons « Voir le prix du jour » : affichés seulement quand un lien affilié est renseigné ;
- balise canonical sur chaque page, sitemap.xml et robots.txt quand le domaine est renseigné.
Le script peut être relancé autant de fois que nécessaire.
"""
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
    page.write_text(html, encoding="utf-8")

if domaine:
    mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
            "septembre", "octobre", "novembre", "décembre"]

    def derniere_maj(page):
        """Date « Mis à jour le 23 décembre 2026 » de la page, ou rien si elle n'en a pas."""
        m = re.search(r"Mis à jour le (\d{1,2})(?:er)? (\w+) (\d{4})", page.read_text(encoding="utf-8"))
        if not m or m.group(2) not in mois:
            return ""
        return f"<lastmod>{m.group(3)}-{mois.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}</lastmod>"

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
