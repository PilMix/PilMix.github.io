"""La musique d'ambiance du site : sept boucles originales, une par page, entièrement calculées ici (numpy).

Usage : python3 -B outils/boucles.py [cle ...]      (sans clé : les sept)
Écrit assets/son/<cle>.mp3. Demande numpy et ffmpeg. 44,1 kHz, stéréo, MP3 128 kb/s.

Les sept boucles sont sept arrangements du même morceau : 140 battements par minute (ressentis à 70), 16 mesures,
fa mineur naturel, même grille, même petit thème. On peut donc passer de l'une à l'autre à tout instant par un fondu.
Trois choses rendent ce fondu propre :
  - la basse suit partout la même onde (même phase au même instant) : deux basses mélangées s'ajoutent sans se battre ;
  - les petits décalages « humains » sont les mêmes partout : deux batteries mélangées ne se dédoublent pas ;
  - une nappe et une réverbération communes restent en place d'une page à l'autre.

Dans le fichier : MARGE secondes de la fin de la boucle, la boucle, puis MARGE secondes de son début.
Côté site : loopStart = MARGE, loopEnd = MARGE + BOUCLE, et départ de la lecture à MARGE.
"""
import functools
import multiprocessing
import os
import pathlib
import subprocess
import sys
import zlib

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

SR = 44100
PAS = 4725                                  # une double croche à 140 BPM : un nombre entier d'échantillons
MESURES = 16
L = MESURES * 16 * PAS                      # 1 209 600 échantillons
BOUCLE = L / SR                             # 27,428571... s
MARGE = SR // 2                             # 0,5 s
SORTIE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "son"
SONIE = -18.0                               # LUFS visés
DEUX_PI = 2 * np.pi
FREQ = np.fft.rfftfreq(L, 1 / SR)


# ------------------------------------------------------------------ l'écriture, commune aux sept boucles
# Pour chaque accord : mesure de départ, durée en mesures, basse, quatre notes (le minimum de mouvement entre deux accords)
GRILLE = [
    (0, 2, 37, (53, 56, 60, 63)),           # ré bémol maj9
    (2, 2, 36, (55, 58, 63, 65)),           # do mineur 11
    (4, 2, 29, (56, 60, 63, 67)),           # fa mineur 9
    (6, 1, 39, (56, 58, 61, 65)),           # mi bémol 9 sus4
    (7, 1, 36, (56, 58, 60, 63)),           # la bémol 9, basse do
    (8, 2, 37, (56, 60, 63, 65)),           # ré bémol maj9, renversé
    (10, 2, 39, (55, 58, 60, 65)),          # mi bémol 6/9
    (12, 1, 29, (56, 60, 63, 67)),          # fa mineur 9
    (13, 1, 36, (55, 58, 63, 68)),          # la bémol maj9, basse do
    (14, 1, 34, (53, 56, 61, 68)),          # si bémol mineur 7
    (15, 1, 39, (53, 56, 58, 61)),          # mi bémol 9 sus4 : ramène au début
]
ACCORD = {m + i: a for m, d, _, a in GRILLE for i in range(d)}
BASSE = {m + i: b for m, d, b, _ in GRILLE for i in range(d)}

# Le petit thème, mesure par mesure : (pas, durée, note). Il laisse le premier temps libre et respire toutes les deux mesures.
THEME = [
    [(4, 4, 68), (8, 4, 72), (12, 9, 75)], [(6, 3, 72), (10, 6, 68)],
    [(0, 10, 67)], [(6, 4, 70), (10, 6, 67)],
    [(4, 4, 68), (8, 4, 72), (12, 9, 79)], [(6, 3, 77), (10, 6, 75)],
    [(0, 10, 77)], [(6, 4, 75), (10, 6, 72)],
    [(4, 4, 68), (8, 4, 72), (12, 9, 75)], [(6, 3, 77), (10, 6, 75)],
    [(0, 10, 70)], [(6, 4, 67), (10, 6, 70)],
    [(0, 6, 72), (8, 8, 68)], [(4, 4, 67), (8, 8, 70)],
    [(0, 10, 72), (12, 4, 73)], [(0, 12, 70)],
]
GAMME = {5, 7, 8, 10, 0, 1, 3}              # fa mineur naturel
JOUEES = set()                              # toutes les notes jouées, pour la vérification
_h = np.random.default_rng(140)
HUMAIN = _h.normal(0, .0035, MESURES * 16).clip(-.007, .007) * SR           # décalage de chaque pas, en échantillons
HUMAIN[::16] = 0                                                            # le premier temps reste exact
TOUCHER = _h.uniform(.86, 1.06, MESURES * 16)                               # et sa force


# ------------------------------------------------------------------ outils
def hasard(nom):
    """Un hasard toujours identique pour un même nom."""
    return np.random.default_rng(zlib.crc32(nom.encode()))


def hz(n):
    return 440 * 2 ** ((np.asarray(n, float) - 69) / 12)


def temps(s):
    return np.arange(int(s * SR)) / SR


def piste():
    return np.zeros((L, 2))


def poser(p, son, pas, vol=1.0, pan=0.0):
    """Pose un son au pas donné, avec le décalage et la force communs ; ce qui dépasse la fin revient au début."""
    if son.ndim == 1:
        a = (pan + 1) * np.pi / 4
        son = np.stack([son * np.cos(a), son * np.sin(a)], 1) * 1.414
    i = int(np.floor(pas + 1e-6)) % len(HUMAIN)
    d = int(round(pas * PAS + HUMAIN[i])) % L
    vol *= TOUCHER[i]
    for k in range(0, len(son), L):
        m = son[k:k + L]
        n = min(len(m), L - d)
        p[d:d + n] += m[:n] * vol
        p[:len(m) - n] += m[n:] * vol


def filtrer(x, gain):
    """Filtre circulaire sans décalage de phase ; gain est une fonction de la fréquence."""
    g = gain(FREQ).astype(np.float32)
    return np.fft.irfft(np.fft.rfft(x.astype(np.float32), axis=0) * (g[:, None] if x.ndim == 2 else g), n=L, axis=0)


def bas(fc, ordre=2):
    return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * ordre))


def haut(fc, ordre=2):
    return lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * ordre))


def lisser(e, s):
    """Moyenne glissante circulaire, en cloche, de durée s : elle suit un niveau sans à-coups."""
    n = int(s * SR)
    w = np.zeros(L)
    h = np.hanning(n + 2)[1:-1]
    w[:n] = h / h.sum()
    return np.fft.irfft(np.fft.rfft(e) * np.fft.rfft(np.roll(w, -(n // 2))), n=L)


def env(n, att, rel):
    e = np.ones(n)
    a, r = min(int(att * SR), n), min(int(rel * SR), n)
    e[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[n - r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def bruit(n, a, b, r):
    """Du bruit entre a et b hertz."""
    f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(np.fft.rfft(r.standard_normal(n)) * haut(a, 3)(f) * bas(b, 3)(f), n=n)
    return y / (np.abs(y).max() + 1e-9)


def cycle(tours, phase=0.0):
    """Une vague de 0 à 1 qui fait un nombre entier de tours dans la boucle."""
    return .5 - .5 * np.cos(DEUX_PI * (np.arange(L) / L * tours + phase))


@functools.lru_cache(None)
def _salle(duree, sombre):
    """La même salle pour tout le monde : quelques premiers rebonds, puis une queue qui s'éteint plus vite dans l'aigu."""
    r = hasard("salle")
    n = int(duree * 1.3 * SR)
    t = np.arange(n) / SR
    ir = np.zeros((L, 2))
    d = int(.024 * SR)
    for c in (0, 1):
        q = sum(bruit(n, a, b, r) * np.exp(-6.9 * t / (duree * k)) * g
                for a, b, k, g in ((220, 800, 1, .8), (800, 2400, .8, .9), (2400, sombre, .5, .5), (sombre, 11000, .25, .12)))
        ir[d:d + n, c] = q * np.minimum(1, t / .03) * env(n, 0, .3)
        for _ in range(7):
            ir[int(r.uniform(.007, .05) * SR), c] += r.choice([-1, 1]) * r.uniform(.6, 1.6)
    ir /= np.sqrt((ir ** 2).sum(0))
    return (np.fft.rfft(ir, axis=0) * haut(220, 2)(FREQ)[:, None]).astype(np.complex64)


def reverb(x, part, duree=2.8, sombre=5000):
    return x + part * np.fft.irfft(np.fft.rfft(x.astype(np.float32), axis=0) * _salle(duree, sombre), n=L, axis=0)


def echo(x, pas, retour, n=6, coupe=2600):
    """Écho qui passe d'une oreille à l'autre, s'assombrit et s'amincit."""
    # tout se fait en une fois sur le spectre : un retard y est une rotation de phase
    y = np.fft.rfft(x.astype(np.float32), axis=0)
    tour = np.exp(-1j * DEUX_PI * np.arange(len(FREQ)) * (round(pas * PAS) / L)) * bas(coupe, 1)(FREQ) * haut(220, 1)(FREQ) * retour
    tour = tour.astype(np.complex64)[:, None]
    s = y.copy()
    for _ in range(n):
        y = y[:, ::-1] * tour
        s += y
    return np.fft.irfft(s, n=L, axis=0)


def scie(f, r):
    """Dent de scie sans repliement audible (polyBLEP). f : la fréquence, échantillon par échantillon."""
    dt = f / SR
    p = (np.cumsum(dt) + r.random()) % 1
    y = 2 * p - 1
    a, b = p < dt, p > 1 - dt
    u = p[a] / dt[a]
    y[a] -= u + u - u * u - 1
    u = (p[b] - 1) / dt[b]
    y[b] -= u * u + u + u + 1
    return y


# ------------------------------------------------------------------ mesure de la sonie (ITU-R BS.1770)
def _poids_k(f):
    """Réponse de l'oreille moyenne : les deux filtres de la norme, recalculés pour 44,1 kHz."""
    z = np.exp(-1j * DEUX_PI * f / SR)
    k, q, v = np.tan(np.pi * 1681.974 / SR), .7071752, 10 ** (3.99984385 / 20)
    vb = v ** .4996667741545416
    a0 = 1 + k / q + k * k
    h1 = ((v + vb * k / q + k * k) + 2 * (k * k - v) * z + (v - vb * k / q + k * k) * z ** 2) / (a0 + 2 * (k * k - 1) * z + (1 - k / q + k * k) * z ** 2)
    k, q = np.tan(np.pi * 38.13547 / SR), .5003270373238773
    a0 = 1 + k / q + k * k
    h2 = (1 - 2 * z + z ** 2) / (1 + 2 * (k * k - 1) / a0 * z + (1 - k / q + k * k) / a0 * z ** 2)
    return np.abs(h1 * h2)


POIDS_K = _poids_k(FREQ)


def sonie(x):
    """Sonie intégrée, en LUFS, avec les deux seuils de la norme."""
    e = (filtrer(x, lambda f: POIDS_K) ** 2).sum(1)
    c = np.concatenate([[0], np.cumsum(np.concatenate([e, e[:SR]]))])
    i, n = np.arange(0, L, SR // 10), int(.4 * SR)
    b = (c[i + n] - c[i]) / n + 1e-12
    db = -.691 + 10 * np.log10(b)
    b, db = b[db > -70], db[db > -70]
    return -.691 + 10 * np.log10(b[db > -.691 + 10 * np.log10(b.mean()) - 10].mean())


# ------------------------------------------------------------------ les instruments
def note_ok(n):
    JOUEES.add(int(n))
    return float(n)


@functools.lru_cache(None)
def piano(n, pas, force=.7):
    """Piano électrique : une onde pure que module une autre, très brillante à l'attaque puis ronde, et le petit « ting » de la lame."""
    f = hz(note_ok(n))
    t = temps(pas * PAS / SR + .35)
    m = (.35 + 1.6 * force) * np.exp(-t * 4) + .22
    s = []
    for c in (-1, 1):                                        # un léger désaccord entre les deux oreilles
        g = f * 2 ** (c * 1.6 / 1200)
        x = np.sin(DEUX_PI * g * t + m * np.sin(DEUX_PI * g * t)) + .16 * np.sin(DEUX_PI * 2 * g * t) * np.exp(-t * 2.5)
        x += .09 * force * np.sin(DEUX_PI * g * 7.02 * t) * np.exp(-t * 16)
        s.append(x)
    return np.stack(s, 1) * (np.exp(-t * (.75 + f / 900)) * env(len(t), .003, .3) * force)[:, None]


@functools.lru_cache(None)
def pluck(n, pas, brillant=.5):
    """Pincé de synthèse : les harmoniques aiguës s'éteignent les premières."""
    f = hz(note_ok(n))
    t = temps(pas * PAS / SR + .3)
    s = np.zeros(len(t))
    for k in range(1, 15):
        if k * f < 9000:
            s += np.sin(DEUX_PI * k * f * t) / k ** (1.9 - .7 * brillant) * np.exp(-t * (3.2 + (3.6 - 1.8 * brillant) * k))
    return s * env(len(t), .003, .15)


@functools.lru_cache(None)
def cloche(n, duree=2.6):
    """Cloche douce, presque un célesta : peu de partiels, attaque arrondie."""
    f = hz(note_ok(n))
    t = temps(duree)
    s = sum(a * np.sin(DEUX_PI * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 1.9), (2.0, .22, 3.2), (3.01, .13, 6), (5.4, .035, 13)))
    return s * env(len(t), .006, .5)


@functools.lru_cache(None)
def corde(n, duree=2.2, pince=.23, douceur=.5):
    """Corde pincée (Karplus-Strong) : un bruit court tourne dans une boucle qui l'adoucit à chaque passage."""
    f = hz(note_ok(n))
    r = hasard(f"corde{n}")
    # la boucle adoucit avec le noyau (d, 1-2d, d), retard 1, puis ajuste la hauteur entre deux échantillons
    d = .10 + .1 * douceur
    retard = SR / f
    N = int(retard - 1.001)
    x = retard - 1 - N
    noyau = np.convolve([d, 1 - 2 * d, d], [1 - x, x])
    perte = 10 ** (-3 / (f * (2.6 - .010 * (n - 45))))        # durée de la résonance
    nb = int(duree * SR)
    y = np.zeros(nb + N + 8)
    o = N + 4
    e = bruit(N, 60, 2600 + 1800 * (1 - douceur), r)
    e = e - np.roll(e, int(N * pince))                        # l'endroit où l'on pince la corde
    y[o:o + N] = (e - e.mean()) * np.hanning(N) ** .25
    for i in range(o + N, len(y), N):
        j = np.arange(i, min(i + N, len(y)))
        y[j] = perte * sum(c * y[j - N - k] for k, c in enumerate(noyau))
    y = y[o:o + nb]
    t = np.arange(nb) / SR
    caisse = np.sin(DEUX_PI * 112 * t) * np.exp(-t * 38) * .10     # le petit choc de la caisse en bois
    return (y / np.abs(y).max() + caisse) * env(nb, .002, .35)


VOYELLES = {"o": ((430, 80, 1), (820, 100, .55), (2700, 220, .10)), "a": ((700, 100, 1), (1150, 120, .6), (2750, 240, .16)),
            "e": ((460, 80, 1), (1750, 160, .38), (2500, 220, .2)), "ou": ((330, 70, 1), (760, 90, .32), (2500, 240, .05))}


@functools.lru_cache(None)
def voix(n, pas, v1="o", v2="a", souffle=.05):
    """Voix de synthèse : trois chanteurs légèrement désaccordés, passés dans les résonances de deux voyelles qui se fondent."""
    note_ok(n)
    r = hasard(f"voix{n}{pas}{v1}{v2}")
    t = temps(pas * PAS / SR + .18)
    nb = len(t)
    f = np.fft.rfftfreq(nb, 1 / SR)
    fond = np.linspace(0, 1, nb) ** .7
    s = []
    for c in (0, 1):
        x = np.zeros(nb)
        for det in (-7, 1, 8):
            vib = .16 * np.clip((t - .18) / .3, 0, 1) * np.sin(DEUX_PI * r.uniform(4.9, 5.5) * t + r.uniform(0, 6))
            x += scie(hz(n + det * (1 if c else -1) / 100 + vib - .9 * np.exp(-t * 28)), r)
        x += souffle * 8 * bruit(nb, 800, 6000, r)
        X = np.fft.rfft(x) * bas(1500, .5)(f)
        fil = [np.fft.irfft(X * sum(g / np.sqrt(1 + ((f - a) / l) ** 2) for a, l, g in VOYELLES[v]), n=nb) for v in (v1, v2)]
        s.append(fil[0] * (1 - fond) + fil[1] * fond)
    return np.stack(s, 1) * env(nb, .028, .16)[:, None]


# ------------------------------------------------------------------ nappes, basse, batterie
def nappe(nom, coupe=(600, 2100), tours=4, monte=0, notes=4, onde="scie"):
    """Accords tenus. Le filtre s'ouvre et se referme un nombre entier de fois, d'où une respiration sans raccord."""
    r = hasard(nom)
    p = np.zeros((2, L))
    for m, d, _, a in GRILLE:
        n = d * 16 * PAS + int(.45 * SR)
        t = np.arange(n) / SR
        e = env(n, .28, .45)
        i = (m * 16 * PAS + np.arange(n)) % L
        for j, x in enumerate(a[:notes]):
            x = note_ok(x + monte)
            for c in (0, 1):
                for cents in (-9, 3, 11):
                    dec = cents * (1 if c else -1) + 4 * np.sin(DEUX_PI * (.31 * t + r.random()))
                    f = hz(x) * (1 + dec * .00057762)       # dec en centièmes de demi-ton
                    if onde == "scie":
                        s = scie(f, r)
                    else:                                        # « verre » : trois ondes pures
                        ph = DEUX_PI * (np.cumsum(f) / SR + r.random())
                        s = np.sin(ph) + .3 * np.sin(2 * ph) + .12 * np.sin(3 * ph)
                    p[c, i] += s * e * (1, .9, .85, .7)[j]
    p, x = p.T.copy(), cycle(tours)[:, None]
    ferme = filtrer(p, bas(coupe[0]))
    p = ferme + (filtrer(p, bas(coupe[1])) - ferme) * .7 * x
    p /= np.sqrt((p ** 2).mean())
    return filtrer(np.tanh(.55 * p) / .55, haut(170))


def sub(motifs, chaleur=1.0, chute=.5, tenue=.97):
    """La basse. Sa phase dépend seulement de l'heure et de la note : dans les sept boucles, c'est la même onde.
    motifs : par mesure (répétés), une liste de (pas, durée, force)."""
    p = np.zeros(L)
    for m in range(MESURES):
        for q, d, v in motifs[m % len(motifs)]:
            f = float(hz(note_ok(BASSE[m])))
            n = int(d * PAS * tenue)
            t = np.arange(n) / SR
            i = m * 16 * PAS + q * PAS + np.arange(n)
            # l'attaque descend un peu, puis rejoint exactement l'onde commune
            ph = DEUX_PI * f * (i % L) / SR - 1.1 * np.exp(-t * 34)
            s = np.sin(ph) * np.exp(-t * chute)
            s = np.tanh((1 + .9 * chaleur) * s) + .10 * chaleur * np.sin(2 * ph) * np.exp(-t * 2.2)
            # les notes graves sont moins audibles : on les soutient un peu
            np.add.at(p, i % L, s * env(n, .010, .045) * v * (60 / f) ** .18)
    p = filtrer(p, bas(700 + 700 * chaleur, 1))
    return np.stack([p, p], 1)


def creux(kicks, force, duree=.3):
    """Le creux que laisse la grosse caisse dans le reste : descente courte et arrondie, remontée lente."""
    e = np.zeros(L)
    n = int(duree * SR)
    c = np.sin(np.linspace(0, np.pi / 2, int(.012 * SR))) ** 2
    c = np.concatenate([c, np.cos(np.linspace(0, np.pi / 2, n)) ** 2])
    for q, v in kicks:
        i = (int(q * PAS + HUMAIN[int(q)]) - int(.008 * SR) + np.arange(len(c))) % L
        e[i] = np.maximum(e[i], c * min(1, v))
    return (1 - force * e)[:, None]


def etaler(motifs):
    """Des motifs par mesure vers une liste de (pas absolu, force)."""
    return [(m * 16 + q, v) for m in range(MESURES) for q, v in motifs[m % len(motifs)]]


def grosse_caisse(kicks):
    p = piste()
    r = hasard("kick")
    t = temps(.32)
    s = np.sin(DEUX_PI * np.cumsum(49 + 95 * np.exp(-t * 42)) / SR) * np.exp(-t * 12)
    s = np.tanh(1.5 * s) + bruit(len(t), 900, 3500, r) * np.exp(-t * 300) * .10
    for q, v in kicks:
        poser(p, s * env(len(t), .0015, .08), q, v)
    return p


def frappes(coups, genre="claquement"):
    """Le temps fort de la mesure (pas 8) : claquement de doigts, clap feutré ou bord de caisse. Jamais sec ni aigu."""
    r = hasard(genre)
    p = piste()
    t = temps(.26)
    n = len(t)
    if genre == "claquement":
        s = bruit(n, 1100, 3600, r) * np.exp(-t * 46) + .35 * np.sin(DEUX_PI * 1240 * t) * np.exp(-t * 60)
        s = np.stack([s, np.roll(s, 60)], 1)
    elif genre == "clap":
        s = np.zeros((n, 2))
        for c in (0, 1):
            for d in (0, .012, .023):
                k = int((d + .0015 * c) * SR)
                s[k:, c] += bruit(n, 800, 4200, r)[:n - k] * np.exp(-t[:n - k] * (120 if d < .02 else 24)) * .6
        s += (np.sin(DEUX_PI * np.cumsum(185 + 70 * np.exp(-t * 50)) / SR) * np.exp(-t * 26) * .45)[:, None]
    else:                                                       # bord de caisse, boisé
        s = (np.sin(DEUX_PI * 820 * t) + .5 * np.sin(DEUX_PI * 1390 * t)) * np.exp(-t * 62) + .25 * bruit(n, 700, 3000, r) * np.exp(-t * 90)
    s = s * (env(n, .0015, .06) if s.ndim == 1 else env(n, .0015, .06)[:, None])
    for q, v in coups:
        poser(p, s, q, v)
    return reverb(filtrer(p, bas(5200, 1)), .5, 1.5)


def charleys(coups, grain="charley"):
    """Charleys ou œuf (shaker) : du bruit très court, adouci au-dessus de 9 kHz. coups : (pas, force, côté, longueur)."""
    r = hasard(grain)
    p = piste()
    sons = {}
    for lg in (0, 1):
        for i in range(4):
            t = temps(.24 if lg else .09)
            if grain == "charley":
                s = bruit(len(t), 5200, 9000, r) * np.exp(-t * (15 if lg else 62))
                s *= env(len(t), .001, .02)
            else:
                s = bruit(len(t), 3600, 7200, r) * env(len(t), .022, .05) * np.exp(-t * 30)
            sons[lg, i] = s
    for k, (q, v, pan, lg) in enumerate(coups):
        poser(p, sons[lg, k % 4], q, v, pan)
    return p


def grille_charley(fond, densite=.25, rouls=(), ouverts=()):
    """Croches régulières, quelques doubles croches, et de rares roulements en douceur."""
    r = hasard(fond)
    c = []
    for m in range(MESURES):
        for q in range(16):
            if any(m == a and b <= q < b + d for a, b, d, _ in rouls):
                continue
            if q % 2 == 0:
                c.append((m * 16 + q, .9 if q % 4 == 0 else .62, .18 * (-1) ** (q // 2), 0))
            elif r.random() < densite:
                c.append((m * 16 + q + .08, .34, r.uniform(-.4, .4), 0))
    for a, b, d, n in rouls:
        c += [(a * 16 + b + d * i / n, .22 + .36 * i / n, -.3 + .6 * i / n, 0) for i in range(n)]
    c += [(m * 16 + q, .42, .25, 1) for m, q in ouverts]
    return c


# ------------------------------------------------------------------ mélange et mastering
def niveau(x, db):
    """Règle une piste à une sonie donnée (moyenne pondérée comme l'oreille)."""
    e = (np.abs(np.fft.rfft(x.astype(np.float32), axis=0)) ** 2 * (POIDS_K ** 2)[:, None]).sum() * 2 / L ** 2
    return x * 10 ** ((db + .691) / 20) / np.sqrt(e + 1e-15)


# équilibre visé, par octave (à partir de 120 Hz), en décibels : un son rond dont l'aigu descend doucement
OCTAVES = np.array([120, 250, 500, 1000, 2000, 4000, 8000, 14000])
CIBLE = np.array([-27, -23.5, -25, -29.5, -35.5, -42, -47.5])


def equilibrer(x):
    """Rapproche à moitié chaque boucle du même équilibre graves / aigus, pour que le timbre ne saute pas d'une page à l'autre."""
    x = x * 10 ** ((SONIE - sonie(x)) / 20)
    e = (np.abs(np.fft.rfft(x.astype(np.float32), axis=0)) ** 2).sum(1) * 2 / L ** 2
    db = np.array([10 * np.log10(e[(FREQ >= a) & (FREQ < b)].sum() + 1e-12) for a, b in zip(OCTAVES[:-1], OCTAVES[1:])])
    g = np.clip((CIBLE - db) * .55, -5, 6)
    centres = np.log2(np.sqrt(OCTAVES[:-1] * OCTAVES[1:]))
    return filtrer(x, lambda f: 10 ** (np.interp(np.log2(np.maximum(f, 1)), [np.log2(100), *centres], [0, *g]) / 20))


def finir(x):
    """Basses au centre, niveau régulier d'une page à l'autre, crêtes arrondies, sonie finale."""
    x = equilibrer(x)
    milieu, cote = x.mean(1), (x[:, 0] - x[:, 1]) / 2
    cote = filtrer(cote, haut(190, 4))                          # rien sur les côtés sous 120 Hz
    milieu = filtrer(milieu, lambda f: haut(30, 3)(f) * (f > 0))
    x = np.stack([milieu + cote, milieu - cote], 1)
    x = filtrer(x, lambda f: bas(13500, 3)(f) * (1 + .16 * bas(260, 1)(f)))
    # un compresseur très lent : il rapproche les passages forts et faibles sans qu'on l'entende agir
    e = (filtrer(x, lambda f: POIDS_K) ** 2).sum(1)
    for duree, force in ((3.2, .45), (.35, .2)):
        s = np.sqrt(lisser(e, duree) + 1e-9)
        g = (s / np.sqrt(e.mean())) ** -force
        x, e = x * g[:, None], e * g ** 2
    for _ in range(3):
        x *= 10 ** ((SONIE - sonie(x)) / 20)
        a = np.abs(x)                                           # au-dessus de -7 dB, la courbe s'arrondit vers -3 dB
        s0, s1 = .45, .70
        x = np.where(a > s0, np.sign(x) * (s0 + (s1 - s0) * np.tanh((a - s0) / (s1 - s0))), x)
    return x


def commun(db, kicks, force=.3):
    """La nappe de fond, identique dans les sept boucles : le sol sur lequel on passe d'une page à l'autre."""
    return niveau(reverb(nappe("commune"), .5), db) * creux(kicks, force)


# ------------------------------------------------------------------ les sept arrangements
def presentation():
    """Accueillant : piano électrique chaud, basse ronde, batterie légère."""
    k = etaler([[(0, 1), (10, .7)], [(0, .9), (7, .55)], [(0, 1), (10, .7)], [(0, .9), (6, .5), (10, .7)]])
    p, chant = piste(), piste()
    for m in range(MESURES):
        a = ACCORD[m]
        for j, n in enumerate(a):                               # les notes d'un accord arrivent l'une après l'autre
            poser(p, piano(n, 14 if m % 2 == 0 else 9, .62), m * 16 + j * .11, .8)
            if m % 2:
                poser(p, piano(n, 3, .45), m * 16 + 10 + j * .06, .55)
            elif m % 4 == 2 and j:
                poser(p, piano(n, 2, .4), m * 16 + 14 + j * .05, .4)
        for q, d, n in THEME[m]:
            if m < 8 or m % 4 != 3:
                poser(chant, piano(n, d + 2, .8), m * 16 + q, .8)
                if m >= 8 and d >= 8:
                    poser(chant, piano(n + 12 if n < 72 else n, d, .4), m * 16 + q + 3, .3)
    trem = np.stack([1 - .16 * cycle(32), 1 - .16 * cycle(32, .5)], 1)      # le tremblement d'une oreille à l'autre
    b = [[(0, 9, 1), (10, 5, .8)], [(0, 6, .95), (7, 6, .7)], [(0, 9, 1), (10, 5, .8)], [(0, 5, .95), (6, 3, .6), (10, 5, .8)]]
    f = [(m * 16 + 8, 1) for m in range(MESURES)] + [(m * 16 + 15, .3) for m in (3, 11)]
    return (commun(-29, k) + niveau(reverb(p * trem, .32), -23) * creux(k, .18)
            + niveau(reverb(echo(chant * trem, 6, .3, 4), .45), -27)
            + niveau(sub(b, .9) * creux(k, .5, .16), -25.5) + niveau(grosse_caisse(k), -31)
            + niveau(frappes(f, "bord"), -36) + niveau(charleys(grille_charley("pres", .12, ouverts=((7, 14), (15, 10)))), -45))


def realisations():
    """Le plus énergique : basse 808 souple, charleys, pincés de synthèse."""
    k = etaler([[(0, 1), (6, .7), (10, .85)], [(0, 1), (10, .85), (13, .6)], [(0, 1), (7, .7), (10, .85)], [(0, 1), (3, .6), (10, .85)]])
    p, chant = piste(), piste()
    for m in range(MESURES):
        a = [n + 12 for n in ACCORD[m]]
        a = a + [a[1] + 12]
        for i, (q, j) in enumerate(((0, 0), (3, 2), (6, 3), (8, 1), (11, 4), (14, 2))):
            if (m % 4 == 3 and i > 3) or (m < 4 and i in (3,)):
                continue
            poser(p, pluck(a[j] - (12 if a[j] > 79 else 0), 3, .35 + .3 * cycle(2)[m * 16 * PAS]), m * 16 + q, (.9, .6, .75, .5, .65, .5)[i], (-.3, .3, -.15, .4, -.4, .2)[i])
        for q, d, n in THEME[m]:
            if 4 <= m < 8 or m >= 12:
                poser(chant, voix(n, min(d, 7), "ou", "o"), m * 16 + q, .8)
            elif d >= 8:
                poser(chant, cloche(n), m * 16 + q, .10)
    b = [[(0, 6, 1), (6, 4, .75), (10, 6, .9)], [(0, 9, 1), (10, 3, .85), (13, 3, .7)], [(0, 7, 1), (7, 3, .75), (10, 6, .9)], [(0, 3, 1), (3, 6, .75), (10, 6, .9)]]
    r = ((3, 12, 3, 6), (7, 10, 4, 12), (11, 12, 3, 6), (13, 4, 2, 6), (15, 8, 4, 8))
    f = [(m * 16 + 8, 1) for m in range(MESURES)] + [(7 * 16 + 14, .35), (15 * 16 + 13, .3), (15 * 16 + 14.5, .4)]
    large = nappe("large", (800, 2800), 2)
    return (commun(-29, k, .45) + niveau(reverb(large, .4), -29) * creux(k, .5)
            + niveau(reverb(echo(filtrer(p, bas(5200, 1)), 3, .34, 5), .35), -25) * creux(k, .2)
            + niveau(reverb(echo(chant, 6, .3, 4), .5), -30)
            + niveau(sub(b, 1.5, .8) * creux(k, .5, .14), -23) + niveau(grosse_caisse(k), -28)
            + niveau(frappes(f, "clap"), -31) + niveau(charleys(grille_charley("real", .4, r, ((3, 10), (9, 14), (13, 10)))), -37.5))


def ia():
    """Arpèges synthétiques, petits accidents numériques très doux."""
    k = etaler([[(0, .9)], [(0, .8), (10, .6)], [(0, .9), (11, .5)], [(0, .8), (10, .6)]])
    r = hasard("ia")
    p, chant = piste(), piste()
    monte = (0, 1, 2, 3, 4, 3, 2, 1)
    vague = cycle(4, .1)
    for m in range(MESURES):
        a = sorted([n + 12 for n in ACCORD[m]] + [ACCORD[m][0] + 24])
        for q in range(16):
            if (m % 4 == 3 and q >= 12) or (m % 2 == 0 and q in (5, 13)):
                continue                                        # des trous : l'arpège respire
            j = monte[q % 8] if m % 4 < 2 else monte[(q * 3) % 8]
            v = vague[(m * 16 + q) * PAS]
            v = round(v * 5) / 5
            poser(p, pluck(a[j], 2 if q % 4 else 4, .1 + .55 * v), m * 16 + q, (.9 if q % 4 == 0 else .55 if q % 2 == 0 else .42) * (.75 + .25 * v), .55 * np.sin(q * 1.9 + m))
        for q, d, n in THEME[m]:
            if d >= 6:
                t = temps(d * PAS / SR + .3)
                note_ok(n)
                s = np.sin(DEUX_PI * hz(n) * t + .5 * np.sin(DEUX_PI * hz(n) * 2 * t) * np.exp(-t * 2)) * env(len(t), .09, .35)
                poser(chant, s, m * 16 + q, .7, .15 * (-1) ** m)
    arp = filtrer(p, bas(4800, 1))
    # accidents : un court fragment de l'arpège, répété très vite, à l'envers ou en marches d'escalier
    g = piste()
    for i, (m, q, d, n, genre) in enumerate(((1, 14, .5, 4, 0), (3, 12, .75, 5, 1), (5, 6, .5, 3, 2), (7, 12, .5, 8, 0), (9, 14, .5, 4, 1), (11, 13, .375, 8, 2), (13, 6, .5, 3, 0), (15, 12, 1, 3, 1))):
        lg = int(d * PAS)
        o = (m * 16 + q - 4) * PAS
        x = arp[o:o + lg].copy()
        if genre == 1:
            x = x[::-1]
        if genre == 2:
            x = np.repeat(x[::7], 7, axis=0)[:lg]
        x *= env(len(x), .004, .012)[:, None]
        for c in range(n):
            poser(g, x if c % 2 else x[:, ::-1], m * 16 + q + c * d, .9 * (.35 + .65 * (1 - c / n)))
    grain = piste()                                             # la texture : de minuscules bips dans la gamme
    for q in range(0, 256):
        if r.random() < .22:
            t = temps(.05)
            n = note_ok(r.choice(ACCORD[q // 16]) + 36)
            poser(grain, np.sin(DEUX_PI * hz(n) * t) * np.exp(-t * 90) * env(len(t), .002, .01), q + r.choice([0, .5]), r.uniform(.2, .8), r.uniform(-.8, .8))
    b = [[(0, 15, .95)], [(0, 9, .9), (10, 5, .7)], [(0, 10, .95), (11, 4, .6)], [(0, 9, .9), (10, 5, .7)]]
    f = [(m * 16 + 8, 1) for m in range(MESURES)] + [(m * 16 + 8.5, .3) for m in (5, 13)]
    tics = [(m * 16 + q, .5 if q % 4 else .7, .5 * (-1) ** q, 0) for m in range(MESURES) for q in ((2, 6, 10, 14) if m % 2 else (4, 6, 12, 15))]
    return (commun(-28, k) + niveau(reverb(nappe("numerique", (600, 1700), 8, 0, 4, "verre"), .4), -28) * creux(k, .25)
            + niveau(reverb(echo(arp, 3, .38, 6), .35), -24) + niveau(reverb(g, .3), -34) + niveau(reverb(echo(grain, 5, .4), .4), -40)
            + niveau(reverb(echo(chant, 6, .28, 4), .5), -29)
            + niveau(sub(b, .9) * creux(k, .45, .16), -25.5) + niveau(grosse_caisse(k), -31)
            + niveau(frappes(f, "claquement"), -37) + niveau(charleys(tics), -47))


def apprentissage():
    """Posé : nappes, cloches douces, presque pas de batterie."""
    k = etaler([[(0, .8)], [], [(0, .7)], []])
    p, c = piste(), piste()
    for m, d, _, a in GRILLE:
        for j, n in enumerate(a):
            poser(p, piano(n, 14 * d, .35), m * 16 + j * .35, .7)
    for m in range(MESURES):
        for i, (q, d, n) in enumerate(THEME[m]):
            if d >= 5 or m % 4 == 0:
                poser(c, cloche(n), m * 16 + q, .8 if d >= 8 else .55, (-.35, .3, -.1)[i])
        if m % 4 == 3:                                          # une réponse lointaine, à la fin de chaque phrase
            for i, q in enumerate((2, 5, 8)):
                poser(c, cloche(ACCORD[m][3 - i] + 12, 1.8), m * 16 + q, .3, .5 - .4 * i)
    b = [[(0, 15.6, .9)]]
    oeuf = [(m * 16 + q, v, .3 * (-1) ** (q // 4), 0) for m in range(MESURES) for q, v in ((4, .5), (8, .8), (12, .5), (14, .3)) if not (m % 4 == 3 and q > 8)]
    choeur = nappe("choeur", (520, 1300), 2, 0, 3)
    choeur = filtrer(choeur, lambda f: .35 + sum(g / np.sqrt(1 + ((f - a) / (l * 2)) ** 2) for a, l, g in VOYELLES["ou"]))
    return (commun(-25.5, k, .15) + niveau(reverb(choeur, .7, 3.6), -26) * creux(k, .12) + niveau(reverb(nappe("verre", (800, 1600), 4, 12, 3, "verre"), .7, 3.6), -34)
            + niveau(reverb(p, .5), -26.5) + niveau(reverb(echo(c, 6, .36, 5), .7, 3.6), -26.5)
            + niveau(sub(b, .6, .16) * creux(k, .3, .2), -26.5) + niveau(grosse_caisse(k), -37) + niveau(charleys(oeuf, "oeuf"), -50))


def parcours():
    """En marche : guitare en picking, œuf, balancement 3 + 3 + 2."""
    k = etaler([[(0, 1), (6, .5), (10, .75)], [(0, .9), (10, .75)], [(0, 1), (6, .5), (10, .75)], [(0, .9), (10, .75), (14, .5)]])
    g, chant = piste(), piste()
    for m in range(MESURES):
        a = list(ACCORD[m])
        base = BASSE[m] + 12
        # le pouce tient les temps, les doigts passent entre
        jeu = [(0, base, 1, -.1), (3, a[1], .6, .25), (4, a[2], .5, -.25), (6, a[3], .75, .3), (8, base + (12 if base < 47 else 7 if (base + 7) % 12 in GAMME else 0), .8, -.1),
               (10, a[1], .55, .25), (11, a[2], .5, -.25), (14, a[3], .7, .3)]
        if m % 4 == 3:
            jeu = jeu[:5] + [(10, a[3], .6, .3), (11, a[2], .5, 0), (12, a[1], .5, -.2), (14, a[0], .6, 0)]
        for q, n, v, pan in jeu:
            poser(g, corde(int(n)), m * 16 + q + (.10 if q % 2 else 0), v, pan)
            if m >= 8 and q in (6, 14):                         # seconde moitié : un doigt de plus
                poser(g, corde(int(a[2])), m * 16 + q + .12, v * .5, -pan)
        for q, d, n in THEME[m]:
            if m % 8 >= 4 or d >= 8:
                poser(chant, corde(n, 2.4, .31, .8), m * 16 + q, .85, .12)
                if d >= 8:                                      # la même note, une seconde corde presque ensemble
                    poser(chant, corde(n - 12, 2.4, .31, .8), m * 16 + q + .1, .4, -.2)
    b = [[(0, 6, 1), (6, 4, .7), (10, 5, .85)], [(0, 9, .95), (10, 5, .85)], [(0, 6, 1), (6, 4, .7), (10, 5, .85)], [(0, 9, .95), (10, 4, .85), (14, 2, .65)]]
    oeuf = [(m * 16 + q + (.12 if q % 2 else 0), (.9 if q % 8 == 4 else .55 if q % 2 == 0 else .36), .25, 0) for m in range(MESURES) for q in range(16) if not (m % 8 == 7 and q > 11)]
    f = [(m * 16 + 8, 1) for m in range(MESURES)] + [(m * 16 + 14, .3) for m in range(1, 16, 4)]
    return (commun(-28, k, .35) + niveau(reverb(filtrer(g, lambda f: haut(110, 1)(f) * bas(6000, 1)(f)), .28, 2.0), -22.5)
            + niveau(reverb(echo(filtrer(chant, bas(4500, 1)), 6, .3, 4), .45), -26.5)
            + niveau(sub(b, 1) * creux(k, .5, .16), -25) + niveau(grosse_caisse(k), -30.5)
            + niveau(frappes(f, "claquement"), -35) + niveau(charleys(oeuf, "oeuf"), -39.5))


def passions():
    """Joueur : petites voix de synthèse qui se répondent, basse qui rebondit."""
    k = etaler([[(0, 1), (3, .5), (10, .8)], [(0, .95), (6, .6), (11, .7)], [(0, 1), (3, .5), (10, .8)], [(0, .95), (6, .6), (10, .7), (13, .5)]])
    v, chant, mar = piste(), piste(), piste()
    for m in range(MESURES):
        a = ACCORD[m]
        coups = [(3, 1.6, "a", "a"), (6, 2.2, "o", "a"), (11, 1.6, "a", "o")] if m % 2 == 0 else [(3, 1.6, "a", "o"), (8, 1.4, "e", "a"), (11, 1.4, "a", "a"), (14, 1.6, "o", "a")]
        for i, (q, d, v1, v2) in enumerate(coups[:2] if m % 8 == 7 else coups):
            for j in (1, 2, 3):
                poser(v, voix(a[j], d, v1, v2), m * 16 + q, (.7, .6, .75)[j - 1] * (1 - .15 * i))
        for i, (q, d, n) in enumerate(THEME[m]):
            if m % 4 != 3:
                poser(chant, voix(n, d * .95, ("o", "ou", "a")[i], ("a", "o", "o")[i], .07), m * 16 + q, .8)
        if m % 2 and m < 8 or m % 4 == 3 or m > 12:             # les lames répondent dans les trous
            for q, j in ((1, 3), (2.5, 2), (4, 1), (13, 2), (14, 3)):
                poser(mar, pluck(a[j] + 12, 1.5, .15), m * 16 + q, .7, .45 - .3 * j)
    b = [[(0, 2.4, 1), (3, 2.6, .8), (8, 1.6, .65), (10, 4, .9)], [(0, 4, 1), (6, 2.4, .8), (11, 3.6, .85)], [(0, 2.4, 1), (3, 2.6, .8), (8, 1.6, .65), (10, 4, .9)], [(0, 4, 1), (6, 2.4, .8), (10, 2.4, .8), (13, 2.4, .7)]]
    f = [(m * 16 + 8, 1) for m in range(MESURES)] + [(m * 16 + 15, .35) for m in range(1, 16, 2)]
    ch = grille_charley("pass", .3, ((7, 12, 3, 6), (15, 12, 3, 9)), ((1, 14), (5, 14), (9, 14), (13, 14)))
    return (commun(-28, k, .4) + niveau(reverb(echo(filtrer(v, haut(180)), 3, .28, 4), .35), -25.5) * creux(k, .2)
            + niveau(reverb(echo(chant, 6, .3, 4), .45), -26.5) + niveau(reverb(echo(mar, 3, .35, 4), .3), -31)
            + niveau(sub(b, 1.1, .7) * creux(k, .4, .13), -24.5) + niveau(grosse_caisse(k), -29.5)
            + niveau(frappes(f, "claquement"), -33.5) + niveau(charleys(ch), -40))


def contact():
    """Fin de soirée : une nappe, la basse, quelques notes de piano qui s'éloignent dans l'écho."""
    k = etaler([[(0, .6)], [], [], []])
    p, a2 = piste(), piste()
    for m in range(MESURES):
        for q, d, n in THEME[m]:
            if (m % 4 == 0 and d >= 4) or d >= 8:
                poser(p, piano(n, d + 3, .6), m * 16 + q, .85 if d >= 8 else .6)
    for m, d, _, a in GRILLE:
        for j in (0, 2) if m % 4 else (0, 1, 3):
            poser(a2, piano(a[j], 15 * d, .3), m * 16 + 2 + j * .5, .6)
    b = [[(0, 15.6, .9)], [(0, 15.6, .85)], [(0, 15.6, .9)], [(0, 13, .85)]]
    bord = [(m * 16 + 8, 1) for m in (3, 7, 11, 15)]
    return (commun(-23.5, k, .1) + niveau(reverb(nappe("nuit", (450, 1700), 2), .7, 3.6), -26.5) + niveau(reverb(nappe("verre", (700, 1400), 4, 12, 3, "verre"), .7, 3.6), -35)
            + niveau(reverb(echo(p, 6, .52, 8, 2000), .6, 3.6), -25) + niveau(reverb(a2, .6, 3.6), -28.5)
            + niveau(sub(b, .6, .14) * creux(k, .2, .2), -26) + niveau(reverb(echo(frappes(bord, "bord"), 6, .5), .8, 3.6), -44))


BOUCLES = {f.__name__: f for f in (presentation, realisations, ia, apprentissage, parcours, passions, contact)}


# ------------------------------------------------------------------ export
def exporter(cle, x):
    x = np.concatenate([x[-MARGE:], x, x[:MARGE]]) / .95       # (LAME baisse le son de 5 % : on compense) une demi-seconde de marge de chaque côté : le MP3 boucle sans blanc
    SORTIE.mkdir(parents=True, exist_ok=True)
    f = SORTIE / f"{cle}.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-b:a", "128k", "-map_metadata", "-1",
                    "-c:a", "libmp3lame", "-id3v2_version", "0", "-write_id3v1", "0", str(f)], input=x.astype(np.float32).tobytes(), check=True)
    return f


def faire(cle):
    x = finir(BOUCLES[cle]())
    fausses = sorted(n for n in JOUEES if n % 12 not in GAMME)
    assert not fausses, f"{cle} : notes hors de la gamme {fausses}"
    f = exporter(cle, x)
    if os.environ.get("BOUCLES_NPY"):                           # pour les contrôles : la boucle exacte, avant le MP3
        np.save(pathlib.Path(os.environ["BOUCLES_NPY"]) / f"{cle}.npy", x.astype(np.float32))
    return f"{cle:14} {f.stat().st_size / 1000:.0f} Ko  {sonie(x):.2f} LUFS  crête {20 * np.log10(np.abs(x).max()):.1f} dB"


if __name__ == "__main__":
    cles = sys.argv[1:] or list(BOUCLES)
    if set(cles) - set(BOUCLES):
        sys.exit("Clés possibles : " + ", ".join(BOUCLES))
    with multiprocessing.Pool(min(4, len(cles)), maxtasksperchild=1) as pool:
        for ligne in pool.imap(faire, cles, chunksize=1):
            print(ligne, flush=True)
    print(f"MARGE {MARGE / SR} s, BOUCLE {BOUCLE!r} s")
