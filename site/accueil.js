// Outil de l'accueil : règle le seuil et l'espace sous le canapé, puis montre les robots qui passent.
// Chiffres repris des guides (h = hauteur, m = marche simple, en cm). Classés du moins cher au plus cher.
(function () {
  var ROBOTS = [
    { n: "Xiaomi Robot Vacuum S40 Pro", h: 9.9, m: 2, g: "quel-robot-aspirateur-laveur-sans-station-choisir" },
    { n: "Ecovacs Deebot T50 Pro Omni Gen3", h: 8.1, m: 2, g: "robot-aspirateur-ultra-plat-moins-de-8-cm" },
    { n: "eufy C10", h: 7.2, m: 1.7, g: "robot-aspirateur-ultra-plat-moins-de-8-cm", x: "aspire sans laver" },
    { n: "Roborock Qrevo Edge 2", h: 7.98, m: 2.2, g: "robot-aspirateur-ultra-plat-moins-de-8-cm" },
    { n: "Roborock Qrevo Curv 2 Pro", h: 7.98, m: 4, g: "roborock-saros-20-ou-qrevo-curv-2-pro" },
    { n: "Roborock Saros 20", h: 7.98, m: 4.5, g: "roborock-saros-20-ou-qrevo-curv-2-pro" },
    { n: "Dreame L60 Ultra", h: 8.9, m: 4, g: "robot-aspirateur-seuil-de-porte-haut" },
    { n: "Xiaomi Robot Vacuum 6 Max", h: 9, m: 6, g: "robot-aspirateur-seuil-de-porte-haut" }
  ];
  var S = 9, W = 315, MARGE = 0.5, DEPART = 455, BARRE = 840, BL = 60, FIN = 905;
  var $ = function (id) { return document.getElementById(id); };
  var seuil = $("r-seuil"), vide = $("r-vide"), liste = $("robots"), choisi = 4, anim = 0, x = DEPART;
  if (!seuil || !liste) return;
  var cm = function (v) { return String(v).replace(".", ",") + " cm"; };
  var entre = function (r) { return vide.value >= 12 || r.h + MARGE <= +vide.value + 1e-9; };
  var monte = function (r) { return r.m >= +seuil.value; };

  function regle(id, H, texte) {
    var d = "", i;
    for (i = 1; i * S < H; i++) d += "M0 " + -i * S + "h" + (i % 5 ? 8 : 14);
    $(id + "-f").setAttribute("d", "M0 " + -H + "h24V0H0z");
    $(id + "-t").setAttribute("d", d + "M-5 " + -H + "h34");
    $(id + "-n").setAttribute("transform", "translate(" + (id === "ru2" ? -22 : 12) + " " + -H + ")");
    $(id + "-n").lastElementChild.textContent = texte;
  }

  // Position du robot : il monte sur la barre, la passe et redescend.
  function place(nx) {
    x = nx;
    var H = seuil.value * S, av = x + W, ar = x + 52, y = 0, a = 0;
    if (H && av > BARRE && ar < BARRE) { a = -Math.atan(H / Math.max(BARRE + 12 - ar, 90)) * 57.3 * Math.min(1, (av - BARRE) / 34); }
    else if (H && ar >= BARRE && ar <= BARRE + BL) { y = -H; a = Math.asin(H / (W - 52)) * 57.3; }
    $("robot").setAttribute("transform", "translate(" + x + " " + y + ") rotate(" + a + " 52 0)");
  }

  function dessine() {
    var v = +vide.value, H = seuil.value * S, h = ROBOTS[choisi].h * S;
    $("canape").setAttribute("transform", "translate(0 " + -v * S + ")");
    $("pieds").setAttribute("transform", "scale(1 " + v + ")");
    regle("ru1", v * S, v >= 12 ? "12 +" : cm(v));
    regle("ru2", H, cm(+seuil.value));
    $("ru2").setAttribute("visibility", H ? "visible" : "hidden");
    $("barre").setAttribute("d", H ? "M840 0v" + (6 - H) + "q0-6 6-6h48q6 0 6 6V0z" : "");
    $("caisse").setAttribute("y", 5 - h); $("caisse").setAttribute("height", h - 14);
    $("dessus").setAttribute("transform", "translate(0 " + -h + ")");
    $("nez").setAttribute("y", 13 - h); $("nez").setAttribute("height", h - 34);
    $("oeil").setAttribute("cy", -h / 2);
    $("o-seuil").textContent = +seuil.value ? cm(+seuil.value) : "pas de seuil";
    $("o-vide").textContent = v >= 12 ? "12 cm ou plus" : cm(v);
  }

  function raison(r) {
    var e = entre(r), m = monte(r);
    if (e && m) return "Passe partout" + (r.x ? ", " + r.x : "");
    if (!e && !m) return "Trop haut, et bloqué au seuil";
    return e ? "Bloqué au seuil" : "Trop haut pour le canapé";
  }

  function montre() {
    var ok = 0;
    ROBOTS.forEach(function (r, i) {
      var li = liste.children[i], bon = entre(r) && monte(r);
      if (bon) ok++;
      li.className = (bon ? "" : "non") + (i === choisi ? " choisi" : "");
      li.querySelector(".etat").textContent = raison(r);
      li.querySelector("button").setAttribute("aria-pressed", i === choisi);
      li.style.order = bon ? 0 : 1;
    });
    $("compte").textContent = ok === 0 ? "Aucun de ces robots ne passe chez toi" : ok === 1 ? "1 robot passe chez toi" : ok + " robots passent chez toi";
    $("verdict").textContent = ok === 0 ? "Un robot passe peut-être avec une rampe devant le seuil, ou des patins sous le canapé." : "";
  }

  function change() {
    arrete();
    if (!(entre(ROBOTS[choisi]) && monte(ROBOTS[choisi]))) {
      for (var i = 0; i < ROBOTS.length; i++) if (entre(ROBOTS[i]) && monte(ROBOTS[i])) { choisi = i; break; }
    }
    dessine(); place(DEPART); montre();
  }
  function arrete() { cancelAnimationFrame(anim); $("lancer").disabled = false; }

  function roule(cible, puis) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { place(cible); return puis(); }
    var de = x, t0 = 0, duree = Math.max(250, Math.abs(cible - de) * 3.2);
    (function pas(t) {
      t0 = t0 || t;
      var k = t ? Math.min(1, (t - t0) / duree) : 0;
      place(de + (cible - de) * (k < .5 ? 2 * k * k : 1 - Math.pow(2 - 2 * k, 2) / 2));
      if (k < 1) anim = requestAnimationFrame(pas); else puis();
    })(0);
  }

  function lance() {
    arrete(); place(DEPART);
    var r = ROBOTS[choisi], e = entre(r), m = monte(r);
    $("verdict").textContent = "";
    roule(e ? 60 : 402, function () {
      roule(m ? FIN : BARRE - W, function () {
        $("verdict").textContent = r.n + " : " + (e ? "il passe sous le canapé" : "il ne passe pas sous le canapé avec 0,5 cm de marge") + (m ? (seuil.value > 0 ? (e ? " et " : ", mais il ") + "monte le seuil." : ".") : (e ? ", mais il " : " et ") + "reste bloqué au seuil.");
      });
    });
  }

  ROBOTS.forEach(function (r, i) {
    var li = document.createElement("li");
    li.innerHTML = '<button type="button"></button><span>' + cm(r.h) + ' de haut</span><span>monte ' + cm(r.m) + '</span><span class="etat"></span><a class="lien" href="/' + r.g + '" aria-label="Lire le guide : ' + r.n + '">Lire le guide</a>';
    li.firstChild.textContent = r.n;
    li.firstChild.onclick = function () { arrete(); choisi = i; dessine(); montre(); lance(); };
    liste.appendChild(li);
  });
  liste.style.display = "grid";
  seuil.oninput = vide.oninput = change;
  $("lancer").onclick = lance;
  change();
})();
