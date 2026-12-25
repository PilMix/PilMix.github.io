"""Le film plastique et l'usure de la pochette de la page d'arrivée, calculés une fois : python3 outils/cellophane.py
Écrit assets/img/concert-film.webp : des reflets blancs et des ombres, transparents ailleurs, posés par-dessus la pochette."""
from pathlib import Path

import numpy as np
from PIL import Image

N = 900


def bruit(rng, nx, ny):
    """Un champ lisse de nx sur ny mailles, étiré à la taille de l'image, entre 0 et 1."""
    a = Image.fromarray(rng.random((ny, nx)).astype("float32")).resize((N, N), Image.BICUBIC)
    return np.asarray(a, dtype=float)


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def main():
    rng = np.random.default_rng(12)
    y, x = np.mgrid[0:N, 0:N] / N
    q = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))                # distance au bord
    coin = np.minimum.reduce([np.hypot(x - a, y - b) for a in (0, 1) for b in (0, 1)])
    # les plis : des crêtes fines qui partent des coins, là où le film est tiré
    plis = np.zeros((N, N))
    for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
        angle, d = np.arctan2(np.abs(y - b), np.abs(x - a)) / (np.pi / 2), np.hypot(x - a, y - b)
        base = rng.random(40)
        onde = np.interp((angle + .10 * (bruit(rng, 5, 5) - .5)) * 26 + 5, np.arange(40), base)
        plis = np.maximum(plis, lisse(onde, .70, .98) * lisse(d, .015, .08) * (1 - lisse(d, .10, .34)))
    # les grands reflets : deux nappes obliques, cassées par le relâchement du film
    u = x * .82 + y * .57 + .05 * (bruit(rng, 6, 6) - .5)
    nappes = lisse(u, .30, .33) * (1 - lisse(u, .36, .47)) + .6 * lisse(u, 1.02, 1.04) * (1 - lisse(u, 1.05, 1.13))
    nappes *= .35 + .65 * bruit(rng, 9, 4)
    # la marque ronde du disque et les bords frottés
    r, n = np.hypot(x - .5, y - .5), .6 * bruit(rng, 34, 34) + .4 * bruit(rng, 150, 150)
    marque = np.exp(-((r - .470) / .006) ** 2) * lisse(n, .42, .72)
    bord = (1 - lisse(q, 0, .012)) * lisse(n, .35, .7) + (1 - lisse(coin, .012, .05)) * lisse(n, .3, .6)
    clair = np.clip(plis * .75 + nappes * .20 + (1 - lisse(q, .002, .006)) * .5, 0, .85)
    sombre = np.clip(marque * .22 + bord * .15 + np.roll(plis, (4, 4), (0, 1)) * .20, 0, .5)
    alpha = clair + sombre * (1 - clair)
    ton = np.where(alpha > 0, clair / np.maximum(alpha, 1e-6), 0)[..., None] * np.array([255, 253, 246]) + (1 - np.where(alpha > 0, clair / np.maximum(alpha, 1e-6), 0))[..., None] * np.array([58, 44, 34])
    rgba = np.dstack([ton, alpha * 255]).astype("uint8")
    f = Path(__file__).resolve().parent.parent / "assets/img/concert-film.webp"
    Image.fromarray(rgba, "RGBA").save(f, quality=55, alpha_quality=60, method=6)
    print(f.name, f.stat().st_size // 1024, "Ko")


if __name__ == "__main__":
    main()
