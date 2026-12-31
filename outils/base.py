# Textes de l'interface et fonctions partagées, importés par build.py. Ce fichier ne génère plus de pages lui-même.
"""Génère toutes les pages HTML du portfolio à partir de outils/contenu.py.

    python3 outils/build.py

Les pages sont écrites à la racine du dépôt (prêtes pour GitHub Pages).
"""
import hashlib
import html
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contenu as C  # noqa: E402
import dessins as D  # noqa: E402

# Empreinte des fichiers : le navigateur recharge la feuille et le script dès qu'ils changent (pas de mélange d'anciennes et de nouvelles versions).
_RACINE = Path(__file__).resolve().parent.parent
VERSION_SON = ""
VERSION = {"css": "", "js": ""}

RACINE = Path(__file__).resolve().parent.parent
ID = C.IDENTITE
PAR_SLUG = {r["slug"]: r for r in C.REALISATIONS}
NUM = {r["slug"]: i for i, r in enumerate(C.REALISATIONS, start=1)}  # numéro de repère unique

NAV = [
    ("index.html", "Accueil"),
    ("realisations.html", "Réalisations"),
    ("ia.html", "IA & projets"),
    ("apprentissage.html", "Apprentissage"),
    ("parcours.html", "Parcours & CV"),
    ("passions.html", "Passions"),
    ("contact.html", "Contact"),
]


# --------------------------------------------------------------------------- outils
def t(s):
    """Texte riche : [[...]] devient une zone à compléter."""
    return re.sub(r"\[\[(.+?)\]\]", r'<mark class="a-completer" title="À compléter">\1</mark>', s, flags=re.S)


def plain(s):
    return html.escape(re.sub(r"\[\[(.+?)\]\]", r"\1", re.sub(r"<[^>]+>", "", s)))


def mini_disque(taille=26, etiquette="#ff5f45", classe="marque-disque"):
    """Petit vinyle : disque noir, sillons, étiquette colorée."""
    return (f'<svg class="{classe}" width="{taille}" height="{taille}" viewBox="0 0 32 32" aria-hidden="true">'
            '<circle cx="16" cy="16" r="15.5" fill="#12061a" stroke="#8a6496"/>'
            '<circle cx="16" cy="16" r="12" fill="none" stroke="#553c5e" stroke-width=".8"/>'
            '<circle cx="16" cy="16" r="9.5" fill="none" stroke="#553c5e" stroke-width=".8"/>'
            f'<circle cx="16" cy="16" r="6" fill="{etiquette}"/><circle cx="16" cy="16" r="1.4" fill="#12061a"/>'
            '<path d="M7 9.5 A11 11 0 0 1 12 6" stroke="#fff3d8" stroke-opacity=".35" stroke-width="1.2" fill="none" stroke-linecap="round"/></svg>')


def symbole(cat, taille=18):
    """Symboles des catégories, des objets de musique dessinés en SVG (une couleur par catégorie)."""
    if cat == "academique":    # vinyle
        forme = ('<circle cx="10" cy="10" r="8" fill="none" stroke="var(--c-academique)" stroke-width="1.7"/>'
                 '<circle cx="10" cy="10" r="4.6" fill="none" stroke="var(--c-academique)" stroke-width=".9" opacity=".6"/>'
                 '<circle cx="10" cy="10" r="1.9" fill="var(--c-academique)"/>')
    elif cat == "perso":       # cassette
        forme = ('<rect x="1.8" y="4.2" width="16.4" height="11.6" rx="1.8" fill="none" stroke="var(--c-perso)" stroke-width="1.7"/>'
                 '<circle cx="7" cy="9.4" r="1.8" fill="none" stroke="var(--c-perso)" stroke-width="1.4"/>'
                 '<circle cx="13" cy="9.4" r="1.8" fill="none" stroke="var(--c-perso)" stroke-width="1.4"/>'
                 '<path d="M6 15.8 L7.4 13.2 H12.6 L14 15.8" fill="none" stroke="var(--c-perso)" stroke-width="1.2"/>')
    elif cat == "ia":          # forme d'onde
        forme = ('<g stroke="var(--c-ia)" stroke-width="1.9" stroke-linecap="round">'
                 + "".join(f'<line x1="{x}" y1="{10 - h}" x2="{x}" y2="{10 + h}"/>' for x, h in ((2.5, 1.5), (6.2, 4.5), (10, 7.5), (13.8, 3.5), (17.5, 5.5)))
                 + '</g>')
    elif cat == "pro":         # casque
        forme = ('<path d="M3.2 12.5 V10 A6.8 6.8 0 0 1 16.8 10 V12.5" fill="none" stroke="var(--c-pro)" stroke-width="1.7"/>'
                 '<rect x="1.8" y="11.2" width="4" height="6.2" rx="1.4" fill="var(--c-pro)"/>'
                 '<rect x="14.2" y="11.2" width="4" height="6.2" rx="1.4" fill="var(--c-pro)"/>')
    else:                      # étape du parcours
        forme = '<circle cx="10" cy="10" r="8.5" fill="var(--noir)" stroke="var(--blanc)" stroke-width="1.2"/><circle cx="10" cy="10" r="3" fill="var(--rouge)"/>'
    return f'<svg class="sym" width="{taille}" height="{taille}" viewBox="0 0 20 20" aria-hidden="true">{forme}</svg>'


ICONES = {
    "mail": '<path d="M3 6h18v12H3z" fill="none"/><path d="m3 7 9 6 9-6" fill="none"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="2" fill="none"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7" fill="none"/>',
    "github": '<path d="M9 19c-4 1.5-4-2-6-2.5m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12 12 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21" fill="none"/>',
    "pdf": '<path d="M6 3h8l4 4v14H6z" fill="none"/><path d="M14 3v4h4M9 13h6M9 17h6" fill="none"/>',
    "instagram": '<rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none"/><circle cx="12" cy="12" r="4" fill="none"/><path d="M17 7h.01" fill="none"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="4" fill="none"/><path d="M10 9.5v5l4.5-2.5z" fill="currentColor" stroke="none"/>',
    "soundcloud": '<path d="M9 17V9M12 17V7.5M6 17v-6M3 17v-3M15 17V8a5 5 0 0 1 5 5 2.5 2.5 0 0 1-1 4z" fill="none"/>',
    "tiktok": '<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5M14 3c.5 2.5 2.5 4.5 5 4.5" fill="none"/>',
    "fleche": '<path d="M5 12h14M13 6l6 6-6 6" fill="none"/>',
    "retour": '<path d="M19 12H5M11 6l-6 6 6 6" fill="none"/>',
    "copier": '<rect x="8" y="8" width="12" height="12" fill="none"/><path d="M16 8V4H4v12h4" fill="none"/>',
    "externe": '<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6" fill="none"/>',
    "jeux": '<rect x="2.5" y="7" width="19" height="11" rx="5.5" fill="none"/><path d="M7 10.5v4M5 12.5h4" fill="none"/><path d="M15.5 11.5h.01M18 13.5h.01" fill="none"/>',
    "montage": '<rect x="3" y="9" width="18" height="11" rx="1.5" fill="none"/><path d="M3 9l2.5-5 15 0L18 9M8.5 4 6.5 9M14 4l-2 5" fill="none"/>',
    "musique": '<path d="M9 18V5l11-2v13" fill="none"/><circle cx="6.5" cy="18" r="2.5" fill="none"/><circle cx="17.5" cy="16" r="2.5" fill="none"/>',
    "sport": '<circle cx="12" cy="12" r="9" fill="none"/><path d="M12 7.5l4.3 3.1-1.6 5H9.3l-1.6-5z" fill="none"/><path d="M12 3v4.5M20.6 9.2l-4.3 1.4M17.3 19.3l-2.6-3.7M6.7 19.3l2.6-3.7M3.4 9.2l4.3 1.4" fill="none"/>',
    "mangas": '<path d="M12 6.5C10 5 7 4.5 3 5v13c4-.5 7 0 9 1.5 2-1.5 5-2 9-1.5V5c-4-.5-7 0-9 1.5zM12 6.5v13" fill="none"/>',
    "geo": '<circle cx="12" cy="12" r="9" fill="none"/><ellipse cx="12" cy="12" rx="4" ry="9" fill="none"/><path d="M3 12h18" fill="none"/>',
    "lecture": '<path d="M7 4.5v15l12-7.5z" fill="currentColor" stroke="none"/>',
    "pause": '<path d="M7 5v14M17 5v14" fill="none" stroke-width="3"/>',
    "suivant": '<path d="M5 5v14l10-7z" fill="currentColor" stroke="none"/><path d="M18.5 5v14" fill="none" stroke-width="2.6"/>',
    "precedent": '<path d="M19 5v14L9 12z" fill="currentColor" stroke="none"/><path d="M5.5 5v14" fill="none" stroke-width="2.6"/>',
    "lieu": '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z" fill="none"/><circle cx="12" cy="9.5" r="2.5" fill="none"/>',
}


_BALISES = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<pre\b.*?</pre>|<code\b.*?</code>|<[^>]+>)", re.S)


def typographie(doc):
    """Espaces insécables à la française dans le texte (jamais dans les balises, le code ou les scripts) :
    fine avant ? ! ; et dans les guillemets, insécable avant les deux-points."""
    morceaux = _BALISES.split(doc)
    for i, m in enumerate(morceaux):
        if not m or m.startswith("<"):
            continue
        m = re.sub(r"[ \u00a0]([?!;])", "\u202f\\1", m)
        m = re.sub(r" :(?=[\s<]|$)", "\u00a0:", m)
        m = m.replace("« ", "«\u202f").replace(" »", "\u202f»")
        morceaux[i] = m
    return "".join(morceaux)


def icone(nom, taille=18):
    return (f'<svg class="ico" width="{taille}" height="{taille}" viewBox="0 0 24 24" aria-hidden="true" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONES[nom]}</svg>')


def puce_comp(code):
    court, long = C.COMPETENCES[code]
    return f'<span class="comp" title="{html.escape(long)}"><b>{code}</b> {court}</span>'


# --------------------------------------------------------------------------- gabarit
def page(nom_fichier, titre, description, corps, racine="", actif=None, classe="", deck=None, etiquette=None):
    """Une page complète. La platine (div.lecteur) est hors du contenu : avec JavaScript, le site change
    seulement <main> d'une page à l'autre et la platine reste en place, musique comprise."""
    r = racine
    liens = []
    for href, lib in NAV:
        courant = ' aria-current="page"' if href == actif else ""
        liens.append(f'<li><a href="{r}{href}"{courant}>{lib}</a></li>')
    nav = "".join(liens)
    cle = deck or PAGE_CLE.get(actif) or "accueil"
    # l'étiquette du logo : la cire du disque de la page, ou son étiquette quand la cire est trop sombre pour la nuit
    q = PALETTES[cle]
    marque = mini_disque(etiquette="#ff5f45" if cle == "accueil" else q["v1"] if contraste(q["v1"], NUIT) >= 3 else q["v2"])
    entete_page = '<header class="page-tete">'
    if entete_page in corps:
        debut = corps.index(entete_page)
        # le bouton Écouter puis la place de la platine se mettent juste après le texte d'introduction
        # (sur grand écran la platine part dans la colonne de droite, sur téléphone elle reste sous l'intro)
        intro = corps.index("</p>", debut) + 4
        ajout = ("\n  " + ecoute(cle) if cle in MUSIQUES else "") + PLACE_PLATINE
        corps = corps[:intro] + ajout + corps[intro:]
        corps = corps[:debut] + '<header class="page-tete avec-deck">' + corps[debut + len(entete_page):]
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="dark">
<style>html{{background:#1f0d29}}</style>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="author" content="{ID['nom']}">
<meta property="og:title" content="{titre}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#1f0d29">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}assets/fonts/dela-gothic-one-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/css/site.css?v={VERSION['css']}">
<script>document.documentElement.classList.add("js")</script>
<script src="{r}assets/js/site.js?v={VERSION['js']}" defer></script>
</head>
<body class="{classe}">
<a class="evitement" href="#contenu">Aller au contenu</a>
<div class="feuille">
<header class="entete">
  <a class="marque" href="{r}index.html">
    {marque}
    <span class="marque-nom">{ID['nom']}</span>
    <span class="marque-feuille">BUT Informatique · {ID['parcours']}</span>
  </a>
  <details class="menu">
    <summary><span>Menu</span><span class="burger" aria-hidden="true"></span></summary>
    <nav aria-label="Navigation principale"><ul>{nav}</ul></nav>
  </details>
  <nav class="nav-large" aria-label="Navigation principale"><ul>{nav}</ul></nav>
</header>
<main id="contenu" {attrs_disque(cle, etiquette)}>
{t(corps)}
</main>
<footer class="pied">
  <div class="pied-contact">
    <a href="mailto:{ID['email']}">{icone('mail')}<span>{ID['email']}</span></a>
    <a href="{ID['linkedin']}" rel="me noopener" target="_blank">{icone('linkedin')}<span>LinkedIn</span></a>
    <a href="{ID['github']}" rel="me noopener" target="_blank">{icone('github')}<span>GitHub</span></a>
    <a href="{r}{ID['cv']}" download>{icone('pdf')}<span>CV en PDF</span></a>
  </div>
  <p class="pied-mention">Pressage test · décembre 2026 · {ID['iut']}</p>
</footer>
</div>
{lecteur(cle, etiquette)}
</body>
</html>
"""


# L'emplacement réservé à la platine dans l'en-tête des pages : la platine (hors du contenu) vient s'y poser.
PLACE_PLATINE = '<div class="place-platine" aria-hidden="true"></div>'


def lecteur(cle, etiquette=None):
    """La platine du site, la même sur toutes les pages, et le panneau vidéo qui apparaît pendant la musique."""
    # le petit script place la platine sur son emplacement avant le premier affichage (pas de saut)
    return f"""<aside class="lecteur" aria-label="Platine et musique">
  <div class="lecteur-platine"><div class="deck-cadre">{tourne_disque(cle, titre=etiquette)}{bouton_platine()}</div></div>
  <div class="lecteur-video" hidden>
    <div class="lecteur-ecran"></div>
    <div class="lecteur-bas"><p class="lecteur-titre"></p>
    <button type="button" class="lecteur-arret">{icone("pause", 14)}<span>Arrêter</span></button></div>
  </div>
</aside>
<script>(function(){{var p=document.querySelector("main .place-platine"),l=document.querySelector(".lecteur-platine");if(!p||!l||!p.offsetWidth)return;var r=p.getBoundingClientRect();l.style.top=r.top+scrollY+"px";l.style.left=r.left+scrollX+"px";l.style.width=r.width+"px";document.querySelector(".lecteur").classList.add("place")}})()</script>"""


def attrs_disque(cle, etiquette=None):
    """Ce que la platine doit savoir de la page : le disque (couleurs, étiquette, bras) et sa musique."""
    p = PALETTES[cle]
    a = dict(cle=cle, titre=p["titre"], etiquette=(etiquette or p["titre"]).upper(),
             sous="Valentin Boubil" if cle == "accueil" else "Face A · 33⅓",
             v1=p["v1"], v2=p["v2"], v3=p["v3"], v4=p["v4"],
             bras=BRAS_ICI if cle == "parcours" else angle_deck(118))
    if cle in MUSIQUES:
        yt, morceau, artiste, chaine = MUSIQUES[cle]
        a.update(yt=yt, morceau=morceau, artiste=artiste, chaine=chaine)
    return " ".join(f'data-{k}="{html.escape(str(v))}"' for k, v in a.items())


# --------------------------------------------------------------------------- le disque du parcours
# Sur la page Parcours, le disque de la platine est pressé en pistes : une bande de sillons par étape,
# de l'extérieur (bac STI2D) vers le centre (après le BUT), comme sur un vrai vinyle.
PISTES = [
    # (code, titre, années, note, rayon extérieur, rayon intérieur, état), rayons sur le disque de la platine (R 170)
    ("A1", "Bac STI2D", "2022–2024", "Lycée Jean Mermoz, Montpellier", 166, 148, "passe"),
    ("A2", "BUT 1", "2024–2025", "IUT de Montpellier-Sète", 145, 129, "passe"),
    ("A3", "BUT 1, redoublement", "2025–2026", "Une deuxième 1re année", 126, 110, "passe"),
    ("A4", "BUT 2 · IAMSI", "2026–2027", "En lecture", 107, 91, "ici"),
    ("A5", "BUT 3", "2027–2028", "En alternance, à trouver", 88, 75, "avenir"),
    ("A6", "Après le BUT", "", "Intégration et pilotage de SI", 72, 61, "avenir"),
]


def pistes_disque():
    """Les bandes du disque du parcours, dessinées dans la platine (visibles seulement sur la page Parcours)."""
    bandes = []
    for code, _, _, _, r_ext, r_int, etat in PISTES:
        sillons = "".join(f'<circle cx="{DX}" cy="{DY}" r="{r / 10}"/>' for r in range(r_int * 10 + 12, r_ext * 10 - 5, 24))
        bandes.append(f'<g class="bande bande-{etat}" data-piste="{code}">'
                      f'<circle cx="{DX}" cy="{DY}" r="{(r_ext + r_int) / 2}" class="bande-fond" stroke-width="{r_ext - r_int}"/>'
                      f'<g class="bande-sillons">{sillons}</g></g>')
    return f'<g class="deck-pistes">{"".join(bandes)}</g>'


def tracklist():
    """La tracklist A1 à A6 de la page Parcours : survoler une piste y pose le bras de la platine."""
    lignes = []
    for code, titre, annees, note, r_ext, r_int, etat in PISTES:
        statut = ' <span class="statut">En lecture</span>' if etat == "ici" else ""
        note_txt = "" if etat == "ici" else f'<span class="piste-note">{note}</span>'
        cls = f"piste-{etat}" + (" actif" if etat == "ici" else "")
        lignes.append(
            f'<li class="{cls}" data-piste="{code}" data-angle="{angle_deck((r_ext + r_int) / 2)}">'
            f'<a href="parcours.html#h-frise"><span class="piste-code">{code}</span>'
            f'<span class="piste-titre">{titre}{statut}</span>'
            f'<span class="piste-annees">{annees or "Ensuite"}</span>{note_txt}</a></li>')
    return "".join(lignes)


# --------------------------------------------------------------------------- disques par page
# Une couleur de vinyle par page, reprise des pochettes préférées de Valentin (couleurs seulement).
# v1 : cire du disque, v2 : étiquette, v3 : texte de l'étiquette, v4 : sillons.
PALETTES = {
    "accueil":       dict(v1="#161617", v2="#d6d6d2", v3="#0c0c0d", v4="rgba(255,255,255,.07)", titre="Accueil"),  # A Great Chaos
    "parcours":      dict(v1="#6b2fa0", v2="#f06aa6", v3="#1a0b24", v4="rgba(0,0,0,.3)", titre="Parcours & CV"),   # Graduation
    "realisations":  dict(v1="#f2b33d", v2="#2f5fb3", v3="#ffffff", v4="rgba(0,0,0,.2)", titre="Réalisations"),   # Astroworld
    "ia":            dict(v1="#7d1a1d", v2="#c9c3bd", v3="#0c0c0d", v4="rgba(0,0,0,.35)", titre="IA & projets"),  # Hurry Up Tomorrow
    "apprentissage": dict(v1="#1a0d0a", v2="#e2431e", v3="#0c0c0d", v4="rgba(0,0,0,.32)", titre="Apprentissage"),  # Life of a Don
    "passions":      dict(v1="#f28dbb", v2="#3a0f24", v3="#fde8f1", v4="rgba(0,0,0,.18)", titre="Passions"),      # Pink Tape
    "contact":       dict(v1="#e3262b", v2="#0c0c0d", v3="#f3f2ee", v4="rgba(0,0,0,.3)", titre="Contact"),        # Whole Lotta Red
    "introuvable":   dict(v1="#0a0a0b", v2="#f3f2ee", v3="#b81419", v4="#262324", titre="Sillon rayé"),
}
PAGE_CLE = {"parcours.html": "parcours", "realisations.html": "realisations", "ia.html": "ia",
            "apprentissage.html": "apprentissage", "passions.html": "passions", "contact.html": "contact"}


# instrumentales jouées par la platine de chaque page (vidéos YouTube intégrées, chargées seulement au clic)
MUSIQUES = {
    "accueil":       ("bE0wkorzLgY", "i need u", "Ken Carson", "redpath"),
    "parcours":      ("-FJoTupdY58", "I Wonder", "Kanye West", "Ace"),
    "realisations":  ("BLl8FzWa0ag", "ASTROTHUNDER", "Travis Scott", "untit!ed beats"),
    "ia":            ("LiXIoqGXfh8", "Timeless", "The Weeknd", "The Weeknd - Topic"),
    "apprentissage": ("F21p4NMBLoA", "Drugs N Hella Melodies", "Don Toliver", "Rockstar Beats"),
    "passions":      ("ISXMByV8q8k", "x2", "Lil Uzi Vert", "und3rwrld4"),
    "contact":       ("rDOPUUTplRI", "ILoveUIHateU", "Playboi Carti", "cashnitro"),
}

# Le même morceau sur SoundCloud (adresse après soundcloud.com/). Sans adresse, ou si le morceau disparaît, la vidéo YouTube prend le relais.
SOUNDCLOUD = {
    "accueil": "rhys-jenkins-556275090/ken-carson-i-need-u-instrumental",
    "realisations": "b-u-n-n-724684642/travis-scott-astrothunder",
    "passions": "lord_xtg/lil-uzi-vert-x2-instrumental",
    "contact": "vince-paul-329088795/playboi-carti-iloveuihateu-instrumental",
}


# touche START/STOP du socle : position dans le viewBox de la platine (x, y, largeur, hauteur)
def bouton_platine():
    x, y, l, h, vl, vh = 38, 356, 64, 32, 440, 400
    pos = f"left:{x / vl * 100:.2f}%;top:{y / vh * 100:.2f}%;width:{l / vl * 100:.2f}%;height:{h / vh * 100:.2f}%"
    return (f'<button type="button" class="deck-lecture" style="{pos}" aria-pressed="false" aria-label="Start / stop : lire ou arrêter la musique">'
            f'<span class="touche-icones">{icone("lecture", 12)}{icone("pause", 12)}</span></button>')


def bloc_ecoute(yt, morceau, artiste, chaine, classe="", choix=""):
    return (f'<div class="ecoute{classe}" data-yt="{yt}" data-titre="{html.escape(morceau)} (instrumentale), {html.escape(artiste)}">'
            f'<button type="button" class="bouton ecoute-bouton" aria-pressed="false">'
            f'<span class="ecoute-on">{icone("lecture", 16)} Écouter</span><span class="ecoute-off">{icone("pause", 16)} Couper le son</span></button>'
            f'<p class="ecoute-titre"><b>{html.escape(morceau)}</b> · {html.escape(artiste)}, instrumentale'
            f'<small>Vidéo YouTube de {html.escape(chaine)}, chargée seulement si vous cliquez.</small></p>'
            f'{choix}</div>')


def ecoute(cle):
    return bloc_ecoute(*MUSIQUES[cle])


def id_youtube(lien):
    """Identifiant d'une vidéo à partir d'un lien YouTube (ou de l'identifiant lui-même)."""
    m = re.search(r"(?:v=|youtu\.be/|embed/|shorts/)([\w-]{11})", lien)
    return m.group(1) if m else lien.strip()


def style_palette(cle):
    p = PALETTES[cle]
    return f"--v1:{p['v1']};--v2:{p['v2']};--v3:{p['v3']};--v4:{p['v4']}"


# tourne-disque : viewBox 440 x 400, disque centré en (190, 200)
DX, DY, DR = 190, 200, 170
DPIVOT, DPOINTE = (398, 56), (-12, 262)    # pivot du bras, pointe du bras au repos (relative au pivot)


def angle_deck(r_cible):
    """Rotation du bras (degrés, sens horaire) qui pose la pointe sur le rayon r_cible."""
    px, py = DPIVOT
    meilleur, ecart = 0, 1e9
    for i in range(0, 4600):
        a = math.radians(i / 100)
        x = px + DPOINTE[0] * math.cos(a) - DPOINTE[1] * math.sin(a)
        y = py + DPOINTE[0] * math.sin(a) + DPOINTE[1] * math.cos(a)
        e = abs(math.hypot(x - DX, y - DY) - r_cible)
        if e < ecart:
            meilleur, ecart = i / 100, e
    return meilleur


BRAS_ICI = angle_deck(99)       # le bras posé sur la piste A4 (BUT 2), l'année en cours


def tourne_disque(cle, titre=None):
    """La platine du site : disque aux couleurs de la page, étiquette au titre de la page, bras de lecture.
    Le disque est seulement posé : il ne tourne (et le bras ne descend) que pendant la musique."""
    p = PALETTES[cle]
    px, py = DPIVOT
    sillons = "".join(f'<circle cx="{DX}" cy="{DY}" r="{r / 10}"/>' for r in range(660, 1660, 32))
    strobo = "".join(
        f'<circle cx="{DX + 175 * math.cos(math.radians(a)):.1f}" cy="{DY + 175 * math.sin(math.radians(a)):.1f}" r="1.2"/>'
        for a in range(0, 360, 6))
    def coin(a1, a2):
        return (f'<path d="M{DX} {DY} L{DX + 166 * math.cos(math.radians(a1)):.1f} {DY + 166 * math.sin(math.radians(a1)):.1f} '
                f'A166 166 0 0 1 {DX + 166 * math.cos(math.radians(a2)):.1f} {DY + 166 * math.sin(math.radians(a2)):.1f} Z" class="deck-reflet"/>')
    sous = "Valentin Boubil" if cle == "accueil" else "Face A · 33⅓"
    etiquette = html.escape((titre or p["titre"]).upper())
    bras = BRAS_ICI if cle == "parcours" else angle_deck(118)
    return f"""<svg class="deck" viewBox="0 0 440 400" style="{style_palette(cle)};--bras:{bras}deg" data-cle="{cle}" role="img" aria-label="Tourne-disque : le disque « {html.escape(p['titre'])} »">
<defs><linearGradient id="deck-reflet" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="438" height="398" rx="14" class="deck-socle"/>
<circle cx="{DX}" cy="{DY}" r="180" class="deck-plateau"/>
<g class="deck-vinyle">
  <g class="deck-rond" transform="rotate(0 {DX} {DY})"><g class="deck-strobo">{strobo}</g>
    <circle cx="{DX}" cy="{DY}" r="{DR}" class="deck-cire"/>
    <g class="deck-sillons">{sillons}</g>
    {pistes_disque()}
    <circle cx="{DX}" cy="{DY}" r="56" class="deck-etiquette"/>
    <circle cx="{DX}" cy="{DY}" r="49" class="deck-etiquette-anneau"/>
    <text x="{DX}" y="{DY - 14}" class="deck-titre">{etiquette}</text>
    <text x="{DX}" y="{DY + 26}" class="deck-sous">{sous}</text>
  </g>
  {coin(-62, -36)}{coin(118, 144)}
  <circle cx="{DX}" cy="{DY}" r="3.6" class="deck-axe"/>
</g>
<circle cx="22" cy="372" r="4.5" class="deck-led"/>
<rect x="35" y="353" width="70" height="38" rx="4" class="deck-bouton"/>
<g class="deck-bras">
  <circle cx="{px}" cy="{py}" r="26" class="bras-socle"/>
  <rect x="{px - 10}" y="{py - 48}" width="20" height="24" rx="3" class="bras-contrepoids"/>
  <path d="M{px} {py - 24} L{px} {py + 222} L{px - 8} {py + 244}" class="bras-tige"/>
  <rect x="{px - 23}" y="{py + 234}" width="22" height="30" rx="3" transform="rotate(20 {px - 12} {py + 249})" class="bras-tete"/>
  <circle cx="{px + DPOINTE[0]}" cy="{py + DPOINTE[1]}" r="2.8" class="bras-pointe"/>
  <circle cx="{px}" cy="{py}" r="8" class="bras-pivot"/>
</g>
</svg>"""


def mini_vinyle(cle):
    p = PALETTES[cle]
    sillons = "".join(f'<circle cx="50" cy="50" r="{r}"/>' for r in range(21, 48, 3))
    return (f'<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="49.5" fill="{p["v1"]}"/>'
            f'<g fill="none" stroke="{p["v4"]}" stroke-width=".6">{sillons}</g>'
            f'<path d="M50 50 L28 7 A48 48 0 0 1 50 2 Z" fill="#fff" opacity=".12"/>'
            f'<circle cx="50" cy="50" r="17" fill="{p["v2"]}"/><circle cx="50" cy="50" r="1.8" fill="#0c0c0d"/></svg>')


# pochettes du mur : un dessin de ce que contient la page, aux couleurs d'un album (jamais la vraie pochette)
def _barres_niveaux():
    # six compétences, chacune avec sa jauge (comme l'autoévaluation de la page Apprentissage)
    out = []
    for i, niv in enumerate((.55, .7, .62, .85, .5, .75)):
        x = 14 + i * 13
        out.append(f'<rect x="{x}" y="40" width="8" height="46" rx="1.5" fill="#4a1a10"/>'
                   f'<rect x="{x}" y="{86 - 46 * niv:.1f}" width="8" height="{46 * niv:.1f}" rx="1.5" fill="#e2431e"/>')
    return "".join(out)


def _reseau():
    couches = [(20, (46, 62, 78)), (50, (40, 54, 68, 82)), (80, (52, 72))]
    traits, noeuds = [], []
    for (x1, ys1), (x2, ys2) in zip(couches, couches[1:]):
        for y1 in ys1:
            for y2 in ys2:
                traits.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    for x, ys in couches:
        for y in ys:
            noeuds.append(f'<circle cx="{x}" cy="{y}" r="4.2"/>')
    return (f'<g stroke="#c9c3bd" stroke-width=".8" opacity=".55">{"".join(traits)}</g>'
            f'<g fill="#5e1214" stroke="#eeeae6" stroke-width="1.8">{"".join(noeuds)}</g>'
            '<circle cx="80" cy="52" r="4.2" fill="#eeeae6"/>')


POCHETTES = {
    "accueil": ("#f3f2ee", "A Great Chaos", "Ken Carson",
        '<rect width="100" height="100" fill="#3a3a3d"/>'
        '<g fill="none" stroke="#d6d6d2" stroke-width=".7" opacity=".35"><circle cx="78" cy="78" r="30"/><circle cx="78" cy="78" r="24"/><circle cx="78" cy="78" r="18"/></g>'
        '<rect x="14" y="42" width="56" height="46" rx="4" fill="#d6d6d2"/>'
        '<rect x="14" y="42" width="56" height="9" rx="4" fill="#9b9b98"/>'
        '<circle cx="31" cy="64" r="7" fill="#3a3a3d"/><path d="M19 84 a12 10 0 0 1 24 0z" fill="#3a3a3d"/>'
        '<g stroke="#3a3a3d" stroke-width="2.4" stroke-linecap="round"><line x1="49" y1="60" x2="63" y2="60"/><line x1="49" y1="67" x2="60" y2="67" opacity=".7"/><line x1="49" y1="74" x2="63" y2="74" opacity=".5"/></g>'
        '<circle cx="78" cy="78" r="4" fill="#d6d6d2"/>'),
    "realisations": ("#173a73", "Astroworld", "Travis Scott",
        '<rect width="100" height="100" fill="#f2b33d"/>'
        '<rect x="22" y="32" width="66" height="50" rx="3" fill="none" stroke="#2f5fb3" stroke-width="2" opacity=".55"/>'
        '<rect x="12" y="40" width="68" height="52" rx="3" fill="#2f5fb3"/>'
        '<rect x="12" y="40" width="68" height="9" rx="3" fill="#173a73"/>'
        '<g fill="#f2b33d"><circle cx="18" cy="44.5" r="1.6"/><circle cx="23.5" cy="44.5" r="1.6"/><circle cx="29" cy="44.5" r="1.6"/></g>'
        '<g stroke-width="2.6" stroke-linecap="round"><line x1="19" y1="57" x2="44" y2="57" stroke="#f2b33d"/>'
        '<line x1="25" y1="64" x2="60" y2="64" stroke="#ffffff"/><line x1="25" y1="71" x2="52" y2="71" stroke="#ffffff" opacity=".75"/>'
        '<line x1="19" y1="78" x2="38" y2="78" stroke="#f2b33d"/><line x1="44" y1="78" x2="70" y2="78" stroke="#ffffff" opacity=".5"/></g>'
        '<rect x="20" y="83" width="5" height="2.4" fill="#f2b33d"/>'),
    "ia": ("#eeeae6", "Hurry Up Tomorrow", "The Weeknd",
        '<rect width="100" height="100" fill="#7d1a1d"/>' + _reseau()),
    "apprentissage": ("#f3e3c0", "Life of a Don", "Don Toliver",
        '<rect width="100" height="100" fill="#1a0d0a"/>' + _barres_niveaux()
        + '<line x1="10" y1="90" x2="90" y2="90" stroke="#f3e3c0" stroke-width="1.4"/>'),
    "parcours": ("#ffffff", "Graduation", "Kanye West",
        '<rect width="100" height="100" fill="#6b2fa0"/>'
        '<line x1="18" y1="38" x2="18" y2="90" stroke="#f7c948" stroke-width="1.6" stroke-dasharray="2 3"/>'
        '<g fill="#f7c948"><circle cx="18" cy="40" r="3"/><circle cx="18" cy="56" r="3"/><circle cx="18" cy="72" r="3"/></g>'
        '<circle cx="18" cy="88" r="4.4" fill="#f06aa6" stroke="#ffffff" stroke-width="1.4"/>'
        '<g transform="rotate(5 64 64)"><rect x="40" y="34" width="46" height="58" rx="2" fill="#fbe7f1"/>'
        '<circle cx="51" cy="46" r="6" fill="#f06aa6"/>'
        '<g stroke-linecap="round"><line x1="61" y1="43" x2="79" y2="43" stroke="#6b2fa0" stroke-width="2.6"/><line x1="61" y1="50" x2="74" y2="50" stroke="#c2457f" stroke-width="1.8"/>'
        '<g stroke="#6b2fa0" stroke-width="1.6" opacity=".55"><line x1="46" y1="62" x2="80" y2="62"/><line x1="46" y1="68" x2="76" y2="68"/><line x1="46" y1="74" x2="80" y2="74"/><line x1="46" y1="80" x2="70" y2="80"/></g></g></g>'),
    "passions": ("#3a0f24", "Pink Tape", "Lil Uzi Vert",
        '<rect width="100" height="100" fill="#f28dbb"/>'
        '<g fill="#3a0f24">'
        # deux croches (musique)
        '<ellipse cx="20" cy="57" rx="4.6" ry="3.6" transform="rotate(-20 20 57)"/><ellipse cx="36" cy="53" rx="4.6" ry="3.6" transform="rotate(-20 36 53)"/>'
        '<path d="M22.5 37L40.5 32.5V52.4H38.5V38L24.5 41.5V56.4H22.5Z"/>'
        # manette (jeux vidéo)
        '<rect x="56" y="38" width="34" height="18" rx="9"/></g>'
        '<g fill="#f28dbb"><rect x="61.5" y="45.8" width="8" height="2.4"/><rect x="64.3" y="43" width="2.4" height="8"/>'
        '<circle cx="80" cy="44.5" r="1.8"/><circle cx="84.5" cy="49" r="1.8"/></g>'
        # ballon (sport)
        '<circle cx="27" cy="80" r="10" fill="#3a0f24"/>'
        '<polygon points="27.0,76.0 30.8,78.8 29.4,83.2 24.6,83.2 23.2,78.8" fill="#f28dbb"/><g stroke="#f28dbb" stroke-width="1.3"><line x1="27.0" y1="76.0" x2="27.0" y2="70.0"/><line x1="30.8" y1="78.8" x2="36.5" y2="76.9"/><line x1="29.4" y1="83.2" x2="32.9" y2="88.1"/><line x1="24.6" y1="83.2" x2="21.1" y2="88.1"/><line x1="23.2" y1="78.8" x2="17.5" y2="76.9"/></g>'
        # globe et repère (GeoGuessr)
        '<g fill="none" stroke="#3a0f24" stroke-width="2"><circle cx="70" cy="80" r="10"/><ellipse cx="70" cy="80" rx="4.4" ry="10"/><line x1="60" y1="80" x2="80" y2="80"/></g>'
        '<path d="M83 61 a5 5 0 0 1 5 5 c0 4-5 9-5 9 s-5-5-5-9 a5 5 0 0 1 5-5z" fill="#3a0f24"/><circle cx="83" cy="66" r="1.8" fill="#f28dbb"/>'),
    "contact": ("#ffffff", "Whole Lotta Red", "Playboi Carti",
        '<rect width="100" height="100" fill="#c8161c"/>'
        '<rect x="14" y="44" width="72" height="46" rx="3" fill="#0c0c0d"/>'
        '<polyline points="14,46 50,72 86,46" fill="none" stroke="#c8161c" stroke-width="2.4" stroke-linejoin="round"/>'
        '<polygon points="50,62 52.6,68.4 59.5,68.8 54.2,73.2 55.9,79.9 50,76.2 44.1,79.9 45.8,73.2 40.5,68.8 47.4,68.4" fill="#ffffff"/>'),
}


def _lum(hexa):
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def melange(a, b, k):
    """La couleur a, teintée de b (k entre 0 et 1)."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def contraste(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + .05) / (lb + .05)


NUIT, CREME = "#1f0d29", "#fff3d8"      # --noir et --blanc de site.css


def pochettes_accueil():
    """Les sept pages en pochettes : (clé, lien, nom, petite ligne de la pochette, description, action)."""
    n_ia = sum(1 for r in C.REALISATIONS if r["cat"] == "ia")
    n_cours = sum(1 for r in C.REALISATIONS if r["en_cours"])
    n = len(C.REALISATIONS)
    return [
        ("accueil", "presentation.html", "Présentation", "Valentin Boubil · BUT 2",
         "Valentin en quelques mots, ses disques d'or et les réalisations à la une.", "Lire la présentation"),
        ("realisations", "realisations.html", "Réalisations", f"{n} réalisations",
         "Les projets du BUT, les projets perso et l'expérience pro, avec leurs preuves.", f"Voir les {n} réalisations"),
        ("ia", "ia.html", "IA & projets", f"{n_ia} projets IA · {n_cours} en cours",
         "Les projets menés avec l'IA, et ce qui s'apprend en les construisant.", f"Voir les {n_ia} projets IA"),
        ("apprentissage", "apprentissage.html", "Apprentissage", "Compétences C2, C3, C4",
         "Le portfolio d'apprentissage : les compétences du parcours IAMSI et leurs preuves.", "Voir les compétences"),
        ("parcours", "parcours.html", "Parcours & CV", "6 pistes · CV en PDF",
         "Le parcours piste par piste, le projet professionnel et le CV.", "Voir le parcours"),
        ("passions", "passions.html", "Passions", f"Face B · {len(C.PASSIONS)} pistes",
         "Jeux vidéo, montage vidéo, musique, sport, manga et GeoGuessr.", "Voir les passions"),
        ("contact", "contact.html", "Contact", "E-mail · LinkedIn · GitHub",
         "Pour une alternance, un projet ou une question.", "Me contacter"),
    ]


def bac():
    """Le choix du vinyle : une pochette par page, son disque qui dépasse. Sans JavaScript, une grille de liens."""
    items = []
    for i, (cle, href, nom, info, desc, action) in enumerate(pochettes_accueil(), start=1):
        encre, _, _, art = POCHETTES[cle]
        couleur = {"contact": "#c8161c", "accueil": "#3a3a3d"}.get(cle, PALETTES[cle]["v1"])
        # le fond : la couleur de la pochette, rapprochée de celles du concert
        if _lum(couleur) > .3:
            fond, onde, texte = melange(couleur, "#ff7c4e", .3), melange(couleur, "#fff0b8", .25), NUIT
        else:
            fond, onde, texte = melange(couleur, NUIT, .55), melange(couleur, NUIT, .25), CREME
        assert min(contraste(fond, texte), contraste(onde, texte), contraste(couleur, encre)) >= 4.5, cle
        items.append(
            f'<li class="bac-item" data-nom="{html.escape(nom)}" data-desc="{html.escape(desc)}" data-action="{html.escape(action)}" {attrs_disque(cle)} '
            f'style="--fort:{fond};--onde:{onde};--sur-fort:{texte};--p:{couleur};--t:{encre}">'
            f'<a href="{href}" aria-label="{html.escape(nom)} : {html.escape(desc)}">'
            f'<span class="pochette-disque">{mini_vinyle(cle)}</span>'
            f'<span class="pochette"><svg class="pochette-art" viewBox="0 0 100 100" aria-hidden="true">{art}</svg>'
            f'<span class="pochette-num">{i:02d}</span><span class="pochette-titre">{html.escape(nom)}</span>'
            f'<span class="pochette-info">{html.escape(info)}</span></span></a></li>')
    cle, href, nom, _, desc, action = pochettes_accueil()[0]
    m = MUSIQUES[cle]
    return f"""<nav class="bac" aria-label="Les pages du portfolio, en pochettes">
      {D.anneaux()}
      <ol class="bac-liste">{''.join(items)}</ol>
      <div class="bac-bas">
        <div class="bac-barre">
          <button type="button" class="bac-lire" aria-label="Écouter le morceau de cette pochette">{icone('lecture', 26)}{icone('pause', 26)}</button>
          <p aria-live="polite"><b class="bac-nom">{nom}</b><span class="bac-morceau">{m[1]} · {m[2]}</span></p>
          <button type="button" class="bac-prec" aria-label="Pochette précédente">{icone('precedent', 20)}</button>
          <button type="button" class="bac-suiv" aria-label="Pochette suivante">{icone('suivant', 20)}</button>
        </div>
        <p class="bac-desc">{desc}</p>
        <a class="bac-ouvrir" href="{href}"><span>{action}</span>{icone('fleche')}</a>
      </div>
    </nav>"""


# --------------------------------------------------------------------------- pages
def zone_vide():
    return ""


def ligne_realisation(r, n=None, racine=""):
    n = n or NUM[r["slug"]]
    vignette = ""
    img = r.get("vignette") or (r["preuves"][0][0] if r["preuves"] else "")
    if img:
        pos = f' style="object-position: {r["vignette_pos"]}"' if r.get("vignette_pos") else ""
        vignette = f'<img src="{racine}assets/img/{img}" alt="" loading="lazy" width="160" height="100"{pos}>'
    else:
        vignette = '<span class="vignette-vide" aria-hidden="true"></span>'
    num = f'<span class="ligne-num">{n}</span>' if n else ""
    comp = "".join(puce_comp(c) for c in sorted(r["comp"]))
    statut = '<span class="statut">En cours</span>' if r["en_cours"] else ""
    return f"""<li class="ligne" data-cat="{r['cat']}" data-encours="{str(r['en_cours']).lower()}">
<a href="{racine}realisations/{r['slug']}.html">
  <span class="ligne-sym">{symbole(r['cat'], 20)}{num}</span>
  <span class="ligne-texte">
    <span class="ligne-titre">{t(r['titre'])}{statut}</span>
    <span class="ligne-sous">{t(r['sous_titre'])}</span>
    <span class="ligne-comp">{comp}</span>
  </span>
  <span class="ligne-meta"><span>{r['annee']}</span> <span>{t(r['periode'])}</span></span>
  <span class="ligne-vignette">{vignette}</span>
</a></li>"""


# Le concert : un pad par page (dans l'ordre des pochettes). Le nom affiché, le fichier de assets/son, la couleur du pad,
# et de combien on monte la piste quand elle joue seule (à sept, les pistes redonnent exactement le mix d'origine).
PADS = {
    "accueil": ("Accords", "accords", "#fff0b8", 2),
    "realisations": ("Kick", "kick", "#ffc06a", 1.5),
    "ia": ("Aigus", "brillance", "#a5f5cf", 2.5),
    "apprentissage": ("Basse", "basse", "#93bdf5", 1.4),
    "parcours": ("Percus", "caisse", "#c9a2ff", 1.5),
    "passions": ("Mélodie", "melodie", "#ff9bc8", 2),
    "contact": ("Charley", "charley", "#ff7c62", 1.5),
}


def concert_ecran():
    """L'écran géant derrière le DJ : il montre la page du dernier pad touché (rempli par site.js)."""
    return f"""<section class="geant" aria-label="Écran géant">
        <div class="geant-art" aria-hidden="true"></div>
        <div class="geant-texte"><div class="geant-boite" aria-live="polite"><p class="geant-piste"></p><h2 class="geant-titre"></h2><p class="geant-desc"></p></div>
        <a class="geant-lien" href="presentation.html"><span></span>{icone('fleche')}</a></div>
      </section>"""


def concert_pads():
    b = []
    for i, (cle, _, nom, *_r) in enumerate(pochettes_accueil(), start=1):
        son, fichier, couleur, seul = PADS[cle]
        assert contraste(couleur, NUIT) >= 4.5, cle
        b.append(f'<button type="button" class="pad" aria-pressed="false" data-piste="{fichier}" data-son="{son}" data-seul="{seul}" style="--pad:{couleur};--i:{i}">'
                 f'<span class="pad-num" aria-hidden="true">{i}</span><b>{html.escape(nom)}</b><small>{son}</small></button>')
    return (f'<div class="pads" data-version="{VERSION_SON}" role="group" aria-label="Les pads du DJ : chacun lance une piste du morceau et montre une page"><p class="pads-etat" role="status"></p>{"".join(b)}'
            f'<button type="button" class="pad pad-quitter" style="--i:8"><b>Quitter</b><small>la scène</small></button></div>')


def page_accueil():
    """Le concert (le public danse devant la scène), puis le choix du vinyle, puis une phrase de présentation."""
    corps = f"""
<section class="concert" aria-label="Accueil" style="--n:{len(pochettes_accueil())}">
  <span id="pochettes" class="concert-ancre"></span>
  <div class="plateau">
    <div class="scene">
      {D.scene_arriere()}
      <div class="affiche">
        <h1><span>Valentin</span> <span>Boubil</span></h1>
        <p>Étudiant en <b>2e année de BUT Informatique</b>, parcours <abbr title="{ID['parcours_long']}"><b>IAMSI</b></abbr>, à l'{ID['iut']}.</p>
      </div>
      <div class="penombre"></div>
      {concert_ecran()}
      {D.dj()}
      {D.scene_plateau()}
      {D.foule()}
      <div class="noir"></div><div class="confettis" aria-hidden="true"></div>
      {concert_pads()}
      <div class="entree"><a class="bouton-scene bouton-menthe" href="#pochettes">Découvrir</a>
      <button type="button" class="bouton-scene bouton-nuit" data-concert>{icone('lecture')}{icone('pause')}<span>Lancer le concert</span></button></div>
    </div>
    {bac()}
  </div>
</section>
<section class="accueil-suite">
  <p class="accueil-phrase">Développeur et chef de projet : je code en Java et en PHP, avec une tendance naturelle à prendre la conduite des projets d'équipe.</p>
  <div><p>À la recherche d'une alternance à Montpellier pour la 3e année de BUT, à partir de septembre 2027.</p>
  <p class="accueil-actions"><a class="bouton bouton-route" href="{ID['cv']}" download>{icone('pdf')} CV en PDF</a>
  <a class="bouton" href="contact.html">Me contacter</a></p></div>
</section>
"""
    return page("index.html", f"{ID['nom']} · Portfolio BUT Informatique",
                "Portfolio de Valentin Boubil, étudiant en BUT Informatique parcours IAMSI à l'IUT de Montpellier-Sète.",
                corps, actif="index.html", classe="p-accueil")


def page_presentation():
    """L'ancien bas de l'accueil, sur sa propre page : c'est là que mène la pochette « Accueil »."""
    vedettes = [r for r in C.REALISATIONS if r["vedette"]]
    lignes = "".join(ligne_realisation(r) for r in vedettes)
    corps = f"""
<header class="page-tete">
  <h1>En quelques mots</h1>
  <p>Qui je suis, d'où je viens, ce dont je suis fier et ce que je fais en dehors des cours.</p>
</header>

<section class="bloc presentation" aria-labelledby="titre-pres">
  <h2 id="titre-pres">Présentation</h2>
  <div class="presentation-texte">
    <p>Je m'appelle Valentin, j'ai 20 ans. Issu d'un bac STI2D option SIN, je suis entré en BUT Informatique à Montpellier-Sète en 2024. Depuis le collège, j'ai toujours été aux commandes des projets de groupe : organiser, répartir le travail et mener une équipe jusqu'à un résultat concret sont des compétences que j'ai pu développer. J'ai été délégué de classe pendant 9 ans, du collège au BUT, et c'est cette envie de mêler technique et management qui m'a guidé vers le parcours IAMSI.</p>
    <p>Je suis ponctuel, rigoureux et adaptable, avec une expérience de terrain : pendant deux étés, j'ai géré le parc informatique des écoles et de la mairie, et conçu une interface de supervision du réseau de la ville. En dehors des cours, je compose sur FL Studio, je fais du montage vidéo, je pratique le handball depuis 14 ans et je joue beaucoup à GeoGuessr.</p>
    <p>Mon projet : faire ma 3e année de BUT en alternance, puis poursuivre en master. J'hésite encore entre le jeu vidéo, les bases de données et la gestion.</p>
    <p class="liens-suite"><a class="lien-fleche" href="parcours.html">Parcours, compétences et projet {icone('fleche')}</a>
    <a class="lien-fleche" href="passions.html">Toutes les passions {icone('fleche')}</a></p>
  </div>
</section>

<section class="bloc remarquables" aria-labelledby="titre-rem">
  <h2 id="titre-rem">Disques d'or</h2>
  <dl class="releve">
    <div><dt>{mini_disque(22, '#f2b33d', 'disque-or')}Major de promotion</dt><dd>SAÉ 1.05, premier projet de gestion : 16,69/20. <a href="realisations/sae-1-05-escape-game.html">Voir le projet</a></dd></div>
    <div><dt>{mini_disque(22, '#f2b33d', 'disque-or')}Code Game Jam 2025</dt><dd>2e meilleur jeu de Montpellier, 1er au prix du design à l'international. <a href="realisations/code-game-jam-2025.html">Voir le projet</a></dd></div>
    <div><dt>{mini_disque(22, '#f2b33d', 'disque-or')}Mairie de Saint-Gély-du-Fesc</dt><dd>Deux étés en poste : maintenance du parc des écoles et supervision réseau avec Zabbix. <a href="realisations/mairie-saint-gely.html">Voir l'expérience</a></dd></div>
  </dl>
</section>

<section class="bloc" aria-labelledby="titre-ved">
  <div class="bloc-tete">
    <h2 id="titre-ved">Réalisations à la une</h2>
    <a class="lien-fleche" href="realisations.html">Les {len(C.REALISATIONS)} réalisations {icone('fleche')}</a>
  </div>
  <ol class="liste-realisations">{lignes}</ol>
</section>

<section class="bloc bloc-ia" aria-labelledby="titre-iaa">
  <div class="bloc-ia-texte">
    <h2 id="titre-iaa">L'IA comme équipe de production</h2>
    <p>J'utilise l'IA comme un collaborateur à diriger : le cadrage, les vérifications et les décisions restent humains. De là sont nés des projets comme des vidéos bilingues publiées sur les réseaux, les jeux Roblox « LAST-STOP » et « Mutation Lab », mon jeu perso « The Cursed Commerce » et, en premier essai, mon site de mini-jeux « ValGames ».</p>
    <a class="lien-fleche" href="ia.html">Les projets IA et la méthode {icone('fleche')}</a>
  </div>
  <img src="assets/img/ia-scp-cellule.webp" alt="Le stagiaire SCP devant une cellule de confinement, image d'un épisode" width="380" height="676" loading="lazy">
</section>
"""
    return page("presentation.html", f"En quelques mots · {ID['nom']}",
                "Valentin Boubil en quelques mots : parcours, disques d'or, réalisations à la une et méthode avec l'IA.",
                corps, actif="presentation.html", classe="p-presentation", deck="accueil")


def code_barres(graine):
    """Code-barres décoratif, toujours le même pour un projet donné."""
    import hashlib
    octets = hashlib.sha1(graine.encode()).digest() * 2
    x, barres = 0, []
    for i, o in enumerate(octets[:28]):
        large = 1 + o % 3
        if i % 2 == 0:
            barres.append(f'<rect x="{x}" width="{large}" height="30"/>')
        x += large
    return f'<svg class="code-barres" viewBox="0 0 {x} 30" preserveAspectRatio="none" aria-hidden="true">{"".join(barres)}</svg>'


def page_realisation(r, prec, suiv):
    rr = "../"
    cat_lib = C.CATEGORIES[r["cat"]][0]
    outils = "".join(f"<li>{t(o)}</li>" for o in r["outils"])
    comp = "".join(puce_comp(c) for c in sorted(r["comp"]))
    cat_ref = f"VB-{C.REALISATIONS.index(r) + 1:02d}"
    tech = "".join(f"<li>{t(x)}</li>" for x in r["technique"])
    gest = "".join(f"<li>{t(x)}</li>" for x in r["gestion"])
    ac = "".join(f"<li>{t(x)}</li>" for x in sorted(r["ac"]))
    preuves = ""
    if r["preuves"]:
        figs = "".join(
            f'<figure><a href="{rr}assets/img/{img}" class="zoom" aria-label="Agrandir l\'image : {plain(leg)}">'
            f'<img src="{rr}assets/img/{img}" alt="{plain(leg)}" loading="lazy"></a>'
            f'<figcaption><span class="fig-num">Piste {i:02d}</span> {t(leg)}</figcaption></figure>'
            for i, (img, leg) in enumerate(r["preuves"], start=1))
        preuves = f'<div class="preuves preuves-{min(len(r["preuves"]), 3)}">{figs}</div>'
    if r.get("preuve_manquante"):
        preuves += f'<p class="preuve-vide">{t(r["preuve_manquante"])}</p>'
    if r.get("video"):   # vidéo YouTube : une affiche locale, le lecteur n'est chargé qu'au clic (site.js)
        v = r["video"]
        yt = id_youtube(v["yt"])
        preuves = (f'<figure class="film"><div class="film-cadre"><a class="film-lien" href="https://www.youtube.com/watch?v={yt}" data-yt="{yt}" '
                   f'data-titre="{plain(v["titre"])}" target="_blank" rel="noopener" aria-label="Lire la vidéo : {plain(v["titre"])}">'
                   f'<img src="{rr}assets/img/{v["affiche"]}" alt="" loading="lazy" width="1280" height="720">'
                   f'<span class="film-touche" aria-hidden="true"><svg viewBox="0 0 24 24" width="20" height="20"><path d="M7 4.5v15l12.5-7.5z" fill="currentColor"/></svg>Voir le trailer</span></a></div>'
                   f'<figcaption>{t(v["legende"])} <small>Vidéo YouTube, chargée seulement si vous cliquez.</small></figcaption></figure>') + preuves
    code = ""
    if r.get("code"):
        c = r["code"]
        code = (f'<figure class="code"><pre><code>{html.escape(c["texte"])}</code></pre>'
                f'<figcaption>{t(c["legende"])}</figcaption></figure>')
    liens = ""
    if r["liens"]:
        liens = '<p class="liens-projet">' + "".join(
            f'<a class="bouton" href="{u}" target="_blank" rel="noopener">{l} {icone("externe")}</a>' for l, u in r["liens"]) + "</p>"
    if r.get("reseaux"):
        liens += '<ul class="reseaux-projet" aria-label="Les comptes du projet">' + "".join(
            f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{plat} ({lang})">{icone(ic)}<span>{lang}</span></a></li>'
            for ic, plat, lang, u in r["reseaux"]) + "</ul>"
    statut = '<span class="statut">En cours</span>' if r["en_cours"] else ""
    volets = r.get("volets", ("Technique et réalisation", "Gestion de projet et analyse"))
    retiens = r.get("volets_retiens", ("Sur le plan technique", "Sur le plan humain"))
    nav_bas = '<nav class="suite" aria-label="Autres réalisations">'
    if prec:
        nav_bas += f'<a href="{prec["slug"]}.html" class="suite-prec">{icone("retour")}<span><small>Précédente</small>{t(prec["titre"])}</span></a>'
    nav_bas += f'<a href="{rr}realisations.html" class="suite-index">Toutes les réalisations</a>'
    if suiv:
        nav_bas += f'<a href="{suiv["slug"]}.html" class="suite-suiv"><span><small>Suivante</small>{t(suiv["titre"])}</span>{icone("fleche")}</a>'
    nav_bas += "</nav>"
    corps = f"""
<article class="fiche">
  <header class="fiche-tete">
    <p class="fil"><a href="{rr}realisations.html">Réalisations</a> <span aria-hidden="true">/</span> {symbole(r['cat'])} {cat_lib}{statut}</p>
    <h1>{t(r['titre'])}</h1>
    <p class="fiche-sous">{t(r['sous_titre'])}</p>
    <p class="fiche-resume">{t(r['resume'])}</p>
    {liens}
  </header>
  <div class="fiche-deck">{PLACE_PLATINE}</div>
  <aside class="cartouche" aria-label="Fiche d'identité du projet">
    <p class="dos-tete"><span>Face A</span><span>{cat_ref}</span></p>
    <dl>
      <div><dt><span class="piste">A1</span>Période</dt><dd>{t(r['periode'])}</dd></div>
      <div><dt><span class="piste">A2</span>Durée</dt><dd>{t(r['duree'])}</dd></div>
      <div><dt><span class="piste">A3</span>Équipe</dt><dd>{t(r['equipe'])}</dd></div>
      <div><dt><span class="piste">A4</span>Mon rôle</dt><dd>{t(r['role'])}</dd></div>
    </dl>
    <p class="dos-tete dos-tete-b"><span>Face B</span><span>{cat_ref}</span></p>
    <dl>
      <div><dt><span class="piste">B1</span>Outils</dt><dd><ul class="outils">{outils}</ul></dd></div>
      <div><dt><span class="piste">B2</span>Compétences</dt><dd class="comp-liste">{comp}</dd></div>
    </dl>
    <p class="dos-pied">{code_barres(r['slug'])}<span>{cat_ref}<br>33⅓ tours · stéréo</span></p>
  </aside>
  <div class="fiche-corps">
    <section aria-labelledby="h-contexte"><h2 id="h-contexte">Contexte</h2><p>{t(r['contexte'])}</p></section>
    <section aria-labelledby="h-fait"><h2 id="h-fait">Ce qui a été réalisé</h2>
      <div class="deux-volets">
        <div><h3>{volets[0]}</h3><ul class="puces">{tech}</ul></div>
        <div><h3>{volets[1]}</h3><ul class="puces">{gest}</ul></div>
      </div>
    </section>
    <section aria-labelledby="h-contrib" class="contribution"><h2 id="h-contrib">Ma contribution</h2><p>{t(r['contribution'])}</p></section>
    {f'<section aria-labelledby="h-preuves"><h2 id="h-preuves">Preuves</h2>{preuves}{code}</section>' if preuves or code else ""}
    <section aria-labelledby="h-ac"><h2 id="h-ac">Compétences travaillées</h2><ul class="ac">{ac}</ul></section>
    <section aria-labelledby="h-retiens"><h2 id="h-retiens">Ce que j'en retiens</h2>
      <div class="deux-volets retiens">
        <div><h3>{retiens[0]}</h3><p>{t(r['retiens_tech'])}</p></div>
        <div><h3>{retiens[1]}</h3><p>{t(r['retiens_humain'])}</p></div>
      </div>
    </section>
  </div>
  {nav_bas}
</article>
"""
    return page(f"realisations/{r['slug']}.html", f"{plain(r['titre'])} · {ID['nom']}",
                plain(r["resume"]), corps, racine=rr, actif="realisations.html", classe="p-fiche", etiquette=cat_ref)


def page_realisations():
    groupes = [
        ("Expérience professionnelle", "pro", lambda r: r["cat"] == "pro"),
        ("BUT 2 · 2026–2027", "annee", lambda r: r["annee"] == "BUT 2"),
        ("BUT 1 · 2024–2026", "annee", lambda r: r["annee"] == "BUT 1"),
        ("Lycée · STI2D", "annee", lambda r: r["annee"] == "Lycée"),
        ("Projets IA et projets en cours", "ia", lambda r: r["cat"] == "ia"),
        ("Projets personnels et bénévolat", "perso", lambda r: r["cat"] == "perso"),
    ]
    sections = []
    for titre, cat, filtre in groupes:
        items = [r for r in C.REALISATIONS if filtre(r)]
        sections.append(f'<section class="groupe" data-cat="{cat}"><h2>{titre}</h2><ol class="liste-realisations">{"".join(ligne_realisation(r) for r in items)}</ol></section>')
    filtres = ''.join(
        f'<button type="button" data-filtre="{cat}" aria-pressed="false">{symbole(cat)}{lib}</button>'
        for cat, (lib, _) in C.CATEGORIES.items())
    corps = f"""
<header class="page-tete">
  <h1>Réalisations</h1>
  <p>{len(C.REALISATIONS)} projets, de la STI2D au lycée jusqu’à la plateforme CTF de cette année. Chaque page détaille le contexte, le travail réalisé, les preuves et les compétences travaillées.</p>
  <div class="filtres" role="group" aria-label="Filtrer par type">
    <button type="button" data-filtre="tout" aria-pressed="true">Tout</button>{filtres}
    <button type="button" data-filtre="encours" aria-pressed="false"><span class="statut-point" aria-hidden="true"></span>En cours</button>
  </div>
  <p class="filtre-vide" hidden>Aucune réalisation dans cette catégorie pour l'instant.</p>
</header>
<div class="groupes">{''.join(sections)}</div>
"""
    return page("realisations.html", f"Réalisations · {ID['nom']}",
                "Les réalisations de Valentin Boubil : SAÉ du BUT Informatique, projets personnels, projets IA et expériences.",
                corps, actif="realisations.html", classe="p-index")


def page_parcours():
    etapes = []
    for e in reversed(C.PARCOURS):
        ici = " etape-ici" if e.get("ici") else ""
        etapes.append(f'<li class="frise-etape frise-{e["type"]}{ici}"><span class="frise-date">{e["date"]}</span>'
                      f'<div><h3>{e["titre"]}</h3><p>{t(e["texte"])}</p></div></li>')
    corps = f"""
<header class="page-tete">
  <h1>Parcours &amp; CV</h1>
  <p>La formation, les savoir-faire, et la suite envisagée après le BUT.</p>
  <p class="actions"><a class="bouton bouton-route" href="{ID['cv']}" download>{icone('pdf')} Télécharger le CV (PDF)</a>
  <a class="bouton" href="{ID['linkedin']}" target="_blank" rel="noopener">{icone('linkedin')} LinkedIn</a>
  <a class="bouton" href="{ID['github']}" target="_blank" rel="noopener">{icone('github')} GitHub</a></p>
</header>

<section class="bloc tracklist-bloc" aria-labelledby="h-face-a">
  <h2 id="h-face-a">Face A, piste par piste</h2>
  <ol class="tracklist">{tracklist()}</ol>
</section>

<section class="bloc deux-col" aria-labelledby="h-moi">
  <h2 id="h-moi">Présentation</h2>
  <div class="texte-courant">
    <p>De nature <strong>organisé et fiable</strong> : un projet engagé doit aboutir, à l'heure et proprement. En groupe, souvent dans le rôle de coordinateur, avec une idée simple de la collaboration : garder une communication claire, anticiper les besoins de l'équipe et valoriser les compétences de chacun.</p>
    <p><strong>Curieux et autodidacte</strong>, avec beaucoup d'apprentissages faits en dehors des cours : déployer un serveur dans le cloud, programmer des bots Discord, composer de la musique et, cette année, piloter des projets entiers avec l'intelligence artificielle. Le sport collectif (14 ans de handball, du volley à l'université) a forgé l'esprit d'équipe et la persévérance.</p>
    <p><strong>Centres d'intérêt :</strong> informatique, musique, montage vidéo, sport, mangas, jeux vidéo et GeoGuessr, détaillés sur la <a href="passions.html">page Passions</a>.</p>
  </div>
</section>

<section class="bloc" aria-labelledby="h-frise">
  <h2 id="h-frise">Chronologie</h2>
  <ol class="frise">{''.join(etapes)}</ol>
</section>

<section class="bloc deux-col" aria-labelledby="h-projet">
  <h2 id="h-projet">Projet professionnel</h2>
  <div class="texte-courant">
    <p><strong>À court terme :</strong> effectuer la 3e année de BUT en alternance et obtenir le diplôme.</p>
    <p><strong>À moyen terme :</strong> le parcours IAMSI prépare aux métiers d'intégrateur d'applications, d'assistant chef de projet et de Product Owner. Une direction qui correspond au profil : rester proche de la technique tout en coordonnant les équipes, les utilisateurs et les prestataires. Les meilleurs résultats obtenus sont d'ailleurs en conduite de projet et en bases de données.</p>
    <p><strong>Après le BUT :</strong> poursuivre en master. J'hésite encore entre trois voies : le jeu vidéo, les bases de données ou la gestion.</p>
  </div>
</section>

<section class="bloc" aria-labelledby="h-comp">
  <h2 id="h-comp">Compétences et outils</h2>
  <div class="grille-competences">
    <div><h3>Langages</h3><p>Java (POO, JavaFX), PHP, HTML, CSS, SQL et PL/SQL, C</p></div>
    <div><h3>Outils</h3><p>Git, GitLab, GitHub, VS Code, IntelliJ IDEA, Docker, Oracle, MariaDB (phpMyAdmin), Unity, App Inventor</p></div>
    <div><h3>Gestion de projet</h3><p>Trello, MindView, GANTT, PERT, story mapping, Draw.io (SysML)</p></div>
    <div><h3>Systèmes et réseaux</h3><p>Linux Ubuntu, SSH, VLAN, Zabbix, Oracle Cloud</p></div>
    <div><h3>Création</h3><p>FL Studio, CapCut, Alight Motion, SolidWorks, SketchUp</p></div>
    <div><h3>Langues</h3><p>Anglais B2, espagnol (niveau scolaire)</p></div>
    <div><h3>Représentation</h3><p>Délégué de classe pendant 9 ans : 4 ans au collège, en 1re et en terminale, et 3 ans en BUT. Porter la voix de la classe en conseil et faire le lien avec l'équipe pédagogique.</p></div>
  </div>
</section>

<section class="bloc cv" aria-labelledby="h-cv">
  <div>
    <h2 id="h-cv">Le CV</h2>
    <p>Version à jour, au format PDF. Formations, expériences, bénévolat et compétences, sur une page.</p>
    <p class="actions"><a class="bouton bouton-route" href="{ID['cv']}" download>{icone('pdf')} Télécharger le CV</a>
    <a class="bouton" href="{ID['cv']}" target="_blank" rel="noopener">Ouvrir dans le navigateur {icone('externe')}</a></p>
  </div>
  <a href="{ID['cv']}" target="_blank" rel="noopener" class="cv-apercu"><img src="assets/img/cv-apercu.webp" alt="Aperçu de la première page du CV de Valentin Boubil" width="600" height="850" loading="lazy"></a>
</section>
"""
    return page("parcours.html", f"Parcours & CV · {ID['nom']}",
                "Parcours de formation, expériences, compétences, projet professionnel et CV de Valentin Boubil.",
                corps, actif="parcours.html", classe="p-parcours")


def page_ia():
    ia = [r for r in C.REALISATIONS if r["cat"] == "ia"]
    encours = [r for r in C.REALISATIONS if r["en_cours"] and r["cat"] != "ia"]
    corps = f"""
<header class="page-tete">
  <h1>IA &amp; projets</h1>
  <p>L'intelligence artificielle fait partie du quotidien de travail, et c'est le domaine où l'envie d'apprendre est la plus forte en ce moment. L'objectif n'est pas seulement de s'en servir, mais de comprendre comment construire avec.</p>
</header>

<section class="bloc" aria-labelledby="h-apprendre">
  <h2 id="h-apprendre">Apprendre à construire avec l'IA</h2>
  <p class="intro">Les outils changent tous les mois. Plutôt que de suivre de loin, l'apprentissage passe par la pratique, sur des projets personnels : chacun sert à tester une compétence encore nouvelle.</p>
  <ul class="atelier">
    <li><h3><span>Skills</span> Écrire des méthodes réutilisables</h3>
      <p>Une skill est une fiche de méthode qu'un agent IA relit avant de travailler. Le Stagiaire SCP avait les siennes : la charte, la liste des sujets, les étapes de production et de publication. Chaque épisode suivait ainsi le même cadre, quel que soit le jour de son lancement.</p></li>
    <li><h3><span>Agents</span> Découper le travail comme pour une équipe</h3>
      <p>Sur Le Stagiaire SCP, toute la chaîne était déléguée à Claude Code : écrire le script en français et en anglais, générer la voix, les sous-titres et la miniature, puis publier sur TikTok, Instagram et YouTube. Le vrai travail était en amont : découper, dire précisément ce qui est attendu, puis contrôler le résultat.</p></li>
    <li><h3><span>Automatisations</span> Garder du temps pour les choix</h3>
      <p>Toujours sur Le Stagiaire SCP, au lieu de passer des journées à monter des vidéos, le PC restait allumé une heure le soir : des tâches planifiées publiaient les épisodes, répondaient aux commentaires et notaient les SCP les plus demandés par les abonnés. Le temps gagné servait à ce qui demande du jugement.</p></li>
  </ul>
  <p class="prochaine"><strong>Prochaine étape :</strong> créer mes propres sous-agents, apprendre à utiliser des API et automatiser d'autres tâches.</p>
</section>

<section class="bloc deux-col" aria-labelledby="h-methode">
  <h2 id="h-methode">La méthode</h2>
  <ol class="regles">
    <li><h3>Cadrer avant de déléguer</h3><p>Chaque projet IA démarre par un contexte complet et une charte écrite : objectif, ton, structure, règles à ne jamais enfreindre. On approfondit ensuite ensemble, puis je demande à l'IA de lister les points flous ou manquants pour m'assurer que le projet suit bien mes demandes. Sans cadre, l'IA produit du générique.</p></li>
    <li><h3>Vérifier tout ce qui sort</h3><p>Voix, faits, code : rien n'est publié ni rendu sans relecture. En cours, l'IA sert surtout à relire le code et à chercher des failles ; quand elle écrit du code, comme le JavaScript de l'interface joueur de Break The Code (podium en temps réel, animations), il est relu, intégré et testé avant d'être rendu.</p></li>
    <li><h3>Garder la décision</h3><p>L'IA propose et exécute ; le choix des sujets, la validation et la publication restent les miens.</p></li>
    <li><h3>Rester transparent</h3><p>Chaque usage de l'IA est signalé, comme dans le README du projet PHP. Ce site a lui aussi été construit avec l'aide de Claude Code, puis relu et complété à la main.</p></li>
  </ol>
</section>

<section class="bloc" aria-labelledby="h-proj-ia">
  <h2 id="h-proj-ia">Projets réalisés avec l'IA</h2>
  <ol class="liste-realisations">{''.join(ligne_realisation(r) for r in ia)}</ol>
</section>

<section class="bloc" aria-labelledby="h-encours">
  <h2 id="h-encours">Autres projets en cours</h2>
  <ol class="liste-realisations">{''.join(ligne_realisation(r) for r in encours)}</ol>
</section>

<section class="bloc deux-col" aria-labelledby="h-lien">
  <h2 id="h-lien">Le lien avec IAMSI</h2>
  <div class="texte-courant">
    <p>Piloter une IA ressemble beaucoup au métier visé par le parcours IAMSI : exprimer un besoin clairement, découper le travail, contrôler la qualité des livrables et intégrer des briques qu'on n'a pas écrites soi-même. Ces projets permettent de pratiquer, à petite échelle, la coordination d'une production et la recette d'un résultat.</p>
  </div>
</section>
"""
    return page("ia.html", f"IA & projets · {ID['nom']}",
                "Comment Valentin Boubil utilise l'intelligence artificielle : comptes vidéo bilingues, jeux et méthode de travail.",
                corps, actif="ia.html", classe="p-ia")


APPRENTISSAGE = [
    # {{slug|texte}} : lien vers la page de la réalisation, dans le fil du texte.
    ("C2", "Optimiser des applications", "Sélectionner les algorithmes adéquats pour répondre à un problème donné", [
        ("Choisir des structures de données complexes adaptées au problème", "La hiérarchie de cartes et la gestion des effets sur plusieurs tours de {{sae-2-01-dominion|Dominion (SAÉ 2.01)}}, prolongées par la ressource Développement efficace (S3).", ""),
        ("Utiliser des techniques algorithmiques adaptées pour des problèmes complexes", "{{sae-2-02-attracteurs|Attracteurs (SAÉ 2.02)}}, à prolonger au S3.", ""),
        ("Comprendre les enjeux et moyens de sécurisation des données et du code", "Requêtes préparées et hachage de la {{boutique-manga-php|Boutique de manga (PHP)}}, analyse de sécurité de {{sae-3-01-break-the-code|CTFd (SAÉ 3.01)}}, ressource Cryptographie.", ""),
        ("Évaluer l'impact environnemental et sociétal des solutions proposées", "L'analyse PESTEL de la {{sae-1-06-controverse|controverse sur l'IA (SAÉ 1.06)}}, facteurs sociaux et écologiques compris.", ""),
    ]),
    ("C3", "Administrer des systèmes informatiques communicants complexes", "Déployer des services dans une architecture réseau", [
        ("Concevoir et développer des applications communicantes", "Ressource Programmation système (TD sockets), {{bots-discord|Bots Discord}} reliés aux API de Discord et de YouTube, et en amont le {{rover-lunaire|Rover lunaire (1re STI2D)}}, piloté depuis un smartphone en Bluetooth, et la {{harpe-laser|Harpe laser (Terminale SIN)}} sur carte Arduino.", ""),
        ("Utiliser des serveurs et des services réseaux virtualisés", "Docker et {{sae-3-01-break-the-code|CTFd (SAÉ 3.01)}} sur un VPS, {{serveur-cobblemon|Serveur Cobblemon}} sur Oracle Cloud.", ""),
        ("Sécuriser les services et données d'un système", "Comptes nominatifs et compte root désactivé sur le VPS de {{sae-3-01-break-the-code|Break The Code (SAÉ 3.01)}}, accès SSH par clés sur le {{serveur-cobblemon|Serveur Cobblemon}}.", ""),
    ]),
    ("C4", "Gérer des données de l'information", "Optimiser une base de données, interagir avec une application et mettre en œuvre la sécurité", [
        ("Optimiser les modèles de données de l'entreprise", "Schéma de la {{boutique-manga-php|Boutique de manga (PHP)}} : clés étrangères, contraintes UNIQUE et CHECK. Modèle de données de l'{{sae-2-04-exploitation-bd|exploitation d'une base (SAÉ 2.04)}}.", ""),
        ("Assurer la confidentialité des données (intégrité et sécurité)", "Transactions et requêtes préparées de la {{boutique-manga-php|Boutique de manga (PHP)}}.", ""),
        ("Organiser la restitution de données à travers la programmation et la visualisation", "Historique des commandes de la {{boutique-manga-php|Boutique de manga (PHP)}}, ressource SQL dans un langage de programmation (JDBC).", ""),
        ("Manipuler des données hétérogènes", "Migration de fichiers CSV vers Oracle ({{sae-2-04-exploitation-bd|SAÉ 2.04}}).", ""),
    ]),
]


# composantes essentielles : intitulés du référentiel national (V33), puis argument et traces
COMPOSANTES = {
    "C2": [
        ("En formalisant et modélisant des situations complexes", "Pour les {{sae-2-02-attracteurs|attracteurs (SAÉ 2.02)}}, un jeu de stratégie devient un graphe orienté : chaque position est un sommet, chaque coup un arc. Les positions gagnantes se calculent alors au lieu de se deviner. Dans {{exige-gestion-entreprise|EXIGE}}, notre équipe a représenté le marché par un modèle pour comparer 32 256 combinaisons de décisions."),
        ("En recensant les algorithmes et les structures de données usuels", "En Développement efficace, j'ai programmé en Java des algorithmes « diviser pour régner » : le flocon de von Koch et un arbre fractal, tous deux récursifs. En Cryptographie, j'ai écrit en Python l'algorithme d'Euclide étendu et le chiffrement de Vigenère."),
        ("En s'appuyant sur des schémas de raisonnement", "Je pars d'un cas simple, puis je généralise. L'attracteur est défini de façon récursive, à partir des positions déjà gagnantes. Pour le {{sae-2-02-attracteurs|jeu de Marienbad}}, un tableau d'équilibre binaire donne le bon coup à chaque tour, et j'ai défendu ce raisonnement au tableau."),
        ("En justifiant les choix et validant les résultats", "Dans le TP d'optimisation sous Oracle, j'ai ajouté un index et des vues matérialisées, puis comparé les plans d'exécution, le coût estimé et le temps des requêtes avant et après. Dans {{sae-2-01-dominion|Dominion (SAÉ 2.01)}}, ce sont les tests JUnit qui valident l'effet des cartes."),
    ],
    "C3": [
        ("En sécurisant le système d'information", "Sur le VPS de {{sae-3-01-break-the-code|Break The Code (SAÉ 3.01)}}, chacun a son compte, root est désactivé et la plateforme est séparée des machines volontairement vulnérables. Sur le {{serveur-cobblemon|Serveur Cobblemon}}, l'accès se fait par clés SSH et une liste blanche filtre les joueurs."),
        ("En appliquant les normes en vigueur et les bonnes pratiques architecturales et de sécurité", "Le réseau de l'{{sae-2-03-reseau-coworking|espace de coworking (SAÉ 2.03)}} sépare serveurs, imprimantes, postes fixes et visiteurs en quatre VLAN, filtrés par des listes de contrôle d'accès, avec un adressage privé et du NAT. Dans {{sae-3-01-break-the-code|Break The Code}}, les défis qui ont besoin d'un service tournent dans leurs propres conteneurs Docker."),
        ("En offrant une qualité de service optimale", "Sur le {{serveur-cobblemon|Serveur Cobblemon}}, j'ai réglé la mémoire et le processeur alloués, puis suivi les performances et les logs pour garder un jeu fluide. À la {{mairie-saint-gely|mairie de Saint-Gély-du-Fesc}}, l'interface Zabbix que j'ai conçue devait montrer en un coup d'œil les équipements en panne ; elle n'a pas pu être terminée avant la fin du contrat."),
        ("En assurant la continuité d'activité", "Pour le {{serveur-cobblemon|Serveur Cobblemon}}, je sauvegardais le monde et j'essayais les mods avant de les installer sur le vrai serveur. Mon {{bots-discord|Daily Music Bot}} enregistre l'ordre de passage dans un fichier : après un redémarrage, il reprend là où il en était."),
    ],
    "C4": [
        ("En respectant les réglementations sur le respect de la vie privée et la protection des données personnelles", "En droit, sur un cas d'agence de voyages, j'ai appris à repérer les données personnelles, les droits des personnes et les obligations de l'entreprise (RGPD). Notre {{boutique-manga-php|boutique de mangas}} ne demande que le nom, le prénom, l'e-mail, un identifiant et un mot de passe, conservé haché, et chacun peut modifier ou supprimer son compte. Une limite reste à traiter : un compte qui a passé commande ne peut pas être supprimé. Il faudrait l'anonymiser."),
        ("En respectant les enjeux économiques, sociétaux et écologiques de l'utilisation du stockage de données, ainsi que les différentes infrastructures (data centers, cloud, etc.)", "Pour héberger le {{serveur-cobblemon|Serveur Cobblemon}} et mes {{bots-discord|bots Discord}}, deux critères ont compté : le coût, et ne pas laisser un PC allumé en permanence. La {{sae-1-04-bdd-plongee|base du club de plongée (SAÉ 1.04)}} m'a fait analyser ce qu'apporte le passage du papier à une base centralisée, et la {{sae-1-06-controverse|controverse sur l'IA (SAÉ 1.06)}} m'a fait étudier les facteurs sociaux et écologiques d'une technologie."),
        ("En s'appuyant sur des bases mathématiques", "Pour l'{{sae-2-04-exploitation-bd|exploitation d'une base (SAÉ 2.04)}}, les indicateurs remis à la direction reposent sur des statistiques : dispersion des moyennes par groupe et quartiles d'échec. Le {{sae-1-01-blackjack|Blackjack (SAÉ 1.01)}} m'avait déjà fait calculer des probabilités de tirage."),
        ("En assurant la cohérence et la qualité", "Dans la {{boutique-manga-php|boutique de mangas}}, j'ai écrit la commande sous forme de transaction : si le stock manque, tout est annulé. Dans la {{sae-2-04-exploitation-bd|SAÉ 2.04}}, j'ai éliminé les doublons et bloqué les notes négatives par une contrainte. En PL/SQL, j'ai écrit des triggers, dont un qui refuse d'affecter un salarié à plus de trois équipes."),
    ],
}


def traces(s, racine=""):
    """{{slug|texte}} devient un lien vers la réalisation."""
    return re.sub(r"\{\{([a-z0-9-]+)\|(.+?)\}\}",
                  lambda m: f'<a class="lien-trace" href="{racine}realisations/{m.group(1)}.html">{m.group(2)}</a>', t(s))


BILAN_BUT1 = {
    "C1": "Le développement a demandé le plus d'efforts. La POO et les interfaces JavaFX ont marqué un tournant : voir le code s'afficher a aidé à structurer la logique. La propreté du code reste l'axe de progrès.",
    "C2": "À l'aise avec la modélisation mathématique, moins avec sa traduction en code optimisé. Les bases sont acquises ; l'écriture autonome reste un objectif.",
    "C3": "Un domaine concret et motivant. Les bases de l'IUT ont été consolidées par le job d'été à la mairie, au contact de vrais équipements.",
    "C4": "Le vrai déclic de l'année : après de grosses difficultés, une méthode rigoureuse a permis de maîtriser la conception de schémas et le SQL.",
    "C5": "Le domaine de prédilection : major de la SAÉ 1.05. Comprendre un client et structurer un projet confirme le choix d'IAMSI.",
    "C6": "Le travail en équipe vient naturellement. Prochaine étape : collaborer avec des équipes plus larges et des interlocuteurs externes.",
}


def page_apprentissage():
    blocs = []
    for code, nom, niveau, acs in APPRENTISSAGE:
        lignes = []
        for ac, trace, note in acs:
            lignes.append(f"<tr><th scope=\"row\">{ac}</th><td>{traces(trace)} {t(note)}</td></tr>")
        blocs.append(f"""<section class="competence-n2">
  <h3><span class="comp-code">{code}</span> {nom}</h3>
  <p class="niveau">Niveau 2 : {niveau}</p>
  <div class="tableau-defile"><table><thead><tr><th scope="col">Apprentissage critique</th><th scope="col">Mise en pratique et traces</th></tr></thead><tbody>{''.join(lignes)}</tbody></table></div>
</section>""")
    notes = dict(C.NOTES_BUT1)
    bilan = []
    for code, (court, long) in C.COMPETENCES.items():
        p = C.POSITIONNEMENT_BUT1[code]
        moy = float(notes[code].replace(",", "."))
        bilan.append(f"""<li><div class="bilan-tete"><span class="comp-code">{code}</span><h3>{long}</h3></div>
<div class="bilan-jauges">
  <div class="jauge jauge-moyenne"><p><small>Moyenne de l'année</small><span>{notes[code]}<small> /20</small></span></p><div class="jauge-barre" aria-hidden="true"><span style="width:{moy / 20 * 100:.1f}%"></span></div></div>
  <div class="jauge jauge-auto"><p><small>Auto-positionnement</small><span>{p}<small> %</small></span></p><div class="jauge-barre" aria-hidden="true"><span style="width:{p}%"></span></div></div>
</div>
<p>{BILAN_BUT1[code]}</p></li>""")
    corps = f"""
<header class="page-tete">
  <h1>Portfolio d'apprentissage</h1>
  <p>Les compétences du BUT, comment elles sont travaillées et parfois validées, preuves à l'appui. En parcours IAMSI, les compétences C2, C3 et C4 s'arrêtent au niveau 2 : elles sont documentées ici au fil de la 2e année. Cette page sera complétée pour l'évaluation du semestre 4.</p>
</header>
<section class="bloc" aria-labelledby="h-n2">
  <h2 id="h-n2">Compétences de niveau 2</h2>
  {''.join(blocs)}
</section>
<section class="bloc" aria-labelledby="h-bilan">
  <h2 id="h-bilan">Bilan de la 1re année</h2>
  <p class="intro">Moyennes de l'année (semestres 1 et 2) et auto-positionnement de fin de BUT 1, par compétence.</p>
  <ol class="bilan">{''.join(bilan)}</ol>
</section>
"""
    return page("apprentissage.html", f"Portfolio d'apprentissage · {ID['nom']}",
                "Portfolio d'apprentissage de Valentin Boubil : compétences du BUT Informatique, apprentissages critiques et traces.",
                corps, actif="apprentissage.html", classe="p-apprentissage")


def page_contact():
    corps = f"""
<header class="page-tete">
  <h1>Contact</h1>
  <p>Un projet, une question sur une réalisation ? Un e-mail suffit, la réponse arrive vite.</p>
</header>
<section class="bloc contact" aria-label="Coordonnées">
  <div class="contact-principal">
    <h2>Par e-mail</h2>
    <p class="contact-mail"><a href="mailto:{ID['email']}">{ID['email'].replace("@", "<wbr>@")}</a></p>
    <p class="actions">
      <a class="bouton bouton-route" href="mailto:{ID['email']}?subject=Portfolio">{icone('mail')} Écrire un e-mail</a>
      <button type="button" class="bouton" data-copier="{ID['email']}">{icone('copier')} <span>Copier l'adresse</span></button>
    </p>
    <p class="contact-statut" role="status" aria-live="polite"></p>
  </div>
  <dl class="contact-liste">
    <div><dt>{icone('linkedin')} LinkedIn</dt><dd><a href="{ID['linkedin']}" target="_blank" rel="me noopener">{ID['linkedin_label']}</a></dd></div>
    <div><dt>{icone('github')} GitHub</dt><dd><a href="{ID['github']}" target="_blank" rel="me noopener">{ID['github_label']}</a></dd></div>
    <div><dt>{icone('tiktok')} TikTok</dt><dd><a href="{ID['tiktok_edits']}" target="_blank" rel="noopener">@pilmix_edit</a></dd></div>
    <div><dt>{icone('lieu')} Localisation</dt><dd>{ID['ville']} · télétravail ou présentiel · permis B</dd></div>
    <div><dt>{icone('pdf')} CV</dt><dd><a href="{ID['cv']}" download>Télécharger le CV (PDF)</a></dd></div>
  </dl>
</section>
<section class="bloc deux-col" aria-labelledby="h-recherche">
  <h2 id="h-recherche">Recherche actuelle</h2>
  <div class="texte-courant"><p>Une alternance pour la 3e année de BUT, sur toute l'année à partir de septembre 2027, à Montpellier ou dans ses environs, avec la possibilité de la prolonger pendant un master. Domaines visés : développement, bases de données, gestion de projet ou réseau. Habitué au travail collaboratif sur Git et GitLab, à la programmation orientée objet et au développement web avec bases de données.</p></div>
</section>
"""
    return page("contact.html", f"Contact · {ID['nom']}",
                "Contacter Valentin Boubil : e-mail, LinkedIn, GitHub et CV.",
                corps, actif="contact.html", classe="p-contact")


def page_passions():
    pistes = []
    for i, p in enumerate(C.PASSIONS, start=1):
        albums = ""
        if p.get("albums"):
            albums = '<ul class="albums" aria-label="Albums qui tournent en boucle">' + "".join(
                f"<li><b>{a}</b> <span>{art}</span></li>" for a, art in p["albums"]) + "</ul>"
        liens = []
        for lib, url in p["liens"]:
            if url == "soundcloud":
                url = ID.get("soundcloud")
                if not url:
                    liens.append('<span class="bouton bouton-attente">[[Lien SoundCloud à ajouter dans contenu.py]]</span>')
                    continue
            liens.append(f'<a class="bouton" href="{url}" target="_blank" rel="noopener">{lib} {icone("externe")}</a>')
        if p.get("projet"):
            r = PAR_SLUG[p["projet"]]
            liens.append(f'<a class="lien-fleche" href="realisations/{r["slug"]}.html">Réalisation liée : {r["titre"]} {icone("fleche")}</a>')
        liens_html = f'<p class="passion-liens">{"".join(liens)}</p>' if liens else ""
        if p["photos"]:
            photos = "".join(
                f'<figure{" class=\""+opt[0]+"\"" if opt else ""}><a href="assets/img/{img}" class="zoom" aria-label="Agrandir l\'image : {plain(leg)}">'
                f'<img src="assets/img/{img}" alt="{plain(leg)}" loading="lazy"></a><figcaption>{t(leg)}</figcaption></figure>'
                for img, leg, *opt in p["photos"])
        else:
            photos = "".join(f'<figure class="photo-vide"><span>[[Photo : {c}]]</span></figure>' for c in p["cadres"])
        pistes.append(f"""<li class="passion" id="{p['cle']}">
  <div class="passion-texte">
    <div class="passion-tete"><span class="passion-pastille">{icone(p['cle'], 26)}</span>
      <h2><span class="piste-code">B{i}</span> {p['titre']}</h2></div>
    <p>{p['texte']}</p>
    {albums}{liens_html}
  </div>
  <div class="passion-photos">{photos}</div>
</li>""")
    sommaire = "".join(f'<li><a href="#{p["cle"]}"><span class="piste-code">B{i}</span>{icone(p["cle"], 20)}<span class="sommaire-titre">{p["titre"]}</span></a></li>'
                       for i, p in enumerate(C.PASSIONS, start=1))
    corps = f"""
<header class="page-tete">
  <h1>Passions</h1>
  <p>La face B : ce qui occupe le temps hors des cours, et qui nourrit souvent les projets. Six pistes, à lire dans l'ordre ou à la volée.</p>
  <nav aria-label="Les passions"><ol class="sommaire-b">{sommaire}</ol></nav>
</header>
<section class="bloc passions" aria-label="Les passions, piste par piste">
  <ol class="face-b">{''.join(pistes)}</ol>
</section>
"""
    return page("passions.html", f"Passions · {ID['nom']}",
                "Les passions de Valentin Boubil : jeux vidéo, montage vidéo, musique, sport, manga et GeoGuessr.",
                corps, actif="passions.html", classe="p-passions")


def page_404():
    corps = """
<header class="page-tete">
  <h1>Sillon rayé</h1>
  <p>Le diamant a sauté : cette page n'existe pas, ou plus. Le mieux est de repartir de l'accueil ou de la liste des réalisations.</p>
  <p class="actions"><a class="bouton bouton-route" href="/index.html">Retour à l'accueil</a> <a class="bouton" href="/realisations.html">Réalisations</a></p>
</header>"""
    return page("404.html", f"Page introuvable · {ID['nom']}", "Page introuvable.", corps, racine="/", deck="introuvable")


def favicon():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            '<circle cx="16" cy="16" r="15.5" fill="#1f0d29"/>'
            '<circle cx="16" cy="16" r="11.5" fill="none" stroke="#fff0b8" stroke-width="1"/>'
            '<circle cx="16" cy="16" r="6.5" fill="#ff5f45"/><circle cx="16" cy="16" r="1.6" fill="#1f0d29"/></svg>')


def main():
    sorties = {
        "index.html": page_accueil(),
        "presentation.html": page_presentation(),
        "realisations.html": page_realisations(),
        "parcours.html": page_parcours(),
        "ia.html": page_ia(),
        "apprentissage.html": page_apprentissage(),
        "passions.html": page_passions(),
        "contact.html": page_contact(),
        "404.html": page_404(),
    }
    ordre = C.REALISATIONS
    for i, r in enumerate(ordre):
        prec = ordre[i - 1] if i > 0 else None
        suiv = ordre[i + 1] if i + 1 < len(ordre) else None
        sorties[f"realisations/{r['slug']}.html"] = page_realisation(r, prec, suiv)
    (RACINE / "realisations").mkdir(exist_ok=True)
    for chemin, contenu in sorties.items():
        (RACINE / chemin).write_text(typographie(contenu), encoding="utf-8")
    (RACINE / "assets/img/favicon.svg").write_text(favicon(), encoding="utf-8")
    print(f"{len(sorties)} pages générées")
