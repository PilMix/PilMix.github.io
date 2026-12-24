/* Portfolio de Valentin Boubil. Sans ce script, chaque page reste une page HTML complète.
   Avec lui : on change de page sans rechargement, une seule scène 3D continue, et un lecteur de musique qui suit. */
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const racine = document.documentElement;
const mouvement = matchMedia("(prefers-reduced-motion: reduce)");
const calme = () => mouvement.matches;
const borne = (x, a, b) => Math.min(b, Math.max(a, x));
const attendre = ms => new Promise(f => setTimeout(f, ms));
const doux = t => t * t * t * (t * (t * 6 - 15) + 10);
const BASE = new URL("../../", import.meta.url);
let scene = null, accueil = null;
const large = () => innerWidth >= 860 || (innerWidth >= 560 && innerHeight <= 540);   /* nom sur une seule ligne */
const memoire = { lire(k) { try { return localStorage.getItem(k); } catch { return null; } }, ecrire(k, v) { try { localStorage.setItem(k, v); } catch { /* stockage bloqué : tant pis */ } } };

/* ================================================================== couleurs */
const barreCouleur = $('meta[name="theme-color"]');
{ const i = $('link[rel=icon]'); if (i) i.href = i.href; }   /* adresse complète : elle reste valable quand l'URL change */
function habiller(palette, champ) {
  palette.split(";").forEach(x => { const [k, v] = x.split(":"); if (k) racine.style.setProperty(k.trim(), v); });
  if (barreCouleur) barreCouleur.content = champ;
}

/* ================================================================== titres : chaque lettre est une barre d'égaliseur
   La largeur totale de la ligne ne change jamais ; les lettres se partagent la place. */
const LARGE = [50, 100, 150];
let repere = 0;   /* change quand la page bouge : les positions mémorisées des lettres sont alors à relire */
for (const t of ["scroll", "resize"]) addEventListener(t, () => repere++, { passive: true });
class Titre {
  constructor(el) {
    this.el = el; this.nom = el.dataset.eq === "nom"; this.texte = el.textContent.replace(/\s+/g, " ").trim();
    this.naissance = performance.now(); this.vu = true; this.construire();
    this.obs = new IntersectionObserver(e => { this.vu = e[0].isIntersecting; if (this.vu) relancer(); }); this.obs.observe(el);
  }
  construire() {
    const el = this.el; el.setAttribute("aria-label", this.texte); el.textContent = ""; el.style.fontSize = "";
    const mots = this.texte.split(" ").map(m => { const s = document.createElement("span"); s.className = "mot"; s.textContent = m; return s; });
    mots.forEach((m, i) => { if (i) el.append(" "); el.append(m); });
    if (this.nom && large()) mots.forEach(m => (m.dataset.l = 0));
    /* les lignes telles que le navigateur les coupe */
    const lignes = []; let y = null;
    mots.forEach(m => { const t = this.nom ? (large() ? 0 : m.textContent) : Math.round(m.offsetTop / 8); if (t !== y) { lignes.push([]); y = t; } lignes.at(-1).push(m.textContent); });
    el.textContent = ""; this.lignes = lignes.map(l => {
      const d = document.createElement("span"); d.className = "ligne"; d.setAttribute("aria-hidden", "true");
      const lettres = []; [...l.join(" ")].forEach(c => { const s = document.createElement("span"); s.className = c === " " ? "vide" : "lettre"; s.textContent = c === " " ? "\u00a0" : c; d.append(s); if (c !== " ") lettres.push(s); });
      el.append(d); return { d, lettres };
    });
    const total = this.lignes.reduce((n, l) => n + l.lettres.length, 0); let k = 0;
    this.lignes.forEach(l => l.lettres.forEach(s => s.style.setProperty("--k", (k++ / total).toFixed(3))));
    this.mesurer();
  }
  mesurer() {
    const el = this.el; el.style.fontSize = "";
    const large = el.clientWidth, taille = parseFloat(getComputedStyle(el).fontSize);
    for (const l of this.lignes) l.av = l.lettres.map(() => []);
    for (const w of LARGE) { this.lignes.forEach(l => l.lettres.forEach(s => (s.style.fontStretch = w + "%"))); this.lignes.forEach(l => l.lettres.forEach((s, i) => l.av[i].push(s.getBoundingClientRect().width / taille))); }
    let plus = 0; this.lignes.forEach(l => { l.vides = $$(".vide", l.d).reduce((n, s) => n + s.getBoundingClientRect().width / taille, 0); l.nat = l.av.reduce((n, a) => n + a[1], 0); l.max = l.av.reduce((n, a) => n + a[2], 0); plus = Math.max(plus, l.nat + l.vides); });
    if (this.nom) {
      const t = this.lignes.length > 1 ? Math.min(...this.lignes.map(l => large / (l.nat + l.vides))) : large / plus; this.taille = t; el.style.fontSize = t.toFixed(2) + "px";
      this.lignes.forEach(l => (l.but = Math.min(l.max * .985, large / t - l.vides)));
    } else {
      const t = Math.min(taille, large / plus); this.taille = t; if (t < taille) el.style.fontSize = t.toFixed(2) + "px";
      this.lignes.forEach(l => (l.but = l.nat));
    }
    this.lignes.forEach(l => (l.w = l.lettres.map(() => 100))); this.dessiner(performance.now(), true);
  }
  dessiner(ici, force) {
    const age = (ici - this.naissance) / 1000, son = musique.anime() ? 1 : 0, s = musique.bandes; let vivant = false; let n = 0; const total = this.lignes.reduce((a, l) => a + l.lettres.length, 0);
    const elan = calme() ? 0 : Math.max(0, 1 - age / 2.2);   /* une vague à l'arrivée, puis le calme */
    for (const l of this.lignes) {
      const r = l.lettres.map((_, i) => {
        const k = n++ / Math.max(1, total - 1); let v = .5 + (this.nom ? .16 * Math.sin(i * 1.9 + 1) : 0);
        if (elan) v += Math.sin(k * 9 - age * 6) * .6 * elan * elan;
        if (son && !calme()) v = .10 + 1.25 * Math.pow((s[Math.floor(k * 25)] || 0) / 255, 1.15);
        return v;
      });
      if (pointeur.actif && !calme() && !son) {
        if (l.repere !== repere) { l.repere = repere; l.r = l.d.getBoundingClientRect(); l.c = l.lettres.map(e => { const r = e.getBoundingClientRect(); return r.left + r.width / 2; }); }
        const b = l.r, dy = Math.abs(pointeur.y - (b.top + b.height / 2)) / b.height;
        if (dy < 1.3) { const f = Math.pow(1 - dy / 1.3, 1) * .85, L = b.width / l.lettres.length; l.c.forEach((c, i) => { const d = (pointeur.x - c) / (L * 1.6); r[i] += f * Math.exp(-d * d) - f * .16; }); }
      }
      /* décalage commun pour que la ligne garde sa longueur */
      const largeur = q => borne(q, .1, 1);
      const adv = (a, q) => (q < .5 ? a[0] + (a[1] - a[0]) * q * 2 : a[1] + (a[2] - a[1]) * (q - .5) * 2);
      let bas = -2, haut = 2; for (let z = 0; z < 16; z++) { const m = (bas + haut) / 2; let t = 0; r.forEach((v, i) => (t += adv(l.av[i], largeur(v + m)))); if (t > l.but) haut = m; else bas = m; }
      r.forEach((v, i) => {
        const but = 50 + 100 * largeur(v + bas), w = force ? but : l.w[i] + (but - l.w[i]) * (son ? .3 : .2); if (Math.abs(but - w) > .25) vivant = true;
        const pas = Math.round(w * 2) / 2; if (force || pas !== l.mis?.[i]) { l.lettres[i].style.fontStretch = pas + "%"; (l.mis ||= [])[i] = pas; } l.w[i] = w;
      });
    }
    return vivant || elan > 0 || !!son;
  }
  finir() { this.obs.disconnect(); }
}
let titres = [], tic = 0; const pointeur = { x: 0, y: 0, actif: false };
function relancer() { if (!tic) tic = requestAnimationFrame(battre); }
function battre(t) { tic = 0; let encore = false; musique.lire(); for (const x of titres) if (x.vu && x.dessiner(t)) encore = true; musique.voyants(); if ((encore || musique.anime()) && !document.hidden) relancer(); }
addEventListener("pointermove", e => { if (e.pointerType === "touch") return; pointeur.x = e.clientX; pointeur.y = e.clientY; pointeur.actif = true; relancer(); }, { passive: true });
document.addEventListener("pointerleave", () => { pointeur.actif = false; relancer(); });
document.addEventListener("visibilitychange", relancer);
let largeurAvant = innerWidth, hauteurAvant = innerHeight;
addEventListener("resize", () => {
  const l = innerWidth !== largeurAvant, h = Math.abs(innerHeight - hauteurAvant) > (matchMedia("(pointer: coarse)").matches ? 130 : 0); if (!l && !h) return;
  largeurAvant = innerWidth; hauteurAvant = innerHeight; if (l || accueil) titres.forEach(x => x.construire());
  if (accueil) { const dans = scrollY <= accueil.geo.fin, i = accueil.i; accueil.placer(); if (dans) scrollTo({ top: i * accueil.pas, behavior: "instant" }); accueil.defiler(true); }
});

/* ================================================================== musique : des boucles calées entre elles, fondues d'une page à l'autre */
const lecteur = $(".lecteur");
const musique = {
  ctx: null, joue: false, piste: null, tampons: {}, bandes: new Uint8Array(32), depart: 0, volume: +(memoire.lire("volume") ?? 60),
  actif() { return this.joue && !!this.piste; },
  anime() { return this.actif() || yt.joue; },
  infos: null,
  preparer() {
    if (this.ctx) return; const C = window.AudioContext || window.webkitAudioContext; this.ctx = new C();
    this.sortie = this.ctx.createGain(); this.sortie.gain.value = 0; this.analyse = this.ctx.createAnalyser(); this.analyse.fftSize = 2048; this.analyse.smoothingTimeConstant = .72; this.analyse.minDecibels = -78; this.analyse.maxDecibels = -22;
    this.mesure = this.ctx.createGain(); this.mesure.connect(this.analyse); this.mesure.connect(this.sortie); this.sortie.connect(this.ctx.destination);
    this.brut = new Uint8Array(this.analyse.frequencyBinCount);
  },
  charger(f) {
    if (!this.tampons[f]) { this.tampons[f] = fetch(new URL("assets/son/" + f, BASE)).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => new Promise((ok, non) => this.ctx.decodeAudioData(b, ok, non))); this.tampons[f].catch(() => delete this.tampons[f]); }
    return this.tampons[f];
  },
  async demarrer(d) {
    fermerVideo(); fermerFilm(); this.preparer(); this.joue = true; this.demande = d; this.voir(); this.ctx.resume();
    try {
      const t = await this.charger(d.fichier); if (!this.joue || this.demande !== d) return;
      if (this.piste && this.piste.f === d.fichier) { this.monter(); return; }
      const m = parseFloat(d.marge) || 0, b = parseFloat(d.boucle) || 0, s = this.ctx.createBufferSource(), g = this.ctx.createGain(), z = this.ctx.createGain(), ici = this.ctx.currentTime + .03, fondu = this.piste ? 1.6 : .05;
      s.buffer = t; s.loop = true; if (b) { s.loopStart = m; s.loopEnd = m + b; } s.connect(g); g.connect(z); z.connect(this.mesure);   /* g : entrée, z : sortie, pour qu'un départ en plein fondu ne saute pas */
      if (!this.piste) this.depart = ici;
      const ou = b ? m + ((ici - this.depart) % b) : 0;
      /* fondu mi-linéaire, mi-puissance constante : les boucles sont proches, ce mélange garde le niveau stable */
      const n = 32, A = new Float32Array(n), Z = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i / (n - 1); A[i] = (x + Math.sin(x * Math.PI / 2)) / 2; Z[i] = (1 - x + Math.cos(x * Math.PI / 2)) / 2; }
      g.gain.setValueCurveAtTime(A, ici, fondu); s.start(ici, ou);
      if (this.piste) { this.piste.z.gain.setValueCurveAtTime(Z, ici, fondu); this.piste.s.stop(ici + fondu + .05); }
      this.piste = { f: d.fichier, s, z }; this.monter(); this.etat(""); this.voir();
    } catch (e) { if (this.demande === d) { this.joue = !!this.piste; this.etat("La musique n'a pas pu être chargée. Vérifie la connexion, puis réessaie."); this.voir(); this.montrer(); } }
  },
  monter() { const g = this.sortie.gain, t = this.ctx.currentTime; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(Math.pow(this.volume / 100, 1.6) * 1.1, t + .5); if (scene) scene.reveiller(); relancer(); },
  arreter() {
    if (!this.joue) return; this.joue = false; this.demande = null; if (this.ctx) { const g = this.sortie.gain, t = this.ctx.currentTime, p = this.piste; g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + .35); if (p) p.s.stop(t + .4); } this.piste = null; this.bandes.fill(0); this.voir(); relancer();
  },
  lire() {
    if (!this.actif() && yt.joue) {   /* YouTube ne donne pas accès au son : un balancement calme, purement décoratif */
      const t = performance.now() / 1000, k = Math.exp(-5 * (t * 1.17 % 1)), c = Math.exp(-7 * (t * 2.34 % 1)); if (calme()) { this.bandes.fill(0); return false; }
      for (let i = 0; i < 32; i++) this.bandes[i] = i < 6 ? 60 + 120 * k * (1 - i * .08) : i < 18 ? 70 + 55 * Math.sin(t * 1.9 + i * .9) * Math.sin(t * .7 + i * 2.1) + 25 * k : 45 + 60 * c * (.5 + .5 * Math.sin(i * 2.7 + t));
      return true;
    }
    if (!this.actif()) { this.bandes.fill(0); return false; } this.analyse.getByteFrequencyData(this.brut); const n = this.brut.length, hz = this.ctx.sampleRate / 2 / n;
    for (let i = 0; i < 32; i++) { const a = Math.max(1, Math.floor(40 * Math.pow(12000 / 40, i / 32) / hz)), b = Math.max(a + 1, Math.floor(40 * Math.pow(12000 / 40, (i + 1) / 32) / hz)); let m = 0; for (let k = a; k < b; k++) m = Math.max(m, this.brut[k]); this.bandes[i] = Math.min(255, m * (.82 + i * .012)); }
    return true;
  },
  voyants() { if (!lecteur) return; const b = this.bandes; $$(".lecteur-eq i").forEach((e, i) => (e.style.transform = `scaleY(${(this.anime() ? .15 + .85 * b[2 + i * 7] / 255 : .15).toFixed(2)})`)); },
  etat(x) { const e = $(".reglages-etat"); if (e) e.textContent = x; },
  voir() {
    if (!lecteur) return; const t = $(".lecteur-touche"), d = this.infos || {}, on = this.joue || !!yt.id, b = (this.joue && this.demande) || d; $(".lecteur-mot").textContent = on ? "Couper" : "Écouter"; racine.classList.toggle("en-musique", this.joue || yt.joue);
    t.setAttribute("aria-label", on ? "Couper la musique" : `Écouter « ${d.morceau} », ${d.artiste}`);
    $$(".morceau").forEach(e => e.setAttribute("aria-pressed", e.dataset.yt === yt.id));
    $(".bouton-boucle span").textContent = this.joue ? "Couper la boucle" : "Boucle originale"; $(".reglages-boucle").textContent = `« ${b.sontitre} », composée pour cette page. Elle change avec les pages et les pochettes réagissent au son.`;
  },
  page(d) { this.infos = d; if (yt.cadre) racine.classList.add("en-video"); yt.proposer(d); this.voir(); if (this.joue) this.demarrer(d); }
};
if (lecteur) {
  lecteur.hidden = false; const plus = $(".lecteur-plus"), panneau = $(".reglages"), v = $(".volume input"); v.value = musique.volume;
  const change = $(".video-titre"), ouvrir = o => { panneau.hidden = !o; plus.setAttribute("aria-expanded", o); change.setAttribute("aria-expanded", o); }; musique.montrer = () => ouvrir(true);
  $(".lecteur-touche").addEventListener("click", () => { if (musique.joue) musique.arreter(); else if (yt.id) fermerVideo(); else jouerVideo(musique.infos); });
  $(".bouton-boucle").addEventListener("click", () => (musique.joue ? musique.arreter() : musique.demarrer(musique.infos)));
  plus.addEventListener("click", () => { panneau.classList.remove("decale"); ouvrir(panneau.hidden); });
  document.addEventListener("pointerdown", e => { if (!panneau.hidden && !lecteur.contains(e.target) && !cadreVideo.contains(e.target)) ouvrir(false); });
  lecteur.addEventListener("keydown", e => { if (e.key === "Escape" && !panneau.hidden) { ouvrir(false); plus.focus(); } });
  v.addEventListener("input", () => { musique.volume = +v.value; v.style.setProperty("--v", v.value + "%"); memoire.ecrire("volume", v.value); if (musique.joue && musique.ctx) musique.monter(); yt.dire("setVolume", [+v.value]); }); v.style.setProperty("--v", v.value + "%");
  /* le choix du morceau : le panneau reste ouvert pour en essayer plusieurs, un second clic coupe */
  $$(".morceau").forEach(e => e.addEventListener("click", () => (yt.id === e.dataset.yt ? fermerVideo() : jouerVideo({ ...e.dataset }))));
  change.addEventListener("click", () => { const o = panneau.hidden; panneau.classList.toggle("decale", o); ouvrir(o); if (o) $(".morceau[aria-pressed=true]")?.focus({ preventScroll: true }); });
}

/* ------------------------------ vidéos YouTube : toujours visibles, jamais deux sons à la fois */
/* Le lecteur du pied de page se charge dès l'arrivée, en pause : au clic il n'y a plus qu'à lancer la lecture, et changer de morceau ne le recrée pas. */
const cadreVideo = $(".video"), YT = "https://www.youtube-nocookie.com";
const yt = {
  id: "", joue: false, cadre: null, appel: 0, pret: false, charge: "", dernier: null, coupe: 0, garde: 0, choix: 0,   /* id : le morceau voulu ; charge : celui posé dans le lecteur */
  dire(func, args = []) { this.cadre?.contentWindow?.postMessage(JSON.stringify({ event: "command", func, args }), YT); },
  ecouter() { clearInterval(this.appel); let n = 0; this.appel = setInterval(() => { if (!this.cadre || ++n > 80) return clearInterval(this.appel); this.cadre.contentWindow?.postMessage(JSON.stringify({ event: "listening", id: 1, channel: "widget" }), YT); }, 120); },
  etat(j) { if (j === this.joue) return; this.joue = j; musique.voir(); relancer(); if (scene) scene.reveiller(); },
  creer(d, lancer) {
    this.pret = false; this.dernier = null; this.charge = d.yt; this.cadre = lecteurYT(d.yt, `${d.morceau} · ${d.artiste}, instrumentale`, true, lancer); this.cadre.addEventListener("load", () => this.ecouter());
    $(".video-ecran").replaceChildren(this.cadre); cadreVideo.hidden = false; this.nommer(d); racine.classList.add("en-video"); relancer();
  },
  nommer(d) {
    const b = document.createElement("b"), s = document.createElement("small"), c = document.createElement("span"); b.textContent = d.morceau; s.textContent = d.artiste; c.className = "video-changer"; c.textContent = "Changer";
    $(".video-titre").replaceChildren(b, s, c); $(".video-titre").title = `Vidéo YouTube de ${d.chaine}. Choisir un autre morceau`; if (this.cadre) this.cadre.title = `Vidéo YouTube : ${d.morceau} · ${d.artiste}, instrumentale`;
  },
  /* rien ne joue : le morceau de la page (ou de la pochette de devant) se tient prêt */
  proposer(d) { clearTimeout(this.choix); this.choix = setTimeout(() => { if (this.id || !this.pret || this.charge === d.yt) return; this.charge = d.yt; this.nommer(d); this.dire("cueVideoById", [d.yt]); }, 450); }
};
addEventListener("message", e => {
  if (e.origin !== YT || !yt.cadre || e.source !== yt.cadre.contentWindow) return; let m; try { m = JSON.parse(e.data); } catch { return; }
  if (yt.appel) { clearInterval(yt.appel); yt.appel = 0; }
  if (!yt.pret) { yt.pret = true; yt.dire("setVolume", [musique.volume]); if (yt.id) yt.dire("playVideo"); else if (musique.infos) yt.proposer(musique.infos); }
  const s = m.event === "onStateChange" ? m.info : m.info?.playerState; if (s === undefined) return; yt.dernier = s;
  if (s === 1) {
    if (!yt.id) { if (performance.now() - yt.coupe < 1200) return; yt.id = yt.charge; musique.arreter(); fermerFilm(); musique.voir(); }   /* lecture lancée depuis la vidéo elle-même */
    yt.etat(true);
  } else if (s === 0 || s === 2) { if (s === 0) yt.id = ""; yt.etat(false); musique.voir(); }
});
function lecteurYT(id, titre, pilote, lancer = true) {
  const f = document.createElement("iframe"); f.src = `${YT}/embed/${encodeURIComponent(id)}?${lancer ? "autoplay=1&" : ""}rel=0&playsinline=1${pilote ? "&enablejsapi=1&origin=" + encodeURIComponent(location.origin) : ""}`; f.title = "Vidéo YouTube : " + titre;
  f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; f.allowFullscreen = true; f.referrerPolicy = "strict-origin-when-cross-origin"; return f;
}
function jouerVideo(d) {
  musique.arreter(); fermerFilm(); clearTimeout(yt.choix); yt.id = d.yt; yt.joue = false; yt.dernier = null;
  if (!yt.cadre) yt.creer(d, true);
  else {
    yt.nommer(d); const meme = yt.charge === d.yt; yt.charge = d.yt; if (yt.pret || !meme) yt.dire(meme ? "playVideo" : "loadVideoById", meme ? [] : [d.yt]);
    if (!yt.pret && !meme) yt.creer(d, true);
  }
  /* aucun signe du lecteur : on le recrée, lecture comprise */
  clearTimeout(yt.garde); yt.garde = setTimeout(() => { if (yt.id === d.yt && yt.dernier === null) yt.creer(d, true); }, 5000);
  musique.voir(); relancer(); $(".annonce").textContent = `Vidéo YouTube lancée : ${d.morceau} · ${d.artiste}, instrumentale`;
}
function fermerVideo() { if (!yt.id) return; clearTimeout(yt.garde); yt.id = ""; yt.joue = false; yt.coupe = performance.now(); if (yt.pret) yt.dire("pauseVideo"); else yt.creer(musique.infos, false); musique.voir(); relancer(); if (musique.infos) yt.proposer(musique.infos); }
/* le lecteur se prépare une fois la page affichée ; pas en mode économie de données */
function preparerVideo() { if (cadreVideo && !yt.cadre && musique.infos && !navigator.connection?.saveData) yt.creer(musique.infos, false); }
let film = null;
function fermerFilm() { if (film) film.cadre.replaceChildren(film.lien); film = null; }

/* ================================================================== accueil : on fait tourner l'anneau en faisant défiler */
class Accueil {
  constructor(el) {
    this.el = el; this.items = $$(".albums li", el); this.n = this.items.length; this.i = -1; this.ouvrir = $(".choix-ouvrir", el);
    $(".choix-son", el).addEventListener("click", () => (yt.id === musique.infos.yt ? fermerVideo() : jouerVideo(musique.infos)));
    this.placer(); this.suivre = () => this.defiler(); addEventListener("scroll", this.suivre, { passive: true }); this.defiler(true);
    $(".choix-prec", el).addEventListener("click", () => this.vers(this.i - 1)); $(".choix-suiv", el).addEventListener("click", () => this.vers(this.i + 1));
    this.items.forEach((li, i) => $("a", li).addEventListener("focus", e => { if (e.target.matches(":focus-visible")) this.vers(i, true); }));
    const f = $(".scene-fixe", el); let p = null;
    f.addEventListener("pointerdown", e => { if (e.button || e.target.closest("a:not(.albums a),button")) return; p = { x: e.clientX, y0: scrollY, bouge: false, id: e.pointerId }; });
    f.addEventListener("pointermove", e => {
      if (!p) { if (scene && e.pointerType !== "touch") f.style.cursor = !e.target.closest("a,button") && scene.sous(e.clientX, e.clientY) ? "pointer" : ""; return; }
      const dx = e.clientX - p.x; if (!p.bouge && Math.abs(dx) > 8) { p.bouge = true; f.setPointerCapture(p.id); f.classList.add("tire"); } if (p.bouge) scrollTo({ top: borne(p.y0 - dx / (this.geo.S * .95) * this.pas, 0, this.pas * (this.n - 1)), behavior: "instant" });
    });
    const fin = e => {
      if (!p) return; const b = p.bouge; p = null; f.classList.remove("tire"); if (b) { this.vers(Math.round(scrollY / this.pas)); this.bloque = performance.now(); return; }
      if (e.type === "pointercancel" || !scene) return; const c = scene.sous(e.clientX, e.clientY); if (!c) return; const i = this.items.findIndex(x => x.dataset.cle === c); if (i === this.i) aller(this.ouvrir.href); else if (i >= 0) this.vers(i);
    };
    f.addEventListener("pointerup", fin); f.addEventListener("pointercancel", fin);
    this.clavier = e => { if (enConcert || e.target.closest("input,dialog") || e.altKey || e.ctrlKey || e.metaKey || scrollY > this.pas * this.n) return; if (e.key === "ArrowRight") this.vers(this.i + 1); else if (e.key === "ArrowLeft") this.vers(this.i - 1); else return; e.preventDefault(); };
    addEventListener("keydown", this.clavier);
    /* l'anneau s'arrête toujours sur une pochette, jamais entre deux */
    this.caler = () => { if (calme() || p || scrollY >= this.geo.fin) return; const x = scrollY / this.pas; if (Math.abs(x - Math.round(x)) > .02) this.vers(Math.round(x)); };
    addEventListener("scrollend", this.caler);
  }
  placer() {
    const L = innerWidth, H = innerHeight, colonne = innerWidth < 860 && !large(), dessus = colonne ? ".scene-qui" : ".nom"; this.pas = Math.round(H * .5); this.el.style.setProperty("--pas", this.pas + "px");
    /* la pochette remplit l'espace libre entre le nom (ou la phrase) et la description */
    const f = $(".scene-fixe", this.el).getBoundingClientRect(), bas = e => $(e, this.el).getBoundingClientRect().bottom - f.top, h0 = $(".barre").offsetHeight;
    const haut = e => $(e, this.el).getBoundingClientRect().top - f.top, court = large() && H <= 540;
    const a = h0 + bas(dessus), z = h0 + (court ? Math.min(haut(".choix-actions"), haut(".scene-qui")) : haut($(".choix-son", this.el)?.offsetParent ? ".choix-son" : ".choix-desc")), libre = z - a;
    const S = Math.max(90, Math.min(libre * (colonne ? .82 : .84), L * (colonne ? .66 : .36)));
    this.geo = { S, R: S * (colonne ? 1.22 : 1.30), ecart: colonne ? 1 : borne(L / S / 2.2, 1, 1.75), x: 0, y: H / 2 - (a + z) / 2 + libre * .015, inc: .025, fin: this.pas * (this.n - 1) }; if (scene) scene.geo = this.geo;
  }
  vers(i, sec) { i = borne(i, 0, this.n - 1); scrollTo({ top: i * this.pas, behavior: calme() || sec ? "instant" : "smooth" }); }
  defiler(premier) {
    const p = borne(scrollY / this.pas, 0, this.n - 1), f = Math.floor(p), r = p - f, u = f + r * .15 + doux(r) * .85, i = Math.round(u);
    if (scene) { scene.rotCible = u / this.n * Math.PI * 2; if (premier || calme()) scene.rot = scene.rotCible; scene.reveiller(); }
    if (i !== this.i) {
      this.i = i; const d = this.items[i].dataset; habiller(d.palette, d.champ); const nom = $(".choix-titre", this.el), desc = $(".choix-desc", this.el);
      nom.textContent = d.nom; desc.textContent = d.desc; $("span", this.ouvrir).textContent = d.action; musique.infos = Object.assign({}, $("main").dataset, d); yt.proposer(musique.infos); musique.voir(); $(".choix-son b", this.el).textContent = d.morceau; $(".choix-son span", this.el).textContent = d.artiste; this.ouvrir.href = $("a", this.items[i]).getAttribute("href");
      if (!premier && !calme()) for (const x of [nom, desc]) x.animate([{ clipPath: "inset(0 0 100% 0)", translate: "0 .5em" }, { clipPath: "inset(-10% 0 -20% 0)", translate: "0 0" }], { duration: 520, easing: "cubic-bezier(.16,1,.3,1)" });
      $(".choix-prec", this.el).disabled = i === 0; $(".choix-suiv", this.el).disabled = i === this.n - 1; charger(new URL(this.ouvrir.href, location.href).href);
    }
  }
  finir() { removeEventListener("scrollend", this.caler); removeEventListener("scroll", this.suivre); removeEventListener("keydown", this.clavier); }
}

/* ================================================================== changer de page sans recharger */
const cache = new Map();
function charger(url) {
  url = url.split("#")[0]; if (!cache.has(url)) { const p = fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.text(); }); p.catch(() => cache.delete(url)); cache.set(url, p); } return cache.get(url);
}
const interne = a => { if (!a || a.target === "_blank" || a.hasAttribute("download") || a.classList.contains("zoom")) return null; const u = new URL(a.href, location.href); return u.origin === location.origin && u.pathname.startsWith(BASE.pathname) && /(\.html|\/)$/.test(u.pathname) ? u : null; };
const chemin = u => u.pathname.replace(/index\.html$/, "");
/* des adresses complètes : un lien reste juste même si l'URL change pendant qu'il est affiché */
function completer(e, base) { $$("a[href]", e).forEach(a => a.setAttribute("href", new URL(a.getAttribute("href"), base).href)); $$("img[src]", e).forEach(i => { const s = new URL(i.getAttribute("src"), base).href; if (i.src !== s) i.setAttribute("src", s); }); }
completer(document, location.href);
/* la position de lecture est gardée dans l'historique, pour Précédent, Suivant et Actualiser */
let enRoute = false;
function retenir() { if (!enRoute && chemin(location) === ici) history.replaceState({ y: Math.round(scrollY) }, ""); }
addEventListener("scrollend", retenir); addEventListener("pagehide", retenir);
const cible = u => u.hash.length > 1 && document.getElementById(decodeURIComponent(u.hash.slice(1)));
function placerPage(u, y) { const c = y == null && cible(u); if (c) c.scrollIntoView({ behavior: "instant" }); else scrollTo({ top: y || 0, behavior: "instant" }); }
let voyage = 0, ici = chemin(location);
history.scrollRestoration = "manual";

/* une copie de la vignette cliquée reste en place jusqu'à ce que la pochette 3D prenne le relais */
function effacerFantomes() { $$(".fantome").forEach(x => x.remove()); }
function fantome(v, face) {
  const r = v.getBoundingClientRect(), f = v.cloneNode(true), st = getComputedStyle(v); f.classList.add("fantome"); f.setAttribute("aria-hidden", "true");
  for (const k of ["--champ", "--encre", "--a1", "--a2", "--tc"]) { const x = st.getPropertyValue(k); if (x) f.style.setProperty(k, x); }
  Object.assign(f.style, { left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px" });
  $(".pochette-face", f).style.translate = getComputedStyle(face).translate;
  const d = $(".pochette-disque", v), e = $(".pochette-disque", f); if (d) { const s = getComputedStyle(d); e.style.translate = s.translate; e.style.rotate = s.rotate; }
  document.body.append(f); v.style.visibility = "hidden"; if (e) { void e.offsetWidth; e.style.translate = "0 0"; }
}

async function aller(url, { retour = false, y = null, lien = null } = {}) {
  const u = new URL(url, location.href), n = ++voyage; fermerMenu(); effacerFantomes(); $$("dialog.loupe").forEach(d => { d.close(); d.remove(); }); if (retour) enRoute = true;
  let texte; try { texte = await charger(u.href); } catch { location.href = u.href; return; }
  if (n !== voyage) return;
  const doc = new DOMParser().parseFromString(texte, "text/html"), neuf = $("main", doc), vieux = $("main"); if (!neuf) { location.href = u.href; return; }
  /* d'où part la pochette ? de la fin de page, de la vignette cliquée, ou de l'anneau */
  const vignette = lien && $("[data-pochette]", lien), face = vignette && $(".pochette-face", vignette), suite = lien && lien.closest(".suite");
  const origine = scene && face ? scene.depuis(face) : null;
  if (!retour) retenir(); enRoute = true;
  if (suite) racine.classList.add("sans-glisse");
  if (!calme()) { vieux.classList.add("sort"); const attente = [attendre(170)];
    if (origine) { fantome(vignette, face); const c = u.pathname.match(/([^/]+)\.html$/); if (c) attente.push(Promise.race([scene.image3d(c[1]), attendre(600)])); }
    await Promise.all(attente); if (n !== voyage) return; }
  if (!retour) history.pushState(null, "", u.href);
  ici = chemin(u); completer(doc, u.href); titres.forEach(x => x.finir()); titres = []; accueil && accueil.finir(); accueil = null; fermerFilm();
  document.title = doc.title; document.body.className = doc.body.className; habiller(neuf.dataset.palette, neuf.dataset.champ);
  $(".menu").innerHTML = $(".menu", doc).innerHTML; $(".marque").setAttribute("href", $(".marque", doc).getAttribute("href")); $(".pied-textes").innerHTML = $(".pied-textes", doc).innerHTML;   /* la vidéo du pied de page, elle, continue */
  vieux.replaceWith(document.adoptNode(neuf));
  placerPage(u, y); void racine.offsetWidth; installer(origine); if (y || cible(u)) { placerPage(u, y); if (accueil) accueil.defiler(true); }
  if (!calme()) { neuf.classList.add("arrive"); setTimeout(() => neuf.classList.remove("arrive"), 1500); }   /* après les mesures : l'animation décale la feuille */
  requestAnimationFrame(() => requestAnimationFrame(effacerFantomes));
  enRoute = false; retenir(); teinterBarre(); requestAnimationFrame(() => requestAnimationFrame(() => racine.classList.remove("sans-glisse")));
  neuf.focus({ preventScroll: true }); $(".annonce").textContent = doc.title;
}
document.addEventListener("click", e => {
  if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; const a = e.target.closest("a[href]"); if (!a) return;
  if (a.matches(".film-lien")) { e.preventDefault(); musique.arreter(); fermerVideo(); fermerFilm(); film = { cadre: a.parentNode, lien: a }; const f = lecteurYT(a.dataset.yt, a.dataset.titre); film.cadre.replaceChildren(f); f.focus(); return; }
  if (a.matches(".zoom")) { e.preventDefault(); agrandir(a); return; }
  const u = interne(a); if (!u) return;
  if (chemin(u) === ici) { e.preventDefault(); fermerMenu(); const c = cible(u); if (c) { retenir(); history.pushState(null, "", u.href); c.scrollIntoView({ behavior: calme() ? "instant" : "smooth" }); if (!c.hasAttribute("tabindex")) c.tabIndex = -1; c.focus({ preventScroll: true }); } else scrollTo({ top: 0, behavior: calme() ? "instant" : "smooth" }); return; }
  e.preventDefault(); aller(u.href, { lien: a });
});
addEventListener("popstate", e => { if (chemin(location) !== ici) aller(location.href, { retour: true, y: e.state?.y });
  else { voyage++; enRoute = false; effacerFantomes(); $("main").classList.remove("sort"); racine.classList.remove("sans-glisse"); $$("[data-pochette]").forEach(x => (x.style.visibility = "")); placerPage(location, e.state?.y); } });
for (const t of ["pointerover", "focusin", "touchstart"]) document.addEventListener(t, e => { const a = e.target.closest?.("a[href]"), u = interne(a); if (!u || chemin(u) === ici) return; charger(u.href).catch(() => {}); const c = u.pathname.match(/([^/]+)\.html$/); if (scene && c) scene.prete(c[1]); }, { passive: true });

/* la barre prend la couleur de l'album suivant quand il arrive dessous */
const barre = $(".barre"); let barreSuite = "";
function teinterBarre() {
  const s = $(".suite"), v = !!s && s.getBoundingClientRect().top <= barre.offsetHeight / 2 ? s.style.getPropertyValue("--champ") : ""; if (v === barreSuite) return; barreSuite = v;
  for (const k of ["--champ", "--encre", "--a1"]) v ? barre.style.setProperty(k, s.style.getPropertyValue(k)) : barre.style.removeProperty(k);
}
addEventListener("scroll", teinterBarre, { passive: true });

/* ================================================================== petits comportements des pages */
const toucheMenu = $(".menu-touche");
function fermerMenu() { racine.classList.remove("menu-ouvert"); $("main").inert = $(".pied").inert = false; toucheMenu.setAttribute("aria-expanded", "false"); $("span", toucheMenu).textContent = "Menu"; }
toucheMenu.addEventListener("click", () => { const o = racine.classList.toggle("menu-ouvert"); toucheMenu.setAttribute("aria-expanded", o); $("span", toucheMenu).textContent = o ? "Fermer" : "Menu"; $("main").inert = $(".pied").inert = o; if (o) $(".menu a").focus({ preventScroll: true }); });
addEventListener("keydown", e => { if (e.key === "Escape" && racine.classList.contains("menu-ouvert")) { fermerMenu(); toucheMenu.focus(); } });

document.addEventListener("click", e => {
  const f = e.target.closest("[data-filtre]");
  if (f) {
    const v = f.dataset.filtre, faire = () => {
      $$("[data-filtre]").forEach(b => b.setAttribute("aria-pressed", b === f)); let n = 0;
      $$(".groupe").forEach(g => { let k = 0; $$(".single", g).forEach(s => { const ok = v === "tout" || (v === "encours" ? s.dataset.encours === "true" : s.dataset.cat === v); s.hidden = !ok; if (ok) k++; }); g.hidden = !k; n += k; }); $(".filtre-vide").hidden = n > 0;
      if (scene) scene.reveiller();
    };
    if (document.startViewTransition && !calme()) document.startViewTransition(faire); else faire(); return;
  }
  const c = e.target.closest("[data-copier]");
  if (c) { const s = $("span", c), avant = s.dataset.avant || (s.dataset.avant = s.textContent); navigator.clipboard.writeText(c.dataset.copier).then(() => (s.textContent = "Adresse copiée"), () => (s.textContent = "Copie impossible : sélectionne l'adresse")).finally(() => { $(".annonce").textContent = s.textContent; setTimeout(() => (s.textContent = avant), 2400); }); }
});

/* image en grand : elle part de sa vignette et y retourne */
function agrandir(a) {
  const d = document.createElement("dialog"), im = new Image(), leg = document.createElement("p"), b = document.createElement("button"), petite = $("img", a);
  d.className = "loupe"; d.setAttribute("aria-label", petite.alt || "Image agrandie"); im.src = a.href; im.alt = petite.alt; leg.textContent = a.closest("figure")?.querySelector("figcaption")?.textContent || ""; b.type = "button"; b.className = "bouton bouton-plein"; b.textContent = "Fermer"; d.append(im, leg, b); document.body.append(d); d.showModal();
  const jeu = inverse => { if (calme() || !im.naturalWidth) return Promise.resolve(); const p = petite.getBoundingClientRect(), g = im.getBoundingClientRect(); const de = { transform: `translate(${p.left + p.width / 2 - g.left - g.width / 2}px,${p.top + p.height / 2 - g.top - g.height / 2}px) scale(${p.width / g.width})` }, k = [de, { transform: "none" }]; return im.animate(inverse ? k.reverse() : k, { duration: inverse ? 260 : 480, easing: "cubic-bezier(.16,1,.3,1)", fill: "both" }).finished; };
  im.decode().catch(() => {}).then(() => jeu(false));
  const fermer = async () => { d.classList.add("ferme"); await jeu(true); d.close(); d.remove(); a.focus({ preventScroll: true }); };
  b.addEventListener("click", fermer); d.addEventListener("click", e => { if (e.target === d || e.target === im) fermer(); }); d.addEventListener("cancel", e => { e.preventDefault(); fermer(); });
}

/* ================================================================== mise en place de la page */
function emplacements() { const e = {}; $$("[data-slot]").forEach(x => (e[x.dataset.slot] = x)); return e; }
function installer(origine, premier) {
  const m = $("main"); titres = $$("[data-eq]", m).map(e => new Titre(e)); musique.page(Object.assign({}, m.dataset)); relancer();
  const el = $(".scene", m); if (el && !racine.classList.contains("plat")) accueil = new Accueil(el);
  const s = $(".suite-lien", m); if (s) { const k = $(".suite [data-slot]", m).dataset.cle, survol = v => { if (!scene) return; const o = scene.objets[k]; if (o) o.survol = v; scene.reveiller(); }; s.addEventListener("pointerenter", () => survol(true)); s.addEventListener("pointerleave", () => survol(false)); }
  if (!scene) return;
  if (el) { scene.geo = accueil.geo; if (premier) scene.anneau(accueil.geo); else { const c = Object.values(scene.objets).find(o => o.mode === "tete"); const i = accueil.items.findIndex(x => x.dataset.cle === (c && c.cle)); if (i > 0 && !scrollY) scrollTo({ top: i * accueil.pas, behavior: "instant" }); accueil.defiler(true); scene.anneau(accueil.geo, true); } }
  else if (premier) scene.installer(m.dataset.cle, emplacements()); else scene.page(m.dataset.cle, emplacements(), origine);
}

/* sans 3D : des pochettes fixes, en grille */
function plat() { racine.classList.remove("trois-d"); racine.classList.add("plat"); if (accueil) { accueil.finir(); accueil = null; } scene = null; }

/* ================================================================== le concert : on arrive devant la scène, l'accueil attend derrière */
let enConcert = racine.classList.contains("au-concert") ? 1 : 0;   /* 1 : devant la scène, 2 : le DJ monte et le disque s'ouvre, 0 : fini */
{
  const c = $(".concert"), derriere = [$(".evitement"), $(".barre"), $("main"), $(".pied")];
  if (c && enConcert) {
    const inerte = o => derriere.forEach(x => (x.inert = o)), champ = barreCouleur.content; inerte(true); barreCouleur.content = "#f28dbb";
    const finir = () => {
      if (!enConcert) return; enConcert = 0; c.remove(); inerte(false); racine.classList.remove("au-concert"); barreCouleur.content = champ; scrollTo({ top: 0, behavior: "instant" });
      removeEventListener("wheel", molette); removeEventListener("touchstart", pose); removeEventListener("touchmove", glisse); removeEventListener("keydown", touche);
      if (scene && accueil && !calme()) scene.rot = scene.rotCible - 1.9;   /* l'anneau de pochettes arrive en tournant */
      if (scene) { scene.pause = false; scene.reveiller(); } const m = $("main"); m.classList.add("arrive"); setTimeout(() => m.classList.remove("arrive"), 1600); m.focus({ preventScroll: true }); relancer();
    };
    const commencer = async geste => {
      if (enConcert !== 1) return; enConcert = 2; if (navigator.userActivation?.hasBeenActive ?? !geste) jouerVideo(musique.infos);   /* le concert commence en musique (un simple défilement n'autorise pas le son) */
      if (calme()) return finir();
      if (scene) { scene.pause = false; scene.reveiller(); } c.classList.add("joue"); await attendre(1350); c.classList.add("ouvre"); await attendre(720); finir();
    };
    /* faire défiler, glisser ou appuyer sur une flèche commence aussi le concert */
    let y0 = 0; const molette = e => { if (e.deltaY > 0 && !e.ctrlKey) commencer(true); }, pose = e => (y0 = e.touches[0].clientY), glisse = e => { if (e.touches.length === 1 && y0 - e.touches[0].clientY > 40) commencer(true); };
    const touche = e => { if (["ArrowDown", "ArrowRight", "PageDown", "Escape"].includes(e.key)) { e.preventDefault(); commencer(); } };
    addEventListener("wheel", molette, { passive: true }); addEventListener("touchstart", pose, { passive: true }); addEventListener("touchmove", glisse, { passive: true }); addEventListener("keydown", touche);
    $(".concert-bouton", c).addEventListener("click", e => { e.preventDefault(); commencer(); });
  }
}

/* les titres attendent leur police (sinon les largeurs mesurées seraient fausses) */
const polices = Promise.race([Promise.all([document.fonts.load("900 100px Anybody", "Valentin é"), document.fonts.load("400 18px Atkinson")]).catch(() => {}), attendre(2500)]);
polices.then(async () => {
  installer(null, true); racine.classList.add("pret"); if (history.state?.y || location.hash) placerPage(location, history.state?.y); teinterBarre(); if (document.readyState === "complete") preparerVideo(); else addEventListener("load", () => setTimeout(preparerVideo, 150), { once: true });
  if (new URLSearchParams(location.search).has("sans3d")) { plat(); return; }
  try {
    const { default: Scene } = await import(document.querySelector("script[data-scene]").dataset.scene);
    scene = new Scene({ calme: calme(), base: BASE.href, ordre: ["presentation", "realisations", "ia", "apprentissage", "parcours", "passions", "contact"] });
    scene.lireSon = s => { if (!musique.anime()) return false; s.set(musique.bandes); return true; };
    mouvement.addEventListener("change", () => { if (!scene) return; scene.calme = calme(); scene.reveiller(); });
    racine.classList.add("trois-d"); const m = $("main");
    if (accueil) { accueil.placer(); accueil.defiler(true); scene.anneau(accueil.geo); } else { scene.installer(m.dataset.cle, emplacements()); }
    setTimeout(() => { if (!scene) return; scene.prechauffer(); if (enConcert) setTimeout(() => { if (scene && enConcert === 1) scene.pause = true; }, 900); }, enConcert ? 600 : 1800); scene.surPerte = plat; window.__scene = scene;
  } catch (e) { console.warn("Scène 3D indisponible, pochettes fixes à la place.", e); scene = null; plat(); }
});
