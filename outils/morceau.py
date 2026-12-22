"""Le morceau du concert : une boucle trap originale, entièrement calculée ici (numpy), en sept pistes.

Usage : python3 outils/morceau.py [dossier pour des WAV d'écoute]
Écrit assets/son/concert-*.mp3. 140 battements par minute, 16 mesures, fa mineur.
Tout est rendu en boucle : la fin d'une note, d'un écho ou d'une réverbération revient au début du fichier.
"""
import pathlib
import sys
import wave

import numpy as np

from pistes import SR, exporter

BPM, MESURES = 140, 16
PAS = 60 / BPM / 4 * SR                      # une double croche, en échantillons
L = round(MESURES * 16 * PAS)
rng = np.random.default_rng(29)


# ------------------------------------------------------------------ outils
def hz(m):
    return 440 * 2 ** ((np.asarray(m, float) - 69) / 12)


def temps(s):
    return np.arange(int(s * SR)) / SR


def poser(piste, son, pas, vol=1.0, pan=0.0):
    """Pose un son (mono ou stéréo) au pas donné ; ce qui dépasse la fin revient au début."""
    if son.ndim == 1:
        a = (pan + 1) * np.pi / 4
        son = np.stack([son * np.cos(a), son * np.sin(a)], 1) * 1.414
    d = int(round(pas * PAS)) % L
    for i in range(0, len(son), L):
        m = son[i:i + L]
        k = min(len(m), L - d)
        piste[d:d + k] += m[:k] * vol
        piste[:len(m) - k] += m[k:] * vol


FREQ = np.fft.rfftfreq(L, 1 / SR)


def filtrer(x, gain):
    """Filtre fixe et circulaire ; gain est une fonction de la fréquence."""
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (gain(FREQ)[:, None] if x.ndim == 2 else gain(FREQ)), n=L, axis=0)


def bas(fc, ordre=2):
    return lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * ordre))


def haut(fc, ordre=2):
    return lambda f: 1 / np.sqrt(1 + (fc / np.maximum(f, 1e-3)) ** (2 * ordre))


def bruit(n, a, b):
    """Du bruit entre a et b hertz."""
    f = np.fft.rfftfreq(n, 1 / SR)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * haut(a, 3)(f) * bas(b, 3)(f), n=n)
    return y / (np.abs(y).max() + 1e-9)


def reverb(x, duree, part, sombre=3500, avant=.02):
    """Réverbération : un bruit qui s'éteint, plus vite dans l'aigu."""
    n = int(duree * 1.4 * SR)
    t = np.arange(n) / SR
    ir = np.zeros((L, 2))
    d = int(avant * SR)
    for c in (0, 1):
        q = sum(bruit(n, a, b) * np.exp(-6.9 * t / (duree * k)) * g for a, b, k, g in ((180, 900, 1, 1), (900, sombre, .7, .8), (sombre, 12000, .35, .3)))
        ir[d:d + n, c] = q * np.minimum(1, t / .008)
    ir /= np.sqrt((ir ** 2).sum(0))
    return x * (1 - part * .4) + np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(ir, axis=0), n=L, axis=0) * part


def echo(x, pas, retour, n=5, coupe=3200):
    """Écho qui passe d'une oreille à l'autre et s'assombrit."""
    s, y = x.copy(), x
    for i in range(n):
        y = filtrer(np.roll(y, int(round(pas * PAS)), axis=0)[:, ::-1], bas(coupe, 1)) * retour
        s = s + y
    return s


def scie(f):
    """Dent de scie sans repliement audible (polyBLEP). f : la fréquence, échantillon par échantillon."""
    dt = f / SR
    p = (np.cumsum(dt) + rng.random()) % 1
    y = 2 * p - 1
    a, b = p < dt, p > 1 - dt
    u = p[a] / dt[a]
    y[a] -= u + u - u * u - 1
    u = (p[b] - 1) / dt[b]
    y[b] -= u * u + u + u + 1
    return y


def env(n, att, rel):
    e = np.ones(n)
    a, r = min(int(att * SR), n), min(int(rel * SR), n)
    e[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    e[n - r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


# ------------------------------------------------------------------ l'écriture (fa mineur)
FM9, FMEB, DB9, BBM9, EB9 = [53, 60, 63, 68, 79], [51, 60, 63, 68, 79], [49, 60, 65, 68, 75], [46, 61, 65, 68, 72], [51, 58, 61, 65, 68]
CSUS, C7 = [48, 58, 61, 65, 67], [48, 58, 61, 64, 67]
ACCORDS = [FM9, FM9, DB9, DB9, BBM9, BBM9, CSUS, C7, FM9, FMEB, DB9, DB9, BBM9, EB9, CSUS, C7]
BASSES = [29, 29, 37, 37, 34, 34, 36, 36, 29, 39, 37, 37, 34, 39, 36, 36]

# grosses caisses par mesure (en doubles croches) : un motif de quatre mesures, puis sa variation
KICKS = [(0, 6, 10), (0, 10, 13), (0, 7, 10), (0, 3, 10, 14)]
KICKS = (KICKS + [(0, 6, 10), (0, 10, 13), (0, 3, 7, 10), (0, 6)]) * 2
KICKS[15] = (0, 3, 6)

# mélodie : (pas, durée, note), mesure par mesure
THEME = [
    [(0, 3, 72), (3, 1, 75), (4, 5, 72), (10, 2, 68), (12, 4, 70)],
    [(0, 6, 67), (8, 2, 68), (10, 2, 67), (12, 4, 65)],
    [(0, 3, 68), (3, 3, 72), (6, 6, 75), (12, 2, 73), (14, 2, 72)],
    [(0, 9, 72)],
    [(0, 3, 73), (3, 3, 72), (6, 6, 70), (12, 2, 68), (14, 2, 70)],
    [(0, 6, 65), (8, 4, 68), (12, 4, 70)],
    [(0, 4, 67), (6, 2, 70), (8, 6, 73), (14, 2, 72)],
    [(0, 7, 64), (8, 4, 67), (12, 4, 70)],
]
REPRISE = [
    [(0, 3, 72), (3, 1, 75), (4, 5, 72), (10, 2, 77), (12, 4, 75)],
    [(0, 6, 72), (8, 8 / 3, 75), (8 + 8 / 3, 8 / 3, 72), (8 + 16 / 3, 8 / 3, 68)],
    [(0, 3, 68), (3, 3, 72), (6, 6, 75), (12, 2, 77), (14, 2, 75)],
    [(0, 6, 72), (8, 4, 68), (12, 4, 67)],
    THEME[4],
    [(0, 6, 67), (8, 4, 70), (12, 4, 73)],
    THEME[6],
    [(0, 10, 72)],
]


# ------------------------------------------------------------------ les sept pistes
def kick():
    p = np.zeros((L, 2))
    t = temps(.34)
    f = 47 + 150 * np.exp(-t * 48) + 60 * np.exp(-t * 14)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * env(len(t), .0006, .05)
    s = np.tanh(2.4 * s) + bruit(len(t), 1800, 7000) * np.exp(-t * 420) * .55
    for m, pas in enumerate(KICKS):
        for q in pas:
            poser(p, s, m * 16 + q, 1 if q in (0, 10) else .84)
    return p


def appui(force):
    """Le creux que laisse la grosse caisse dans les nappes."""
    e = np.zeros((L, 2))
    t = temps(.26)
    c = np.cos(np.linspace(0, np.pi / 2, len(t))) ** 1.5
    for m, pas in enumerate(KICKS):
        for q in pas:
            poser(e, np.stack([c, c], 1), m * 16 + q)
    return 1 - force * np.minimum(e, 1)


def basse():
    """808 : une sinusoïde saturée, tenue, qui glisse d'une note à l'autre."""
    notes = []
    for m, pas in enumerate(KICKS):
        for q in pas:
            n = BASSES[m]
            if q in (13, 14):
                n = BASSES[(m + 1) % 16] + (12 if BASSES[(m + 1) % 16] < 32 else 0)
            notes.append((m * 16 + q, n))
    p = np.zeros((L, 2))
    for i, (q, n) in enumerate(notes):
        fin = notes[(i + 1) % len(notes)][0] + (MESURES * 16 if i == len(notes) - 1 else 0)
        nb = int(min(fin - q, 9) * PAS)
        t = np.arange(nb) / SR
        note = np.full(nb, float(n))
        if q % 64 in (10, 42) and fin - q >= 5:            # le glissé typique : une octave plus haut, puis retour
            a, b = int(3 * PAS), int(3.6 * PAS)
            note[a:b] += np.linspace(0, 12, b - a)
            note[b:] += 12
        f = hz(note) * (1 + 1.6 * np.exp(-t * 55))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.15)
        s = .8 * np.tanh(2.8 * s) + .2 * np.tanh(9 * s)        # la saturation la fait entendre sur de petites enceintes
        poser(p, s * env(nb, .002, .018), q)
    return filtrer(p, bas(2600, 1))


def percus():
    p, salle = np.zeros((L, 2)), np.zeros((L, 2))
    t = temps(.3)
    corps = (np.sin(2 * np.pi * np.cumsum(188 + 130 * np.exp(-t * 60)) / SR) * np.exp(-t * 24) + .5 * np.sin(2 * np.pi * 331 * t) * np.exp(-t * 34))
    caisse = np.tanh(1.7 * (corps * .8 + bruit(len(t), 1400, 9500) * np.exp(-t * 17)))
    clap = np.zeros(len(t))
    for d in (0, .011, .021, .034):
        k = int(d * SR)
        clap[k:] += bruit(len(t), 900, 6500)[:len(t) - k] * np.exp(-t[:len(t) - k] * (130 if d < .03 else 20)) * .7
    frappe = np.stack([caisse * .75 + np.roll(clap, 90) * .6, caisse * .75 + clap * .6], 1)
    t2 = temps(.09)
    rim = (np.sin(2 * np.pi * 1720 * t2) + .6 * np.sin(2 * np.pi * 2550 * t2)) * np.exp(-t2 * 75) * env(len(t2), .0005, .02)
    t3 = temps(.4)
    tom = np.sin(2 * np.pi * np.cumsum(118 + 90 * np.exp(-t3 * 20)) / SR) * np.exp(-t3 * 11) * env(len(t3), .001, .05)
    for m in range(MESURES):
        poser(p, frappe, m * 16 + 8)
        poser(salle, frappe, m * 16 + 8, .5)
        for q, v, o in ((3, .20, -.5), (11, .26, .5)) if m % 2 else ((6, .2, .5), (14.02, .22, -.4)):
            poser(p, rim, m * 16 + q, v, o)
            poser(salle, rim, m * 16 + q, v * .5, -o)
        if m % 4 == 3:
            poser(p, tom, m * 16 + 13, .5, -.3)
            poser(p, tom, m * 16 + 14.5, .42, .3)
    for i in range(8):                                             # le roulement qui ramène au début
        poser(p, frappe, 15 * 16 + 12 + i * .5, .14 + .05 * i)
    n = int(6 * PAS)
    souffle = bruit(n, 700, 8000) * np.linspace(0, 1, n) ** 3    # une aspiration avant les mesures 1 et 9
    for q in (-6, 8 * 16 - 6):
        poser(p, np.stack([souffle, np.roll(souffle, 700)], 1), q, .32)
    return p + reverb(salle, 1.1, 1.0, 5000) - salle * .6


def charley():
    p = np.zeros((L, 2))
    carre = lambda t: sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (3170, 4230, 5410, 6350, 7920, 8860)) / 6

    def coup(d, chute):
        t = temps(d)
        n = len(t)
        f = np.fft.rfftfreq(n, 1 / SR)
        x = np.fft.irfft(np.fft.rfft(bruit(n, 6500, 16000) * .8 + carre(t) * .5) * haut(7200, 4)(f), n=n)
        return x * np.exp(-t * chute) * env(n, .0004, .01)

    fermes, ouvert = [coup(.08, 62) for _ in range(5)], coup(.42, 9)
    # les roulements : (mesure sur 8, pas de départ, durée en pas, nombre de coups)
    rouls = {(1, 12, 4, 12), (3, 4, 2, 6), (3, 12, 2, 8), (4, 14, 2, 6), (5, 12, 4, 6), (6, 2, 2, 8), (7, 8, 4, 12), (7, 12, 4, 16)}
    for m in range(MESURES):
        ici = [r for r in rouls if r[0] == m % 8]
        pris = [(d, d + n) for _, d, n, _ in ici]
        for q in range(16):
            if any(a <= q < b for a, b in pris) or (q % 2 and rng.random() > .2):
                continue
            v = (.95 if q % 4 == 0 else .72 if q % 2 == 0 else .42) * rng.uniform(.9, 1.06)
            poser(p, fermes[rng.integers(5)], m * 16 + q + (.06 if q % 2 else 0), v, .12 * (-1) ** (q // 2))
        for _, d, n, coups in ici:
            for i in range(coups):
                x = i / coups
                s = fermes[i % 5]
                k = 1 + .28 * x * (1 if m % 2 else -1)             # le roulement monte ou descend
                s = np.interp(np.arange(0, len(s) - 1, k), np.arange(len(s)), s)
                poser(p, s, m * 16 + d + n * i / coups, .4 + .45 * x, -.4 + .8 * x)
        if m % 2 == 0:
            poser(p, ouvert, m * 16 + 10, .5, .2)
    return p


def accords():
    """Nappe sombre : des scies désaccordées, comme sur une bande usée."""
    p = np.zeros((L, 2))
    n = int(16.8 * PAS)
    t = np.arange(n) / SR
    for m, a in enumerate(ACCORDS):
        for j, note in enumerate(a):
            for c in (0, 1):
                for cents in (-11, 4, 13):
                    dec = cents * (1 if c else -1) + 7 * np.sin(2 * np.pi * (.37 * t + rng.random())) + 2.5 * np.sin(2 * np.pi * (4.7 * t + rng.random()))
                    p[(int(m * 16 * PAS) + np.arange(n)) % L, c] += scie(hz(note + dec / 100)) * env(n, .05, .1) * (.8, .75, .7, .6, .28)[j]
    ouvre = (.5 - .5 * np.cos(2 * np.pi * np.arange(L) / L * 4))[:, None]     # le filtre s'ouvre et se referme quatre fois
    p = filtrer(p, bas(620)) * (1 - .55 * ouvre) + filtrer(p, bas(1900)) * .6 * ouvre
    p = np.tanh(p / np.abs(p).max() * 2.2)
    return filtrer(reverb(p, 2.6, .55, 2600), haut(150)) * appui(.45)


def melodie():
    """Une voix de synthèse : une scie qui glisse net d'une note à l'autre, passée dans des formants de « o » et de « a »."""
    p = np.zeros((L, 2))
    for m, mes in enumerate(THEME + REPRISE):
        for q, d, note in mes:
            n = int(d * PAS * .97)
            t = np.arange(n) / SR
            vib = .22 * np.clip((t - .2) / .25, 0, 1) * np.sin(2 * np.pi * 5.6 * t)
            h = note + vib - 1.5 * np.exp(-t * 60)
            s = scie(hz(h)) + .55 * scie(hz(h - 12 + .06)) + .3 * scie(hz(h + .11))
            poser(p, s * env(n, .012, .07), m * 16 + q)
    p += .035 * filtrer(rng.standard_normal((L, 2)), bas(5000)) * np.minimum(1, np.abs(p))
    formants = lambda cr: (lambda f: sum(g / np.sqrt(1 + ((f - c) / l) ** 2) for c, l, g in cr) * haut(200)(f))
    o, a = filtrer(p, formants(((430, 90, 1), (830, 110, .8), (2750, 200, .22)))), filtrer(p, formants(((720, 110, 1), (1180, 130, .7), (2800, 220, .3))))
    x = (.5 - .5 * np.cos(2 * np.pi * np.arange(L) / PAS / 32))[:, None]
    p = o * (1 - x) + a * x
    p = np.tanh(p / np.abs(p).max() * 2)
    large = np.stack([np.roll(p[:, 0], int(.011 * SR)), np.roll(p[:, 1], int(.017 * SR))], 1)
    return reverb(echo(p + .35 * large, 6, .36), 2.2, .42, 4000) * appui(.22)


def brillance():
    """Des cloches de verre en arpège, 3 + 3 + 3 + 3 + 4, avec un écho pointé."""
    p = np.zeros((L, 2))
    t = temps(1.1)
    for m, a in enumerate(ACCORDS):
        hautes = sorted({60 + (x % 12) + 12 * o for x in a for o in (1, 2)})
        for i, q in enumerate((0, 3, 6, 9, 12, 14)):
            if (m % 4 == 3 and i > 3) or (m % 2 and i == 1):
                continue
            f = hz(hautes[(i * 3 + m * 2) % min(len(hautes), 8)])
            ind = 2.6 * np.exp(-t * 9)
            s = np.sin(2 * np.pi * f * t + ind * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t * 5.5)
            s += .25 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 9)
            poser(p, s * env(len(t), .001, .1), m * 16 + q, (.9, .6, .75, .55, .7, .5)[i], (-.5, .45, -.15, .6, -.6, .3)[i])
    return reverb(echo(filtrer(p, haut(500)), 3, .42), 3.0, .5, 6000) * appui(.15)


# niveau de chaque piste dans le mix : sa valeur efficace, en décibels
NIVEAUX = {"accords": -28.5, "kick": -23.5, "brillance": -33.5, "basse": -16, "caisse": -28, "melodie": -29, "charley": -36}
PLAFONDS = {"kick": .27, "caisse": .24, "charley": .2, "melodie": .2}      # les pics sont arrondis à ce niveau
JOUEURS = {"accords": accords, "kick": kick, "brillance": brillance, "basse": basse, "caisse": percus, "melodie": melodie, "charley": charley}


def morceau():
    r = {}
    for nom, f in JOUEURS.items():
        s = f()
        s = s * 10 ** (NIVEAUX[nom] / 20) / np.sqrt((s ** 2).mean())
        p = PLAFONDS.get(nom)
        r[nom] = p * np.tanh(s / p) if p else s
    return r


if __name__ == "__main__":
    pistes = morceau()
    for nom, s in pistes.items():
        exporter(nom, s)
    if len(sys.argv) > 1:
        d = pathlib.Path(sys.argv[1])
        for nom, s in [*pistes.items(), ("mix", sum(pistes.values()))]:
            with wave.open(str(d / f"trap-{nom}.wav"), "wb") as w:
                w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR)
                w.writeframes((np.clip(s, -1, 1) * 32767).astype(np.int16).tobytes())
