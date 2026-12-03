/* Outil « Quelle méthode est faite pour vous ? » — purement informatif, aucun résultat financier garanti. */
(function () {
  "use strict";
  var M = window.GP_METHODS || [], SK = window.GP_SKILLS || {};
  var form = document.getElementById("quiz"), out = document.getElementById("quiz-results");
  if (!form || !out) return;

  var FIRST = {
    services: "Listez trois missions concrètes que vous pourriez réaliser dès cette semaine, puis rédigez votre offre en trois lignes : pour qui, quoi, à quel prix.",
    contenu: "Choisissez un sujet précis et un lecteur type, puis produisez un premier contenu (ou une première version du produit) avant d'investir dans quoi que ce soit.",
    ia: "Choisissez une seule tâche répétitive que vous maîtrisez déjà, testez-la avec un outil gratuit et mesurez honnêtement le temps gagné.",
    local: "Parlez-en à cinq personnes de votre entourage ou de votre quartier et notez ce qu'elles seraient prêtes à payer ; vérifiez ensuite les règles applicables à votre activité.",
    objets: "Faites un test minuscule (un objet, un modèle, un produit) pour mesurer la demande avant tout achat important."
  };
  var TIERL = { 1: "Quelques dizaines d'euros possibles", 2: "Complément régulier possible", 3: "Activité professionnelle possible" };

  // Préremplissage depuis l'adresse (?budget=0&temps=5&mode=web&domicile=1&but=2&focus=ia)
  var q = new URLSearchParams(location.search);
  function pre(name, val) {
    if (val === null) return;
    var el = form.querySelector('input[name="' + name + '"][value="' + val + '"]');
    if (el) el.checked = true;
  }
  pre("budget", q.get("budget")); pre("hours", q.get("temps")); pre("mode", q.get("mode"));
  pre("home", q.get("domicile") === "1" ? "yes" : null); pre("goal", q.get("but")); pre("solo", q.get("seul"));
  var focus = q.get("focus");

  function read() {
    function v(n) { var e = form.querySelector('input[name="' + n + '"]:checked'); return e ? e.value : null; }
    return {
      budget: +v("budget"), hours: +v("hours"), mode: v("mode"), solo: v("solo"), goal: +v("goal"),
      learn: v("learn"), home: v("home"),
      skills: Array.prototype.map.call(form.querySelectorAll('input[name="skills"]:checked'), function (e) { return e.value; })
    };
  }

  function pass(m, a, strict) {
    if (m.costMin > a.budget) return false;
    if (a.mode === "web" && m.mode === "local") return false;
    if (a.mode === "local" && m.mode === "web") return false;
    if (!strict) return true;
    if (m.hrs > a.hours * 1.6) return false;
    if (a.solo === "yes" && !m.solo) return false;
    if (a.learn === "no" && m.learn) return false;
    if (a.learn === "little" && m.learn && m.diff === 3) return false;
    if (a.home === "yes" && !m.home) return false;
    return true;
  }
  function score(m, a) {
    var s = 0, why = [];
    var match = m.skills.filter(function (k) { return a.skills.indexOf(k) > -1; });
    s += match.length * 3;
    if (match.length) why.push("Utilise vos compétences : " + match.map(function (k) { return (SK[k] || k).toLowerCase(); }).join(", "));
    if (m.skills.indexOf("aucune") > -1) { s += 1; why.push("Accessible sans compétence particulière"); }
    var g = a.goal, t = m.tier;
    if (g === 1) s += t === 1 ? 3 : t === 2 ? 1 : 0;
    if (g === 2) s += t === 2 ? 3 : t === 3 ? 2 : 0;
    if (g === 3) s += t === 3 ? 4 : t === 2 ? 1 : 0;
    if (m.hrs <= a.hours) { s += 2; why.push("Compatible avec le temps que vous pouvez y consacrer"); }
    if (m.costMin === 0) why.push("Démarrage possible sans dépense obligatoire");
    else why.push("Budget de départ indicatif : " + m.costTxt);
    if (focus === "ia" && m.fam === "ia") { s += 4; why.push("Lié à l'usage de l'IA"); }
    return { m: m, s: s, why: why };
  }
  function run(strict) {
    var a = read();
    return M.filter(function (m) { return pass(m, a, strict); })
      .map(function (m) { return score(m, a); })
      .sort(function (x, y) { return y.s - x.s || x.m.costMin - y.m.costMin; });
  }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function render() {
    var strict = true, list = run(true), relaxed = false;
    if (list.length < 3) { list = run(false); relaxed = true; }
    list = list.slice(0, 6);
    var h = '<h2 id="res-t" tabindex="-1">Pistes à explorer</h2>';
    if (!list.length) {
      h += '<p>Aucune méthode de notre sélection ne correspond à ces critères. Essayez d\'augmenter légèrement le budget ou le temps disponible, ou de choisir « Peu importe » pour le lieu.</p>';
    } else {
      if (relaxed) h += '<div class="note"><p>Peu de méthodes correspondaient exactement à tous vos critères : nous avons assoupli le temps, le travail seul, l\'apprentissage et le travail à domicile. Vérifiez chaque fiche.</p></div>';
      h += '<p>Voici des pistes classées selon vos réponses. Ce sont des <strong>idées à explorer</strong>, pas des promesses de résultat.</p>';
      list.forEach(function (r) {
        var m = r.m;
        h += '<article class="res"><span class="chip t' + m.tier + '">' + esc(TIERL[m.tier]) + '</span>' +
          '<h3><a href="/50-facons/#' + m.id + '">' + esc(m.name) + '</a></h3><p>' + esc(m.desc) + '</p>' +
          '<ul>' + r.why.slice(0, 3).map(function (w) { return "<li>" + esc(w) + "</li>"; }).join("") + '</ul>' +
          '<p class="first"><strong>Première étape aujourd\'hui :</strong> ' + esc(FIRST[m.fam]) + '</p>' +
          '<p class="meta"><a href="/50-facons/#' + m.id + '">Voir la fiche complète</a>' +
          (m.art ? ' · <a href="/articles/' + m.art + '/">Lire l\'article associé</a>' : '') + '</p></article>';
      });
    }
    h += '<p class="meta">Résultat purement informatif : les revenus dépendent de nombreux facteurs et ne sont jamais garantis.</p>';
    out.innerHTML = h;
    var t = document.getElementById("res-t"); if (t) { t.focus({ preventScroll: true }); }
    out.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  }
  form.addEventListener("submit", function (e) { e.preventDefault(); render(); });
  if (q.has("budget") || q.has("temps") || q.has("mode") || q.has("domicile") || q.has("but") || focus) render();
})();
