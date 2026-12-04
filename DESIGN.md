# Design : « Le mur du disquaire »

Le site est un disquaire. L'accueil est un mur de disques où chaque page du portfolio est un vinyle accroché dans sa pochette ; on en sort un, il se pose sur le tourne-disque et la page s'ouvre. Chaque page garde ensuite son disque sur la platine. Le parcours est une face A dont chaque année est une piste. Les couleurs viennent des vinyles préférés de Valentin.
Source de vérité : `assets/css/site.css` (jetons dans `:root`), gabarits et disque SVG dans `outils/build.py`, platine animée dans `assets/js/site.js`.

## Couleurs

| Jeton | Valeur | Usage |
|---|---|---|
| `--noir` | #0c0c0d | fond de toutes les pages (pochette noire mate) |
| `--noir-2` / `--noir-3` | #151415 / #1f1d1e | surfaces surélevées, survols |
| `--sillon` / `--sillon-fort` | #2a2728 / #3e3a3b | filets, séparateurs, bordures |
| `--blanc` | #f3f2ee | texte principal ; papier de la pochette et des étiquettes |
| `--texte-2` / `--texte-3` | #b5afac / #918a87 | texte secondaire, métadonnées (AA sur le noir) |
| `--encre` / `--encre-2` | #0c0c0d / #4a4545 | texte posé sur le blanc |
| `--rouge` | #e3262b | action principale, sillons de la piste en lecture (After Hours, Whole Lotta Red, MBDTF) |
| `--rouge-texte` | #ff5d52 | rouge en texte sur le noir (« En cours », étape actuelle) |
| `--rouge-fonce` | #b81419 | rouge en texte sur le blanc (tampon, « Boubil ») |
| `--c-academique` | #9cc3e6 | projets académiques (Dawn FM) |
| `--c-perso` | #f5a6c8 | projets personnels (Pink Tape) |
| `--c-ia` | #4fd1bf | projets IA (Culture II) |
| `--c-pro` | #f2b33d | expérience pro, « Disques d'or » (Astroworld) |

Le rouge est réservé à ce qui est « en lecture » : l'année en cours, les projets en cours, l'action principale.

## Typographie

- Voix (titres, texte, navigation) : **Archivo**, police variable (graisse 100 à 900, chasse 62 à 125 %). Titres en chasse large (112 à 125 %), h1 en capitales.
- Données (dates, codes de piste A1 à A6, codes de compétences, numéros de projet, tampons) : **JetBrains Mono**. Le mono n'est jamais décoratif.
- Texte courant à 17 px, interligne 1,65, mesure de 68 caractères maximum.
- Sous 600 px, les h1 de page passent à 108 % de chasse pour que « APPRENTISSAGE » tienne sur la ligne.
- Polices auto-hébergées dans `assets/fonts/`.

## Symboles (dessinés en SVG, jamais d'emoji)

- Marque du site et favicon : petit disque noir à étiquette rouge.
- Icônes de catégorie, toutes musicales (`symbole()` dans `build.py`) : projet académique = vinyle bleu Dawn FM, projet personnel = cassette rose, projet IA = ondes sonores turquoise, expérience pro = casque jaune.
- « Disques d'or » (points remarquables) : petit disque à étiquette dorée.
- « En cours » / « En lecture » : tampon encreur rouge, légèrement tourné.

Chaque réalisation porte un numéro unique (`NUM` dans `build.py`), le même partout sur le site.

## Composants

- **Accueil** : intro (nom, pitch), tourne-disque et mur de disques.
  - `.mur` : 5 pochettes accrochées sur deux étagères, 3 en haut (« Travaux » : Réalisations, IA & projets, Apprentissage) et 3 en bas (« Profil » : Parcours & CV, Passions, Contact). Le nom de chaque étagère est une étiquette blanche à liseré rouge, légèrement tournée, collée sur la tablette sous ses pochettes, suivie d'une courte description. Le menu suit le même ordre que le mur : Accueil, Réalisations, IA & projets, Apprentissage, Parcours & CV, Passions, Contact. Chaque pochette dessine ce que contient la page, aux couleurs de son album (jamais la vraie pochette) : Réalisations = fenêtres de code (Astroworld, jaune et bleu) ; IA & projets = réseau de neurones (Hurry Up Tomorrow, rouge sombre et argent) ; Apprentissage = six jauges de compétences (Dawn FM, bleu nuit #1d3654 et bleu clair) ; Parcours & CV = frise d'étapes et feuille de CV (Graduation, violet, rose et jaune) ; Passions = croches, manette, ballon, globe et repère (Pink Tape, rose et prune #3a0f24) ; Contact = enveloppe noire scellée d'une étoile (Whole Lotta Red, rouge et noir) ; elle ne porte que le titre de la page (l'album est nommé dans la légende au survol). Sous 760 px, chaque étagère défile au doigt.
  - `.deck` : tourne-disque (viewBox 440×400, disque en 190/200), chargé du pressage test blanc tant qu'aucun disque n'est choisi.
- **Disques par page** (`PALETTES` dans `build.py`, couleurs seulement) : Parcours & CV = Graduation (violet, rose), Réalisations = Astroworld (jaune, bleu), IA & projets = Hurry Up Tomorrow (rouge sombre, argent), Apprentissage = Dawn FM (bleu nuit, étiquette bleu clair), Passions = Pink Tape (rose #f28dbb, étiquette prune), Contact = Whole Lotta Red (rouge, noir). La pastille de la marque prend la couleur de la page.
- **En-tête des pages** (≥1000 px) : le tourne-disque joue le disque de la page, à droite du titre. Parcours & CV garde la platine du parcours (une bande par année, pressée violet et rose) et sa tracklist A1–A6 sous l'en-tête.
- **Listes de réalisations** (`.liste-realisations`) : symbole et numéro, titre, sous-titre, compétences, date, vignette. Sans image, la vignette est un disque vierge (sillons). Pas de grille de cartes.
- **Page Réalisations** : groupes à onglet d'intercalaire de bac à disques, coloré par catégorie (`data-cat`).
- **Pages projet** : la fiche d'identité est une étiquette blanche, légèrement tournée sur desktop et collante à droite. Sections : Contexte, Technique | Gestion, Ma contribution (filet rouge), Preuves (visionneuse), apprentissages critiques, Ce que j'en retiens, précédent/suivant.
- **Écouter** (`.ecoute`, `MUSIQUES` dans `build.py`) : sous l'introduction de chaque page de section, un bouton « Écouter » joue une instrumentale de l'album de la page (I Wonder, ASTROTHUNDER, Timeless, Is There Someone Else?, x2, ILoveUIHateU) par le lecteur YouTube (youtube-nocookie), créé seulement au clic : rien n'est chargé ni envoyé à YouTube avant. La chaîne d'origine est créditée. Aucun fichier audio n'est hébergé sur le site. Le son s'arrête au changement de page.
- **Touche START/STOP** (`.deck-lecture`, `TOUCHES` dans `build.py`) : une vraie touche du socle, en bas à gauche de la platine, à côté de la diode (comme sur une platine réelle). Touche gris anthracite à relief, gravée ▶ ❚❚ ; enfoncée et diode rouge quand la musique joue. Elle fait la même chose que « Écouter » et reste synchronisée avec lui. Le disque est à l'arrêt tant que la musique ne joue pas : il se lance (et le bras se pose sur les platines de section) à la lecture, puis ralentit jusqu'à l'arrêt quand on coupe. Sur Parcours, le grand disque des étapes est lui aussi posé sur un socle (viewBox 820 × 760, disque décalé de 30).
- **Musique d'accueil** (`ACCUEIL_MUSIQUES` dans `contenu.py`) : liens YouTube (lien, titre, artiste, chaîne). Avec un morceau, la touche et le bouton Écouter apparaissent sous la platine ; avec plusieurs, une liste A1, A2… permet de choisir (le choix est retenu d'une visite à l'autre). Liste vide : ni touche active ni lecteur.
- **Passions** : la face B du disque (le parcours est la face A). Sommaire B1 à B6 sous le titre, puis une piste par passion : code de piste en mono rose, titre, texte, liens, et à droite ses photos (`PASSIONS` dans `contenu.py`, images dans `assets/img/passions/`). Sans photo, des cadres en pointillés disent quoi ajouter.
- **Pages projet, compléments** : compétences et apprentissages critiques triés de C1 à C6. La section Preuves disparaît si le projet n'a ni image ni code. `vignette_pos` recadre la vignette de liste (`object-position`). `reseaux` affiche une rangée de petits liens à icône (TikTok, Instagram, YouTube) avec la langue (FR, EN).
- **Apprentissage** : dans les tableaux de niveau 2, les traces sont des noms de projets en blanc soulignés de rouge (`.lien-trace`, balisage `{{slug|texte}}` dans `build.py`), sans bouton « Voir la trace ». Le bilan de 1re année montre deux petites jauges par compétence : violet pastel #c4b0ec pour la moyenne de l'année (/20) et menthe pastel #9fe3d2 pour l'auto-positionnement (%).
- **Ordre des réalisations** : Expérience professionnelle, BUT 2, BUT 1, Projets IA et en cours, Projets personnels ; le numéro de chaque ligne suit cet ordre.
- **Chronologie** (parcours) : frise verticale, l'année en cours en rouge.
- **IA** : « Ce que j'apprends à construire », trois colonnes Skills / Agents / Automatisations, puis la prochaine étape.
- **Boutons** : rouge plein pour l'action principale, contour pour les autres.
- **404** : « Sillon rayé ».

## Mouvement

- Accueil : survoler ou atteindre au clavier une pochette fait glisser son disque vers la droite, hors de la pochette ; la légende sous le mur dit ce que contient la page et d'après quel album. Au clic, le disque sort entièrement, vole jusqu'au tourne-disque, la platine prend ses couleurs, le bras se pose, puis la page s'ouvre (1,9 s).
- Pages : à l'arrivée, le bras se pose sur le disque de la page et l'étiquette tourne lentement ; on peut attraper le disque pour le scratcher. Entre deux pages, le disque quitte la platine vers la droite et le contenu s'efface (0,4 s) ; sur la page suivante, le nouveau disque arrive par la gauche en tournant et le contenu apparaît en fondu.
- Parcours : survoler une piste déplace le bras sur sa bande et la surligne en rouge.
- `prefers-reduced-motion` : pas de vol de disque (le lien s'ouvre aussitôt), pas de rotation, pas de transition entre pages ; le bras est posé sans animation.
- L'animation s'arrête quand l'onglet est masqué.

## Écriture

Peu de « je » : des phrases nominales ou génériques (« De nature organisé et fiable », « Mise en place du projet… »). Le « je » reste là où il est attendu : « Ma contribution », « Ce que j'en retiens », « Mon rôle ».

## Interdits

Pas de petite étiquette au-dessus des titres, pas de grille de cartes identiques, pas de chiffres-vedettes, pas de dégradé dans le texte, pas d'emoji, pas d'ombre décalée, pas de mono décoratif. Contraste AA, focus visible, gouttières de 16 px minimum sur mobile.
