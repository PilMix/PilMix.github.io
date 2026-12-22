# Design : « Pressage test, une seule platine »

Le site est un disquaire qui ne possède qu'une platine. Il se comporte comme une seule page dans le navigateur : on change de page sans recharger, la platine ne quitte jamais l'écran et seul le disque change. L'accueil est un monde à part, en couleurs : un public danse devant une scène de concert, puis on choisit un vinyle parmi sept pochettes. Le reste du site garde sa structure de pochette, dans la nuit prune du même concert (crème, corail, menthe, or). Chaque page pose ensuite son disque sur la platine. Le parcours est une face A dont chaque année est une piste, les passions une face B. Les couleurs viennent des vinyles préférés de Valentin.
Source de vérité : `assets/css/site.css` (jetons dans `:root`), gabarits et disques SVG dans `outils/build.py` (contenu dans `outils/contenu.py`), scène et public de l'accueil dans `outils/dessins.py`, pochettes dans `outils/build.py`, platine, navigation et bac dans `assets/js/site.js`. Les pages HTML sont générées : ne jamais les modifier à la main.

## Couleurs

| Jeton | Valeur | Usage |
|---|---|---|
| `--noir` | #1f0d29 | fond de toutes les pages : la nuit prune du concert |
| `--noir-2` / `--noir-3` | #3a2049 / #1f1d1e | surfaces surélevées, survols, panneau vidéo |
| `--sillon` / `--sillon-fort` | #6a4678 / #3e3a3b | filets, séparateurs, bordures |
| `--blanc` | #fff3d8 | texte principal ; papier de la pochette et des étiquettes |
| `--texte-2` / `--texte-3` | #b59bb9 / #918a87 | texte secondaire, métadonnées (AA sur le noir) |
| `--encre` / `--encre-2` | #59405f / #4a4545 | texte posé sur le blanc |
| `--rouge` | #ff5f45 | action principale, sillons de la piste en lecture, diode de la platine (After Hours, Whole Lotta Red, MBDTF) |
| `--rouge-texte` | #ff8a70 | rouge en texte sur le noir (« En cours », « En lecture », étape actuelle), anneau de focus |
| `--rouge-fonce` | #b3271a | rouge en texte sur le blanc (numéros de piste de la fiche, étiquette du pressage test) |
| `--c-academique` | #93bdf5 | projets académiques (Dawn FM) |
| `--c-perso` | #ff9bc8 | projets personnels, codes de piste de la face B (Pink Tape) |
| `--c-ia` | #a5f5cf | projets IA (Culture II) |
| `--c-pro` | #ffc06a | expérience pro, « Disques d'or » (Astroworld) |
| `--encre-scene` | réglé par `site.js` | encre de l'en-tête sur l'accueil |
| `--fort` / `--onde` / `--sur-fort` | calculés dans `bac()` : la couleur de la pochette, tirée vers la nuit ou vers le couchant | fond, cercles et encre du choix du vinyle |

Le rouge est réservé à ce qui est « en lecture » : l'année en cours, les projets en cours, l'action principale, la diode quand la musique joue.

**Le choix du vinyle prend la couleur de la pochette.** Fond `--fort`, grands cercles `--onde`, texte et en-tête `--sur-fort`. `build.py` vérifie que le contraste fond / encre est d'au moins 4,5 : une pochette qui échoue casse la génération. La couleur de la barre du navigateur (`theme-color`) suit. Après les pochettes, l'accueil retrouve la nuit du reste du site.

## Typographie

- Voix (titres, texte, navigation, phrases de la scène) : **Archivo**, police variable (graisse 100 à 900, chasse 62 à 125 %). Titres en chasse large (112 à 125 %).
- Affiche (le nom sur l'accueil et le h1 de chaque page, en minuscules) : **Dela Gothic One**. Jamais plus bas dans la page.
- Données : **JetBrains Mono**, seulement pour les dates, codes de piste (A1 à A6, B1 à B6), codes de compétences, numéros de projet et de pochette (`01 / 06`), références de catalogue (`VB-01`), tampons et code.
- **Règle : le mono seulement pour les données.** Une phrase n'est jamais en mono, même sur la scène de l'accueil (corrigé en v6 : les phrases de la scène sont en Archivo).
- Texte courant à 17 px, interligne 1,65, mesure de 68 caractères maximum.
- Sous 600 px, les h1 de page passent à 108 % de chasse pour que « APPRENTISSAGE » tienne sur la ligne. Avec la platine dans l'en-tête (≥ 1000 px), le h1 de page est plafonné à 4 rem.
- **Espaces à la française, générées.** `typographie()` dans `build.py` met une espace fine insécable (U+202F) avant ? ! ; et à l'intérieur des « », et une espace insécable avant les deux-points, sur tout le texte généré, jamais dans les balises, le code (`pre`, `code`), les scripts ni les styles. On écrit le contenu avec des espaces normales ; le générateur s'en charge.
- L'adresse e-mail ne se coupe qu'avant le @.
- Polices auto-hébergées dans `assets/fonts/`.

## Symboles (dessinés en SVG, jamais d'emoji)

- Marque du site et favicon : petit disque noir ; son étiquette prend la couleur du disque de la page (rouge sur l'accueil).
- Icônes de catégorie, toutes musicales (`symbole()` dans `build.py`) : projet académique = vinyle bleu Dawn FM, projet personnel = cassette rose, projet IA = ondes sonores turquoise, expérience pro = casque jaune.
- Icônes d'interface (`ICONES`) : trait de 1,8 en `currentColor`, viewBox 24.
- « Disques d'or » (points remarquables) : petit disque à étiquette dorée.
- « En cours » / « En lecture » : tampon encreur rouge, légèrement tourné.

Chaque réalisation porte un numéro unique (`NUM` dans `build.py`), le même partout sur le site, et une référence de catalogue `VB-NN` sur sa fiche.

## Composants

- **Structure d'une page** : `.feuille` (en-tête, `main#contenu`, pied) puis, hors de la feuille, `<aside class="lecteur">` : la platine (`.lecteur-platine`) et le panneau vidéo (`.lecteur-video`). Seuls l'en-tête, `main` et le pied changent d'une page à l'autre ; le lecteur reste.
- **Navigation sans rechargement** (`site.js`) : les liens du site sont chargés par `fetch` (préchargés au survol, au focus ou au toucher), puis `main`, l'en-tête, le pied, le titre, la description et la classe du `body` sont remplacés. `history.pushState` avant l'échange, défilement rétabli au retour arrière, focus sur le h1. En cas d'échec, le lien s'ouvre normalement. Sans JavaScript : de simples liens, pas de platine.
- **La platine** (`.deck`, viewBox 440 × 400, disque centré en 190/200, une seule pour tout le site) : disque aux couleurs de la page (`PALETTES`, variables `--v1` à `--v4`), étiquette au titre de la page, bras, diode et touche START/STOP. Chaque `main` porte en `data-*` ce que la platine doit savoir de son disque (couleurs, étiquette, angle du bras, morceau).
  - **Grande** : posée sur l'emplacement `.place-platine` de l'en-tête de la page (colonne de droite ≥ 1000 px, 340 px max ; sous 1000 px, sous l'introduction et la ligne Écouter, `min(62vw, 260px)` ; sur les fiches, `.fiche-deck`). Un petit script en ligne la place avant le premier affichage, sans saut.
  - **Mini** : dès que plus de 58 % de l'emplacement est sorti par le haut de l'écran, la platine devient un mini lecteur fixe dans le coin bas droit (16 px du bord), de largeur `--mini` : `clamp(96px, gouttière droite libre + marge − 24px, 132px)`, 84 px sous 600 px (12 px du bord). Elle apparaît en fondu (0,42 s). La touche du mini lecteur a une zone de toucher élargie.
  - **Le pied de page réserve la place du mini lecteur** (`padding-bottom: calc(var(--mini) * .91 + 40px)`, 300 px quand la musique joue ; 7,5 rem et 24 rem sous 600 px) au lieu de le pousser sur le contenu.
- **Couleurs de la platine** : socle et plateau noirs, bras et tête crème, diode corail (choix de Valentin ; le socle crème a été essayé puis abandonné).
- **Disques par page** (`PALETTES`, couleurs seulement) : Accueil = pressage test (noir, étiquette blanche « PRESSAGE TEST · Valentin Boubil »), Parcours & CV = Graduation (violet, rose), Réalisations et fiches = Astroworld (jaune, bleu ; sur une fiche l'étiquette porte `VB-NN`), IA & projets = Hurry Up Tomorrow (rouge sombre, argent), Apprentissage = Dawn FM (bleu nuit, étiquette bleu clair), Passions = Pink Tape (rose #f28dbb, étiquette prune), Contact = Whole Lotta Red (rouge, noir), 404 = « Sillon rayé ». La pastille de la marque prend la couleur de la page.
- **Accueil : le concert** (`.concert`, `.scene`) : nom en Dela Gothic One, la présentation sur un panneau plein (nuit, texte crème, l'essentiel en or) pour rester lisible quoi qu'il passe derrière, le soleil en vinyle qui se couche derrière l'aqueduc des Arceaux, enceintes et projecteurs, et le public vu de dos. Aucun projet n'est caché dans la scène. Deux boutons : « Découvrir » (va aux pochettes) et « Lancer le concert » (voir ci-dessous). Chaque personne est faite de petits SVG séparés (corps, bras) pour que la danse reste fluide.
- **« Lancer le concert »** (`initSpectacle` et `ouvrirSon` dans `site.js`, `PADS` et `concert_*` dans `build.py`, `dj()` dans `dessins.py`) : noir, zoom, un DJ inventé monte derrière la platine, l'écran géant s'allume. Sept pads, un par page : chacun ouvre une piste du morceau et montre sa page sur l'écran, avec un lien. Les sept allumés : montée jusqu'à la mesure suivante, puis final. Clavier : 1 à 7, Échap pour quitter. S'arrête au défilement, au changement de page, ou si une vidéo YouTube démarre.
  - Le son est une boucle trap originale (140 BPM, 16 mesures, fa mineur), calculée par `outils/morceau.py` en sept fichiers de `assets/son`. L'écran du final le dit : code Python écrit avec l'IA. Pour y mettre un morceau de Valentin, `outils/pistes.py` découpe un WAV en sept pistes ; penser alors à changer ce crédit dans `site.js`. Chargés au clic seulement (2 Mo environ).
  - Un seul élément animé caché derrière l'écran suffit à faire perdre la fluidité : pendant le concert, ni le soleil, ni les faisceaux, ni les ampoules ne bougent.
- **Accueil : le choix du vinyle** (`.bac`) : au défilement, un cercle s'ouvre sur sept pochettes (`POCHETTES` : le dessin de ce que contient la page, aux couleurs d'un album, jamais la vraie pochette), une au centre à la fois ; son disque dépasse à droite et tourne avec la musique. Barre noire : écouter, nom de la page, précédente, suivante ; dessous, la description et le lien. Clavier : flèches ; au doigt : glisser. Une pochette de côté vient au centre, celle du centre ouvre la page.
  - Les hauteurs vont ensemble : `.concert` dans `site.css` et `pas` dans `site.js` (.55 écran par pochette).
  - La petite platine n'apparaît sur l'accueil qu'avec la musique. Sous 1150 px, la scène et les pochettes se resserrent pour laisser la place à la vidéo.
  - Sans JavaScript : la scène, puis une grille de pochettes.
- **En-tête des pages** : titre, introduction, ligne Écouter, actions, et la platine à droite (≥ 1000 px). Parcours & CV garde sa tracklist A1–A6 sous l'en-tête, et son disque porte une bande de sillons par année.
- **Écouter** (`.ecoute`, `MUSIQUES` dans `build.py`) : sous l'introduction de chaque page de section, un bouton « Écouter » joue une instrumentale de l'album de la page (I Wonder, ASTROTHUNDER, Timeless, Is There Someone Else?, x2, ILoveUIHateU) par le lecteur YouTube (youtube-nocookie), créé seulement au clic : rien n'est chargé ni envoyé à YouTube avant. La chaîne d'origine est créditée. Aucun fichier audio n'est hébergé sur le site.
- **Musique entre les pages** : la musique continue d'une page à l'autre. Si la nouvelle page a un autre morceau, il s'enchaîne (le disque de la page se pose et sa vidéo remplace la précédente). Quand on coupe, le disque de la page revient sur la platine.
- **Panneau vidéo** (`.lecteur-video`) : fixe en bas à droite (356 px), à gauche du mini lecteur quand celui-ci est affiché ; pleine largeur sous 600 px, le mini lecteur monte au-dessus. Titre du morceau, chaîne, bouton « Arrêter ».
- **Touche START/STOP** (`.deck-lecture`, `bouton_platine()`) : une vraie touche du socle, en bas à gauche de la platine, à côté de la diode. Gris anthracite à relief, gravée des icônes lecture et pause ; enfoncée et diode rouge quand la musique joue. Synchronisée avec « Écouter ». Cachée quand le disque posé n'a pas de morceau (sauf sur l'accueil).
- **Listes de réalisations** (`.liste-realisations`) : symbole et numéro, titre, sous-titre, compétences, date, vignette. Sans image, la vignette est un disque vierge (sillons). Pas de grille de cartes.
- **Page Réalisations** : filtres (boutons à état pressé blanc), puis groupes à onglet d'intercalaire de bac à disques, coloré par catégorie (`data-cat`).
- **Pages projet** : la fiche d'identité (`.cartouche`) est un dos de pochette blanc, légèrement tourné et collant à droite sur desktop : en-têtes identiques « Face A » et « Face B » suivis de la référence `VB-NN`, informations numérotées comme une tracklist (A1 Période, A2 Durée, A3 Équipe, A4 Mon rôle…, numéros en rouge foncé), pied à code-barres. La platine est au-dessus de la fiche (≥ 1000 px) ou sous l'en-tête. Sections : Contexte, Technique | Gestion, Ma contribution (filet rouge), Preuves (visionneuse, légendes « Piste 01 »), apprentissages critiques, Ce que j'en retiens, précédent/suivant.
- **Pages projet, compléments** : compétences et apprentissages critiques triés de C1 à C6. La section Preuves disparaît si le projet n'a ni image ni code. `vignette_pos` recadre la vignette de liste (`object-position`). `reseaux` affiche une rangée de petits liens à icône (TikTok, Instagram, YouTube) avec la langue (FR, EN). Une réalisation peut avoir une `video` (YouTube) : affiche hébergée sur le site en tête des preuves, lecteur chargé au clic ; il coupe la platine, et relancer la platine remet l'affiche.
- **Passions** : la face B du disque (le parcours est la face A). Sommaire B1 à B6 sous le titre, puis une piste par passion : code de piste en mono rose, titre, texte, liens, et ses photos (`PASSIONS` dans `contenu.py`, images dans `assets/img/passions/`), en alternance gauche / droite. Sans photo, des cadres en pointillés disent quoi ajouter.
- **Apprentissage** : dans les tableaux de niveau 2, les traces sont des noms de projets en blanc soulignés de rouge (`.lien-trace`, balisage `{{slug|texte}}` dans `build.py`), sans bouton « Voir la trace ». Le bilan de 1re année montre deux petites jauges par compétence : violet pastel #c4b0ec pour la moyenne de l'année (/20) et menthe pastel #9fe3d2 pour l'auto-positionnement (%).
- **Ordre des réalisations** : Expérience professionnelle, BUT 2, BUT 1, Projets IA et en cours, Projets personnels et bénévolat ; le numéro de chaque ligne suit cet ordre.
- **Chronologie** (parcours) : frise verticale, l'année en cours en rouge.
- **IA** : « Ce que j'apprends à construire », trois colonnes Skills / Agents / Automatisations, puis la prochaine étape.
- **Boutons** : rouge plein pour l'action principale, contour pour les autres, 48 px de haut, rayon 3 px. Sur la scène de l'accueil : deux grandes pilules, menthe et nuit.
- **404** : « Sillon rayé », avec la platine comme partout.

## Mouvement

- **Changement de page** (le seul moment de mouvement signé) : le contenu s'efface (0,17 s), le vinyle est soulevé de la platine (fondu et léger agrandissement, 0,26 s), puis le disque suivant descend s'y poser (0,72 s) ; le contenu de la nouvelle page apparaît en fondu (0,42 s, 8 px). La platine elle-même ne recharge jamais : elle glisse jusqu'à sa nouvelle place (0,65 s, `cubic-bezier(.16, 1, .3, 1)`).
- **Le disque ne tourne que pendant la musique.** Il est seulement posé sinon. Il accélère doucement au lancement et ralentit jusqu'à l'arrêt quand on coupe ; le bras se pose sur le disque à la lecture et se relève à l'arrêt. On peut attraper le disque pour le scratcher.
- Grande platine / mini lecteur : passage en fondu (0,42 s).
- Accueil : le public danse dès l'arrivée ; le vinyle, les enceintes, les niveaux et les projecteurs attendent la musique. La scène masquée n'est plus animée.
- Parcours : survoler ou atteindre au clavier une piste de la tracklist déplace le bras sur sa bande du disque (0,7 s) et la surligne ; en quittant la liste, l'année en cours reste en évidence.
- `prefers-reduced-motion` : pas de glissement de la platine, pas de vinyle soulevé ni posé, pas de rotation, pas de fondu entre les pages ; le public ne danse pas, les pochettes se remplacent sans glisser (toutes les transitions et animations CSS sont ramenées à 0).
- L'animation du disque s'arrête quand l'onglet est masqué ou que le disque est à l'arrêt.

## Écriture

Peu de « je » : des phrases nominales ou génériques (« De nature organisé et fiable », « Mise en place du projet… »). Le « je » reste là où il est attendu : « Ma contribution », « Ce que j'en retiens », « Mon rôle », le pitch de l'accueil. Les zones inconnues restent en `[[...]]` (surlignées « à compléter »), jamais inventées.

## Interdits

Pas de petite étiquette au-dessus des titres, pas de grille de cartes identiques, pas de chiffres-vedettes, pas de dégradé dans le texte, pas d'emoji, pas d'ombre décalée décorative (seul le relief de 2 px de la touche du socle, qui est une vraie touche), pas de mono décoratif. Jamais la vraie pochette d'un album. Pas de fond de page en couleur hors de la scène de l'accueil. Contraste AA (4,5 vérifié par le générateur pour les fonds de scène), focus visible, gouttières de 16 px minimum sur mobile, zones de toucher de 44 px minimum.

## Historique (abandonné, ne pas reproduire)

- v4 : bac à disques avec intercalaires en carton ; transition de vue entre documents (`view-transition` cross-document) pour garder la platine en place. Remplacée en v6 par la navigation sans rechargement.
- v5 : mur de disques sur deux étagères (« Travaux » 3 pochettes, « Profil » 3 pochettes, étiquettes collées sur la tablette, défilement par étagère sous 760 px), disque qui vole de la pochette jusqu'à la platine avant l'ouverture de la page (1,9 s), disque qui quitte la platine vers la droite et arrive par la gauche, grand disque du parcours sur un socle 820 × 760, musique coupée au changement de page, liste de musiques d'accueil A1, A2… (`ACCUEIL_MUSIQUES` dans `contenu.py`, plus lu par `build.py`). Tout cela est remplacé par le bac en coverflow, la platine unique et le vinyle soulevé puis posé.
- v6 (accueil seulement) : bac de pochettes en coverflow, avec la grande platine à droite et le fond à la couleur de la pochette. Remplacé en décembre 2026 par le concert et le choix du vinyle.
