---
version: 6
slug: "index-html"
primary_target: "index.html"
related_targets: []
---

# Surface brief: Portfolio site (all pages)

Scope: whole static site (index, parcours, réalisations index + project pages, IA, apprentissage, contact, 404). Visitor mode: Experience (portfolio), with Read discipline on project pages.
Audience/job: IUT PPP teachers grading against the rubric; alternance recruiters scanning projects + contact.
Constraints: GitHub Pages static, French, editable by the student, no fabricated facts (unknowns stay as `[[...]]` zones).

## Direction contract

THESIS: "Test pressing". The site is a white-label pre-release record: a white jacket with a red rubber stamp, the student's track pressed as side A (one groove band per school year), and the tonearm resting on the year being played now (BUT 2 · IAMSI). Asked for by the student ("une D.A. full musique, vinyles"), replacing the rejected Constellation and IGN-map worlds. FORM seed: seed:6a2d1529f83450b7, rolled degraded (no challengers ran). The student steered the pick to "test pressing" and to the colours of his favourite records.

OWN-WORLD: Matte black jacket ground #0c0c0d (raised #151415 / #1f1d1e), groove hairlines #2a2728 / #3e3a3b, label white #f3f2ee, secondary #b5afac / #918a87, ink #0c0c0d / #4a4545 on white. Red from After Hours / Whole Lotta Red / MBDTF: #e3262b for actions and the playing grooves, #ff5d52 as text on black, #b81419 as text on white; red means "playing now" and nothing else. Category colours from his records: academic #9cc3e6 (Dawn FM, triangle), personal #f5a6c8 (Pink Tape, circle), AI #4fd1bf (Culture II, diamond), pro #f2b33d (Astroworld, square). Archivo variable in wide stretch for the voice, uppercase h1; JetBrains Mono only for data (dates, track codes, competence codes, numbers, stamps).

STORY (v4, record-shop crate, asked for by the student on 2026-12-03): the home is a record crate. Each of the five pages is a record in a flat two-tone sleeve in the colours of one of his favourite albums (colours only, never the art or titles): Parcours & CV = Graduation, Réalisations = Astroworld, IA & projets en cours = Hurry Up Tomorrow, Apprentissage = Dawn FM, Contact = Whole Lotta Red. Cardboard dividers "Travaux" and "Profil". Hover lifts a sleeve and pulls the record out; click flies the record onto the turntable, the arm drops, then the page opens, where the same turntable plays that page's record next to the title. The test-pressing white label stays as the record loaded on the home deck before a choice.

FIRST VIEWPORT: Desktop: name + pitch left, turntable right, the crate full width below. Mobile: intro, small turntable + CV, then the crate scrolling sideways with scroll-snap.

Signature interaction: the crate pull and record flight. Pages: arm drops on load, label spins, scratchable; cross-document view transition keeps the turntable in place between pages. prefers-reduced-motion: links open at once, no spin, no view transition.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance.

## Verification (2026-12-03)

- Checked at 1440x900 and 375x812: home, réalisations, project page (SAÉ 3.01), parcours (chronology with the repeated first year, BUT 2 in red), IA (new "Ce que j'apprends à construire" section), apprentissage. All 30 pages have no horizontal overflow at 375 px after narrowing page h1 stretch under 600 px.
- Stylus lands at r=178 on the BUT 2 band (angle computed with the stylus offset).
- `impeccable detect`: hero eyebrow fixed by moving the stamp to the jacket's bottom corner; "En cours" stamps raised to 11.5 px; tracklist heading tracking reduced. Accepted on purpose: the groove texture of the blank-record thumbnail (repeating-radial-gradient, it is a vinyl) and the 11.5 px sub-line printed on the SVG record label.

## Verification v4 (2026-12-03)

- 1440x900 and 375x812: home (crate, hover pull, click flight to realisations.html), parcours, realisations, IA, contact. No horizontal overflow on the 8 main pages at either size.
- `impeccable detect` on the five section pages + home: only the accepted groove thumbnail texture and the 11.5 px record-label sub-line remain. Contact sleeve red darkened to #c8161c for white text contrast.

## v5 : record wall (2026-12-03, asked for by the student)

- The crate is replaced by a wall: 3 sleeves on the top shelf (Travaux), 2 on the bottom one (Profil); the shelf name is printed on the ledge under its sleeves, so the grouping reads without dividers.
- Sleeves are drawn after each album so they can be told apart (roller coaster, clock, FM dial, mortarboard, torn paper and star), labelled "d'après <album>"; never the real art.
- Hover slides the record out of its sleeve to the right; click slides it out, flies it to the deck, then opens the page.
- Page changes: the record leaves the deck to the right and the content fades out; the next page's record arrives from the left. The cross-document view transition was removed.
- Category icons are musical (vinyl, cassette, waveform, headphones). IA page renamed "IA & projets". Section-page h1 clamped so "PORTFOLIO D'APPRENTISSAGE" clears the header deck.
- Verified at 1440x900 and 375x812: click flight to realisations.html, apprentissage and IA headers, no horizontal overflow on home (shelf min-width fix) and section pages. `impeccable detect`: only the accepted groove texture and 11.5 px record-label sub-line remain.
- Follow-up: sleeves carry only the page title (album named in the hover legend), the 2-sleeve Profil shelf is centred under the 3 above (≥760 px), Dawn FM moved to night blue #1d3654 with a light-blue label.
- Follow-up 2: sleeve art now depicts each page's content in its album's colours (code windows, neural network, six competence gauges, timeline + CV sheet, envelope with star seal) instead of album motifs.
- Follow-up 3: new Passions page (side B, Pink Tape palette, B1–B6 tracks with photo slots and SoundCloud placeholder); wall is now 3+3; copy rewritten with far fewer first-person sentences. Checked at 1440x900, 1042 px (nav fits) and 375x812 (no overflow on 8 pages).

## v6 : one page in the browser, persistent turntable, sleeve carousel (2026-12-20, asked for by the student)

### Direction contract (v6, replaces STORY / FIRST VIEWPORT / signature interaction above)

THESIS: still "Test pressing", but the turntable is now a single object that never leaves the screen: the site behaves as one page in the browser and only the record changes.

OWN-WORLD: unchanged palette and type (matte black #0c0c0d, red = playing now, Archivo wide uppercase h1, JetBrains Mono for data). New: the home stage takes the colour of the centred sleeve (fond darkened from the sleeve colour, contrast with its ink asserted ≥ 4.5 at build time), and the header and stage text switch to that ink.

STORY: the home is a sleeve carousel (coverflow): six sleeves (Réalisations, IA & projets, Apprentissage, Parcours & CV, Passions, Contact), the centred one names its page in a live legend, the background follows its colour, and START on the deck plays that sleeve's record. Everything below the stage (En quelques mots, Disques d'or, Réalisations à la une, IA) keeps the black jacket. Inner pages keep their header, tracklist, project lists and project pages.

FORM: seed: none (pinned). The student chose each option: "Carrousel plein écran (Recommandé)", "Grande puis mini lecteur (Recommandé)", "Enchaîne le morceau de la page (Recommandé)"; and asked: "fais en sorte que "Accueil" et "Réalisations" (pareil pour toutes les pages), soient sur la même pages afin qu'il n'y est pas de bug de transitions", "Le fait pas tourner car la musique n'est pas lancée. Poses le juste sur la platine." References he gave: apple.com/fr, ponpon-mania.com/fr (home), sunmetalon.com, microsoft.ai.

FIRST VIEWPORT: Desktop: name, one line of school context, the carousel with its arrows and legend, pitch + CV/contact buttons; the turntable on the right column. Mobile: name, carousel, legend and arrows, pitch and buttons, then the turntable at full size under them; on inner pages the turntable sits under the intro and the Écouter row. Everywhere it becomes the mini deck once scrolled past.

Signature interaction (the one authored motion moment): changing page lifts the record off the deck and drops the next one; the deck itself glides to its new place and never reloads. Supporting motion: the carousel turns, the page content fades in. The record only spins while music plays. prefers-reduced-motion: no glide, no lift/drop, no spin, carousel jumps.

Mechanics: same-origin links are fetched (prefetched on hover/focus/touch) and swapped in (main, header, footer, title, description, body class), history.pushState before the swap, scroll restored on back/forward, focus to h1. The `<aside class="lecteur">` (deck + YouTube player) lives outside the swapped part, so music keeps playing across pages; on a page with another track the new track starts ("enchaîne"). The deck is large in each page header (≥1000 px) and shrinks to a fixed mini deck in the corner on scroll; at the bottom of a page the mini deck rises above the footer. Without JS: plain links, carousel as a scroll-snap row, no deck.

FINISH: finish review, verdict, DESIGN.md refreshed.

### Verification v6 (2026-12-20)

- 1440x900: home stage (yellow Réalisations, navy Apprentissage), click on the centred sleeve opens apprentissage without reload (1 navigation entry), music started there keeps playing on Parcours & CV and Passions (the track changes, the iframe is replaced), back button restores scroll (y=600), project page Mairie opened from the list with its catalogue label VB-01 on the record, mini deck rises above the footer.
- 375x812: home stage, no horizontal overflow after clipping the stage's groove ring, realisations with the mini deck.
- Keyboard: arrows/Home/End on the carousel, roving tabindex (one tab stop), prev disabled at 01/06.
- `impeccable detect` on every page + CSS: only the accepted groove texture advisory remains (the faded home subtitle was fixed).
- `impeccable first-viewport` 1440x900 and 375x812: thesis (h1) and primary action (centred sleeve) fully in the first viewport and clickable.

### Finish review v6 (2026-12-20)

Verdict "fix", 7 material fixes, all applied: deck slot below 1000 px (large then mini on phones too, under the intro / under the stage), mini deck sized from the free right gutter (96–132 px, 84 px on phones), footer reserves the mini deck's height instead of lifting it onto content, home caption names the real key (▶ ❙❙ icons), stage sentences in Archivo instead of mono, e-mail breaks only before @, French thin no-break spaces before ? ! ; and inside « » (U+202F) and no-break space before : (generated, never inside code or scripts). Captures refreshed in .impeccable/review/.
