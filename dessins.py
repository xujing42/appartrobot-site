"""Dessine les illustrations du site (site/img/). Usage : python3 dessins.py
Une vue au ras du sol, à l'échelle : 1 cm = S unités. Dessins originaux, aucun produit réel.
Pour un nouveau guide : ajoute une fonction dans SCENES avec l'adresse du guide comme clé.
Sans dessin, configurer.py utilise img/defaut.svg."""
from pathlib import Path

IMG = Path(__file__).resolve().parent / "site" / "img"
S = 9
SOL = 0  # y du sol ; le mur est en négatif

DEFS = '''<defs>
<pattern id="p" width="96" height="28" patternUnits="userSpaceOnUse"><path fill="#c98f55" d="M0 0h96v28H0z"/><path fill="#d6a06a" d="M0 0l48 22v14L0 14z"/><path fill="#bb7f45" d="M48 22L96 0v14L48 36z"/><path fill="#bb7f45" d="M48-6L96-28v14L48 8z"/><path fill="none" stroke="#99632f" stroke-width="1.5" d="M0 0l48 22L96 0M0 14l48 22 48-22M0-14L48 8l48-22M48-10v60M0-10v60M96-10v60"/></pattern>
<pattern id="t" width="52" height="90" patternUnits="userSpaceOnUse"><path fill="#b9604a" d="M0 0h52v90H0z"/><path fill="#c66d55" d="M26 0l26 15v30L26 60 0 45V15z"/><path fill="none" stroke="#e3b7a4" stroke-width="2.5" d="M26 0l26 15v30L26 60 0 45V15zM26 60v30M0 15V0M52 15V0"/></pattern>
</defs>'''


def mur(x, w, haut):
    """Mur gris de zinc, plinthe blanche moulurée."""
    o = f'<path fill="#c8dadf" d="M{x} {-haut}h{w}v{haut}h{-w}z"/>'
    o += f'<path fill="#fbfcfc" d="M{x}-104h{w}V0h{-w}z"/>'
    o += f'<path fill="#dfe8ea" d="M{x}-104h{w}v7h{-w}zM{x}-84h{w}v4h{-w}z"/><path fill="#b4c8ce" d="M{x}-6h{w}v6h{-w}z"/>'
    return o


def moulure(x, w, haut):
    return (f'<path fill="none" stroke="#e6eff1" stroke-width="7" d="M{x} {-haut-20}V-146h{w}V{-haut-20}"/>'
            f'<path fill="none" stroke="#a9c1c8" stroke-width="2" d="M{x+6} {-haut-20}V-152h{w-12}V{-haut-20}"/>')


def sol(x, w, motif="p", h=120):
    bord = "#8a5727" if motif == "p" else "#8d4434"
    return f'<path fill="url(#{motif})" d="M{x} 0h{w}v{h}h{-w}z"/><path fill="{bord}" d="M{x} 0h{w}v4h{-w}z"/>'


def porte(x, haut, w=70):
    """Montant de porte."""
    return (f'<path fill="#fff" d="M{x} {-haut-10}h{w}V0h{-w}z"/><path fill="#dfe8ea" d="M{x+12} {-haut-10}h6V0h-6zM{x+w-20} {-haut-10}h9V0h-9z"/>'
            f'<path fill="#b4c8ce" d="M{x} {-haut-10}h3V0h-3zM{x+w-3} {-haut-10}h3V0h-3z"/>')


def robot(x, h=8, y=0, angle=0):
    """Robot vu de profil : 35 cm de large, h cm de haut. x = bord gauche."""
    w, H = 35 * S, h * S
    r = f' rotate({angle} 52 0)' if angle else ''
    return (f'<g transform="translate({x} {y}){r}">'
            f'<ellipse cx="{w/2}" cy="-7" rx="26" ry="9" fill="#0c2029"/><circle cx="52" cy="-6" r="6" fill="#0c2029"/>'
            f'<rect x="0" y="{5-H}" width="{w}" height="{H-14}" rx="16" fill="#143642"/>'
            f'<path fill="#a9c3ca" d="M20 {-H}h{w-40}a18 18 0 0 1 17 13H3a18 18 0 0 1 17-13z"/>'
            f'<path fill="#2c5563" d="M{w-74} {-H+13}h71q3 3 3 8v{H-40}q0 10-10 10h-64z"/>'
            f'<circle cx="{w-40}" cy="{-H/2}" r="7" fill="#ffc629"/></g>')


def regle(x, cm, y=0, texte=None, cote="d"):
    """Mètre ruban jaune gradué, posé debout."""
    H = cm * S
    o = f'<g transform="translate({x} {y})"><path fill="#ffc629" d="M0 {-H}h24V0H0z"/><path fill="none" stroke="#143642" stroke-width="2" d="'
    i = 1
    while i < cm:
        o += f'M0 {-i*S}h{14 if i % 5 == 0 else 8}'
        i += 1
    o += f'M-5 {-H}h34"/>'
    if texte:
        lw = 17 * len(texte) + 20
        o += (f'<path fill="#143642" d="M{12-lw/2} {-H-56}h{lw}v40h{-lw}z"/>'
              f'<text x="12" y="{-H-26}" text-anchor="middle" font-family="Hanken Grotesk,Segoe UI,Roboto,Arial,sans-serif" font-weight="700" font-size="28" fill="#fff">{texte}</text>')
    return o + '</g>'


def canape(x, w, vide, haut):
    b = -vide * S
    return (f'<path fill="#8a5727" d="M{x+30} {b}h30l-7 {-b}h-16zM{x+w-60} {b}h30l-7 {-b}h-16z"/>'
            f'<path fill="#2f6d6a" d="M{x} {-haut-40}h{w}V{b-10}q0 10-10 10H{x+10}q-10 0-10-10z"/>'
            f'<path fill="#285f5c" d="M{x} {b-62}h{w}v8H{x}z"/><path fill="#3a7f7b" d="M{x} {-haut-40}h{w}V{b-84}H{x}z"/>'
            f'<path fill="#285f5c" d="M{x+w/2-2} {-haut-40}h4V{b-84}h-4z"/>')


def barre(x, cm, w=60, y=0):
    H = cm * S
    return f'<path fill="#8a5727" d="M{x} {y}v{-H+8}q0-8 8-8h{w-16}q8 0 8 8v{H-8}z"/><path fill="#a87442" d="M{x+6} {y-H+7}q1-5 6-5h{w-24}q5 0 6 5z"/>'


def s_seuil(h):
    m = barre(150, 4.5, 64)
    return dict(murs=porte(150, h), sols=[(-9999, 182, "p"), (182, 9999, "t")],
                avant=m + robot(-140, 8, 0, -9.5) + regle(232, 4.5, 0, "4,5 cm"))


def s_double(h):
    marche = '<path fill="#8a5727" d="M20 0v-40h150v-39H9999V0z"/><path fill="#a87442" d="M20-40h150v7H20zM170-79H9999v7H170z"/>'
    return dict(murs=porte(170, h), sols=[(-9999, 9999, "p")],
                avant=marche + robot(-320, 8) + regle(60, 4.5, 0, "4,5") + regle(260, 8.8, 0, "8,8"))


def s_duel(h):
    return dict(murs="", sols=[(-9999, 0, "p"), (0, 9999, "t")],
                avant=barre(-30, 4.5, 60) + robot(-425, 8) + '<g transform="scale(-1 1)">' + robot(-425, 8) + '</g>' + regle(-12, 4.5, 0, "4 ou 4,5 ?"))


def s_rampe(h):
    r = '<path fill="#3b4b52" d="M-170 0L70-27V0z"/><path fill="#55676f" d="M-170 0L70-27v6L-120 0z"/>'
    return dict(murs=porte(70, h), sols=[(-9999, 100, "p"), (100, 9999, "t")],
                avant=r + barre(70, 3, 60) + robot(-262, 8, 0, -5.6) + regle(160, 3, 0, "3 cm"))


def s_plat(h):
    return dict(murs="", sols=[(-9999, 9999, "p")],
                avant=robot(-170, 8) + canape(-330, 510, 9.5, h) + regle(200, 9.5, 0, "9,5 cm"))


def s_base(h):
    base = ('<path fill="none" stroke="#7d98a1" stroke-width="3" stroke-dasharray="10 9" d="M150 0v-232q0-14 14-14h142q14 0 14 14V0"/>'
            '<rect x="205" y="-91" width="66" height="91" rx="10" fill="#143642"/><rect x="216" y="-80" width="44" height="6" rx="3" fill="#ffc629"/>'
            '<path fill="none" stroke="#143642" stroke-width="4" d="M271-14c34 0 40-60 74-60"/><rect x="340" y="-92" width="34" height="34" rx="6" fill="#fff" stroke="#b4c8ce" stroke-width="3"/>')
    return dict(murs="", sols=[(-9999, 9999, "p")],
                avant=base + '<path fill="#bfe0ea" opacity=".75" d="M-420 1h340v9h-340q-8-4 0-9z"/>' + robot(-190, 9.9))


def etiquette(x, y, texte):
    lw = 15 * len(texte) + 24
    return (f'<path fill="#143642" d="M{x-lw/2} {y}h{lw}v40h{-lw}z"/><text x="{x}" y="{y+29}" text-anchor="middle" font-family="Hanken Grotesk,Segoe UI,Roboto,Arial,sans-serif" font-weight="700" font-size="26" fill="#fff">{texte}</text>')


def s_parquet(h):
    ronde = '<path fill="#8fcbe0" d="M58 0q-6-44 40-44t40 44z"/><path fill="#d9f0f7" d="M74-14q0-18 16-20-8 10-8 20z"/>'
    bue = '<path fill="#6e4118" opacity=".75" d="M232 2h128q-4 50-64 50t-64-50z"/><path fill="#8fcbe0" d="M256 1q4-13 40-13t40 13z"/>'
    return dict(murs="", sols=[(-9999, 9999, "p")],
                avant='<path fill="#bfe0ea" opacity=".75" d="M-420 1h110v8h-110z"/>' + robot(-330, 8) + ronde + bue
                + etiquette(98, -104, "vitrifié") + etiquette(296, -104, "huilé, ciré"))


def s_defaut(h):
    return dict(murs=porte(190, h), sols=[(-9999, 222, "p"), (222, 9999, "t")], avant=barre(190, 2, 64) + robot(-190, 8))


SCENES = {
    "defaut": s_defaut,
    "robot-aspirateur-seuil-de-porte-haut": s_seuil,
    "seuil-simple-ou-double-robot-aspirateur": s_double,
    "roborock-saros-20-ou-qrevo-curv-2-pro": s_duel,
    "rampe-de-seuil-pour-robot-aspirateur-laquelle-et-quand-ca-suffit": s_rampe,
    "robot-aspirateur-laveur-parquet-vitrifie-huile-cire": s_parquet,
    "robot-aspirateur-ultra-plat-moins-de-8-cm": s_plat,
    "quel-robot-aspirateur-laveur-sans-station-choisir": s_base,
}


def rendre(f, L, haut, bas):
    g = -L // 2
    s = f(haut)
    o = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{g} {-haut} {L} {haut+bas}">{DEFS}'
    o += mur(g, L, haut)
    x = g + 40
    while x < g + L:
        o += moulure(x, 300, haut)
        x += 340
    o += s["murs"]
    for a, b, m in s["sols"]:
        a, b = max(a, g), min(b, g + L)
        o += sol(a, b - a, m, bas)
    o += s["avant"].replace("9999", str(g + L))
    return o + "</svg>\n"


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    for nom, f in SCENES.items():
        (IMG / f"{nom}.svg").write_text(rendre(f, 860, 330, 110), encoding="utf-8")
        (IMG / f"{nom}-large.svg").write_text(rendre(f, 1800, 280, 80), encoding="utf-8")
    (IMG / "icone.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#ffc629"/><path fill="#143642" d="M8 44v-9q0-9 9-9h30q9 0 9 9v9q0 3-3 3H11q-3 0-3-3z"/><circle cx="46" cy="37" r="3.5" fill="#ffc629"/><path fill="#143642" d="M8 50h48v4H8z"/></svg>\n', encoding="utf-8")
    print(len(SCENES), "dessins créés dans site/img/")
