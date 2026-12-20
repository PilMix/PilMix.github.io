# Design : « Pressage test, une seule platine »

Le site est un disquaire qui ne possède qu'une platine. Il se comporte comme une seule page dans le navigateur : on change de page sans recharger, la platine ne quitte jamais l'écran et seul le disque change. L'accueil est un bac de pochettes qu'on feuillette (six pages, six pochettes) ; le fond prend la couleur de la pochette au centre. Chaque page pose ensuite son disque sur la platine. Le parcours est une face A dont chaque année est une piste, les passions une face B. Les couleurs viennent des vinyles préférés de Valentin.
Source de vérité : `assets/css/site.css` (jetons dans `:root`), gabarits, disques SVG et pochettes dans `outils/build.py` (contenu dans `outils/contenu.py`), platine, navigation et bac dans `assets/js/site.js`. Les pages HTML sont générées : ne jamais les modifier à la main.

## Couleurs

| Jeton | Valeur | Usage |
|---|---|---|
| `--noir` | #0c0c0d | fond de toutes les pages (pochette noire mate), sauf la scène de l'accueil |
| `--noir-2` / `--noir-3` | #151415 / #1f1d1e | surfaces surélevées, survols, panneau vidéo |
| `--sillon` / `--sillon-fort` | #2a2728 / #3e3a3b | filets, séparateurs, bordures |
| `--blanc` | #f3f2ee | texte principal ; papier de la pochette et des étiquettes |
| `--texte-2` / `--texte-3` | #b5afac / #918a87 | texte secondaire, métadonnées (AA sur le noir) |
| `--encre` / `--encre-2` | #0c0c0d / #4a4545 | texte posé sur le blanc |
| `--rouge` | #e3262b | action principale, sillons de la piste en lecture, diode de la platine (After Hours, Whole Lotta Red, MBDTF) |
| `--rouge-texte` | #ff5d52 | rouge en texte sur le noir (« En cours », « En lecture », étape actuelle), anneau de focus |
| `--rouge-fonce` | #b81419 | rouge en texte sur le blanc (numéros de piste de la fiche, étiquette du pressage test) |
| `--c-academique` | #9cc3e6 | projets académiques (Dawn FM) |
| `--c-perso` | #f5a6c8 | projets personnels, codes de piste de la face B (Pink Tape) |
| `--c-ia` | #4fd1bf | projets IA (Culture II) |
| `--c-pro` | #f2b33d | expérience pro, « Disques d'or » (Astroworld) |
| `--fond-scene` / `--encre-scene` | réglés par le bac | fond et encre de la scène de l'accueil (voir ci-dessous) |

Le rouge est réservé à ce qui est « en lecture » : l'année en cours, les projets en cours, l'action principale, la diode quand la musique joue.

**La scène prend la couleur de la pochette.** Sur l'accueil (`.p-accueil`), le fond de la page devient `--fond-scene`, la couleur de la pochette au centre assombrie (de 10 % si elle est claire, de 38 % si elle est sombre). Le texte de la scène, la marque, le menu et le burger passent à `--encre-scene`, l'encre de cette pochette (dans l'en-tête, `--blanc`, `--texte-2`, `--texte-3` et `--rouge` sont redéfinis à cette encre). `build.py` vérifie à la génération que le contraste fond / encre est d'au moins 4,5 (`assert contraste(fond, encre) >= 4.5`) : une nouvelle pochette qui échoue casse la génération. La couleur de la barre du navigateur (`theme-color`) suit. Le changement se fait en fondu (0,6 s). Tout ce qui est sous la scène (En quelques mots, Disques d'or, Réalisations à la une, IA, pied de page) retrouve la pochette noire d'un bord à l'autre.

## Typographie

- Voix (titres, texte, navigation, phrases de la scène) : **Archivo**, police variable (graisse 100 à 900, chasse 62 à 125 %). Titres en chasse large (112 à 125 %), h1 en capitales.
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
  - **Grande** : posée sur l'emplacement `.place-platine` de l'en-tête de la page (colonne de droite ≥ 1000 px, 340 px max ; sous 1000 px, sous l'introduction et la ligne Écouter, `min(62vw, 260px)` ; sur l'accueil, colonne de droite ≥ 1000 px, sous la scène en dessous, `min(72vw, 300px)` ; sur les fiches, `.fiche-deck`). Un petit script en ligne la place avant le premier affichage, sans saut.
  - **Mini** : dès que plus de 58 % de l'emplacement est sorti par le haut de l'écran, la platine devient un mini lecteur fixe dans le coin bas droit (16 px du bord), de largeur `--mini` : `clamp(96px, gouttière droite libre + marge − 24px, 132px)`, 84 px sous 600 px (12 px du bord). Elle apparaît en fondu (0,42 s). La touche du mini lecteur a une zone de toucher élargie.
  - **Le pied de page réserve la place du mini lecteur** (`padding-bottom: calc(var(--mini) * .91 + 40px)`, 300 px quand la musique joue ; 7,5 rem et 24 rem sous 600 px) au lieu de le pousser sur le contenu.
- **Disques par page** (`PALETTES`, couleurs seulement) : Accueil = pressage test (noir, étiquette blanche « PRESSAGE TEST · Valentin Boubil »), Parcours & CV = Graduation (violet, rose), Réalisations et fiches = Astroworld (jaune, bleu ; sur une fiche l'étiquette porte `VB-NN`), IA & projets = Hurry Up Tomorrow (rouge sombre, argent), Apprentissage = Dawn FM (bleu nuit, étiquette bleu clair), Passions = Pink Tape (rose #f28dbb, étiquette prune), Contact = Whole Lotta Red (rouge, noir), 404 = « Sillon rayé ». La pastille de la marque prend la couleur de la page.
- **Accueil : la scène et le bac** (`.scene`, `.bac`) : nom en très grand (h1 sur deux lignes), une ligne de contexte scolaire, le bac de six pochettes (Réalisations, IA & projets, Apprentissage, Parcours & CV, Passions, Contact), sa légende et ses flèches, puis le pitch et les boutons CV / contact ; la platine à droite (≥ 1000 px) ou sous la scène. La scène occupe la hauteur de l'écran sur grand écran.
  - Bac en coverflow : la pochette au centre de face, les autres de biais (rotation 38°, reculées en profondeur), un très grand disque de sillons derrière. Flèches rondes de 48 px, compteur `01 / 06` en mono, légende `aria-live` qui nomme la page et ce qu'elle contient. Clavier : flèches, Début, Fin ; une seule tabulation (tabindex mobile) ; flèche précédente désactivée sur la première. On feuillette aussi au doigt, à la souris et à la molette horizontale. Un clic sur une pochette de côté l'amène au centre ; un clic sur celle du centre ouvre la page. La pochette laissée au centre est retenue pendant la visite.
  - Chaque pochette dessine ce que contient la page, aux couleurs de son album (jamais la vraie pochette) : Réalisations = fenêtres de code (Astroworld), IA & projets = réseau de neurones (Hurry Up Tomorrow), Apprentissage = six jauges (Dawn FM), Parcours & CV = frise et feuille de CV (Graduation), Passions = croches, manette, ballon, globe et repère (Pink Tape), Contact = enveloppe scellée d'une étoile (Whole Lotta Red, #c8161c). Elle porte le titre, un numéro et une courte info ; son disque dépasse à droite (plus encore au survol).
  - La touche START de la platine joue le disque de la pochette au centre ; la légende sous la platine le dit, avec les vraies icônes de la touche.
  - Sans JavaScript : une rangée de pochettes qui défile (scroll-snap).
- **En-tête des pages** : titre, introduction, ligne Écouter, actions, et la platine à droite (≥ 1000 px). Parcours & CV garde sa tracklist A1–A6 sous l'en-tête, et son disque porte une bande de sillons par année.
- **Écouter** (`.ecoute`, `MUSIQUES` dans `build.py`) : sous l'introduction de chaque page de section, un bouton « Écouter » joue une instrumentale de l'album de la page (I Wonder, ASTROTHUNDER, Timeless, Is There Someone Else?, x2, ILoveUIHateU) par le lecteur YouTube (youtube-nocookie), créé seulement au clic : rien n'est chargé ni envoyé à YouTube avant. La chaîne d'origine est créditée. Aucun fichier audio n'est hébergé sur le site.
- **Musique entre les pages** : la musique continue d'une page à l'autre. Si la nouvelle page a un autre morceau, il s'enchaîne (le disque de la page se pose et sa vidéo remplace la précédente). Quand on coupe, le disque de la page revient sur la platine.
- **Panneau vidéo** (`.lecteur-video`) : fixe en bas à droite (356 px), à gauche du mini lecteur quand celui-ci est affiché ; pleine largeur sous 600 px, le mini lecteur monte au-dessus. Titre du morceau, chaîne, bouton « Arrêter ».
- **Touche START/STOP** (`.deck-lecture`, `bouton_platine()`) : une vraie touche du socle, en bas à gauche de la platine, à côté de la diode. Gris anthracite à relief, gravée des icônes lecture et pause ; enfoncée et diode rouge quand la musique joue. Synchronisée avec « Écouter ». Cachée quand le disque posé n'a pas de morceau (sauf sur l'accueil).
- **Listes de réalisations** (`.liste-realisations`) : symbole et numéro, titre, sous-titre, compétences, date, vignette. Sans image, la vignette est un disque vierge (sillons). Pas de grille de cartes.
- **Page Réalisations** : filtres (boutons à état pressé blanc), puis groupes à onglet d'intercalaire de bac à disques, coloré par catégorie (`data-cat`).
- **Pages projet** : la fiche d'identité (`.cartouche`) est un dos de pochette blanc, légèrement tourné et collant à droite sur desktop : en-têtes identiques « Face A » et « Face B » suivis de la référence `VB-NN`, informations numérotées comme une tracklist (A1 Période, A2 Durée, A3 Équipe, A4 Mon rôle…, numéros en rouge foncé), pied à code-barres. La platine est au-dessus de la fiche (≥ 1000 px) ou sous l'en-tête. Sections : Contexte, Technique | Gestion, Ma contribution (filet rouge), Preuves (visionneuse, légendes « Piste 01 »), apprentissages critiques, Ce que j'en retiens, précédent/suivant.
- **Pages projet, compléments** : compétences et apprentissages critiques triés de C1 à C6. La section Preuves disparaît si le projet n'a ni image ni code. `vignette_pos` recadre la vignette de liste (`object-position`). `reseaux` affiche une rangée de petits liens à icône (TikTok, Instagram, YouTube) avec la langue (FR, EN).
- **Passions** : la face B du disque (le parcours est la face A). Sommaire B1 à B6 sous le titre, puis une piste par passion : code de piste en mono rose, titre, texte, liens, et ses photos (`PASSIONS` dans `contenu.py`, images dans `assets/img/passions/`), en alternance gauche / droite. Sans photo, des cadres en pointillés disent quoi ajouter.
- **Apprentissage** : dans les tableaux de niveau 2, les traces sont des noms de projets en blanc soulignés de rouge (`.lien-trace`, balisage `{{slug|texte}}` dans `build.py`), sans bouton « Voir la trace ». Le bilan de 1re année montre deux petites jauges par compétence : violet pastel #c4b0ec pour la moyenne de l'année (/20) et menthe pastel #9fe3d2 pour l'auto-positionnement (%).
- **Ordre des réalisations** : Expérience professionnelle, BUT 2, BUT 1, Projets IA et en cours, Projets personnels ; le numéro de chaque ligne suit cet ordre.
- **Chronologie** (parcours) : frise verticale, l'année en cours en rouge.
- **IA** : « Ce que j'apprends à construire », trois colonnes Skills / Agents / Automatisations, puis la prochaine étape.
- **Boutons** : rouge plein pour l'action principale, contour pour les autres, 48 px de haut, rayon 3 px. Sur la scène de l'accueil : plein à l'encre de la pochette, ou contour à cette encre.
- **404** : « Sillon rayé », avec la platine comme partout.

## Mouvement

- **Changement de page** (le seul moment de mouvement signé) : le contenu s'efface (0,17 s), le vinyle est soulevé de la platine (fondu et léger agrandissement, 0,26 s), puis le disque suivant descend s'y poser (0,72 s) ; le contenu de la nouvelle page apparaît en fondu (0,42 s, 8 px). La platine elle-même ne recharge jamais : elle glisse jusqu'à sa nouvelle place (0,65 s, `cubic-bezier(.16, 1, .3, 1)`).
- **Le disque ne tourne que pendant la musique.** Il est seulement posé sinon. Il accélère doucement au lancement et ralentit jusqu'à l'arrêt quand on coupe ; le bras se pose sur le disque à la lecture et se relève à l'arrêt. On peut attraper le disque pour le scratcher.
- Grande platine / mini lecteur : passage en fondu (0,42 s).
- Accueil : le bac tourne (0,7 s), le fond et l'encre changent en fondu (0,6 s) ; au survol, le disque sort un peu de sa pochette.
- Parcours : survoler ou atteindre au clavier une piste de la tracklist déplace le bras sur sa bande du disque (0,7 s) et la surligne ; en quittant la liste, l'année en cours reste en évidence.
- `prefers-reduced-motion` : pas de glissement de la platine, pas de vinyle soulevé ni posé, pas de rotation, pas de fondu entre les pages ; le bac saute d'une pochette à l'autre (toutes les transitions et animations CSS sont ramenées à 0).
- L'animation du disque s'arrête quand l'onglet est masqué ou que le disque est à l'arrêt.

## Écriture

Peu de « je » : des phrases nominales ou génériques (« De nature organisé et fiable », « Mise en place du projet… »). Le « je » reste là où il est attendu : « Ma contribution », « Ce que j'en retiens », « Mon rôle », le pitch de l'accueil. Les zones inconnues restent en `[[...]]` (surlignées « à compléter »), jamais inventées.

## Interdits

Pas de petite étiquette au-dessus des titres, pas de grille de cartes identiques, pas de chiffres-vedettes, pas de dégradé dans le texte, pas d'emoji, pas d'ombre décalée décorative (seul le relief de 2 px de la touche du socle, qui est une vraie touche), pas de mono décoratif. Jamais la vraie pochette d'un album. Pas de fond de page en couleur hors de la scène de l'accueil. Contraste AA (4,5 vérifié par le générateur pour les fonds de scène), focus visible, gouttières de 16 px minimum sur mobile, zones de toucher de 44 px minimum.

## Historique (abandonné, ne pas reproduire)

- v4 : bac à disques avec intercalaires en carton ; transition de vue entre documents (`view-transition` cross-document) pour garder la platine en place. Remplacée en v6 par la navigation sans rechargement.
- v5 : mur de disques sur deux étagères (« Travaux » 3 pochettes, « Profil » 3 pochettes, étiquettes collées sur la tablette, défilement par étagère sous 760 px), disque qui vole de la pochette jusqu'à la platine avant l'ouverture de la page (1,9 s), disque qui quitte la platine vers la droite et arrive par la gauche, grand disque du parcours sur un socle 820 × 760, musique coupée au changement de page, liste de musiques d'accueil A1, A2… (`ACCUEIL_MUSIQUES` dans `contenu.py`, plus lu par `build.py`). Tout cela est remplacé par le bac en coverflow, la platine unique et le vinyle soulevé puis posé.
