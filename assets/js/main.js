/* GagnerPlus — JavaScript léger, sans dépendance */
(function () {
  "use strict";
  var C = window.GP_CONFIG || {};
  var KEY = "gp_consent";

  /* Année du pied de page */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = C.FOOTER_YEAR === "auto" ? new Date().getFullYear() : (C.FOOTER_YEAR || el.textContent);
  });

  /* Menu mobile */
  var btn = document.querySelector(".nav-btn"), nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
  }

  /* Consentement (cookies) */
  function getConsent() { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } }
  function setConsent(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {} }
  var loaded = { stats: false, ads: false };

  function loadStats() {
    if (loaded.stats || !C.ANALYTICS_SRC) return;
    loaded.stats = true;
    var s = document.createElement("script");
    s.src = C.ANALYTICS_SRC; s.async = true;
    var a = C.ANALYTICS_ATTRS || {};
    Object.keys(a).forEach(function (k) { s.setAttribute(k, a[k]); });
    document.head.appendChild(s);
  }
  function loadAds() {
    if (loaded.ads || !C.ADSENSE_CLIENT) return;
    loaded.ads = true;
    var s = document.createElement("script");
    s.async = true; s.crossOrigin = "anonymous";
    s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(C.ADSENSE_CLIENT);
    document.head.appendChild(s);
    document.querySelectorAll(".ad-slot").forEach(function (box) {
      var id = (C.ADSENSE_SLOTS || {})[box.getAttribute("data-slot")];
      if (!id) return;
      var ins = document.createElement("ins");
      ins.className = "adsbygoogle"; ins.style.display = "block";
      ins.setAttribute("data-ad-client", C.ADSENSE_CLIENT);
      ins.setAttribute("data-ad-slot", id);
      ins.setAttribute("data-ad-format", "auto");
      ins.setAttribute("data-full-width-responsive", "true");
      box.querySelector(".ad-box").appendChild(ins);
      box.hidden = false;
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    });
  }
  function apply(c) {
    if (c && c.stats) loadStats();
    if (c && c.ads) loadAds();
  }

  var cc = document.getElementById("cc");
  if (cc) {
    var opts = cc.querySelector(".cc-opts"), save = document.getElementById("cc-save");
    var cs = document.getElementById("cc-stats"), ca = document.getElementById("cc-ads");
    var prev = getConsent();
    function close() { cc.hidden = true; }
    function decide(stats, ads) {
      var had = getConsent();
      setConsent({ v: 1, stats: !!stats, ads: !!ads, t: Date.now() });
      close();
      if (had && ((had.stats && !stats) || (had.ads && !ads)) && (loaded.stats || loaded.ads)) { location.reload(); return; }
      apply({ stats: stats, ads: ads });
    }
    function open() {
      var c = getConsent() || {};
      cs.checked = !!c.stats; ca.checked = !!c.ads;
      cc.hidden = false;
      document.getElementById("cc-accept").focus();
    }
    document.getElementById("cc-accept").addEventListener("click", function () { decide(true, true); });
    document.getElementById("cc-refuse").addEventListener("click", function () { decide(false, false); });
    document.getElementById("cc-custom").addEventListener("click", function () {
      opts.hidden = false; save.hidden = false; this.hidden = true;
    });
    save.addEventListener("click", function () { decide(cs.checked, ca.checked); });
    document.querySelectorAll("[data-cc-open]").forEach(function (b) {
      b.addEventListener("click", function () {
        opts.hidden = false; save.hidden = false; document.getElementById("cc-custom").hidden = true; open();
      });
    });
    if (!prev) { if (C.ANALYTICS_SRC || C.ADSENSE_CLIENT) open(); else { /* aucun traceur configuré : pas de bandeau nécessaire */ } }
    else apply(prev);
  }

  /* Messages « formulaire pas encore connecté » : masqués dès qu'un service est configuré */
  document.querySelectorAll(".nl-pending").forEach(function (el) { el.hidden = !!C.NEWSLETTER_ENDPOINT; });
  document.querySelectorAll(".ct-pending").forEach(function (el) { el.hidden = !!C.CONTACT_ENDPOINT; });

  /* Formulaires (contact et newsletter) */
  function wireForm(f) {
    var st = f.querySelector(".form-st");
    function msg(t, cls) { st.textContent = t; st.className = "form-st " + (cls || ""); }
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var email = f.querySelector('input[type="email"]');
      var consent = f.querySelector('input[name="consent"]');
      var hp = f.querySelector('input[name="website"]');
      var name = f.querySelector('input[name="name"]'), text = f.querySelector('textarea');
      if (name && !name.value.trim()) { msg("Merci d'indiquer votre nom.", "err"); name.focus(); return; }
      if (email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) { msg("Merci de saisir une adresse e-mail valide.", "err"); email.focus(); return; }
      if (text && !text.value.trim()) { msg("Merci d'écrire votre message.", "err"); text.focus(); return; }
      if (consent && !consent.checked) { msg("Merci de cocher la case de consentement.", "err"); consent.focus(); return; }
      if (hp && hp.value) { msg("Merci ! Votre demande a bien été prise en compte.", "ok"); f.reset(); return; }
      var url = C[f.getAttribute("data-endpoint")];
      if (!url) {
        msg("Ce formulaire n'est pas encore connecté à un service d'envoi. Écrivez-nous directement à " + (C.CONTACT_EMAIL || "") + ".", "err");
        return;
      }
      msg("Envoi en cours…", "");
      var fd = new FormData(f);
      fetch(url, { method: "POST", body: fd, headers: { Accept: "application/json" } })
        .then(function (r) { if (!r.ok) throw new Error("http"); msg("Merci ! Votre demande a bien été envoyée.", "ok"); f.reset(); })
        .catch(function () { msg("L'envoi a échoué. Réessayez plus tard ou écrivez à " + (C.CONTACT_EMAIL || "") + ".", "err"); });
    });
  }
  document.querySelectorAll("form.nl-form, #contact-form").forEach(wireForm);

  /* Filtres de la page « 50 façons » */
  var fb = document.querySelectorAll(".filters button");
  if (fb.length) {
    fb.forEach(function (b) {
      b.addEventListener("click", function () {
        var f = b.getAttribute("data-f");
        fb.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        document.querySelectorAll(".meth").forEach(function (m) {
          var ok = f === "all" || m.getAttribute("data-fam") === f || m.getAttribute("data-mode") === f;
          m.hidden = !ok;
        });
        var n = document.getElementById("f-count");
        if (n) n.textContent = document.querySelectorAll(".meth:not([hidden])").length + " méthode(s) affichée(s)";
      });
    });
  }
})();
