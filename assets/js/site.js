/* Portfolio Valentin Boubil. Le site reste lisible sans JavaScript.
   Avec JavaScript, on change de page sans recharger : seul <main> change. La platine reste en place
   et change seulement de disque ; la musique continue, ou enchaîne sur le morceau de la page. */
(function () {
  "use strict";

  var calme = window.matchMedia("(prefers-reduced-motion: reduce)");
  var racine = document.documentElement;
  var attendre = function (ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); };
  var duree = function (ms) { return calme.matches ? 0 : ms; };
  var deux = function (n) { return (n < 10 ? "0" : "") + n; };

  /* ---------- Faire tourner le disque : lentement pendant la musique, « scratch » au doigt ---------- */
  var tourner = function (svg, rond, prise, cx, cy, largeur, actif) {
    var angle = 0, vitesse = 0, croisiere = 0.045, dernier = 0, anim = null;
    var tire = false, depart = 0, angleDepart = 0, precedent = 0, tPrec = 0;
    var angleSouris = function (e) {
      var b = svg.getBoundingClientRect(), k = b.width / largeur;
      return Math.atan2(e.clientY - (b.top + cy * k), e.clientX - (b.left + cx * k)) * 180 / Math.PI;
    };
    var dessiner = function () { rond.setAttribute("transform", "rotate(" + angle.toFixed(2) + " " + cx + " " + cy + ")"); };
    var boucle = function (t) {
      var dt = dernier ? Math.min(t - dernier, 50) : 16;
      dernier = t;
      if (!tire) {
        var cible = (actif() && !calme.matches) ? croisiere : 0;
        vitesse += (cible - vitesse) * 0.03;
        angle += vitesse * dt;
        dessiner();
        if (!cible && Math.abs(vitesse) < 0.0005) { anim = null; return; }   /* à l'arrêt : plus rien à dessiner */
      }
      anim = requestAnimationFrame(boucle);
    };
    var reveiller = function () { if (!anim && !document.hidden) { dernier = 0; anim = requestAnimationFrame(boucle); } };
    prise.addEventListener("pointerdown", function (e) {
      tire = true; depart = angleSouris(e); angleDepart = angle;
      precedent = angle; tPrec = performance.now();
      prise.setPointerCapture(e.pointerId);
      reveiller();
    });
    prise.addEventListener("pointermove", function (e) {
      if (!tire) return;
      var d = angleSouris(e) - depart;
      if (d > 180) d -= 360; else if (d < -180) d += 360;
      angle = angleDepart + d;
      var t = performance.now();
      if (t > tPrec) vitesse = (angle - precedent) / (t - tPrec);
      precedent = angle; tPrec = t;
      if (Math.abs(d) > 120) { depart = angleSouris(e); angleDepart = angle; }
      dessiner();
    });
    var lacher = function () { tire = false; vitesse = Math.max(-1.5, Math.min(1.5, vitesse)); reveiller(); };
    prise.addEventListener("pointerup", lacher);
    prise.addEventListener("pointercancel", lacher);
    document.addEventListener("visibilitychange", function () {
      if (document.hidden && anim) { cancelAnimationFrame(anim); anim = null; } else reveiller();
    });
    return reveiller;
  };

  /* ---------- La platine : une seule pour tout le site ---------- */
  var lecteur = document.querySelector(".lecteur");
  var lp = lecteur.querySelector(".lecteur-platine");
  var deck = lecteur.querySelector(".deck");
  var touche = lecteur.querySelector(".deck-lecture");
  var panneau = lecteur.querySelector(".lecteur-video");
  var ecran = lecteur.querySelector(".lecteur-ecran");
  var legendeVideo = lecteur.querySelector(".lecteur-titre");
  var etiquette = deck.querySelector(".deck-titre");
  var sousTitre = deck.querySelector(".deck-sous");

  var CHAMPS = ["cle", "titre", "etiquette", "sous", "v1", "v2", "v3", "v4", "bras", "yt", "morceau", "artiste", "chaine"];
  var lire = function (el) { var d = {}; CHAMPS.forEach(function (k) { d[k] = el.dataset[k] || ""; }); return d; };
  var meme = function (a, b) { return !!(a && b && a.cle === b.cle && a.etiquette === b.etiquette); };

  var surPlatine = null;   /* le disque posé sur la platine */
  var musique = null;      /* le disque qu'on écoute (null : silence) */
  var disquePage = null;   /* le disque de la page affichée */

  var reveiller = tourner(deck, deck.querySelector(".deck-rond"), deck.querySelector(".deck-vinyle"), 190, 200, 440,
    function () { return !!musique; });

  var majCommandes = function () {
    var joue = !!musique;
    touche.setAttribute("aria-pressed", String(joue));
    touche.hidden = !joue && !(surPlatine && surPlatine.yt) && !document.querySelector("main .bac");
    lecteur.classList.toggle("joue", joue);
    deck.classList.toggle("joue", joue);
    racine.classList.toggle("musique", joue);
    document.querySelectorAll("main .ecoute").forEach(function (bloc) {
      var b = bloc.querySelector(".ecoute-bouton");
      if (b) b.setAttribute("aria-pressed", String(joue && musique.yt === bloc.dataset.yt));
    });
    if (joue) reveiller();
  };

  /* l'ancienne étiquette s'efface pendant que la nouvelle apparaît, au même endroit : un fondu enchaîné */
  var fondreEtiquette = function () {
    [etiquette, sousTitre].forEach(function (t) {
      var ancien = t.cloneNode(true);
      ancien.classList.add("deck-ancien");
      ancien.setAttribute("aria-hidden", "true");
      t.after(ancien);
      setTimeout(function () { ancien.remove(); }, 700);
    });
  };
  var dessinerDisque = function (d, fondu) {
    if (fondu && etiquette.textContent !== d.etiquette) fondreEtiquette();
    ["v1", "v2", "v3", "v4"].forEach(function (k) { deck.style.setProperty("--" + k, d[k]); });
    deck.style.setProperty("--bras", d.bras + "deg");
    deck.setAttribute("data-cle", d.cle);
    etiquette.textContent = d.etiquette;
    sousTitre.textContent = d.sous;
    deck.setAttribute("aria-label", "Tourne-disque : le disque « " + d.titre + " »");
    surPlatine = d;
    majCommandes();
  };

  /* Changer de disque : le vinyle reste sur la platine (et continue de tourner si la musique joue) ;
     seules ses couleurs passent d'un disque à l'autre, en fondu, et l'étiquette s'échange en douceur. */
  var echange = 0;
  var poser = function (d, anime) {
    if (meme(d, surPlatine)) return;
    var n = ++echange;
    if (!anime || calme.matches || !surPlatine) {
      deck.classList.remove("fondu");
      dessinerDisque(d);
      return;
    }
    deck.classList.add("fondu");
    dessinerDisque(d, true);
    setTimeout(function () { if (n === echange) deck.classList.remove("fondu"); }, 700);
  };

  /* La vidéo YouTube n'est chargée qu'au clic : rien n'est envoyé à YouTube avant.
     Un seul lecteur pour tout le site : on lui change de morceau au lieu de le recréer,
     ce qui évite un nouveau chargement (et le bandeau de YouTube) à chaque disque. */
  var lecteurYT = null, ytPret = false, ytAttente = null, apiDemandee = false;
  var legende = function (d) {
    var b = document.createElement("b"); b.textContent = d.morceau;
    var s = document.createElement("small"); s.textContent = "Instrumentale · vidéo YouTube de " + d.chaine;
    legendeVideo.replaceChildren(b, " · " + d.artiste, s);
  };
  var iframeSimple = function (d) {   /* si l'API de YouTube ne répond pas : une simple vidéo intégrée */
    lecteurYT = null;
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(d.yt) + "?autoplay=1&rel=0&playsinline=1&iv_load_policy=3";
    f.title = "Lecteur YouTube : " + d.morceau + " (instrumentale), " + d.artiste;
    f.allow = "autoplay; encrypted-media; picture-in-picture";
    f.referrerPolicy = "strict-origin-when-cross-origin";
    ecran.replaceChildren(f);
  };
  /* Garde-fou : si YouTube reste bloqué sur son chargement, on relance la lecture, puis on recrée le lecteur. */
  var garde = 0;
  var etat = function () { try { return lecteurYT.getPlayerState(); } catch (err) { return -9; } };
  var surveiller = function () {
    clearTimeout(garde);
    garde = setTimeout(function () {
      if (!musique || !lecteurYT || !ytPret || etat() === 1 || etat() === 2) return;
      try { lecteurYT.playVideo(); } catch (err) { /* lecteur indisponible */ }
      garde = setTimeout(function () {
        if (!musique || !lecteurYT || etat() === 1 || etat() === 2) return;
        try { lecteurYT.destroy(); } catch (err) { /* déjà détruit */ }
        lecteurYT = null; ytPret = false; ytAttente = musique;
        creerLecteur();
      }, 3000);
    }, 4000);
  };
  var creerLecteur = function () {
    var d = ytAttente, cible = document.createElement("div");
    ecran.replaceChildren(cible);
    lecteurYT = new window.YT.Player(cible, {
      host: "https://www.youtube-nocookie.com", width: 200, height: 200, videoId: d.yt,
      playerVars: { autoplay: 1, rel: 0, playsinline: 1, iv_load_policy: 3 },
      events: {
        onReady: function (e) {
          ytPret = true;
          if (ytAttente && ytAttente.yt !== d.yt) e.target.loadVideoById(ytAttente.yt);
          else if (musique) e.target.playVideo();
          surveiller();
        },
        onError: function () { if (musique) iframeSimple(musique); }
      }
    });
    var f = lecteurYT.getIframe && lecteurYT.getIframe();
    if (f) f.title = "Lecteur YouTube des instrumentales du portfolio";
  };
  var jouer = function (d) {
    musique = d;
    ytAttente = d;
    legende(d);
    panneau.hidden = false;
    if (lecteurYT && ytPret) { lecteurYT.loadVideoById(d.yt); surveiller(); }
    else if (window.YT && window.YT.Player) { if (!lecteurYT) creerLecteur(); }
    else if (!apiDemandee) {
      apiDemandee = true;
      window.onYouTubeIframeAPIReady = function () { if (ytAttente) creerLecteur(); };
      var sc = document.createElement("script");
      sc.src = "https://www.youtube.com/iframe_api";
      sc.onerror = function () { if (musique) iframeSimple(musique); };
      document.head.appendChild(sc);
      setTimeout(function () { if (musique && !lecteurYT) iframeSimple(musique); }, 5000);
    } else if (!lecteurYT && musique) iframeSimple(d);
    majCommandes();
  };
  var couper = function () {
    musique = null;
    ytAttente = null;
    clearTimeout(garde);
    if (lecteurYT && ytPret) lecteurYT.pauseVideo(); else { ecran.replaceChildren(); lecteurYT = null; ytPret = false; }
    panneau.hidden = true;
    majCommandes();
    var revient = bac ? bac.disque() : disquePage;   /* le disque de la page (à l'accueil : celui de la pochette au centre) revient */
    if (revient && !meme(revient, surPlatine)) poser(revient, true);
  };
  var ecouter = function (d) { poser(d, true); jouer(d); };

  touche.addEventListener("click", function () {
    if (musique) { couper(); return; }
    if (surPlatine && surPlatine.yt) { jouer(surPlatine); return; }
    var centre = document.querySelector("main .bac .pochette.centre");   /* accueil : le disque de la pochette au centre */
    if (centre) ecouter(lire(centre));
  });
  lecteur.querySelector(".lecteur-arret").addEventListener("click", couper);
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".ecoute-bouton");
    if (!b) return;
    var bloc = b.closest(".ecoute");
    if (musique && musique.yt === bloc.dataset.yt) couper();
    else if (disquePage && disquePage.yt === bloc.dataset.yt) ecouter(disquePage);
  });

  /* Grande en haut de la page, à sa place dans l'en-tête ; mini lecteur dans le coin dès qu'on descend. */
  var place = null, mode = "";
  var placer = function (avant) {
    var r = place && place.offsetWidth ? place.getBoundingClientRect() : null;
    var grand = !!r;   /* la platine reste à sa place, en haut de la page : elle ne suit pas le défilement */
    if (grand) {
      lp.style.top = (r.top + window.scrollY) + "px";
      lp.style.left = (r.left + window.scrollX) + "px";
      lp.style.width = r.width + "px";
    } else {
      lp.style.top = lp.style.left = lp.style.width = "";
    }
    /* la pochette vidéo se pose sous la platine, à la même largeur qu'elle */
    var dessous = grand;
    lecteur.classList.toggle("sous-platine", dessous);
    if (dessous) {
      var h = r.width * 400 / 440;
      var hv = Math.max(200, Math.round((r.width - 21) * 9 / 16));
      panneau.style.top = (r.top + window.scrollY + h + 16) + "px";
      panneau.style.left = (r.left + window.scrollX) + "px";
      panneau.style.width = r.width + "px";
      ecran.style.height = hv + "px";
      racine.style.setProperty("--sous", (hv + 90) + "px");
    } else panneau.style.top = panneau.style.left = panneau.style.width = ecran.style.height = "";
    var nouveau = grand ? "grand" : "mini";
    if (nouveau !== mode) {
      lecteur.classList.toggle("mini", !grand);
      lecteur.classList.add("place");
      if (mode && !calme.matches) { lp.classList.remove("apparait"); void lp.offsetWidth; lp.classList.add("apparait"); }
      mode = nouveau;
      return;
    }
    if (!avant || !grand || calme.matches) return;
    /* d'une page à l'autre, la platine glisse jusqu'à sa nouvelle place */
    var apres = lp.getBoundingClientRect();
    var dx = avant.left - apres.left, dy = avant.top - apres.top, k = avant.width / apres.width;
    if (Math.abs(dx) < 1 && Math.abs(dy) < 1 && Math.abs(k - 1) < 0.01) return;
    lp.style.transition = "none";
    lp.style.transformOrigin = "0 0";
    lp.style.transform = "translate(" + dx + "px," + dy + "px) scale(" + k + ")";
    void lp.offsetWidth;
    lp.style.transition = "transform .65s cubic-bezier(.16, 1, .3, 1)";
    lp.style.transform = "";
    clearTimeout(lp.finGlisse);
    lp.finGlisse = setTimeout(function () { lp.style.transition = ""; lp.style.transformOrigin = ""; }, 700);
  };
  var prevu = false;
  var replacer = function () {
    if (prevu) return;
    prevu = true;
    requestAnimationFrame(function () { prevu = false; placer(null); });
  };
  window.addEventListener("scroll", replacer, { passive: true });
  window.addEventListener("resize", replacer);
  if ("ResizeObserver" in window) new ResizeObserver(replacer).observe(document.body);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(replacer);

  /* ---------- Changer de page sans recharger ---------- */
  var cache = {};
  var charger = function (url) {
    if (!cache[url]) {
      cache[url] = fetch(url, { credentials: "same-origin" }).then(function (r) { return r.text(); });
      cache[url].catch(function () { delete cache[url]; });
    }
    return cache[url];
  };
  var sansAncre = function (u) { return u.origin + u.pathname + u.search; };
  var adresse = function (a) {
    if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download")) return null;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin || !/(\.html|\/)$/.test(u.pathname)) return null;
    return u;
  };
  /* une fois la page affichée, les pages du menu se téléchargent en arrière-plan : changer de page devient instantané */
  var precharger = function () {
    document.querySelectorAll(".entete a[href]").forEach(function (a) {
      var u = adresse(a);
      if (u && u.pathname !== location.pathname) charger(sansAncre(u));
    });
  };
  window.addEventListener("load", function () {
    (window.requestIdleCallback || function (f) { setTimeout(f, 800); })(precharger);
  });
  ["pointerover", "focusin", "touchstart"].forEach(function (type) {
    document.addEventListener(type, function (e) {
      var u = adresse(e.target.closest && e.target.closest("a[href]"));
      if (u && u.pathname !== location.pathname) charger(sansAncre(u));   /* préchargée dès le survol */
    }, { passive: true });
  });

  var memoriser = function () {
    try { history.replaceState({ y: window.scrollY }, ""); } catch (err) { /* historique indisponible */ }
  };
  var jeton = 0, chemin = location.pathname, finEntree = 0;
  var naviguer = function (href, retour, y) {
    var n = ++jeton;
    var u = new URL(href, location.href);
    /* la page actuelle reste affichée pendant le téléchargement ; le fondu ne commence qu'une fois la suivante prête */
    charger(sansAncre(u)).then(function (texte) {
      if (n !== jeton) return null;
      racine.classList.add("nav-sort");
      return attendre(duree(110)).then(function () { return [texte]; });
    }).then(function (res) {
      if (!res) return;
      if (n !== jeton) return;
      var doc = new DOMParser().parseFromString(res[0], "text/html");
      var neuf = doc.querySelector("main#contenu");
      if (!neuf) throw new Error("page sans contenu");
      var avant = mode === "grand" ? lp.getBoundingClientRect() : null;
      if (!retour) { memoriser(); history.pushState({ y: 0 }, "", u.href); }   /* avant l'insertion : les liens relatifs suivent */
      document.title = doc.title;
      var d1 = doc.querySelector('meta[name="description"]'), d2 = document.querySelector('meta[name="description"]');
      if (d1 && d2) d2.setAttribute("content", d1.getAttribute("content"));
      document.body.className = doc.body.className;
      [".entete", ".pied"].forEach(function (sel) {
        var ici = document.querySelector(sel), la = doc.querySelector(sel);
        if (ici && la) ici.replaceWith(document.adoptNode(la));
      });
      document.querySelector("main#contenu").replaceWith(document.adoptNode(neuf));
      chemin = location.pathname;
      var ancre = u.hash && document.getElementById(decodeURIComponent(u.hash.slice(1)));
      if (retour && typeof y === "number") window.scrollTo({ top: y, left: 0, behavior: "instant" });
      else if (ancre) ancre.scrollIntoView();
      else window.scrollTo({ top: 0, left: 0, behavior: "instant" });
      racine.classList.remove("nav-sort");
      if (!calme.matches) {
        racine.classList.add("nav-entre");
        clearTimeout(finEntree);
        finEntree = setTimeout(function () { racine.classList.remove("nav-entre"); }, 500);
      }
      if (!retour) {
        var h1 = neuf.querySelector("h1");
        if (h1) { h1.setAttribute("tabindex", "-1"); h1.focus({ preventScroll: true }); }
      }
      initPage(avant, false);
    }).catch(function () { if (n === jeton) location.href = u.href; });
  };

  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest("a[href]");
    var u = adresse(a);
    if (!u) return;
    if (u.pathname === location.pathname && u.search === location.search) {
      if (u.hash) return;                                   /* ancre de la page : le navigateur s'en charge */
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: calme.matches ? "auto" : "smooth" });
      return;
    }
    e.preventDefault();
    naviguer(u.href, false);
  });
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  memoriser();
  window.addEventListener("popstate", function (e) {
    if (location.pathname === chemin) return;
    naviguer(location.href, true, e.state && e.state.y);
  });
  var memo = 0;
  window.addEventListener("scroll", function () { clearTimeout(memo); memo = setTimeout(memoriser, 300); }, { passive: true });

  /* ---------- Éléments communs ---------- */
  /* menu mobile : se referme avec Échap */
  document.addEventListener("keydown", function (e) {
    var menu = document.querySelector(".menu[open]");
    if (e.key === "Escape" && menu) { menu.removeAttribute("open"); menu.querySelector("summary").focus(); }
  });
  document.addEventListener("click", function (e) {
    var menu = e.target.closest && e.target.closest(".menu[open]");
    if (menu && e.target.closest("a")) menu.removeAttribute("open");
  });

  /* copier l'adresse e-mail */
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-copier]");
    if (!b) return;
    var statut = document.querySelector(".contact-statut");
    var fini = function (msg) { if (statut) statut.textContent = msg; };
    if (navigator.clipboard) {
      navigator.clipboard.writeText(b.dataset.copier).then(
        function () { fini("Adresse copiée dans le presse-papiers."); },
        function () { fini("Copie impossible : sélectionnez l'adresse ci-dessus."); });
    } else fini("Copie impossible : sélectionnez l'adresse ci-dessus.");
  });

  /* visionneuse des preuves */
  var dlg = null;
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a.zoom");
    if (!a || typeof HTMLDialogElement !== "function") return;
    e.preventDefault();
    if (!dlg) {
      dlg = document.createElement("dialog");
      dlg.className = "visionneuse";
      dlg.setAttribute("aria-label", "Image agrandie");
      dlg.innerHTML = '<button type="button">Fermer</button><img alt=""><p></p>';
      document.body.appendChild(dlg);
      dlg.querySelector("button").addEventListener("click", function () { dlg.close(); });
      dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });
    }
    var source = a.querySelector("img");
    var img = dlg.querySelector("img");
    img.src = a.href;
    img.alt = source ? source.alt : "";
    var cap = a.closest("figure") && a.closest("figure").querySelector("figcaption");
    dlg.querySelector("p").textContent = cap ? cap.textContent : "";
    dlg.showModal();
  }, true);

  /* ---------- Réalisations : les filtres ---------- */
  var initFiltres = function (main) {
    var filtres = main.querySelector(".filtres");
    if (!filtres) return;
    var boutons = filtres.querySelectorAll("button");
    var lignes = main.querySelectorAll(".groupes .ligne");
    var groupes = main.querySelectorAll(".groupes .groupe");
    var vide = main.querySelector(".filtre-vide");
    var filtrer = function (filtre) {
      boutons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filtre === filtre)); });
      var vus = 0;
      lignes.forEach(function (li) {
        var ok = filtre === "tout" || (filtre === "encours" ? li.dataset.encours === "true" : li.dataset.cat === filtre);
        li.hidden = !ok;
        if (ok) vus++;
      });
      groupes.forEach(function (g) { g.hidden = !g.querySelector(".ligne:not([hidden])"); });
      if (vide) vide.hidden = vus > 0;
    };
    filtres.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      filtrer(b.dataset.filtre);
      history.replaceState(history.state, "", b.dataset.filtre === "tout" ? location.pathname : "#" + b.dataset.filtre);
    });
    var depart = location.hash.slice(1);
    if (depart && filtres.querySelector('[data-filtre="' + depart + '"]')) filtrer(depart);
  };

  /* ---------- Parcours : survoler une piste y pose le bras de la platine ---------- */
  var initTracklist = function (main) {
    var liste = main.querySelector(".tracklist");
    if (!liste) return;
    var ici = liste.querySelector(".piste-ici");
    var viser = function (li) {
      var cible = li || ici;
      liste.querySelectorAll("li").forEach(function (p) { p.classList.toggle("actif", p === cible); });
      deck.querySelectorAll(".bande").forEach(function (b) { b.classList.toggle("actif", !!cible && b.dataset.piste === cible.dataset.piste); });
      if (li && surPlatine && surPlatine.cle === "parcours") {
        deck.style.setProperty("--vise", li.dataset.angle + "deg");
        deck.classList.add("vise");
      } else deck.classList.remove("vise");
    };
    liste.addEventListener("pointerover", function (e) { var li = e.target.closest("li"); if (li) viser(li); });
    liste.addEventListener("focusin", function (e) { var li = e.target.closest("li"); if (li) viser(li); });
    liste.addEventListener("pointerleave", function () { viser(null); });
    liste.addEventListener("focusout", function (e) { if (!liste.contains(e.relatedTarget)) viser(null); });
    viser(null);
  };

  /* ---------- Accueil : le bac de pochettes ---------- */
  var bac = null;
  var couleurNavigateur = function (c) {
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", c);
  };
  var suivreMusique = 0;
  var initBac = function (main, premier) {
    var el = main.querySelector(".bac");
    if (!el) { bac = null; couleurNavigateur("#0c0c0d"); return; }
    var liste = el.querySelector(".bac-liste");
    var items = Array.prototype.slice.call(liste.children);
    var liens = items.map(function (li) { return li.querySelector(".pochette-lien"); });
    var n = items.length;
    var compteur = el.querySelector(".bac-compteur"), desc = el.querySelector(".bac-desc");
    var prec = el.querySelector(".bac-prec"), suiv = el.querySelector(".bac-suiv");
    var courant = 0, anime = !premier;
    var boucle = function (i) { return ((Math.round(i) % n) + n) % n; };
    var rendre = function (p) {   /* en boucle : chaque pochette prend le plus court chemin vers le centre */
      items.forEach(function (li, i) {
        var d = ((i - p) % n + n) % n;
        if (d >= n / 2) d -= n;
        var ad = Math.abs(d);
        li.style.setProperty("--d", d.toFixed(3));
        li.style.setProperty("--ad", ad.toFixed(3));
        li.style.zIndex = String(100 - Math.round(ad * 10));
      });
    };
    var aller = function (i) {
      courant = boucle(i);
      rendre(courant);
      items.forEach(function (li, k) {
        li.classList.toggle("centre", k === courant);
        liens[k].tabIndex = k === courant ? 0 : -1;
      });
      var li = items[courant];
      compteur.textContent = deux(courant + 1) + " / " + deux(n);
      var b = document.createElement("b"); b.textContent = li.dataset.nom;
      desc.replaceChildren(b, " · " + li.dataset.desc);
      if (!musique) poser(lire(li), anime);   /* sans musique, le disque de la pochette au centre se pose sur la platine */
      else if (li.dataset.yt && li.dataset.yt !== musique.yt) {   /* avec musique, le morceau suit la pochette au centre */
        clearTimeout(suivreMusique);
        suivreMusique = setTimeout(function () { if (bac && musique) ecouter(lire(items[courant])); }, 650);
      }
      document.body.style.setProperty("--fond-scene", li.dataset.fond);
      document.body.style.setProperty("--encre-scene", li.dataset.encre);
      couleurNavigateur(li.dataset.fond);
      try { sessionStorage.setItem("bac", String(courant)); } catch (err) { /* stockage indisponible */ }
    };
    el.classList.add("bac-3d");
    var retenu = 0;
    try { retenu = parseInt(sessionStorage.getItem("bac"), 10) || 0; } catch (err) { /* stockage indisponible */ }
    if (premier && retenu) {           /* retour sur le site : la pochette laissée au centre, sans animation */
      racine.classList.add("sans-transition");
      aller(retenu);
      requestAnimationFrame(function () { requestAnimationFrame(function () { racine.classList.remove("sans-transition"); }); });
    } else aller(retenu);
    anime = true;

    prec.addEventListener("click", function () { aller(courant - 1); });
    suiv.addEventListener("click", function () { aller(courant + 1); });

    /* glisser au doigt ou à la souris */
    var id = null, x0 = 0, p0 = 0, bouge = false, vx = 0, xp = 0, tp = 0, centreAvant = -1;
    var pas = function () { return items[0].offsetWidth * 0.78 || 200; };
    liste.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      id = e.pointerId; x0 = xp = e.clientX; tp = performance.now(); p0 = courant; bouge = false; vx = 0;
      centreAvant = courant;
    });
    liste.addEventListener("pointermove", function (e) {
      if (e.pointerId !== id) return;
      var dx = e.clientX - x0;
      if (!bouge && Math.abs(dx) > 8) {
        bouge = true;
        el.classList.add("glisse");
        try { liste.setPointerCapture(id); } catch (err) { /* déjà relâché */ }
      }
      if (!bouge) return;
      var t = performance.now();
      if (t > tp) vx = (e.clientX - xp) / (t - tp);
      xp = e.clientX; tp = t;
      rendre(p0 - dx / pas());
    });
    var lacher = function (e) {
      if (e.pointerId !== id) return;
      id = null;
      if (!bouge) return;
      el.classList.remove("glisse");
      aller(Math.round(p0 - (e.clientX - x0) / pas() - vx * 180 / pas()));
      setTimeout(function () { bouge = false; }, 0);
    };
    liste.addEventListener("pointerup", lacher);
    liste.addEventListener("pointercancel", lacher);
    liste.addEventListener("dragstart", function (e) { e.preventDefault(); });
    liste.addEventListener("mousedown", function (e) { e.preventDefault(); });   /* pas de focus ni de sélection au clic */
    liste.addEventListener("click", function (e) {
      var a = e.target.closest(".pochette-lien");
      if (!a) return;
      var i = liens.indexOf(a), avant = centreAvant;
      centreAvant = -1;
      if (bouge) { e.preventDefault(); return; }
      if (avant !== -1 && i !== avant) { e.preventDefault(); aller(i); }   /* pochette de côté : on l'amène au centre */
    });
    liste.addEventListener("focusin", function (e) {
      var i = liens.indexOf(e.target);
      if (i !== -1 && i !== courant) aller(i);
    });

    /* molette ou pavé tactile, de gauche à droite */
    var cumul = 0, verrou = 0;
    liste.addEventListener("wheel", function (e) {
      if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
      e.preventDefault();
      cumul += e.deltaX;
      var t = performance.now();
      if (Math.abs(cumul) > 40 && t > verrou) { aller(courant + (cumul > 0 ? 1 : -1)); cumul = 0; verrou = t + 380; }
    }, { passive: false });

    bac = {
      el: el,
      aller: function (i, focus) {
        aller(i);
        if (focus) liens[courant].focus({ preventScroll: true });
      },
      courant: function () { return courant; },
      disque: function () { return lire(items[courant]); },
      n: n
    };
  };
  /* les flèches du clavier feuillettent le bac (sauf dans un champ ou un autre contrôle) */
  document.addEventListener("keydown", function (e) {
    if (!bac || e.altKey || e.ctrlKey || e.metaKey) return;
    var actif = document.activeElement;
    var dansBac = bac.el.contains(actif);
    if (!dansBac && actif && actif !== document.body && !actif.matches("h1")) return;
    var cible = { ArrowLeft: bac.courant() - 1, ArrowRight: bac.courant() + 1, Home: 0, End: bac.n - 1 }[e.key];
    if (cible === undefined || (!dansBac && (e.key === "Home" || e.key === "End"))) return;
    e.preventDefault();
    bac.aller(cible, dansBac && actif.classList.contains("pochette-lien"));
  });

  /* ---------- À chaque page ---------- */
  var initPage = function (avant, premier) {
    var main = document.querySelector("main#contenu");
    disquePage = lire(main);
    place = main.querySelector(".place-platine");
    deck.classList.remove("vise");
    var accueil = !!main.querySelector(".bac");   /* à l'accueil, c'est la pochette au centre qui choisit le disque */
    if (musique) {
      if (!accueil && disquePage.yt && disquePage.yt !== musique.yt) ecouter(disquePage);   /* enchaîne sur le morceau de la page */
    } else if (!accueil) poser(disquePage, !premier);
    initFiltres(main);
    initTracklist(main);
    initBac(main, premier);
    majCommandes();
    placer(avant);
  };
  initPage(null, true);
})();
