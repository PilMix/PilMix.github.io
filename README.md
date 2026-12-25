# Portfolio — Valentin Boubil

Site statique (HTML/CSS/JS sans framework) hébergé sur GitHub Pages.

## Modifier le contenu

Tout le texte est dans `outils/contenu.py` (identité, réalisations, parcours, notes).
Après une modification :

```bash
python3 outils/build.py
```

Les pages HTML sont régénérées à la racine et dans `realisations/`.
Une zone écrite `[[comme ceci]]` apparaît surlignée en jaune sur le site : c'est un texte à compléter.

- Ajouter une réalisation : copier un bloc dans `REALISATIONS`, changer le `slug`, puis déposer les images (format WebP de préférence) dans `assets/img/`.
- Remplacer le CV : écraser `assets/doc/CV-Valentin-Boubil.pdf`, puis régénérer l'aperçu avec `pdftoppm -r 90 -png -f 1 -l 1 assets/doc/CV-Valentin-Boubil.pdf /tmp/cv` et `magick /tmp/cv-1.png -resize 600x -quality 82 assets/img/cv-apercu.webp`.

## Organisation

- `outils/contenu.py` : les textes. `outils/base.py` : textes de l'interface, couleurs des pochettes, musiques (`SOUNDCLOUD`, et `MUSIQUES` pour YouTube en secours).
- `outils/build.py` : génère les 37 pages. `outils/cellophane.py` : le film plastique de la pochette d'arrivée (à relancer seulement pour le changer).
- `outils/boucles.py` : fabrique les sept boucles de `assets/son/`. Pour mettre un autre morceau : bloc `SONS` de `build.py`.
- `assets/js/app.js` : navigation sans rechargement, lecteur, concert. `assets/js/scene.js` : les pochettes en 3D (three.js, licence MIT).

## Prévisualiser en local

```bash
python3 -m http.server 8765
```

Puis ouvrir http://localhost:8765.

## Déployer sur GitHub Pages

1. Créer le dépôt public `PilMix.github.io` sur GitHub.
2. Dans ce dossier : `git init`, `git add .`, `git commit -m "Portfolio"`, `git branch -M main`, `git remote add origin git@github.com:PilMix/PilMix.github.io.git`, `git push -u origin main`.
3. Sur GitHub : Settings → Pages → Source « Deploy from a branch », branche `main`, dossier `/ (root)`.
4. Le site est en ligne à l'adresse https://pilmix.github.io après une à deux minutes.

Le fichier `.gitignore` empêche de publier les PDF de cours et les dossiers de travail ; `.nojekyll` désactive le traitement Jekyll.
