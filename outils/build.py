"""Génère le site : textes de contenu.py et base.py, dessins du concert dans dessins.py.

    python3 outils/build.py

Pour remplacer une musique : voir SONS ci-dessous.
"""
import colorsys
import hashlib
import html
import json
import math
import re
import shutil
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
SITE = ICI
sys.path.insert(0, str(SITE / "outils"))
import base as B  # noqa: E402
import contenu as C  # noqa: E402
from PIL import Image  # noqa: E402

ID, t, plain, icone = C.IDENTITE, B.t, B.plain, B.icone
PAR_SLUG = {r["slug"]: r for r in C.REALISATIONS}
N = len(C.REALISATIONS)

# ------------------------------------------------------------------ musiques
# Une boucle par page. Pour mettre un de TES morceaux : dépose ton MP3 dans assets/son/, écris son nom ici,
# et mets None à la place des deux nombres (le morceau tourne alors en entier, sans calage avec les autres).
# clé : (fichier, titre affiché, marge avant la boucle en secondes, durée de la boucle en secondes)
MARGE, BOUCLE = 0.5, 192 / 7
SONS = {
    "presentation": ("presentation.mp3", "Porte ouverte", MARGE, BOUCLE),
    "realisations": ("realisations.mp3", "Plein régime", MARGE, BOUCLE),
    "ia": ("ia.mp3", "Circuits tièdes", MARGE, BOUCLE),
    "apprentissage": ("apprentissage.mp3", "Lampe de bureau", MARGE, BOUCLE),
    "parcours": ("parcours.mp3", "Long trajet", MARGE, BOUCLE),
    "passions": ("passions.mp3", "Terrain de jeu", MARGE, BOUCLE),
    "contact": ("contact.mp3", "Dernier métro", MARGE, BOUCLE),
}
SON_CAT = {"academique": "realisations", "ia": "ia", "perso": "passions", "pro": "parcours"}


# ------------------------------------------------------------------ couleurs (OKLCH, pour des contrastes sûrs)
def oklch(L, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_, m_, s_ = L + .3963377774 * a + .2158037573 * b, L - .1055613458 * a - .0638541728 * b, L - .0894841775 * a - 1.291485548 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
           -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
    return [12.92 * v if v <= .0031308 else 1.055 * max(v, 0) ** (1 / 2.4) - .055 for v in rgb]


def coul(L, c, h):
    """Couleur hexadécimale ; la saturation baisse jusqu'à tenir dans l'écran."""
    while c > 0 and not all(-.001 <= v <= 1.001 for v in oklch(L, c, h)):
        c -= .004
    return "#" + "".join(f"{round(min(1, max(0, v)) * 255):02x}" for v in oklch(L, max(c, 0), h))


def vers_oklch(r, g, b):
    r, g, b = [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (r, g, b)]
    l, m, s = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3), (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3), (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    L, A, Bb = .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return L, math.hypot(A, Bb), math.degrees(math.atan2(Bb, A)) % 360


def lum(x):
    v = [int(x[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [a / 12.92 if a <= .04045 else ((a + .055) / 1.055) ** 2.4 for a in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contraste(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def palette(h, L, c, h2, L2=None, h3=None):
    """champ : couleur de l'album ; encre : texte dessus ; papier : la feuille de lecture ; plume : texte de lecture ;
    lien : accent lisible sur le papier ; a1, a2 : les deux autres couleurs du dessin."""
    champ = coul(L, c, h)
    sombre, clair = coul(.2, .06, h), coul(.985, .012, h)
    encre = sombre if contraste(sombre, champ) >= contraste(clair, champ) else clair
    p = dict(champ=champ, encre=encre, papier=coul(.955, .075 if 70 < h < 120 else .036, h), papier2=coul(.905, .115 if 70 < h < 120 else .06, h), plume=coul(.23, .05, h),
             plume2=coul(.42, .06, h), lien=coul(.45, .19, h), a1=coul(L2 or (.86 if L < .7 else .5), .2, h2),
             a2=coul(.2, .06, h) if h3 is None else coul(.88 if 70 < h3 < 120 else .72, .2, h3))
    assert contraste(p["encre"], champ) >= 4.5, (h, L, contraste(p["encre"], champ))
    for k in ("plume", "plume2", "lien"):
        assert contraste(p[k], p["papier2"]) >= 4.5, (k, h, contraste(p[k], p["papier2"]))
    return p


def palette_cover(cle, a1, a2, teinte=None):
    """Couleurs d'une cover du site (outils/base.py, POCHETTES) : le fond et le texte sont repris tels quels.
    teinte : couleur dont dérivent les pages de lecture, quand le fond est presque noir."""
    encre, art = B.POCHETTES[cle][0], B.POCHETTES[cle][3]
    champ = re.search(r'fill="(#[0-9a-f]{6})"', art).group(1)
    _, c, h = vers_oklch(*[int((teinte or champ)[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    k, jaune = min(1, c / .09), 70 < h < 120
    p = dict(champ=champ, encre=encre, papier=coul(.955, k * (.07 if jaune else .034), h), papier2=coul(.905, k * (.11 if jaune else .058), h),
             plume=coul(.23, .05 * k, h), plume2=coul(.42, .06 * k, h), lien=coul(.45, .19 * k, h), a1=a1, a2=a2)
    assert contraste(encre, champ) >= 4.5, cle
    for x in ("plume", "plume2", "lien"):
        assert contraste(p[x], p["papier2"]) >= 4.5, (cle, x)
    return p


ALBUMS = {
    # couleurs des covers du site : a1 est la cire du vinyle (la deuxième couleur de l'album), a2 la troisième
    "presentation": palette_cover("accueil", "#d6d6d2", "#9b9b98", "#cdc1a8"),       # A Great Chaos
    "realisations": palette_cover("realisations", "#2f5fb3", "#ffffff"),  # Astroworld
    "ia": palette_cover("ia", "#c9c3bd", "#eeeae6"),                      # Hurry Up Tomorrow
    "apprentissage": palette_cover("apprentissage", "#e2431e", "#f3e3c0", "#d99a5f"),  # Life of a Don
    "parcours": palette_cover("parcours", "#f06aa6", "#f7c948"),          # Graduation
    "passions": palette_cover("passions", "#3a0f24", "#fde8f1"),          # Pink Tape
    "contact": palette_cover("contact", "#0c0c0d", "#ffffff"),            # Whole Lotta Red
    "introuvable": palette(20, .33, .06, 60, .85, 200),
}
PAGE = {"presentation": "presentation.html", "realisations": "realisations.html", "ia": "ia.html", "apprentissage": "apprentissage.html",
        "parcours": "parcours.html", "passions": "passions.html", "contact": "contact.html"}
POCHETTES = [(p[0] if p[0] != "accueil" else "presentation", p[2]) for p in B.pochettes_accueil()]


def visuel(r):
    return r.get("vignette") or (r["preuves"][0][0] if r["preuves"] else "")


# images changées après coup : la couleur reste calculée sur l'ancienne, pour ne pas décaler celles des autres
TEINTE_DE = {"last-stop-monstre.webp": "last-stop-train.webp"}


def teinte_image(f):
    """Teinte dominante d'une image : ses pixels saturés, pondérés."""
    f = TEINTE_DE.get(f, f)
    im = Image.open(SITE / "assets/img" / f).convert("RGB").resize((48, 48))
    seaux = [0.0] * 36
    for px in im.get_flattened_data():
        L, c, h = vers_oklch(*[v / 255 for v in px])
        if c > .035 and .15 < L < .95:
            seaux[int(h // 10) % 36] += c
    if sum(seaux) < 4:
        return None
    lisse = [seaux[i - 1] * .6 + seaux[i] + seaux[(i + 1) % 36] * .6 for i in range(36)]
    return max(range(36), key=lisse.__getitem__) * 10 + 5


# couleur de chaque vinyle, prise dans l'image de sa pochette ou dans la teinte de son fond
CIRES = {
    "benevole-les-ardentes": "#d3a4ee", "bots-discord": "#8ed8b1", "boutique-manga-php": "#1a4f9c", "code-game-jam-2025": "#2f74ee",
    "code-game-jam-2026": "#d6a24a", "composition-musicale": "#f083c4", "exige-gestion-entreprise": "#c6a9f4", "harpe-laser": "#8ccdf0",
    "jeu-roblox": "#17245f", "le-stagiaire-scp": "#efc02a", "mairie-saint-gely": "#a5371c", "montage-video": "#ab2a52",
    "rover-lunaire": "#96297f", "sae-1-01-blackjack": "#1d150b", "sae-1-03-linux": "#17111f", "sae-1-04-bdd-plongee": "#625a08",
    "sae-1-05-escape-game": "#150708", "sae-1-06-controverse": "#1f5c2c", "sae-2-01-dominion": "#ead7a6", "sae-2-02-attracteurs": "#2c4394",
    "sae-2-03-reseau-coworking": "#f49bc6", "sae-2-04-exploitation-bd": "#0f7479", "sae-2-05-festival": "#74b9ff", "sae-2-06-ateliers-043": "#7a4014",
    "sae-3-01-break-the-code": "#e6b04c", "serveur-cobblemon": "#9b3126", "the-cursed-commerce": "#ffb765", "valgames": "#17253f",
    "mutation-lab": "#1259dc",
}
FONDS = {"code-game-jam-2026": (240, .31, .075)}   # le ciel de nuit de la jaquette (teinte, clarté, saturation)


# projets ajoutés après coup : leur fond est choisi à la main, pour ne pas décaler les couleurs des autres
AJOUTS = {"mutation-lab": (62, .77, .17)}   # l'orange de l'icône du jeu


def texte_en_rond(texte, rayon, corps):
    """Texte tracé lettre par lettre autour de (100, 100) : même rendu dans tous les navigateurs."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    f = instantiateVariableFont(TTFont(SITE / "assets/fonts/anybody-latin.woff2"), {"wght": 900, "wdth": 88})
    lettres, table, chasse = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    noms, tour = [table[ord(c)] for c in texte], 2 * math.pi * rayon
    k = min(corps / f["head"].unitsPerEm, tour / sum(chasse[n][0] for n in noms))
    jeu, x, sortie = (tour - k * sum(chasse[n][0] for n in noms)) / len(noms), 0, ""
    for n in noms:
        plume, l = SVGPathPen(lettres, ntos=lambda v: str(round(v))), chasse[n][0]
        lettres[n].draw(plume)
        if plume.getCommands():
            sortie += f'<path transform="rotate({(x + k * l / 2) / rayon * 180 / math.pi:.2f} 100 100) translate({100 - k * l / 2:.2f} {100 - rayon}) scale({k:.5f} {-k:.5f})" d="{plume.getCommands()}"/>'
        x += k * l + jeu
    return sortie


def palettes_projets():
    out, precedente = {}, None
    for i, r in enumerate(x for x in C.REALISATIONS if x["slug"] not in AJOUTS):
        h = teinte_image(visuel(r)) if visuel(r) else None
        if h is None:
            h = (i * 137.5 + 40) % 360
        if precedente is not None and min((h - precedente) % 360, (precedente - h) % 360) < 34:   # jamais deux voisins de la même couleur
            h = (h + 70) % 360
        precedente = h
        clair = i % 2 == 0
        L, c = (.80, .15) if clair else (.46, .19)
        out[r["slug"]] = palette(h, L, c, (h + (150 if clair else 80)) % 360, None if clair else .86)
        if r["slug"] in FONDS:
            out[r["slug"]] = palette(*FONDS[r["slug"]], h)
        out[r["slug"]]["a1"] = CIRES[r["slug"]]
    for cle, (h, L, c) in AJOUTS.items():
        out[cle] = palette(h, L, c, h) | {"a1": CIRES[cle]}
    return out


PROJETS = palettes_projets()


def style(p):
    return ";".join(f"--{k}:{v}" for k, v in p.items())


# ------------------------------------------------------------------ morceaux de page
_tailles = {}


def img(f, alt="", r="", cls="", lazy=True, extra=""):
    if f not in _tailles:
        _tailles[f] = Image.open(SITE / "assets/img" / f).size
    w, h = _tailles[f]
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{r}assets/img/{f}" alt="{alt}" width="{w}" height="{h}"{" loading=\"lazy\"" if lazy else ""} decoding="async"{extra}>'


def h1(texte):
    """Titre dont les lettres bougent (découpées par app.js) ; sans script, un titre normal."""
    return f'<h1 class="titre" data-eq>{texte}</h1>'


def slot(cle, quoi="tete", r=""):
    """L'emplacement de la pochette 3D. L'image fixe reste visible si la 3D n'est pas disponible."""
    if cle in ALBUMS:
        fixe = f'<img src="{r}assets/pochettes/{cle}.webp" alt="" width="700" height="700">' if cle != "introuvable" else ""
    else:
        fixe = pochette_css(PAR_SLUG[cle], r)
    return f'<div class="emplacement emplacement-{quoi}" data-slot="{quoi}" data-cle="{cle}" aria-hidden="true"><div class="secours">{fixe}</div></div>'


_police = None


def titre_pochette(texte):
    """Même découpe que ecrire() dans scene.js : (taille en % de la pochette, lignes)."""
    global _police
    if _police is None:
        import io
        from fontTools.ttLib import TTFont
        f = TTFont(ICI / "assets/fonts/anybody-latin.woff2")
        f.flavor, tampon = None, io.BytesIO()
        f.save(tampon)
        _police = tampon.getvalue()
    import io
    from PIL import ImageFont
    f = ImageFont.truetype(io.BytesIO(_police), 100)
    f.set_variation_by_axes([{b"Weight": 900, b"Width": 125}.get(a["name"], a["default"]) for a in f.get_variation_axes()])
    mots = texte.split(" ")
    for px in range(132, 20, -4):
        lignes, cours = [], ""
        for m in mots:
            e = f"{cours} {m}" if cours else m
            if f.getlength(e) * px / 100 > 920 and cours:
                lignes.append(cours)
                cours = m
            else:
                cours = e
        lignes.append(cours)
        if len(lignes) <= 2 and all(f.getlength(x) * px / 100 <= 920 for x in lignes):
            break
    return px, lignes


def pochette_css(r, rac=""):
    """La pochette d'un projet en HTML : sa couleur, son titre, son image."""
    p, v = PROJETS[r["slug"]], visuel(r)
    pos = f' style="object-position:{r["vignette_pos"]}"' if r.get("vignette_pos") else ""
    px, lignes = titre_pochette(html.unescape(plain(r["titre"])))
    im = img(v, "", rac, extra=pos) if v else '<span class="disque-nu"></span>'
    return (f'<span class="pochette" data-pochette="{r["slug"]}" style="{style(p)}" aria-hidden="true"><span class="pochette-disque"></span>'
            f'<span class="pochette-face"><span class="pochette-titre" style="--tc:{px / 10.24:.2f}cqw">{" <br>".join(html.escape(x, quote=False) for x in lignes)}</span><span class="pochette-image">{im}</span></span></span>')


def puce(c):
    return f'<span class="puce"><b>{c}</b> {C.COMPETENCES[c][0]}</span>'


def single(r, rac=""):
    statut = ' <span class="statut">En cours</span>' if r["en_cours"] else ""
    return f"""<li class="single" data-cat="{r['cat']}" data-encours="{str(r['en_cours']).lower()}"><a href="{rac}realisations/{r['slug']}.html">
{pochette_css(r, rac)}
<span class="single-texte"><span class="single-num">{C.REALISATIONS.index(r) + 1}</span> <span class="single-titre">{t(r['titre'])}{statut}</span>
<span class="single-sous">{t(r['sous_titre'])}</span>
<span class="single-comp">{''.join(puce(c) + ' ' for c in sorted(r['comp']))}</span>
<span class="single-meta"><span>{r['annee']}</span> <span>{t(r['periode'])}</span></span></span></a></li>"""


def fleche(texte, url):
    return f'<a class="renvoi" href="{url}">{texte} {icone("fleche")}</a>'


def zoom(f, leg, r="", cls=""):
    return (f'<figure{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><a class="zoom" href="{r}assets/img/{f}" aria-label="Agrandir l\'image : {plain(leg)}">{img(f, plain(leg), r)}</a>'
            f'<figcaption>{t(leg)}</figcaption></figure>')


NAV = [("index.html", "Accueil"), ("presentation.html", "Présentation")] + B.NAV[1:]


def suite(cle, r="", prec=None):
    """La fin de page : la pochette suivante attend, on clique et elle devient la page."""
    if cle in ALBUMS:
        titre, url, p = dict(POCHETTES)[cle], r + PAGE[cle], ALBUMS[cle]
    else:
        titre, url, p = PAR_SLUG[cle]["titre"], f"{cle}.html", PROJETS[cle]
    autres = ""
    if prec is not None or cle not in ALBUMS or r:
        autres = '<nav class="suite-autres" aria-label="Autres réalisations">'
        if prec:
            autres += f'<a href="{prec["slug"]}.html">{icone("retour")} <span><small>Précédente</small> {t(prec["titre"])}</span></a>'
        autres += f'<a href="{r}realisations.html">Toutes les réalisations</a></nav>'
    mot = "Suivante" if cle not in ALBUMS else "À suivre"
    return f"""<section class="suite" data-suite style="{style(p)}" aria-label="Page suivante">
  <a class="suite-lien" href="{url}"><span class="suite-mot">{mot}</span> <span class="suite-titre">{t(titre)}</span> {icone('fleche', 40)}</a>
  {slot(cle, 'suite', r)}
  {autres}
</section>"""


def infos_son(son):
    """La musique d'une cover : l'instrumentale YouTube du site, et la boucle originale."""
    f, st, marge, boucle = SONS[son]
    page = "accueil" if son == "presentation" else son
    yt, morceau, artiste, chaine = B.MUSIQUES[page]
    return dict(son=son, fichier=f, sontitre=st, marge=marge or "", boucle=boucle or "", sc=B.SOUNDCLOUD.get(page, ""), yt=yt, morceau=morceau, artiste=artiste, chaine=chaine)


def donnees(d):
    return " ".join(f'data-{k}="{html.escape(str(x))}"' for k, x in d.items())


def morceaux(r):
    """Les sept instrumentales au choix, chacune avec sa cover, dans l'ordre du menu."""
    li = ""
    for cle in PAGE:
        d = infos_son(cle)
        li += (f'<li><button type="button" class="morceau" aria-pressed="false" {donnees({k: d[k] for k in ("sc", "yt", "morceau", "artiste", "chaine")})}><img src="{r}assets/pochettes/{cle}.webp" alt="" width="44" height="44" loading="lazy">'
               f'<span><b>{html.escape(d["morceau"])}</b> <small>{html.escape(d["artiste"])}</small></span><i class="morceau-eq" aria-hidden="true"></i></button></li>')
    return li


# ------------------------------------------------------------------ le concert : la première chose qu'on voit
def concert():
    """La première chose qu'on voit, posée par-dessus l'accueil : une pochette de 45 tours trouée, le disque qui tourne dedans,
    et des ondes de couleur qui en partent (dessinées par app.js). « Commencer le concert » : la pochette rejoint
    sa place, se retourne, et les autres se déploient."""
    tour = texte_en_rond("VALENTIN BOUBIL · PORTFOLIO BUT INFORMATIQUE · ", 46, 13)
    return f"""<section class="concert" aria-label="Le concert">
<script>(h=>{{const n=performance.getEntriesByType("navigation")[0];if(location.hash||n&&n.type=="back_forward")document.currentScript.parentNode.remove();else h.add("au-concert")}})(document.documentElement.classList)</script>
<canvas class="concert-ondes" aria-hidden="true"></canvas>
<div class="concert-pochette"><div class="concert-objet">
<div class="concert-vinyle" aria-hidden="true"><svg viewBox="0 0 200 200">{tour}</svg></div>
<div class="concert-face"><p class="concert-nom"><span>Valentin</span> <span>Boubil</span></p></div>
<img class="concert-film" src="assets/img/concert-film.webp" alt="" width="900" height="900">
</div></div>
<div class="concert-lecteur"><i class="concert-touche">{icone('lecture')}</i>
<div><a class="concert-bouton" href="#contenu">Commencer le concert</a>
<p class="concert-qui">Étudiant en <b>2e année de BUT Informatique</b>, parcours <abbr title="{ID['parcours_long']}"><b>IAMSI</b></abbr>, à l'{ID['iut']}.</p></div></div>
</section>
"""


def page(chemin, titre, desc, corps, cle, pal, r="", actif=None, son=None, classe="", fin=""):
    v = {k: hashlib.sha1((ICI / f).read_bytes()).hexdigest()[:8] for k, f in (("css", "assets/css/site.css"), ("js", "assets/js/app.js"), ("sc", "assets/js/scene.js"))}
    liens = "".join(f'<li><a href="{r}{u}"{" aria-current=\"page\"" if u == (actif or chemin) else ""}>{html.escape(l)}</a></li>' for u, l in NAV)
    son = son or "presentation"
    attrs = donnees(dict(cle=cle, **infos_son(son), champ=pal["champ"], palette=style(pal)))
    return f"""<!doctype html>
<html lang="fr" style="{style(pal)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(html.unescape(titre), quote=False)}</title>
<meta name="description" content="{html.escape(html.unescape(desc))}">
<meta name="author" content="{ID['nom']}">
<meta property="og:title" content="{html.escape(html.unescape(titre))}">
<meta property="og:description" content="{html.escape(html.unescape(desc))}">
<meta property="og:type" content="website">
<meta name="theme-color" content="{pal['champ']}">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/anybody-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/atkinson-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/css/site.css?v={v['css']}">
<script>(h=>{{h.add("js");setTimeout(()=>h.contains("pret")||h.remove("js"),location.protocol=="file:"?0:6000)}})(document.documentElement.classList)</script>
<script type="module" src="{r}assets/js/app.js?v={v['js']}" data-scene="./scene.js?v={v['sc']}"></script>
</head>
<body class="{classe}">
{concert() if chemin == "index.html" else ""}<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="barre">
  <a class="marque" href="{r}index.html" aria-label="{ID['nom']}, accueil">{ID['nom']}</a>
  <nav class="menu" id="menu" aria-label="Navigation principale"><ul>{liens}</ul></nav>
  <div class="lecteur" hidden>
    <button type="button" class="lecteur-touche"><span class="lecteur-disque" aria-hidden="true"></span><span class="lecteur-mot">Écouter</span><span class="lecteur-eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></button>
    <button type="button" class="lecteur-plus" aria-expanded="false" aria-controls="reglages" aria-label="Choisir un morceau, régler le volume" title="Choisir un morceau"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 9 7 7 7-7"/></svg></button>
    <div class="reglages" id="reglages" hidden>
      <fieldset class="modes"><legend class="reglages-titre">Lecture</legend>
        <label><input type="radio" name="mode" value="page" checked><span>Par page</span></label><label><input type="radio" name="mode" value="ordre"><span>Playlist</span></label><label><input type="radio" name="mode" value="hasard"><span>Aléatoire</span></label>
      </fieldset>
      <p class="modes-aide" aria-live="polite">Chaque page lance son morceau.</p>
      <p class="reglages-titre" id="titre-morceaux">Choisir un morceau</p>
      <ul class="morceaux" aria-labelledby="titre-morceaux">{morceaux(r)}</ul>
      <button type="button" class="bouton bouton-suivant" hidden>Morceau suivant {icone('fleche')}</button>
      <p class="reglages-source">Instrumentales sur SoundCloud et YouTube. Le lecteur est dans le pied de page.</p>
      <label class="volume">Volume <input type="range" min="0" max="100" value="25"></label>
      <button type="button" class="bouton bouton-boucle">{icone('lecture')} <span>Boucle originale</span></button>
      <p class="reglages-boucle"></p>
      <p class="reglages-etat" role="status"></p>
    </div>
  </div>
  <button type="button" class="menu-touche" aria-expanded="false" aria-controls="menu"><span>Menu</span></button>
</header>
<main id="contenu" tabindex="-1" {attrs}>
{t(corps)}
</main>
<footer class="pied">
  <div class="pied-textes">
  <p class="pied-liens"><a href="mailto:{ID['email']}">{icone('mail')} {ID['email']}</a> <a href="{ID['linkedin']}" rel="me noopener" target="_blank">{icone('linkedin')} LinkedIn</a> <a href="{ID['github']}" rel="me noopener" target="_blank">{icone('github')} GitHub</a> <a href="{r}{ID['cv']}" download>{icone('pdf')} CV en PDF</a></p>
  <p class="pied-mention">{ID['nom']} · décembre 2026 · {ID['iut']}</p>
  </div>
  <aside class="video" aria-label="Musique en cours" hidden><div class="video-ecran"></div><button type="button" class="video-titre" aria-controls="reglages" aria-expanded="false"></button></aside>
</footer>
<div class="annonce" role="status" aria-live="polite"></div>
</body>
</html>
"""


# ------------------------------------------------------------------ pages
def accueil():
    items, liste = "", B.pochettes_accueil()
    for i, (cle, url, nom, info, desc, action) in enumerate(liste):
        cle = "presentation" if cle == "accueil" else cle
        items += (f'<li data-cle="{cle}" {donnees(infos_son(cle))} data-champ="{ALBUMS[cle]["champ"]}" data-palette="{html.escape(style(ALBUMS[cle]))}" data-nom="{html.escape(nom)}" data-desc="{html.escape(desc)}" data-action="{html.escape(action)}" style="{style(ALBUMS[cle])}"><a href="{url}">'
                  f'<img src="assets/pochettes/{cle}.webp" alt="" width="700" height="700"{" loading='lazy'" if i > 2 else ""}>'
                  f'<span class="album-titre">{html.escape(nom)}</span> <span class="album-sous">{html.escape(info)}</span></a></li>')
    premier = liste[0]
    corps = f"""
<section class="scene" aria-label="Accueil" style="--n:{len(POCHETTES)}">
  <div class="scene-fixe">
    <h1 class="nom" data-eq="nom"><span class="nom-mot">Valentin</span> <span class="nom-mot">Boubil</span></h1>
    <p class="scene-qui">Étudiant en <b>2e année de BUT Informatique</b>, parcours <abbr title="{ID['parcours_long']}"><b>IAMSI</b></abbr>, à l'{ID['iut']}.</p>
    <ol class="albums">{items}</ol>
    <div class="scene-choix">
      <p class="choix-titre" aria-live="polite">{html.escape(POCHETTES[0][1])}</p>
      <button type="button" class="choix-son">{icone('lecture')} <b>{B.MUSIQUES['accueil'][1]}</b> · <span>{B.MUSIQUES['accueil'][2]}</span></button>
      <p class="choix-desc">{premier[4]}</p>
      <p class="choix-actions"><a class="bouton bouton-plein choix-ouvrir" href="{premier[1]}"><span>{premier[5]}</span> {icone('fleche')}</a>
      <button type="button" class="rond choix-prec" aria-label="Pochette précédente">{icone('retour')}</button>
      <button type="button" class="rond choix-suiv" aria-label="Pochette suivante">{icone('fleche')}</button></p>
    </div>
  </div>
</section>
<section class="feuille accueil-suite">
  <p class="phrase">Développeur et chef de projet : je code en Java et en PHP, avec une tendance naturelle à prendre la conduite des projets d'équipe.</p>
  <div class="accueil-appel"><p>À la recherche d'une alternance à Montpellier pour la 3e année de BUT, à partir de septembre 2027.</p>
  <p class="actions"><a class="bouton bouton-plein" href="{ID['cv']}" download>{icone('pdf')} CV en PDF</a>
  <a class="bouton" href="contact.html">Me contacter</a></p></div>
</section>
"""
    return page("index.html", f"{ID['nom']} · Portfolio BUT Informatique",
                "Portfolio de Valentin Boubil, étudiant en BUT Informatique parcours IAMSI à l'IUT de Montpellier-Sète.",
                corps, "accueil", ALBUMS["presentation"], classe="p-accueil")


def tete(titre, intro, cle, r="", dessus="", dessous="", cls=""):
    return f"""<header class="tete {cls}">
  <div class="tete-texte">{dessus}{h1(titre)}
  {intro}{dessous}</div>
  {slot(cle, 'tete', r)}
</header>"""


def suivant(cle):
    cles = [c for c, _ in POCHETTES]
    return cles[(cles.index(cle) + 1) % len(cles)]


def section(ident, titre, corps, cls=""):
    return f'<section class="part {cls}" aria-labelledby="{ident}"><h2 id="{ident}">{titre}</h2>\n<div class="part-corps">{corps}</div></section>'


def extrait(page_html, debut, fin):
    """Reprend tel quel un passage d'une page du site actuel (le texte y est écrit dans le gabarit, pas dans contenu.py)."""
    i = page_html.index(debut) + len(debut)
    return page_html[i:page_html.index(fin, i)]


def inter(page_html, ident, balise="</section>"):
    """Ce qui suit le titre d'identifiant donné, jusqu'à la fin de sa section."""
    i = page_html.index(f'id="{ident}"')
    return page_html[page_html.index("</h2>", i) + 5:page_html.index(balise, i)].strip()


def nettoyer(h):
    """Enlève l'habillage de l'ancien site (classes, icônes) d'un passage repris, sans toucher au texte ni aux liens."""
    h = re.sub(r"<svg\b.*?</svg>", "", h, flags=re.S)
    h = re.sub(r' class="(?:texte-courant|presentation-texte|lien-fleche|intro)"', "", h)
    return h


def paras(h):
    return "".join(re.findall(r"<p\b.*?</p>", nettoyer(h), flags=re.S))


def intro_de(h):
    return "<p class=\"chapo\">" + extrait(h, "</h1>\n  <p>", "</p>") + "</p>"


def presentation():
    s = B.page_presentation()
    pp = [p for p in re.findall(r"<p\b.*?</p>", nettoyer(inter(s, "titre-pres")), flags=re.S) if "<a" not in p]
    ors = re.findall(r"<dt>.*?</svg>(.*?)</dt><dd>(.*?)</dd>", s, flags=re.S)
    assert len(pp) == 3 and len(ors) == 3
    disques = "".join(f'<li><span class="or" aria-hidden="true"></span><div><h3>{a}</h3><p>{b}</p></div></li>' for a, b in ors)
    ia = re.search(r'id="titre-iaa">(.*?)</h2>\s*(<p>.*?</p>)', s, flags=re.S)
    corps = tete("En quelques mots", intro_de(s), "presentation") + '<div class="feuille">' + \
        section("titre-pres", "Présentation", f'<div class="grand-texte">{"".join(pp)}</div><p class="renvois">{fleche("Parcours, compétences et projet", "parcours.html")} {fleche("Toutes les passions", "passions.html")}</p>', "part-ouverture") + \
        section("titre-rem", "Disques d'or", f'<ul class="ors">{disques}</ul>') + \
        section("titre-ved", "Réalisations à la une", f'<ol class="singles etagere">{"".join(single(r) for r in sorted((r for r in C.REALISATIONS if r["vedette"]), key=lambda r: r["vedette"]))}</ol><p class="renvois">{fleche(f"Les {N} réalisations", "realisations.html")}</p>', "part-large") + \
        f'<section class="part-champ duo-image" aria-labelledby="titre-iaa"><div><h2 id="titre-iaa">{ia.group(1)}</h2>{ia.group(2)}<p class="renvois">{fleche("Les projets IA et la méthode", "ia.html")}</p></div>{img("ia-scp-cellule.webp", "Le stagiaire SCP devant une cellule de confinement, image d’un épisode".replace("’", "&#39;"))}</section></div>' + suite(suivant("presentation"))
    return page("presentation.html", f"En quelques mots · {ID['nom']}", "Valentin Boubil en quelques mots : parcours, disques d'or, réalisations à la une et méthode avec l'IA.", corps, "presentation", ALBUMS["presentation"], son="presentation")


def realisations():
    s = B.page_realisations()
    groupes = [("Expérience professionnelle", lambda r: r["cat"] == "pro"), ("BUT 2 · 2026–2027", lambda r: r["annee"] == "BUT 2"),
               ("BUT 1 · 2024–2026", lambda r: r["annee"] == "BUT 1"), ("Lycée · STI2D", lambda r: r["annee"] == "Lycée"),
               ("Projets IA et projets en cours", lambda r: r["cat"] == "ia"), ("Projets personnels et bénévolat", lambda r: r["cat"] == "perso")]
    assert [g[0] for g in groupes] == re.findall(r'<section class="groupe"[^>]*><h2>(.*?)</h2>', s)
    blocs = "".join(f'<section class="groupe"><h2>{g}</h2><ol class="singles">{"".join(single(r) for r in C.REALISATIONS if f(r))}</ol></section>' for g, f in groupes)
    filtres = "".join(f'<button type="button" data-filtre="{c}" aria-pressed="false">{l}</button>' for c, (l, _) in C.CATEGORIES.items())
    corps = tete("Réalisations", intro_de(s), "realisations") + f"""<div class="feuille"><div class="filtres" role="group" aria-label="Filtrer par type"><button type="button" data-filtre="tout" aria-pressed="true">Tout</button>{filtres}<button type="button" data-filtre="encours" aria-pressed="false">En cours</button></div>
<p class="filtre-vide" hidden>Aucune réalisation dans cette catégorie pour l'instant.</p>
{blocs}</div>""" + suite(suivant("realisations"))
    return page("realisations.html", f"Réalisations · {ID['nom']}", "Les réalisations de Valentin Boubil : SAÉ du BUT Informatique, projets personnels, projets IA et expériences.", corps, "realisations", ALBUMS["realisations"], son="realisations")


def fiche(r, prec, suiv):
    rr = "../"
    li = lambda xs: "".join(f"<li>{t(x)}</li>" for x in xs)
    volets = r.get("volets", ("Technique et réalisation", "Gestion de projet et analyse"))
    retiens = r.get("volets_retiens", ("Sur le plan technique", "Sur le plan humain"))
    liens = ""
    if r["liens"]:
        liens = '<p class="actions">' + " ".join(f'<a class="bouton" href="{u}" target="_blank" rel="noopener">{l} {icone("externe")}</a>' for l, u in r["liens"]) + "</p>"
    if r.get("reseaux"):
        liens += '<ul class="reseaux" aria-label="Les comptes du projet">' + "".join(
            f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{plat if lang == plat else f"{plat} ({lang})"}">{icone(ic)}<span>{lang}</span></a></li>' for ic, plat, lang, u in r["reseaux"]) + "</ul>"
    preuves = ""
    if r.get("video"):
        v = r["video"]
        if v.get("fichier"):   # vidéo hébergée sur le site
            adresse, yt, note = f'{rr}assets/video/{v["fichier"]}', "", "Vidéo chargée seulement si vous cliquez."
        else:
            yt = B.id_youtube(v["yt"])
            adresse, yt, note = f"https://www.youtube.com/watch?v={yt}", f' data-yt="{yt}"', "Vidéo YouTube, chargée seulement si vous cliquez."
        preuves += (f'<figure class="film"><div class="film-cadre"><a class="film-lien" href="{adresse}"{yt} data-titre="{plain(v["titre"])}" target="_blank" rel="noopener" aria-label="Lire la vidéo : {plain(v["titre"])}">'
                    f'{img(v["affiche"], "", rr)}<span class="film-touche" aria-hidden="true">{icone("lecture")} Voir le trailer</span></a></div>'
                    f'<figcaption>{t(v["legende"])} <small>{note}</small></figcaption></figure>')
    tailles = [Image.open(SITE / "assets/img" / f).size for f, _ in r["preuves"]]
    formes = ["haute" if h > w * 1.15 else "large" if w > h * 1.9 else "" for w, h in tailles]
    seules = [i for i, x in enumerate(formes) if not x and formes[i + 1:i + 2] != ["haute"]]
    if len(seules) % 2 and len(formes) > 1:   # une image sans voisine prend toute la largeur, pour ne pas laisser de trou
        formes[seules[-1]] = "large"
    preuves += "".join(zoom(f, leg, rr, forme) for (f, leg), forme in zip(r["preuves"], formes))
    if r.get("preuve_manquante"):
        preuves += f'<p class="preuve-vide">{t(r["preuve_manquante"])}</p>'
    if r.get("code"):
        preuves += f'<figure class="code"><pre tabindex="0"><code>{html.escape(r["code"]["texte"])}</code></pre><figcaption>{t(r["code"]["legende"])}</figcaption></figure>'
    statut = ' <span class="statut">En cours</span>' if r["en_cours"] else ""
    dessus = f'<p class="fil"><a href="{rr}realisations.html">Réalisations</a> <span aria-hidden="true">/</span> {C.CATEGORIES[r["cat"]][0]}{statut}</p>'
    intro = f'<p class="sous-titre">{t(r["sous_titre"])}</p><p class="chapo">{t(r["resume"])}</p>'
    nb = len(r["preuves"]) + bool(r.get("video"))
    corps = f'<article>{tete(t(r["titre"]), intro, r["slug"], rr, dessus, liens, "tete-fiche")}<div class="feuille">' + f"""
<dl class="credits" aria-label="Fiche d'identité du projet">
<div><dt>Période</dt><dd>{t(r['periode'])}</dd></div><div><dt>Durée</dt><dd>{t(r['duree'])}</dd></div><div><dt>Équipe</dt><dd>{t(r['equipe'])}</dd></div><div><dt>Mon rôle</dt><dd>{t(r['role'])}</dd></div>
<div class="credits-large"><dt>Outils</dt><dd><ul class="outils">{li(r['outils'])}</ul></dd></div><div class="credits-large"><dt>Compétences</dt><dd>{' '.join(puce(c) for c in sorted(r['comp']))}</dd></div></dl>
""" + section("h-contexte", "Contexte", f'<p class="grand-texte">{t(r["contexte"])}</p>') + \
        section("h-fait", "Ce qui a été réalisé", f'<div class="volets"><div><h3>{volets[0]}</h3><ul>{li(r["technique"])}</ul></div><div><h3>{volets[1]}</h3><ul>{li(r["gestion"])}</ul></div></div>') + \
        f'<section class="part-champ contribution" aria-labelledby="h-contrib"><h2 id="h-contrib">Ma contribution</h2><p>{t(r["contribution"])}</p></section>' + \
        (f'<section class="part part-large" aria-labelledby="h-preuves"><h2 id="h-preuves">Preuves</h2><div class="preuves preuves-{min(nb, 4)}">{preuves}</div></section>' if preuves else "") + \
        section("h-ac", "Compétences travaillées", f'<ul class="ac">{li(sorted(r["ac"]))}</ul><p class="capable">{t(r["capable"])}</p>') + \
        section("h-retiens", "Ce que j'en retiens", f'<div class="volets retiens"><div><h3>{retiens[0]}</h3><p>{t(r["retiens_tech"])}</p></div><div><h3>{retiens[1]}</h3><p>{t(r["retiens_humain"])}</p></div></div>') + "</div></article>"
    corps += suite(suiv["slug"] if suiv else "ia", rr, prec)
    return page(f"realisations/{r['slug']}.html", f"{plain(r['titre'])} · {ID['nom']}", plain(r["resume"]), corps, r["slug"], PROJETS[r["slug"]], rr, "realisations.html", SON_CAT[r["cat"]], "p-fiche")


ANNEES = {"A1": (0, 2), "A2": (2, 3), "A3": (3, 4), "A4": (4, 5), "A5": (5, 6), "A6": (6, 7)}


def parcours():
    s = B.page_parcours()
    pistes = ""
    for code, titre, annees, note, _, _, etat in B.PISTES:
        a, b = ANNEES[code]
        st = ' <span class="statut">En lecture</span>' if etat == "ici" else ""
        nt = "" if etat == "ici" else f' <span class="piste-note">{note}</span>'
        pistes += (f'<li class="piste piste-{etat}" style="--a:{a};--b:{b}"><a href="#h-frise"><span class="piste-code">{code}</span> <span class="piste-clip"><b>{titre}</b>{st} <span class="piste-annees">{annees or "Ensuite"}</span>{nt}</span></a></li>')
    etapes = "".join(f'<li class="etape etape-{e["type"]}{" etape-ici" if e.get("ici") else ""}"><span class="etape-date">{e["date"]}</span> <div><h3>{e["titre"]}</h3><p>{t(e["texte"])}</p></div></li>' for e in reversed(C.PARCOURS))
    comp = inter(s, "h-comp")
    comp = re.findall(r"<div><h3>(.*?)</h3><p>(.*?)</p></div>", comp, flags=re.S)
    assert len(comp) == 7
    comp = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in comp)
    boutons = (f'<p class="actions"><a class="bouton bouton-plein" href="{ID["cv"]}" download>{icone("pdf")} Télécharger le CV (PDF)</a> <a class="bouton" href="{ID["linkedin"]}" target="_blank" rel="noopener">{icone("linkedin")} LinkedIn</a> '
               f'<a class="bouton" href="{ID["github"]}" target="_blank" rel="noopener">{icone("github")} GitHub</a></p>')
    cvp = re.search(r"<p>(Version à jour.*?)</p>", s, flags=re.S).group(1)
    titre1 = re.search(r"<h1>(.*?)</h1>", s).group(1)
    corps = tete(titre1, intro_de(s) if "</h1>\n  <p>" in s else "", "parcours", dessous=boutons) + '<div class="feuille">' + \
        f'<section class="part part-large" aria-labelledby="h-face-a"><h2 id="h-face-a">Face A, piste par piste</h2><ol class="arrangement">{pistes}</ol></section>' + \
        section("h-moi", "Présentation", paras(inter(s, "h-moi"))) + \
        section("h-frise", "Chronologie", f'<ol class="frise">{etapes}</ol>') + \
        f'<section class="part-champ" aria-labelledby="h-projet"><h2 id="h-projet">Projet professionnel</h2><div class="trois-temps">{paras(inter(s, "h-projet"))}</div></section>' + \
        section("h-comp", "Compétences et outils", f'<dl class="lexique">{comp}</dl>') + \
        section("h-cv", "Le CV", f'<div class="cv"><div><p>{cvp}</p><p class="actions"><a class="bouton bouton-plein" href="{ID["cv"]}" download>{icone("pdf")} Télécharger le CV</a> <a class="bouton" href="{ID["cv"]}" target="_blank" rel="noopener">Ouvrir dans le navigateur {icone("externe")}</a></p></div>'
                f'<a class="cv-apercu" href="{ID["cv"]}" target="_blank" rel="noopener">{img("cv-apercu.webp", "Aperçu de la première page du CV de Valentin Boubil")}</a></div>') + "</div>" + suite(suivant("parcours"))
    return page("parcours.html", f"Parcours & CV · {ID['nom']}", "Parcours de formation, expériences, compétences, projet professionnel et CV de Valentin Boubil.", corps, "parcours", ALBUMS["parcours"], son="parcours")


def ia():
    s = B.page_ia()
    a = inter(s, "h-apprendre")
    intro, prochaine = re.search(r'<p class="intro">(.*?)</p>', a, flags=re.S).group(1), re.search(r'<p class="prochaine">(.*?)</p>', a, flags=re.S).group(1)
    ateliers = re.findall(r"<li><h3><span>(.*?)</span> (.*?)</h3>\s*<p>(.*?)</p></li>", a, flags=re.S)
    regles = re.findall(r"<li><h3>(.*?)</h3><p>(.*?)</p></li>", inter(s, "h-methode"), flags=re.S)
    assert len(ateliers) == 3 and len(regles) == 4
    at = "".join(f'<li><h3><span>{x}</span> {y}</h3><p>{z}</p></li>' for x, y, z in ateliers)
    rg = "".join(f"<li><h3>{x}</h3><p>{y}</p></li>" for x, y in regles)
    lst = lambda f: f'<ol class="singles">{"".join(single(r) for r in C.REALISATIONS if f(r))}</ol>'
    corps = tete("IA &amp; projets", intro_de(s), "ia") + '<div class="feuille">' + \
        section("h-apprendre", "Apprendre à construire avec l'IA", f'<p class="grand-texte">{intro}</p><ul class="ateliers">{at}</ul><p class="prochaine">{prochaine}</p>') + \
        section("h-methode", "La méthode", f'<ol class="regles">{rg}</ol>') + \
        f'<section class="part part-large" aria-labelledby="h-proj-ia"><h2 id="h-proj-ia">Projets réalisés avec l\'IA</h2>{lst(lambda r: r["cat"] == "ia")}</section>' + \
        f'<section class="part part-large" aria-labelledby="h-encours"><h2 id="h-encours">Autres projets en cours</h2>{lst(lambda r: r["en_cours"] and r["cat"] != "ia")}</section>' + \
        f'<section class="part-champ" aria-labelledby="h-lien"><h2 id="h-lien">Le lien avec IAMSI</h2>{paras(inter(s, "h-lien"))}</section></div>' + suite(suivant("ia"))
    return page("ia.html", f"IA & projets · {ID['nom']}", "Comment Valentin Boubil utilise l'intelligence artificielle : comptes vidéo bilingues, jeux et méthode de travail.", corps, "ia", ALBUMS["ia"], son="ia")


def apprentissage():
    s = B.page_apprentissage()
    blocs = ""
    for code, nom, niveau, acs in B.APPRENTISSAGE:
        lignes = "".join(f'<tr><th scope="row">{ac}</th><td>{re.sub(chr(32) + "class=.lien-trace.", "", B.traces(tr))} {t(note)}</td></tr>' for ac, tr, note in acs)
        ce = "".join(f'<tr><th scope="row">{c}</th><td>{re.sub(chr(32) + "class=.lien-trace.", "", B.traces(tr))}</td></tr>' for c, tr in B.COMPOSANTES[code])
        blocs += (f'<section class="competence"><h3><b>{code}</b> {nom}</h3><p class="niveau">Niveau 2 : {niveau}</p>'
                  f'<table><thead><tr><th scope="col">Apprentissage critique</th><th scope="col">Mise en pratique et traces</th></tr></thead><tbody>{lignes}</tbody></table>'
                  f'<table class="composantes"><thead><tr><th scope="col">Composante essentielle</th><th scope="col">Comment je la mets en œuvre</th></tr></thead><tbody>{ce}</tbody></table></section>')
    notes, voies = dict(C.NOTES_BUT1), ""
    for code, (_, long) in C.COMPETENCES.items():
        pos, moy = C.POSITIONNEMENT_BUT1[code], float(notes[code].replace(",", "."))
        voies += (f'<li class="voie"><div class="voie-tete"><b>{code}</b> <h3>{long}</h3></div>'
                  f'<div class="faders"><p class="fader" style="--v:{moy / 20:.3f}"><span class="fader-nom">Moyenne de l\'année</span> <span class="fader-val">{notes[code]}<small> /20</small></span><i aria-hidden="true"></i></p>'
                  f'<p class="fader fader-auto" style="--v:{pos / 100:.3f}"><span class="fader-nom">Auto-positionnement</span> <span class="fader-val">{pos}<small> %</small></span><i aria-hidden="true"></i></p></div>'
                  f'<p class="voie-note">{B.BILAN_BUT1[code]}</p></li>')
    ib = re.search(r'id="h-bilan">.*?<p class="intro">(.*?)</p>', s, flags=re.S).group(1)
    corps = tete("Portfolio d'apprentissage", intro_de(s), "apprentissage") + '<div class="feuille">' + \
        f'<section class="part part-large" aria-labelledby="h-n2"><h2 id="h-n2">Compétences de niveau 2</h2><div class="competences">{blocs}</div></section>' + \
        f'<section class="part part-large" aria-labelledby="h-bilan"><h2 id="h-bilan">Bilan de la 1re année</h2><p class="grand-texte">{ib}</p><ol class="console">{voies}</ol></section></div>' + suite(suivant("apprentissage"))
    return page("apprentissage.html", f"Portfolio d'apprentissage · {ID['nom']}", "Portfolio d'apprentissage de Valentin Boubil : compétences du BUT Informatique, apprentissages critiques et traces.", corps, "apprentissage", ALBUMS["apprentissage"], son="apprentissage")


def passions():
    s = B.page_passions()
    blocs = ""
    for i, p in enumerate(C.PASSIONS, start=1):
        liens = []
        for lib, url in p["liens"]:
            url = ID["soundcloud"] if url == "soundcloud" else url
            liens.append(f'<a class="bouton" href="{url}" target="_blank" rel="noopener">{lib} {icone("externe")}</a>')
        if p.get("projet"):
            r = PAR_SLUG[p["projet"]]
            liens.append(fleche(f"Réalisation liée : {r['titre']}", f"realisations/{r['slug']}.html"))
        albums = ""
        if p.get("albums"):
            albums = '<ul class="disques-aimes" aria-label="Albums qui tournent en boucle">' + "".join(f"<li><b>{a}</b> <span>{art}</span></li>" for a, art in p["albums"]) + "</ul>"
        photos = "".join(zoom(f, leg, "", opt[0] if opt else "") for f, leg, *opt in p["photos"])
        blocs += (f'<li class="passion" id="{p["cle"]}"><div class="passion-texte"><h2><span class="piste-code">B{i}</span> {p["titre"]}</h2><p>{p["texte"]}</p>{albums}'
                  f'<p class="actions">{" ".join(liens)}</p></div><div class="passion-photos passion-photos-{min(len(p["photos"]), 3)}">{photos}</div></li>')
    som = "".join(f'<li><a href="#{p["cle"]}"><span class="piste-code">B{i}</span> {p["titre"]}</a></li>' for i, p in enumerate(C.PASSIONS, start=1))
    corps = tete("Passions", intro_de(s), "passions", dessous=f'<nav aria-label="Les passions"><ol class="sommaire">{som}</ol></nav>') + \
        f'<div class="feuille"><section aria-label="Les passions, piste par piste"><ol class="passions">{blocs}</ol></section></div>' + suite(suivant("passions"))
    return page("passions.html", f"Passions · {ID['nom']}", "Les passions de Valentin Boubil : jeux vidéo, montage vidéo, musique, sport, manga et GeoGuessr.", corps, "passions", ALBUMS["passions"], son="passions")


def contact():
    s = B.page_contact()
    lignes = re.findall(r"<div><dt>(.*?)</dt><dd>(.*?)</dd></div>", s, flags=re.S)
    assert len(lignes) == 5
    dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in lignes)
    corps = tete("Contact", intro_de(s), "contact") + f"""<div class="feuille"><section class="courrier" aria-label="Coordonnées"><h2>Par e-mail</h2>
<p class="courrier-adresse"><a href="mailto:{ID['email']}">{ID['email'].replace('@', '<wbr>@')}</a></p>
<p class="actions"><a class="bouton bouton-plein" href="mailto:{ID['email']}?subject=Portfolio">{icone('mail')} Écrire un e-mail</a> <button type="button" class="bouton" data-copier="{ID['email']}">{icone('copier')} <span>Copier l'adresse</span></button></p>
<dl class="lexique">{dl}</dl></section>""" + section("h-recherche", "Recherche actuelle", f'<div class="grand-texte">{paras(inter(s, "h-recherche"))}</div>') + "</div>" + suite(suivant("contact"))
    return page("contact.html", f"Contact · {ID['nom']}", "Contacter Valentin Boubil : e-mail, LinkedIn, GitHub et CV.", corps, "contact", ALBUMS["contact"], son="contact")


def introuvable():
    s = B.page_404()
    corps = tete("Sillon rayé", intro_de(s), "introuvable", dessous='<p class="actions"><a class="bouton bouton-plein" href="index.html">Retour à l\'accueil</a> <a class="bouton" href="realisations.html">Réalisations</a></p>', cls="tete-seule")
    return page("404.html", f"Page introuvable · {ID['nom']}", "Page introuvable.", corps, "introuvable", ALBUMS["introuvable"])


def main():
    sorties = {"index.html": accueil(), "presentation.html": presentation(), "realisations.html": realisations(), "parcours.html": parcours(), "ia.html": ia(),
               "apprentissage.html": apprentissage(), "passions.html": passions(), "contact.html": contact(), "404.html": introuvable()}
    o = C.REALISATIONS
    for i, r in enumerate(o):
        sorties[f"realisations/{r['slug']}.html"] = fiche(r, o[i - 1] if i else None, o[i + 1] if i + 1 < len(o) else None)
    (ICI / "realisations").mkdir(exist_ok=True)
    # la page 404 est servie à n'importe quelle adresse : ses liens partent de la racine
    sorties["404.html"] = re.sub(r'(href|src)="(?![a-z]+:|[#/])([^"]*)"', r'\1="/\2"', sorties["404.html"])
    for ch, h in sorties.items():
        (ICI / ch).write_text(B.typographie(h), encoding="utf-8")
    (ICI / "assets/js/pochettes.js").write_text(
        "// Généré par build.py : titres, couleurs et images des pochettes.\nexport default " + json.dumps({
            **{c: dict(titre=n, album=1, url=PAGE[c], num=f"{i:02d}", info=x[3], **ALBUMS[c]) for i, ((c, n), x) in enumerate(zip(POCHETTES, B.pochettes_accueil()), 1)},
            "introuvable": dict(titre="Sillon rayé", album=1, url="404.html", **ALBUMS["introuvable"]),
            **{r["slug"]: dict(titre=plain(r["titre"]).replace("&#x27;", "'").replace("&amp;", "&"), img=visuel(r), pos=r.get("vignette_pos", ""), url=f"realisations/{r['slug']}.html", **PROJETS[r["slug"]]) for r in o}},
            ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")
    print(f"{len(sorties)} pages générées")


if __name__ == "__main__":
    main()
