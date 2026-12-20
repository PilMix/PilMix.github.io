/* Portfolio Valentin Boubil — interactions légères, le site reste lisible sans JS. */
(function () {
  "use strict";

  var calme = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* Fait tourner un disque : rotation lente, « scratch » à la souris ou au doigt.
     svg : le SVG, rond : le groupe qui tourne, prise : la zone qu'on attrape,
     cx/cy/largeur : centre et largeur du viewBox, actif() : le disque doit-il tourner ?
     decalage : translation du groupe qui contient le disque (socle autour du disque). */
  var tourner = function (svg, rond, prise, cx, cy, largeur, actif, decalage) {
    decalage = decalage || 0;
    var angle = 0, vitesse = 0, croisiere = 0.045, dernier = 0, anim = null;
    var tire = false, depart = 0, angleDepart = 0, precedent = 0, tPrec = 0;
    var centre = function () {
      var b = svg.getBoundingClientRect();
      var k = b.width / largeur;
      return { x: b.left + (cx + decalage) * k, y: b.top + (cy + decalage) * k };
    };
    var angleSouris = function (e) {
      var c = centre();
      return Math.atan2(e.clientY - c.y, e.clientX - c.x) * 180 / Math.PI;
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
      }
      anim = requestAnimationFrame(boucle);
    };
    var lancer = function () { if (!anim) { dernier = 0; anim = requestAnimationFrame(boucle); } };
    var arreter = function () { if (anim) cancelAnimationFrame(anim); anim = null; };
    lancer();
    prise.addEventListener("pointerdown", function (e) {
      tire = true; depart = angleSouris(e); angleDepart = angle;
      precedent = angle; tPrec = performance.now();
      prise.setPointerCapture(e.pointerId);
    });
    prise.addEventListener("pointermove", function (e) {
      if (!tire) return;
      var d = angleSouris(e) - depart;
      if (d > 180) d -= 360; else if (d < -180) d += 360;
      angle = angleDepart + d;
      var t = performance.now();
      if (t > tPrec) { vitesse = (angle - precedent) / (t - tPrec); }
      precedent = angle; tPrec = t;
      if (Math.abs(d) > 120) { depart = angleSouris(e); angleDepart = angle; }
      dessiner();
    });
    var lacher = function () { tire = false; vitesse = Math.max(-1.5, Math.min(1.5, vitesse)); };
    prise.addEventListener("pointerup", lacher);
    prise.addEventListener("pointercancel", lacher);
    document.addEventListener("visibilitychange", function () { if (document.hidden) arreter(); else lancer(); });
  };

  /* Tourne-disque des pages (et de l'accueil) */
  var deck = document.querySelector(".deck");

  /* Venue de l'accueil : la platine glisse de sa place sur l'accueil jusqu'à sa place ici,
     avec le même disque déjà posé (pas de changement de disque). */
  var arrivee = null;
  try { arrivee = JSON.parse(sessionStorage.getItem("platine")); sessionStorage.removeItem("platine"); } catch (err) {}
  var racine = document.documentElement;
  var cadreIci = deck && deck.closest(".deck-cadre");
  /* Chrome, Edge et Safari gardent eux-mêmes la platine d'une page à l'autre (transitions de vue) */
  var transitionsNatives = "PageRevealEvent" in window && window.CSS && CSS.supports("view-transition-name: x");
  if (arrivee && cadreIci) deck.classList.add("sans-arrivee");   /* le disque est déjà posé */
  if (arrivee && cadreIci && cadreIci.offsetParent !== null && !calme.matches && !transitionsNatives) {
    var ici = cadreIci.getBoundingClientRect();
    deck.classList.add("sans-arrivee");
    cadreIci.style.transformOrigin = "0 0";
    cadreIci.style.transform = "translate(" + (arrivee.l - ici.left) + "px," + (arrivee.t - ici.top) + "px) scale(" + (arrivee.w / ici.width) + ")";
    racine.classList.remove("platine-arrive");
    cadreIci.getBoundingClientRect();
    requestAnimationFrame(function () {
      cadreIci.style.transition = "transform .75s cubic-bezier(.16, 1, .3, 1)";
      cadreIci.style.transform = "";
      setTimeout(function () { cadreIci.style.transition = ""; cadreIci.style.transformOrigin = ""; }, 800);
    });
  }
  racine.classList.remove("platine-arrive");

  if (deck && deck.offsetParent !== null) {
    /* le disque posé continue de tourner en arrivant ; START/STOP lance ou coupe la musique (et le disque) */
    if (deck.dataset.joue === "oui") {
      setTimeout(function () { deck.classList.add("joue"); }, calme.matches ? 0 : 350);
    }
    tourner(deck, deck.querySelector(".deck-rond"), deck.querySelector(".deck-vinyle"), 190, 200, 440,
      function () { return deck.classList.contains("joue"); });
  }

  /* Changer de page : le disque quitte la platine et le contenu s'efface, puis la page suivante
     arrive avec son propre disque. Seulement pour les pages qui ont un disque. */
  var sortie = false;
  var jouerPochette = null;                          /* défini plus bas si la page a un mur */
  var feuille = document.querySelector(".feuille");
  var PAGES_DISQUE = /(^|\/)((index|parcours|realisations|ia|apprentissage|passions|contact|404)\.html|realisations\/[\w-]+\.html)?$/;
  var platineParcours = document.querySelector(".tete-deck.platine");
  /* La page suivante est préchargée dès le survol : elle s'affiche aussitôt, sans écran vide entre les deux */
  var prechargees = {};
  var precharger = function (href) {
    if (prechargees[href]) return;
    prechargees[href] = true;
    var l = document.createElement("link");
    l.rel = "prefetch"; l.href = href;
    document.head.appendChild(l);
  };
  var lienInterne = function (a) {
    if (!a || a.target || a.hasAttribute("download")) return null;
    var url = new URL(a.href, location.href);
    if (url.origin !== location.origin || url.pathname === location.pathname || !PAGES_DISQUE.test(url.pathname)) return null;
    return url;
  };
  ["pointerover", "focusin", "touchstart"].forEach(function (type) {
    document.addEventListener(type, function (e) {
      var url = lienInterne(e.target.closest && e.target.closest("a[href]"));
      if (url) precharger(url.origin + url.pathname);
    }, { passive: true });
  });
  var quitter = function (href, garderDisque) {
    precharger(href.split("#")[0]);
    if (calme.matches) { window.location.href = href; return; }
    if (deck && deck.offsetParent !== null) {
      if (garderDisque) {                                // le disque reste posé : la platine voyagera avec lui
        var r = deck.closest(".deck-cadre").getBoundingClientRect();
        try { sessionStorage.setItem("platine", JSON.stringify({ l: r.left, t: r.top, w: r.width })); } catch (err) {}
        if (feuille) feuille.classList.add("garde-platine");
      } else { deck.classList.remove("joue"); deck.classList.add("part"); }
    } else if (platineParcours && platineParcours.offsetParent !== null) platineParcours.classList.add("part");
    if (feuille) feuille.classList.add("part");
    setTimeout(function () { window.location.href = href; }, 380);
  };
  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[href]");
    if (!a || sortie || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target || a.hasAttribute("download") || a.closest(".mur")) return;
    var url = new URL(a.href, location.href);
    if (url.origin !== location.origin || url.hash || !PAGES_DISQUE.test(url.pathname)) return;
    if (url.pathname === location.pathname) return;
    if (calme.matches) return;
    e.preventDefault();
    /* Accueil : un lien du menu vers une page du mur joue la même animation que sa pochette */
    var pochette = jouerPochette && Array.prototype.find.call(document.querySelectorAll(".mur-lien"), function (l) {
      return new URL(l.href, location.href).pathname === url.pathname;
    });
    if (pochette) { jouerPochette(pochette); return; }
    quitter(url.href);
  });
  window.addEventListener("pageshow", function (ev) {
    if (!ev.persisted) return;
    sortie = false;
    if (feuille) feuille.classList.remove("part", "garde-platine");
    if (deck) deck.classList.remove("part");
    if (platineParcours) platineParcours.classList.remove("part");
  });

  /* Le mur de l'accueil : survol = le disque glisse hors de sa pochette, clic = il part sur la platine */
  var mur = document.querySelector(".mur");
  if (mur) {
    var legende = document.querySelector(".mur-legende");
    var montrer = function (item) {
      if (!legende) return;
      if (!item) { legende.textContent = legende.dataset.defaut; return; }
      legende.innerHTML = "";
      var desc = item.dataset.desc;
      var i = desc.indexOf(" : ");
      var b = document.createElement("strong");
      b.textContent = desc.slice(0, i);
      legende.appendChild(b);
      legende.appendChild(document.createTextNode(" · " + desc.slice(i + 3)));
    };
    mur.querySelectorAll(".mur-item").forEach(function (item) {
      item.addEventListener("mouseenter", function () { montrer(item); });
      item.addEventListener("focusin", function () { montrer(item); });
    });
    mur.addEventListener("mouseleave", function () { montrer(null); });

    /* état de départ de la platine, pour le retrouver si on revient sur l'accueil (bouton Précédent) */
    var titreDepart = deck && deck.querySelector(".deck-titre");
    var sousDepart = deck && deck.querySelector(".deck-sous");
    var depart = deck && {
      couleurs: ["v1", "v2", "v3", "v4"].map(function (k) { return deck.style.getPropertyValue("--" + k); }),
      titre: titreDepart ? titreDepart.textContent : "",
      sous: sousDepart ? sousDepart.textContent : "",
      joue: deck.classList.contains("joue") || (deck.dataset.joue === "oui" && !document.querySelector(".deck-lecture"))
    };
    var remettrePlatine = function () {
      if (!deck) return;
      ["v1", "v2", "v3", "v4"].forEach(function (k, i) {
        if (depart.couleurs[i]) deck.style.setProperty("--" + k, depart.couleurs[i]); else deck.style.removeProperty("--" + k);
      });
      if (titreDepart) titreDepart.textContent = depart.titre;
      if (sousDepart) sousDepart.textContent = depart.sous;
      deck.classList.toggle("joue", depart.joue);
    };

    var poserSurPlatine = function (item) {
      ["v1", "v2", "v3", "v4"].forEach(function (k) { deck.style.setProperty("--" + k, item.dataset[k]); });
      var titre = deck.querySelector(".deck-titre");
      var sous = deck.querySelector(".deck-sous");
      if (titre) titre.textContent = item.dataset.titre.toUpperCase();
      if (sous) sous.textContent = "Face A · 33⅓";
      deck.classList.add("joue");
    };

    jouerPochette = function (lien) {
      sortie = true;
      var item = lien.closest(".mur-item");
      var disque = lien.querySelector(".mur-disque");
      item.classList.add("sort");                        // 1. le disque glisse hors de la pochette
      setTimeout(function () {                           // 2. il vole jusqu'à la platine
        var cible = deck.querySelector(".deck-cire").getBoundingClientRect();
        var depart = disque.getBoundingClientRect();
        var volant = document.createElement("div");
        volant.className = "disque-volant";
        volant.innerHTML = disque.innerHTML;
        volant.style.left = depart.left + "px";
        volant.style.top = depart.top + "px";
        volant.style.width = depart.width + "px";
        volant.style.transform = "rotate(110deg)";
        document.body.appendChild(volant);
        item.classList.add("choisi");
        var dx = (cible.left + cible.width / 2) - (depart.left + depart.width / 2);
        var dy = (cible.top + cible.height / 2) - (depart.top + depart.height / 2);
        var s = cible.width / depart.width;
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            volant.style.transform = "translate(" + dx + "px," + dy + "px) scale(" + s + ") rotate(360deg)";
          });
        });
        setTimeout(function () { poserSurPlatine(item); volant.remove(); }, 700);  // 3. le bras se pose
      }, 380);
      setTimeout(function () { quitter(lien.href, true); }, 1900);
    };
    if (!deck) jouerPochette = null;
    mur.addEventListener("click", function (e) {
      var lien = e.target.closest(".mur-lien");
      if (!lien || sortie || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      if (calme.matches || !deck) return;               // pas d'animation : on suit le lien tout de suite
      e.preventDefault();
      jouerPochette(lien);
    });
    window.addEventListener("pageshow", function (ev) {
      if (!ev.persisted) return;
      mur.querySelectorAll(".sort, .choisi").forEach(function (i) { i.classList.remove("sort", "choisi"); });
      document.querySelectorAll(".disque-volant").forEach(function (v) { v.remove(); });
      remettrePlatine();
    });
  }

  /* Platine du parcours : le bras se pose sur l'année en cours, survoler une piste l'y déplace. */
  var platine = document.querySelector(".platine");
  if (platine) {
    var svgP = platine.querySelector(".disque");
    var bras = platine.querySelector(".bras");
    var bandes = platine.querySelectorAll(".bande");
    var pistes = document.querySelectorAll(".tracklist li");
    var ici = document.querySelector(".tracklist li.piste-ici");
    var poser = function (li) {
      if (!li) return;
      bras.style.setProperty("--bras", li.dataset.angle + "deg");
      pistes.forEach(function (p) { p.classList.toggle("actif", p === li); });
      bandes.forEach(function (b) { b.classList.toggle("actif", b.dataset.piste === li.dataset.piste); });
    };
    pistes.forEach(function (li) {
      li.addEventListener("mouseenter", function () { poser(li); });
      li.addEventListener("focusin", function () { poser(li); });
    });
    var liste = document.querySelector(".tracklist");
    if (liste) {
      liste.addEventListener("mouseleave", function () { poser(ici); });
      liste.addEventListener("focusout", function (e) { if (!liste.contains(e.relatedTarget)) poser(ici); });
    }
    poser(ici);
    setTimeout(function () { platine.classList.add("pose", "en-lecture"); }, calme.matches ? 0 : 350);
    var demarre = false;
    setTimeout(function () { demarre = true; }, 1300);
    if (platine.offsetParent !== null) {
      tourner(svgP, platine.querySelector(".rond"), platine.querySelector(".vinyle"), 340, 340, 820,
        function () { return demarre && platine.classList.contains("en-lecture"); }, 30);
    }
  }

  /* Menu mobile : se referme après un clic ou avec Échap */
  var menu = document.querySelector(".menu");
  if (menu) {
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) menu.removeAttribute("open");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.open) {
        menu.removeAttribute("open");
        menu.querySelector("summary").focus();
      }
    });
  }

  /* Filtres de la page Réalisations */
  var filtres = document.querySelector(".filtres");
  if (filtres) {
    var boutons = filtres.querySelectorAll("button");
    var lignes = document.querySelectorAll(".groupes .ligne");
    var groupes = document.querySelectorAll(".groupes .groupe");
    var vide = document.querySelector(".filtre-vide");

    var appliquer = function (filtre) {
      boutons.forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.filtre === filtre));
      });
      var vus = 0;
      lignes.forEach(function (li) {
        var ok = filtre === "tout" ||
          (filtre === "encours" ? li.dataset.encours === "true" : li.dataset.cat === filtre);
        li.hidden = !ok;
        if (ok) vus++;
      });
      groupes.forEach(function (g) {
        g.hidden = !g.querySelector(".ligne:not([hidden])");
      });
      if (vide) vide.hidden = vus > 0;
    };

    filtres.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      appliquer(b.dataset.filtre);
      history.replaceState(null, "", b.dataset.filtre === "tout" ? location.pathname : "#" + b.dataset.filtre);
    });

    var depart = location.hash.slice(1);
    if (filtres.querySelector('[data-filtre="' + depart + '"]')) appliquer(depart);
  }

  /* Copier l'adresse e-mail */
  document.querySelectorAll("[data-copier]").forEach(function (b) {
    b.addEventListener("click", function () {
      var statut = document.querySelector(".contact-statut");
      var fini = function (msg) { if (statut) statut.textContent = msg; };
      if (navigator.clipboard) {
        navigator.clipboard.writeText(b.dataset.copier).then(
          function () { fini("Adresse copiée dans le presse-papiers."); },
          function () { fini("Copie impossible : sélectionnez l'adresse ci-dessus."); });
      } else {
        fini("Copie impossible : sélectionnez l'adresse ci-dessus.");
      }
    });
  });

  /* Visionneuse des preuves */
  var zooms = document.querySelectorAll("a.zoom");
  if (zooms.length && typeof HTMLDialogElement === "function") {
    var dlg = document.createElement("dialog");
    dlg.className = "visionneuse";
    dlg.setAttribute("aria-label", "Image agrandie");
    dlg.innerHTML = '<button type="button">Fermer</button><img alt=""><p></p>';
    document.body.appendChild(dlg);
    var img = dlg.querySelector("img");
    var leg = dlg.querySelector("p");
    dlg.querySelector("button").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    zooms.forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        var source = a.querySelector("img");
        img.src = a.href;
        img.alt = source ? source.alt : "";
        var cap = a.closest("figure") && a.closest("figure").querySelector("figcaption");
        leg.textContent = cap ? cap.textContent : "";
        dlg.showModal();
      });
    });
  }

  /* Écouter : la vidéo YouTube n'est chargée qu'au clic (rien n'est envoyé à YouTube avant).
     La touche START/STOP du socle et le bouton « Écouter » font la même chose et restent synchronisés. */
  var ecouteBloc = document.querySelector(".ecoute");
  if (ecouteBloc) {
    var commandes = document.querySelectorAll(".ecoute-bouton, .deck-lecture");
    var lecteurYt = ecouteBloc.querySelector(".ecoute-lecteur");
    var deckEcoute = document.querySelector(".deck");
    var platineEcoute = document.querySelector(".platine");
    var marquer = function (enLecture) {
      commandes.forEach(function (b) { b.setAttribute("aria-pressed", enLecture ? "true" : "false"); });
      if (deckEcoute) deckEcoute.classList.toggle("joue", enLecture);
      if (platineEcoute) platineEcoute.classList.toggle("en-lecture", enLecture);
    };
    var lancerYt = function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + ecouteBloc.dataset.yt + "?autoplay=1&rel=0&playsinline=1";
      f.title = "Lecteur YouTube : " + ecouteBloc.dataset.titre;
      f.allow = "autoplay; encrypted-media; picture-in-picture";
      f.referrerPolicy = "strict-origin-when-cross-origin";
      lecteurYt.innerHTML = "";
      lecteurYt.appendChild(f);
      marquer(true);
    };
    var basculer = function () {
      if (lecteurYt.firstChild) { lecteurYt.innerHTML = ""; marquer(false); } else lancerYt();
    };
    commandes.forEach(function (b) { b.addEventListener("click", basculer); });

    /* Accueil : choisir l'instrumentale parmi plusieurs (le choix est retenu) */
    var choix = document.querySelectorAll(".piste-choix");
    var titreBloc = ecouteBloc.querySelector(".ecoute-titre");
    var choisir = function (bouton, lancer) {
      var d = bouton.dataset;
      choix.forEach(function (c) { c.setAttribute("aria-pressed", c === bouton ? "true" : "false"); });
      ecouteBloc.dataset.yt = d.yt;
      ecouteBloc.dataset.titre = d.morceau + " (instrumentale), " + d.artiste;
      titreBloc.innerHTML = "";
      var b = document.createElement("b"); b.textContent = d.morceau;
      var s = document.createElement("small"); s.textContent = "Vidéo YouTube de " + d.chaine + ", chargée seulement si vous cliquez.";
      titreBloc.append(b, " · " + d.artiste + ", instrumentale", s);
      try { localStorage.setItem("piste-accueil", d.yt); } catch (e) { /* stockage indisponible */ }
      if (lancer || lecteurYt.firstChild) lancerYt();
    };
    var retenue = null;
    try { retenue = localStorage.getItem("piste-accueil"); } catch (e) { /* stockage indisponible */ }
    choix.forEach(function (c) {
      if (c.dataset.yt === retenue) choisir(c, false);
      c.addEventListener("click", function () { choisir(c, true); });
    });
  }
})();
