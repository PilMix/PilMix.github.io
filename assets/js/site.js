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
    /* à l'accueil : les deux boutons du concert disent si la musique joue */
    var concert = document.querySelector("[data-concert]"), lire1 = document.querySelector(".bac-lire");
    if (concert) {
      concert.classList.toggle("en-lecture", joue);
      concert.querySelector("span").textContent = joue ? "Arrêter la musique" : "Lancer le concert";
    }
    if (lire1) {
      lire1.classList.toggle("en-lecture", joue);
      lire1.setAttribute("aria-label", joue ? "Arrêter la musique" : "Écouter le morceau de cette pochette");
    }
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
  /* Vidéo d'une réalisation (trailer) : l'affiche laisse place au lecteur YouTube au clic, et la platine se tait.
     Si on relance la platine, l'affiche revient : jamais deux sons à la fois. */
  var film = null;
  var fermerFilm = function () {
    if (film) film.cadre.replaceChildren(film.affiche);
    film = null;
  };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".film-lien");
    if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    if (musique) couper();
    fermerFilm();
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(a.dataset.yt) + "?autoplay=1&rel=0&playsinline=1";
    f.title = "Vidéo YouTube : " + a.dataset.titre;
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin";
    film = { cadre: a.parentNode, affiche: a };
    film.cadre.replaceChildren(f);
    f.focus();
  });
  var jouer = function (d) {
    fermerFilm();
    if (spectacle) spectacle.arreter();   /* jamais deux musiques à la fois */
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
    if (bac) ecouter(bac.disque());   /* accueil : le disque de la pochette au centre */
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

  /* ---------- Le concert : une boucle originale en sept pistes, une par pad ----------
     Les sept fichiers de assets/son partent ensemble et tournent en boucle ; un pad ne fait qu'ouvrir ou fermer
     le volume de sa piste, tout reste donc calé. Composition : outils/morceau.py. */
  var MESURE = 4 * 60 / 140, BOUCLE = 16 * MESURE, MARGE = .5, VOLUME = 1.3;
  var sonCharge = null;                                       /* les pistes décodées, gardées pour la prochaine fois */
  var ouvrirSon = function (pistes, version) {
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    var ctx = new AC(), filtre = ctx.createBiquadFilter(), sortie = ctx.createGain(), mesureur = ctx.createAnalyser();
    filtre.type = "lowpass"; filtre.frequency.value = 20000;
    sortie.gain.value = VOLUME;
    mesureur.fftSize = 1024; mesureur.smoothingTimeConstant = .72;
    filtre.connect(sortie); sortie.connect(mesureur); mesureur.connect(ctx.destination);
    if (ctx.state === "suspended") ctx.resume();
    var volumes = [], debut = 0, ferme = false, bruit = null;
    if (!sonCharge) {
      sonCharge = Promise.all(pistes.map(function (n) {
        return fetch("assets/son/concert-" + n + ".mp3?v=" + version).then(function (rep) {
          if (!rep.ok) throw new Error("piste absente");
          return rep.arrayBuffer();
        }).then(function (o) { return new Promise(function (ok, non) { ctx.decodeAudioData(o, ok, non); }); });
      }));
      sonCharge.catch(function () { sonCharge = null; });
    }
    var pret = sonCharge.then(function (tampons) {
      if (ferme) return false;
      debut = ctx.currentTime + .06;
      tampons.forEach(function (t, i) {
        var src = ctx.createBufferSource(), g = ctx.createGain();
        src.buffer = t; src.loop = true; src.loopStart = MARGE; src.loopEnd = MARGE + BOUCLE;
        g.gain.value = 0;
        src.connect(g); g.connect(filtre);
        src.start(debut, MARGE);
        volumes[i] = g.gain;
      });
      return true;
    });
    pret.catch(function () {});   /* l'échec est annoncé au moment où l'écran s'allume */
    return {
      pret: pret,
      mesureur: mesureur,
      regler: function (niveaux) {
        volumes.forEach(function (v, i) { v.setTargetAtTime(niveaux[i], ctx.currentTime, .012); });
      },
      /* la montée : le son se referme et un souffle grandit jusqu'à la prochaine mesure. Renvoie l'attente en ms. */
      monter: function () {
        var t = ctx.currentTime, fin = debut + Math.ceil((t - debut) / MESURE + .55) * MESURE;
        filtre.frequency.cancelScheduledValues(t);
        filtre.frequency.setValueAtTime(9000, t);
        filtre.frequency.exponentialRampToValueAtTime(240, fin - .03);
        filtre.frequency.setValueAtTime(20000, fin);
        var n = Math.ceil((fin - t) * ctx.sampleRate), tampon = ctx.createBuffer(1, n, ctx.sampleRate), c = tampon.getChannelData(0);
        for (var i = 0; i < n; i++) c[i] = Math.random() * 2 - 1;
        var src = ctx.createBufferSource(), bande = ctx.createBiquadFilter(), g = ctx.createGain();
        src.buffer = tampon; bande.type = "bandpass"; bande.Q.value = 1.1;
        bande.frequency.setValueAtTime(400, t); bande.frequency.exponentialRampToValueAtTime(7000, fin);
        g.gain.setValueAtTime(.0008, t); g.gain.exponentialRampToValueAtTime(.09, fin - .04); g.gain.linearRampToValueAtTime(0, fin);
        src.connect(bande); bande.connect(g); g.connect(sortie);
        src.start(t);
        bruit = g;
        return (fin - t) * 1000;
      },
      annuler: function () {
        var t = ctx.currentTime;
        filtre.frequency.cancelScheduledValues(t); filtre.frequency.setTargetAtTime(20000, t, .03);
        if (bruit) { bruit.gain.cancelScheduledValues(t); bruit.gain.setTargetAtTime(0, t, .03); bruit = null; }
      },
      fermer: function () {
        ferme = true;
        sortie.gain.setTargetAtTime(0, ctx.currentTime, .12);
        setTimeout(function () { ctx.close(); }, 700);
      }
    };
  };

  var initSpectacle = function (main, sur, items) {
    var q = function (s) { return main.querySelector(s); };
    var scene = q(".scene"), geant = q(".geant"), etatPads = q(".pads-etat"), confettis = q(".confettis"), lien = q(".geant-lien");
    var pads = Array.prototype.slice.call(main.querySelectorAll(".pad[data-piste]"));
    var barres = Array.prototype.slice.call(main.querySelectorAll(".barre"));
    var enScene = false, son = null, minuteurs = [], affichee = -1, finMontee = 0, finBras = 0, finAnime = 0, image = 0;
    var plusTard = function (f, ms) { minuteurs.push(setTimeout(f, calme.matches ? 0 : ms)); };
    var allumes = function () { return pads.filter(function (p) { return p.getAttribute("aria-pressed") === "true"; }).length; };
    var afficher = function (e) {
      ["--fort", "--onde", "--sur-fort"].forEach(function (v, k) { geant.style.setProperty(v, e.couleurs[k]); });
      q(".geant-art").replaceChildren(e.art);
      q(".geant-piste").textContent = e.piste;
      q(".geant-titre").textContent = e.titre;
      q(".geant-desc").textContent = e.desc;
      lien.firstElementChild.textContent = e.action;
      lien.setAttribute("href", e.href);
      geant.classList.remove("change"); void geant.offsetWidth; geant.classList.add("change");
    };
    var montrer = function (i) {
      var li = items[i], d = li.dataset;
      affichee = i;
      pads.forEach(function (p, k) { p.classList.toggle("vu", k === i); });
      afficher({
        couleurs: ["--fort", "--onde", "--sur-fort"].map(function (v) { return li.style.getPropertyValue(v); }),
        art: li.querySelector(".pochette-art").cloneNode(true), piste: "Piste " + (i + 1) + " · " + pads[i].dataset.son,
        titre: d.nom, desc: d.desc, action: d.action, href: li.querySelector("a").getAttribute("href")
      });
    };
    var montrerFinal = function () {
      var art = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      art.setAttribute("viewBox", "0 0 100 100");
      art.innerHTML = '<rect width="100" height="100" fill="#1f0d29"/>' + pads.map(function (p, i) {
        var h = [38, 56, 30, 70, 48, 62, 34][i];
        return '<rect x="' + (11 + i * 11.6) + '" y="' + (50 - h / 2) + '" width="8" height="' + h + '" rx="2" fill="' + p.style.getPropertyValue("--pad") + '"/>';
      }).join("");
      affichee = -1;
      pads.forEach(function (p) { p.classList.remove("vu"); });
      afficher({ couleurs: ["#ff5f45", "#ff7c4e", "#1f0d29"], art: art, piste: "Final · 7 pistes sur 7", titre: "Le morceau est complet",
        desc: "Une boucle originale, générée par du code Python écrit avec l'IA.", action: "Voir la méthode IA", href: "ia.html" });
    };
    var regler = function () {
      var n = allumes();
      etatPads.textContent = n === 7 ? "7 pistes sur 7 : ça monte…" : n + (n > 1 ? " pistes" : " piste") + " sur 7. Allumez les sept pour le final.";
      if (son) son.regler(pads.map(function (p) {
        return p.getAttribute("aria-pressed") !== "true" ? 0 : 1 + (p.dataset.seul - 1) * (7 - n) / 6;   /* seule, une piste est un peu montée ; à sept, le mix est celui d'origine */
      }));
    };
    var lancerConfettis = function () {
      if (calme.matches) return;
      var couleurs = pads.map(function (p) { return p.style.getPropertyValue("--pad"); }), h = "";
      for (var i = 0, n = window.innerWidth < 600 ? 22 : 44; i < n; i++) {
        h += '<i style="left:' + (Math.random() * 100).toFixed(1) + "%;background:" + couleurs[i % 7] + ";--t:" + (2.2 + Math.random() * 1.8).toFixed(2) + "s;--d:" +
          (Math.random() * .7).toFixed(2) + "s;--x:" + (Math.random() * 160 - 80).toFixed(0) + "px;--r:" + (Math.random() * 1400 - 700).toFixed(0) + 'deg"></i>';
      }
      confettis.innerHTML = h;
      plusTard(function () { confettis.replaceChildren(); }, 5000);
    };
    var annulerFinal = function () {
      clearTimeout(finMontee); finMontee = 0;
      if (scene.classList.contains("monte") && son) son.annuler();
      scene.classList.remove("monte", "final");
    };
    var preparerFinal = function () {
      scene.classList.add("monte", "leve");
      clearTimeout(finBras);
      finMontee = setTimeout(function () {
        finMontee = 0;
        scene.classList.remove("monte");
        scene.classList.add("final");
        montrerFinal();
        etatPads.textContent = "7 pistes sur 7 : le morceau est complet.";
        lancerConfettis();
      }, son && scene.classList.contains("bat") ? son.monter() : 900);
    };
    /* un pad éteint s'allume et montre sa page ; un pad allumé la remontre ; touché une fois de plus, il s'éteint */
    var toucher = function (i) {
      if (!enScene || !scene.classList.contains("lumieres")) return;
      var p = pads[i], allume = p.getAttribute("aria-pressed") === "true";
      if (allume && affichee !== i) { montrer(i); return; }
      p.setAttribute("aria-pressed", String(!allume));
      annulerFinal();
      if (!allume) montrer(i);
      regler();
      scene.classList.add("leve");
      clearTimeout(finBras);
      if (!allume && allumes() === 7) preparerFinal();
      else finBras = setTimeout(function () { scene.classList.remove("leve"); }, 620);
    };
    /* les six barres de la platine suivent le vrai son */
    var bandes = [2, 4, 8, 18, 48, 130, 340], niveaux = null;
    var suivreSon = function () {
      if (!enScene || !son) return;
      niveaux = niveaux || new Uint8Array(son.mesureur.frequencyBinCount);
      son.mesureur.getByteFrequencyData(niveaux);
      barres.forEach(function (b, k) {
        var m = 0;
        for (var j = bandes[k]; j < bandes[k + 1]; j++) m = Math.max(m, niveaux[j]);
        var v = "scaleY(" + (Math.max(1, Math.round(Math.pow(m / 255, 1.6) * 16)) / 16) + ")";   /* 16 crans, comme des diodes : on ne redessine que si un cran change */
        if (b.dataset.v !== v) { b.dataset.v = v; b.style.transform = v; }
      });
      image = requestAnimationFrame(suivreSon);
    };
    var arreter = function (garderFocus) {
      if (!enScene) return;
      enScene = false;
      scene.classList.add("anime"); void scene.offsetWidth;
      minuteurs.splice(0).forEach(clearTimeout);
      annulerFinal();
      clearTimeout(finBras);
      cancelAnimationFrame(image);
      clearTimeout(finAnime);
      if (son) { son.fermer(); son = null; }
      barres.forEach(function (b) { b.style.transform = ""; delete b.dataset.v; });
      confettis.replaceChildren();
      scene.classList.remove("en-concert", "extinction", "dj-la", "lumieres", "bat", "leve");
      finAnime = setTimeout(function () { scene.classList.remove("anime"); }, 1500);
      entete();
      if (garderFocus) q("[data-concert]").focus({ preventScroll: true });
    };
    var entete = function () { window.dispatchEvent(new Event("resize")); };   /* redessine l'en-tête aux couleurs du moment */
    var demarrer = function () {
      if (enScene) return;
      enScene = true;
      clearTimeout(finAnime);
      window.scrollTo({ top: 0, behavior: "instant" });
      pads.forEach(function (p) { p.setAttribute("aria-pressed", "false"); });
      try { son = ouvrirSon(pads.map(function (p) { return p.dataset.piste; }), q(".pads").dataset.version); } catch (err) { son = null; }
      var ici = son, rate = function () { if (enScene && son === ici) { etatPads.textContent = "Le son n'a pas pu être chargé, mais les pads montrent toujours les pages."; if (son) son.fermer(); son = null; } };
      montrer(0);
      etatPads.textContent = "Le son arrive…";
      scene.classList.add("anime"); void scene.offsetWidth;
      scene.classList.add("en-concert", "extinction");
      entete();
      finAnime = setTimeout(function () { scene.classList.remove("anime"); }, 2800);   /* entrée finie : les dessins agrandis redeviennent nets */
      plusTard(function () { scene.classList.add("dj-la"); }, 650);
      plusTard(function () { scene.classList.add("leve"); }, 1250);
      plusTard(function () {
        scene.classList.remove("extinction", "leve");
        scene.classList.add("lumieres");
        pads[0].setAttribute("aria-pressed", "true");
        pads[0].focus({ preventScroll: true });
        if (!son) { rate(); return; }
        ici.pret.then(function (ok) {
          if (!ok || !enScene || son !== ici) return;
          scene.classList.add("bat");
          regler();
          suivreSon();
        }).catch(rate);
      }, 1900);
    };
    pads.forEach(function (p, i) { sur(p, "click", function () { toucher(i); }); });
    sur(q(".pad-quitter"), "click", function () { arreter(true); });
    sur(document, "keydown", function (e) {     /* clavier : 1 à 7 pour les pads, Échap pour quitter */
      if (!enScene || e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
      var m = /^(?:Digit|Numpad)([1-7])$/.exec(e.code);
      if (m) { e.preventDefault(); toucher(m[1] - 1); }
      else if (e.key === "Escape" && !document.querySelector(".menu[open]")) arreter(true);
    });
    return { demarrer: demarrer, arreter: arreter, enScene: function () { return enScene; } };
  };

  /* ---------- Accueil : la scène du concert, puis le choix du vinyle au défilement ---------- */
  var bac = null, quitter = [], spectacle = null;
  var couleurNavigateur = function (c) {
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute("content", c);
  };
  var initConcert = function (main) {
    quitter.splice(0).forEach(function (f) { f(); });   /* on quitte la page précédente : ses écouteurs s'en vont */
    bac = null;
    spectacle = null;
    var concert = main.querySelector(".concert");
    if (!concert) { couleurNavigateur("#1f0d29"); return; }
    var sur = function (cible, type, f, opt) {
      cible.addEventListener(type, f, opt);
      quitter.push(function () { cible.removeEventListener(type, f, opt); });
    };
    var borner = function (x, a, b) { return Math.max(a, Math.min(b, x)); };
    var q = function (s) { return main.querySelector(s); };
    var plateau = q(".plateau"), scene = q(".scene"), nav = q(".bac"), liste = q(".bac-liste");
    var entete = document.querySelector(".entete");
    var items = Array.prototype.slice.call(liste.children);
    var liens = items.map(function (li) { return li.querySelector("a"); });
    var prec = q(".bac-prec"), suiv = q(".bac-suiv");
    var live = spectacle = initSpectacle(main, sur, items);
    quitter.push(function () { live.arreter(); });
    var pas = .55;                /* même valeur que la hauteur de .concert dans site.css */
    var courant = -1, ouvert = false, prevu = false, suivi = 0, focusVoulu = false;
    var couleur = function (li, v) { return li.style.getPropertyValue(v); };
    var hauteur = function () { return plateau.offsetHeight; };
    var aller = function (i) {
      i = borner(i, 0, items.length - 1);
      window.scrollTo({ top: concert.offsetTop + hauteur() * (1 + i * pas), behavior: calme.matches ? "instant" : "smooth" });
    };
    var choisir = function (i) {
      if (i === courant) return;
      courant = i;
      items.forEach(function (x, k) { x.classList.toggle("centre", k === i); });
      var li = items[i], d = li.dataset;
      ["--fort", "--onde", "--sur-fort"].forEach(function (v) { nav.style.setProperty(v, couleur(li, v)); });
      q(".bac-nom").textContent = d.nom;
      q(".bac-morceau").textContent = d.morceau + " · " + d.artiste;
      q(".bac-desc").textContent = d.desc;
      q(".bac-ouvrir span").textContent = d.action;
      q(".bac-ouvrir").setAttribute("href", liens[i].getAttribute("href"));
      prec.disabled = i === 0;
      suiv.disabled = i === items.length - 1;
      liens.forEach(function (a, k) { a.tabIndex = k === i ? 0 : -1; });
      if (!musique) poser(lire(li), false);
      clearTimeout(suivi);        /* avec musique, le morceau suit la pochette sur laquelle on s'arrête */
      suivi = setTimeout(function () { if (ouvert && musique && musique.yt !== d.yt) ecouter(lire(li)); }, 700);
    };
    var dessiner = function () {
      prevu = false;
      if (!concert.isConnected) return;   /* on a changé de page entre-temps */
      var y = (window.scrollY - concert.offsetTop) / hauteur();
      var p = borner(y / .92, 0, 1), o = borner((y - .5) / .5, 0, 1);
      if (calme.matches) p = o = y > .5 ? 1 : 0;
      if (y > .3 && live.enScene()) live.arreter();   /* on descend vers les pochettes : le concert s'arrête */
      ouvert = o > .98;
      scene.style.setProperty("--p", p.toFixed(4));
      nav.style.setProperty("--o", o.toFixed(4));
      nav.classList.toggle("ouvert", o > 0);
      scene.classList.toggle("partie", ouvert);
      scene.inert = o > .6;
      nav.inert = o < .6;
      var pos = borner((y - 1) / pas, 0, items.length - 1), proche = Math.round(pos);
      if (calme.matches) pos = proche;
      else { var f = pos - Math.floor(pos); pos = Math.floor(pos) + (f < .5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2); }   /* chaque pochette marque un temps au centre */
      items.forEach(function (li, i) {
        var d = i - pos, a = Math.abs(d), s = d < 0 ? -1 : 1;
        var x = s * (Math.min(a, 1) * 104 + Math.max(a - 1, 0) * 62);
        li.style.transform = "translate(" + x.toFixed(2) + "%," + (Math.min(a, 1) * 5).toFixed(2) + "%) rotate(" + (borner(d, -1, 1) * 7).toFixed(2) + "deg) scale(" + (1 - Math.min(a, 1) * .44).toFixed(4) + ")";
        li.style.zIndex = 50 - Math.round(a * 5);
        li.style.visibility = a > 3 ? "hidden" : "";
      });
      choisir(proche);
      var fini = window.scrollY > concert.offsetTop + concert.offsetHeight - hauteur() + 4;   /* les pochettes s'en vont : le menu prend son fond noir */
      entete.classList.toggle("pleine", fini);
      if (fini) entete.style.removeProperty("--encre-scene");
      else entete.style.setProperty("--encre-scene", o > .6 ? couleur(items[courant], "--sur-fort") : live.enScene() ? "#fff3d8" : "#1f0d29");
      couleurNavigateur(fini ? "#1f0d29" : o > .6 ? couleur(items[courant], "--fort") : live.enScene() ? "#5a2036" : "#ff5f45");
      if (ouvert && focusVoulu) { focusVoulu = false; liens[courant].focus({ preventScroll: true }); }
    };
    var demander = function () { if (!prevu) { prevu = true; requestAnimationFrame(dessiner); } };
    var basculer = function () { if (musique) couper(); else ecouter(lire(items[courant])); };
    sur(window, "scroll", demander, { passive: true });
    sur(window, "resize", demander);
    sur(q(".entree a"), "click", function (e) { e.preventDefault(); focusVoulu = true; aller(0); });
    sur(q("[data-concert]"), "click", function () { if (musique) couper(); else live.demarrer(); });
    sur(q(".bac-lire"), "click", basculer);
    sur(prec, "click", function () { aller(courant - 1); });
    sur(suiv, "click", function () { aller(courant + 1); });
    sur(liste, "click", function (e) {        /* une pochette de côté vient au centre, celle du centre s'ouvre */
      var i = items.indexOf(e.target.closest(".bac-item"));
      if (i !== -1 && i !== courant) { e.preventDefault(); aller(i); }
    });
    sur(document, "keydown", function (e) {   /* les flèches du clavier feuillettent les pochettes */
      if (!ouvert || e.altKey || e.ctrlKey || e.metaKey) return;
      var actif = document.activeElement;
      if (actif && actif !== document.body && !nav.contains(actif) && !actif.matches("h1")) return;
      var i = { ArrowLeft: courant - 1, ArrowRight: courant + 1 }[e.key];
      if (i === undefined) return;
      e.preventDefault();
      if (liens.indexOf(actif) !== -1) nav.querySelector(".bac-ouvrir").focus({ preventScroll: true });
      aller(i);
    });
    var x0 = null;                            /* au doigt : on feuillette aussi de côté */
    sur(nav, "touchstart", function (e) { x0 = [e.touches[0].clientX, e.touches[0].clientY]; }, { passive: true });
    sur(nav, "touchend", function (e) {
      if (!x0) return;
      var dx = e.changedTouches[0].clientX - x0[0], dy = e.changedTouches[0].clientY - x0[1];
      x0 = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4) aller(courant + (dx < 0 ? 1 : -1));
    }, { passive: true });
    quitter.push(function () { clearTimeout(suivi); });
    bac = { disque: function () { return lire(items[Math.max(courant, 0)]); } };
    dessiner();
  };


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
    initConcert(main);
    majCommandes();
    placer(avant);
  };
  initPage(null, true);
})();
