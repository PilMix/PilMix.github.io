"""Les dessins de l'accueil, tous générés en SVG : le concert et son public.

Aucune image externe, aucune pochette d'album recopiée. Le générateur (build.py) importe ce fichier.
"""
import random


ENCRE = "#1f0d29"

def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------ la scène de l'accueil
def _aqueduc():
    """L'aqueduc des Arceaux : grandes arches en bas, petites arches au-dessus."""
    d = ["M-20 590 H1620 V800 H-20z"]
    for i in range(-1, 17):
        x = 14 + i * 100
        d.append(f"M{x} 800 V704 a36 36 0 0 1 72 0 V800z")
    for i in range(-1, 50):
        x = 7 + i * 33.333
        d.append(f"M{n(x)} 648 V624 a10 10 0 0 1 20 0 V648z")
    return f'<path fill-rule="evenodd" d="{" ".join(d)}" fill="#6b2358"/><rect x="-20" y="582" width="1640" height="12" fill="#7d2b63"/><rect x="-20" y="650" width="1640" height="8" fill="#7d2b63"/>'


def _chateau_deau():
    """Le château d'eau du Peyrou, au bout de l'aqueduc."""
    c = "#541a4c"
    col = "".join(f'<rect x="{x}" y="506" width="13" height="86" fill="{c}"/>' for x in (52, 84, 120, 152))
    return (f'<path d="M44 470 C60 434 156 434 172 470z" fill="{c}"/><rect x="100" y="430" width="16" height="16" rx="8" fill="{c}"/>'
            f'<rect x="34" y="468" width="148" height="18" fill="{c}"/><rect x="42" y="486" width="132" height="22" fill="{c}"/>{col}'
            f'<path d="M97 592 V540 a12 12 0 0 1 24 0" fill="none"/><rect x="22" y="590" width="172" height="220" fill="{c}"/>'
            f'<path d="M76 810 V690 a32 32 0 0 1 64 0 V810z" fill="#ffb066"/>')


def _pin(x, y, k=1.0, c="#46154a"):
    return (f'<g transform="translate({x} {y}) scale({k})" fill="{c}"><path d="M-6 0 C-4 -60 -10 -90 -4 -130 h10 C2 -90 6 -60 8 0z"/>'
            f'<path d="M-92 -122 C-96 -152 -58 -158 -48 -168 C-30 -192 34 -192 50 -168 C64 -158 98 -152 92 -122 C70 -110 -70 -110 -92 -122z"/></g>')


PROJECTEURS = [(262, 372, -26), (394, 372, 14), (1206, 372, -14), (1338, 372, 26)]      # x, y, inclinaison


def _faisceaux():
    """Les faisceaux des projecteurs, posés sur les enceintes, derrière le nom."""
    un = lambda i, x, y, a, c: f'<g transform="translate({x} {y}) rotate({a})"><path class="faisceau" style="--i:{i}" d="M-9 -14 L-74 -620 H74 L9 -14z" fill="{c}"/></g>'
    g = [un(i, *q, c) for i, (q, c) in enumerate(zip(PROJECTEURS, ("#a5f5cf", "#fff0b8", "#fff0b8", "#a5f5cf")))]
    return f'<g class="cote-g">{"".join(g[:2])}</g><g class="cote-d">{"".join(g[2:])}</g>'


def scene_arriere():
    sx, sy, r = 800, 500, 330
    sillons = "".join(f'<circle cx="{sx}" cy="{sy}" r="{k}"/>' for k in range(125, r, 17))
    soleil = (f'<g class="soleil"><circle cx="{sx}" cy="{sy}" r="{r}" fill="#fff0b8"/><g class="soleil-tourne">'
              f'<g fill="none" stroke="#ffcf7d" stroke-width="4">{sillons}</g>'
              f'<path d="M{sx} {sy} L{sx - 130} {sy - 303} A{r} {r} 0 0 1 {sx - 40} {sy - 327}z M{sx} {sy} L{sx + 130} {sy + 303} A{r} {r} 0 0 1 {sx + 40} {sy + 327}z" fill="#fffbe6" opacity=".75"/>'
              f'<circle cx="{sx}" cy="{sy}" r="104" fill="#e8342f"/><circle cx="{sx}" cy="{sy}" r="84" fill="none" stroke="#ff7c4e" stroke-width="4"/>'
              f'<circle cx="{sx}" cy="{sy}" r="15" fill="#1f0d29"/></g></g>')
    return f"""<svg class="scene-dessin scene-arriere" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<rect width="1600" height="1000" fill="#ff5f45"/>
<g class="ciel"><path d="M-20 210 C180 150 320 250 560 214 S980 130 1200 196 S1500 240 1620 180 V1000 H-20z" fill="#ff7c4e"/>
<path d="M-20 352 C160 300 380 390 620 348 S1040 290 1260 350 S1520 372 1620 326 V1000 H-20z" fill="#ff9c5a"/>
<path d="M-20 474 C240 430 420 500 700 470 S1180 430 1360 476 S1560 480 1620 456 V1000 H-20z" fill="#ffc06a"/></g>
{soleil}
<g class="relief"><path d="M940 620 C1040 588 1110 560 1180 512 C1230 478 1268 420 1300 372 C1316 350 1330 346 1344 366 C1360 392 1374 440 1392 474 C1424 512 1450 520 1476 524 L1484 470 L1620 456 V640 H940z" fill="#d6496a"/>
<path d="M-20 640 V520 C80 500 150 540 260 548 S480 604 620 616 S1200 600 1340 566 S1540 540 1620 556 V640z" fill="#a83264"/></g>
{_aqueduc()}
{_chateau_deau()}
<path d="M-20 1000 V772 C120 742 300 786 520 770 S1100 752 1300 780 S1540 760 1620 770 V1000z" fill="#46154a"/>
{_pin(1500, 790, 1.15)}{_pin(1410, 800, .8, "#541a4c")}{_pin(236, 800, .85)}
{_faisceaux()}
</svg>"""


def _enceinte(x, y, l=196, h=132):
    cx, cy, r = x + l * .38, y + h / 2, h * .37
    return (f'<rect x="{x}" y="{y}" width="{l}" height="{h}" rx="10" fill="{ENCRE}"/><rect x="{x + 6}" y="{y + 6}" width="{l - 12}" height="{h - 12}" rx="7" fill="#35143f"/>'
            f'<g class="membrane" style="transform-origin:{n(cx)}px {n(cy)}px"><circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{ENCRE}"/><circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r * .72)}" fill="#ff7c4e"/><circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r * .3)}" fill="{ENCRE}"/></g>'
            f'<circle cx="{n(x + l * .78)}" cy="{n(y + h * .32)}" r="17" fill="{ENCRE}"/><circle cx="{n(x + l * .78)}" cy="{n(y + h * .32)}" r="8" fill="#ffc06a"/>'
            f'<rect x="{n(x + l * .67)}" y="{n(y + h * .62)}" width="{n(l * .22)}" height="16" rx="8" fill="{ENCRE}"/>')


def _platine():
    barres = "".join(f'<g transform="translate({664 + i * 50} 0)"><rect x="0" y="728" width="22" height="64" rx="4" fill="#1a2590"/><rect class="barre" style="--i:{i}" x="0" y="728" width="22" height="64" rx="4" fill="#a5f5cf"/></g>' for i in range(6))
    return (f'<path d="M560 700 h480 v116 h-480z" fill="#3146e0"/><path d="M560 700 h480 v14 h-480z" fill="#1a2590"/>{barres}'
            f'<path d="M618 588 H982 L1052 702 H548z" fill="#fff0b8"/><path d="M548 702 H1052 V716 H548z" fill="#ffcf7d"/>'
            f'<ellipse cx="770" cy="648" rx="156" ry="46" fill="#e0a552"/><g><ellipse cx="770" cy="643" rx="152" ry="44" fill="{ENCRE}"/>'
            f'<g fill="none" stroke="#6b3b6e" stroke-width="2.5"><ellipse cx="770" cy="643" rx="130" ry="37"/><ellipse cx="770" cy="643" rx="108" ry="31"/><ellipse cx="770" cy="643" rx="86" ry="25"/></g>'
            f'<ellipse cx="770" cy="643" rx="50" ry="15" fill="#e8342f"/><ellipse cx="770" cy="643" rx="6" ry="2.5" fill="#fff0b8"/></g>'
            f'<g class="bras"><path d="M962 622 L930 668 L858 664" fill="none" stroke="#6b2358" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"/><rect x="838" y="655" width="28" height="16" rx="4" fill="#e8342f"/><ellipse cx="962" cy="620" rx="22" ry="12" fill="#6b2358"/></g>'
            f'<ellipse cx="984" cy="684" rx="17" ry="7" fill="#e8342f"/>')


def _projecteur(x, y, a):
    return (f'<path d="M{x - 26} 398 v-10 h52 v10z" fill="{ENCRE}"/><path d="M{x - 24} 390 v-26 h7 v26z M{x + 17} 390 v-26 h7 v26z" fill="{ENCRE}"/>'
            f'<g transform="translate({x} {y}) rotate({a})"><rect x="-17" y="-20" width="34" height="42" rx="9" fill="#35143f"/><rect x="-19" y="-24" width="38" height="11" rx="5" fill="{ENCRE}"/><ellipse cy="-24" rx="14" ry="5" fill="#fff0b8"/></g>')


def _caisson(x):
    """Un caisson de basses, à côté de la platine."""
    return (f'<rect x="{x}" y="676" width="116" height="118" rx="10" fill="{ENCRE}"/><rect x="{x + 6}" y="682" width="104" height="106" rx="7" fill="#35143f"/>'
            f'<g class="membrane" style="transform-origin:{x + 58}px 735px"><circle cx="{x + 58}" cy="735" r="44" fill="{ENCRE}"/><circle cx="{x + 58}" cy="735" r="32" fill="#d6496a"/><circle cx="{x + 58}" cy="735" r="13" fill="{ENCRE}"/></g>')


# ------------------------------------------------------------------ le public
PEAUX = ("#f2b48c", "#d98e63", "#a8623f", "#7a4229", "#ffd0a8")
CHEVEUX = ("#2a1033", "#4a2030", "#7a3320", "#1f0d29", "#c9692f")
HAUTS = ("#ff5f45", "#a5f5cf", "#ffb84d", "#e0589a", "#5570e0", "#fff0b8")


def _bras_leve(sens, pose, peau, manche):
    """Un bras levé. pose : coude (x, y) puis main (x, y) ; l'épaule est en (37, 58)."""
    (cx, cy), (mx, my) = pose
    ex, ey = sens * 37, 58
    return (f'<path d="M{ex} {ey} Q{sens * cx} {cy} {sens * mx} {my}" fill="none" stroke="{peau}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="M{ex} {ey} L{n(ex + (sens * cx - ex) * .42)} {n(ey + (cy - ey) * .42)}" stroke="{manche}" stroke-width="25" stroke-linecap="round"/>'
            f'<circle cx="{sens * mx}" cy="{my}" r="12.5" fill="{peau}"/>')


POSES = [((70, 18), (46, -58)), ((84, 30), (82, -34)), ((62, 0), (24, -72)), ((92, 52), (74, -8)), ((60, 10), (66, -76))]


def _personne(rng, i, silhouette=None):
    """Une personne vue de dos : (corps avec la tête, bras gauche, bras droit)."""
    peau, chev, haut = (silhouette,) * 3 if silhouette else (rng.choice(PEAUX), rng.choice(CHEVEUX), HAUTS[(i * 5 + 1) % len(HAUTS)])
    coiffure = {
        0: f'<circle r="31" cy="-3" fill="{chev}"/>',
        1: f'<circle r="31" cy="-3" fill="{chev}"/><circle cy="-38" r="14" fill="{chev}"/>',
        2: f'<circle r="42" cy="-9" fill="{chev}"/>',
        3: f'<path d="M-32 -2 a32 32 0 0 1 64 0 V56 q-32 16 -64 0z" fill="{chev}"/>',
        4: f'<circle r="31" cy="-3" fill="{chev}"/><path d="M-9 -14 h18 l7 74 q-16 10 -32 0z" fill="{chev}"/>',
    }[rng.choice((0, 0, 1, 2, 3, 4))]
    corps = (f'<path d="M-12 14 h24 v28 h-24z" fill="{peau}"/><path d="M-52 240 V74 q0 -34 34 -36 q18 10 36 0 q34 2 34 36 V240z" fill="{haut}"/>'
             f'<circle r="28" fill="{peau}"/>{coiffure}')
    gauche, droit = (_bras_leve(c, rng.choice(POSES), peau, haut) if rng.random() < .86 else "" for c in (-1, 1))
    return corps, gauche, droit


def _places(rng, y, pas, decale):
    x = -30 + decale
    while x < 1650:
        yield x + rng.uniform(-8, 8), y + rng.uniform(-10, 12)
        x += pas


def _danseurs(rng, y, k, pas, decale=0, silhouette=None):
    """Un rang de personnes. Le corps et chaque bras sont des petits dessins séparés : le navigateur les déplace
    sans rien redessiner, et la danse reste fluide."""
    s = []
    for i, (x, py) in enumerate(_places(rng, y, pas, decale)):
        corps, gauche, droit = _personne(rng, i, silhouette)
        bras = "".join(f'<svg class="bras-{c}" viewBox="{vx} -110 110 190">{b}</svg>' for c, vx, b in (("g", -110, gauche), ("d", 0, droit)) if b)
        s.append(f'<div class="danseur {("saute", "balance", "ondule")[i % 3]}" style="--i:{i % 9};left:{(x - 110 * k) / 16:.2f}%;top:{(py - 110 * k) / 10:.2f}%;width:{220 * k / 16:.2f}%">'
                 f'{bras}<svg class="corps" viewBox="-110 -110 220 350">{corps}</svg></div>')
    return "".join(s)


def _fond(rng, y, k, pas, decale, couleur):
    """Le fond du public, en ombre : trois bandes qui sautent à tour de rôle."""
    bandes = ["", "", ""]
    for i, (x, py) in enumerate(_places(rng, y, pas, decale)):
        corps, gauche, droit = _personne(rng, i, couleur)
        bandes[i % 3] += f'<g transform="translate({n(x)} {n(py - 760)}) scale({k})">{gauche}{droit}{corps}</g>'
    return "".join(f'<svg class="bande-fond" style="--i:{i * 2}" viewBox="0 0 1600 240">{b}</svg>' for i, b in enumerate(bandes))


def foule():
    """Le public qui danse : le fond en ombre, le milieu en couleurs, le premier rang en ombre."""
    rng = random.Random(21)
    return (f'<div class="scene-foule" aria-hidden="true">{_fond(rng, 838, .62, 74, 20, "#5a1c5c")}'
            f'{_danseurs(rng, 880, .92, 112)}{_danseurs(rng, 962, 1.12, 146, 60, ENCRE)}</div>')


def scene_plateau():
    ampoules = "".join(f'<circle class="ampoule" style="--i:{i % 6}" cx="{26 + i * 62}" cy="838" r="8" fill="#ffc06a"/>' for i in range(26))
    cote = lambda x, cl, projs: (f'<g class="cote {cl}">{"".join(_projecteur(*q) for q in projs)}{_enceinte(x, 398)}{_enceinte(x, 530)}<g class="basse">{_enceinte(x, 662)}</g></g>')
    return f"""<svg class="scene-dessin scene-plateau" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
<path d="M-20 790 H1620 V822 H-20z" fill="#3146e0"/><path d="M-20 822 H1620 V1000 H-20z" fill="#1a2590"/>{ampoules}
{cote(230, "cote-g", PROJECTEURS[:2])}{cote(1174, "cote-d", PROJECTEURS[2:])}
<g class="caissons">{_caisson(438)}{_caisson(1046)}</g>
{_platine()}
</svg>"""


def dj():
    """Le DJ, vu de face. L'origine est au bord de la platine ; il monte de derrière elle quand le concert commence.
    Personnage inventé, dans le style du public."""
    peau, pull, casque = "#d98e63", "#4c62f2", "#a5f5cf"
    bras = lambda cls, d, main: (f'<g class="{cls}"><path d="{d}" fill="none" stroke="{pull}" stroke-width="27" stroke-linecap="round" stroke-linejoin="round"/>'
                                 f'<circle cx="{main[0]}" cy="{main[1]}" r="14" fill="{peau}"/></g>')
    tete = (f'<circle cy="-164" r="41" fill="#2a1033"/><circle cx="-26" cy="-184" r="17" fill="#2a1033"/><circle cx="24" cy="-188" r="18" fill="#2a1033"/><circle cx="-2" cy="-198" r="18" fill="#2a1033"/>'
            f'<path d="M-29 -158 q0 -20 29 -20 t29 20 v14 q0 30 -29 30 t-29 -30z" fill="{peau}"/>'
            f'<g fill="none" stroke="{ENCRE}" stroke-width="4" stroke-linecap="round"><path d="M-19 -148 q6 -7 12 0 M7 -148 q6 -7 12 0"/><path d="M-10 -131 q10 10 20 0"/></g>'
            f'<path d="M-39 -152 V-164 A39 41 0 0 1 39 -164 V-152" fill="none" stroke="{casque}" stroke-width="9"/>'
            f'<rect x="-49" y="-164" width="19" height="34" rx="9" fill="{casque}"/><rect x="30" y="-164" width="19" height="34" rx="9" fill="{casque}"/>')
    return (f'<div class="scene-cadre" aria-hidden="true"><div class="dj"><svg viewBox="-140 -270 280 300">'
            f'{bras("dj-bras", "M48 -76 L98 -50 L100 -20", (100, -10))}{bras("dj-leve", "M48 -76 L94 -118 L84 -190", (82, -204))}'
            f'<path d="M-13 -122 h26 v34 h-26z" fill="#b8704a"/><path d="M-66 40 V-62 q0 -34 36 -38 q30 18 60 0 q36 4 36 38 V40z" fill="{pull}"/>'
            f'<path d="M-30 -100 q30 30 60 0 l6 8 q-36 34 -72 0z" fill="#3146e0"/><path d="M-12 -80 v26 M12 -80 v20" stroke="#fff0b8" stroke-width="4" stroke-linecap="round"/>'
            f'<g class="dj-tete">{tete}</g>{bras("dj-casque", "M-50 -78 L-94 -104 L-48 -140", (-46, -143))}</svg></div></div>')


def anneaux():
    """Les grands cercles derrière les pochettes."""
    return '<svg class="anneaux" viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><circle class="a1" cx="500" cy="500" r="690"/><circle class="a2" cx="500" cy="500" r="500"/><circle class="a3" cx="500" cy="500" r="330"/></svg>'
