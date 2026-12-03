---
version: 5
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
