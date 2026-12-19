(function () {
  "use strict";

  // Mobile Navigation
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.textContent = open ? "Schließen" : "Menü";
    });
  }

  // Dropdowns: nur eines offen, Klick außerhalb oder Escape schließt
  var drops = Array.prototype.slice.call(document.querySelectorAll(".nav details"));
  drops.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (d.open) drops.forEach(function (o) { if (o !== d) o.open = false; });
    });
  });
  document.addEventListener("click", function (e) {
    drops.forEach(function (d) { if (d.open && !d.contains(e.target)) d.open = false; });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") drops.forEach(function (d) { d.open = false; });
  });

  // E-Mail-Adresse erst im Browser zusammensetzen (Schutz vor Spam-Crawlern)
  Array.prototype.forEach.call(document.querySelectorAll("a[data-mail]"), function (a) {
    var p = a.getAttribute("data-mail").split("|");
    var addr = p[0] + "@" + p[1];
    var subject = a.getAttribute("data-subject");
    a.href = "mailto:" + addr + (subject ? "?subject=" + encodeURIComponent(subject) : "");
    if (a.hasAttribute("data-show")) a.textContent = addr;
  });

  // IBAN / BIC kopieren
  Array.prototype.forEach.call(document.querySelectorAll("[data-copy]"), function (btn) {
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      var done = function () {
        var old = btn.textContent;
        btn.textContent = "Kopiert";
        setTimeout(function () { btn.textContent = old; }, 1800);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { window.prompt("Zum Kopieren:", text); });
      } else {
        window.prompt("Zum Kopieren:", text);
      }
    });
  });
})();
