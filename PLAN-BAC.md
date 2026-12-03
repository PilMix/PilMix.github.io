# Plan : accueil « bac de disquaire », remplacé par le mur de disques (3 déc. 2026)

> Mise à jour : à la demande de Valentin, le bac est devenu un mur (3 pochettes en haut, 2 en bas), avec des pochettes dessinées d'après chaque album. Voir DESIGN.md pour l'état actuel ; ce fichier garde le plan d'origine.

## Idée
- L'accueil est un bac de disquaire avec 5 vinyles, un par page : Parcours & CV, Réalisations, IA & projets en cours, Apprentissage, Contact.
- Des intercalaires sont placés dans le bac (première version, à affiner).
- **Survol ou focus clavier** : le vinyle sort un peu de sa pochette et le titre de la section s'affiche.
- **Clic** : le vinyle sort de la pochette et se pose sur le tourne-disque, puis la page s'ouvre.
- **Tourne-disque persistant** : il reste sur le côté (ou en fond) sur toutes les pages, avec le vinyle de la page courante. Il se met à jour quand on change de page. On réutilise la platine actuelle (bras, rotation, scratch).
- **Mobile** : le bac défile horizontalement au doigt, et le tourne-disque passe en petit.
- **Parcours A1–A6** : la tracklist actuelle part sur la page Parcours, accompagnée de sa platine.
- **Pochettes** : ni titre d'album ni image d'album. On reprend seulement les couleurs (aplats, deux tons) et on y met le titre de la section.

## Couleurs (proposition, à valider)
Les 4 albums préférés vont aux 4 pages principales :

| Page | Album (couleurs seulement) | Tons |
|---|---|---|
| Parcours & CV | Graduation | rose vif #e8458b + violet #6b3fa0 |
| Réalisations | Astroworld | jaune doré #f2b33d + bleu #2f6db5 |
| IA & projets en cours | Hurry Up Tomorrow | rouge sombre #8e1b1b + gris argent #b9b4b0 |
| Contact | Whole Lotta Red | rouge #e3262b + noir |
| Apprentissage | Dawn FM (réserve) | bleu clair #9cc3e6 + gris |

Autres palettes en réserve : A Great Chaos, Life of a Don, Pink Tape, DAMN, Xperiment, Culture II.

## À faire
- `outils/build.py` : `page_accueil()` → bac + intercalaires ; `page()` → platine latérale avec la couleur de la page (`data-page`).
- `assets/css/site.css` : bac, pochettes, sortie du vinyle au survol, platine latérale, défilement horizontal sur mobile.
- `assets/js/site.js` : animation au clic (sortie du vinyle, pose sur la platine, puis navigation). Avec `prefers-reduced-motion` : navigation directe.
- Mettre à jour DESIGN.md et `.impeccable/surfaces/index-html.md`.
