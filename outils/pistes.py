"""Découpe un morceau en 7 pistes pour les pads du concert (assets/son/concert-*.mp3).

Usage : python3 outils/pistes.py "mon morceau.wav" [bpm] [première mesure] [nombre de mesures]
Le morceau d'origine : 140 BPM, mesures 8 à 24. Demande numpy et ffmpeg. WAV 16 bits, 48 kHz, stéréo.
Changer de tempo ou de longueur : reporter MESURE et BOUCLE dans site.js, et les durées de « .en-concert » dans site.css.

Les masques s'additionnent à 1 : les 7 pistes jouées ensemble redonnent le mix d'origine.
"""
import pathlib
import subprocess
import sys
import wave

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

SR, N, H, MARGE = 48000, 4096, 1024, 24000
SORTIE = pathlib.Path(__file__).resolve().parent.parent / "assets" / "son"


def boucle(chemin, bpm, depart, mesures):
    w = wave.open(chemin)
    assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 2, 2), "WAV 16 bits, 48 kHz, stéréo attendu"
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    mesure = 240 / bpm * SR
    a, b, duree = round(depart * mesure), round((depart + mesures) * mesure), round(mesures * mesure)
    y, f = x[a:a + duree].copy(), int(.35 * SR)
    r = np.linspace(0, 1, f, dtype=np.float32)[:, None]
    y[:f] = y[:f] * r + x[b:b + f] * (1 - r)      # raccord : le début reprend la suite naturelle de la fin
    return y


def mediane(m, taille, axe):
    marges = [(0, 0), (0, 0)]
    marges[axe] = (taille // 2, taille // 2)
    q, out = np.pad(m, marges, mode="reflect"), np.empty_like(m)
    for c in range(0, m.shape[1 - axe], 128):
        s = (slice(None), slice(c, c + 128)) if axe == 0 else (slice(c, c + 128), slice(None))
        out[s] = np.median(sliding_window_view(q[s], taille, axis=axe), axis=-1)
    return out


def separer(y):
    bord = 8 * N
    z = np.concatenate([y[-bord:], y, y[:bord]])
    fen = np.sqrt(np.hanning(N + 1)[:-1]).astype(np.float32)
    k = np.arange(0, len(z) - N, H)
    norme = (fen ** 2).reshape(4, H).sum(0).mean()
    X = np.stack([np.fft.rfft(z[i:i + N].T * fen, axis=1) for i in k])
    A, f = np.abs(X).mean(1), np.fft.rfftfreq(N, 1 / SR)
    tenu, frappe = mediane(A, 17, 0), mediane(A, 31, 1)
    P = frappe ** 2 / (tenu ** 2 + frappe ** 2 + 1e-12)      # part de percussion dans chaque case

    def bas(coupure, o=.35):
        t = np.clip((np.log2(np.maximum(f, 1) / coupure) + o) / (2 * o), 0, 1)
        return ((1 + np.cos(np.pi * t)) / 2)[None, :]

    T = 1 - P
    masques = {
        "basse": T * bas(170),
        "kick": P * bas(260),
        "accords": T * (1 - bas(170)) * bas(520),
        "melodie": T * (1 - bas(520)) * bas(1500),
        "brillance": T * (1 - bas(1500)) * bas(6000),
        "caisse": P * (1 - bas(260)) * bas(6000),
        "charley": (1 - bas(6000)) * np.ones_like(P),
    }
    for nom, m in masques.items():
        o = np.zeros_like(z)
        for j, i in enumerate(k):
            o[i:i + N] += (np.fft.irfft(X[j] * m[j], n=N, axis=1) * fen).T / norme
        yield nom, o[bord:bord + len(y)]


def exporter(nom, s):
    s = np.concatenate([s[-MARGE:], s, s[:MARGE]])           # une demi-seconde de marge : le MP3 boucle sans blanc
    qualite = ["-ac", "1", "-b:a", "64k"] if nom in ("basse", "kick") else ["-b:a", "96k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", *qualite, "-map_metadata", "-1",
                    "-c:a", "libmp3lame", "-id3v2_version", "0", "-write_id3v1", "0", str(SORTIE / f"concert-{nom}.mp3")],
                   input=(np.clip(s, -1, 1) * 32767).round().astype(np.int16).tobytes(), check=True)


if __name__ == "__main__":
    fichier, bpm, depart, mesures = (sys.argv[1:] + ["140", "8", "16"][len(sys.argv) - 2:])[:4]
    y = boucle(fichier, float(bpm), int(depart), int(mesures))
    total = np.zeros_like(y)
    for nom, s in separer(y):
        total += s
        exporter(nom, s)
        print(nom)
    print("écart avec le mix :", float(np.abs(total - y).max()))
