/* Ja-Wort Besucherzähler – ohne Cookies, ohne IP, ohne Nutzerkennung.
   Zählt pro Tag nur Summen: Seitenaufrufe je Seite und Herkunft (einmal pro Sitzung). */
(function () {
  try {
    var KEY = "AIzaSyCPar7YluKTiTkBtsdyOhzGRS5ula8QOsU", P = "projects/ja-wort-hochzeitsplaner/databases/(default)/documents";
    function day() { var d = new Date(); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
    function clean(s) { return String(s).toLowerCase().replace(/[^a-z0-9_]/g, "_").slice(0, 50); }
    // In der Android-App (Capacitor) eigene Felder zählen, damit Web und Android getrennt bleiben
    var AND = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
    window.jwCount = function (fields) {
      try {
        if (navigator.webdriver) return;
        if (AND) fields = fields.filter(function (f) { return !/^hochzeit_von_|^anmelden_/.test(f); }).map(function (f) { return f + "_android"; });
        if (!fields.length) return;
        var t = fields.map(function (f) { return { fieldPath: clean(f), increment: { integerValue: "1" } }; });
        fetch("https://firestore.googleapis.com/v1/" + P + ":commit?key=" + KEY, {
          method: "POST", keepalive: true, headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ writes: [{ transform: { document: P + "/visits/" + day(), fieldTransforms: t } }] })
        }).catch(function () {});
      } catch (e) {}
    };
    window.jwStep = function (name, extra) {
      try { var k = "jws-" + name; if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, "1"); } catch (e) {}
      window.jwCount(extra ? [name, extra] : [name]);
    };
    document.addEventListener("click", function (e) {
      var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
      if (a && /apps\.apple\.com|play\.google\.com/.test(a.href)) window.jwStep("store_klick", "store_klick_" + page);
    }, true);
    if (AND) { try { if (!sessionStorage.getItem("jwv-android")) { sessionStorage.setItem("jwv-android", "1"); window.jwCount(["app_start"]); } } catch (e) {} return; }
    var page = (location.pathname.replace(/^\/|\.html$/g, "") || "app").replace(/^index$/, "app");
    var once = "jwv-" + page;
    try { if (sessionStorage.getItem(once)) return; sessionStorage.setItem(once, "1"); } catch (e) {}
    var ref = new URLSearchParams(location.search).get("ref"), src;
    if (ref) src = ref.split("-")[0];
    else {
      var h = ""; try { h = document.referrer ? new URL(document.referrer).hostname : ""; } catch (e) {}
      if (!h) src = "direkt";
      else if (h === location.hostname) src = "intern";
      else if (/google\./.test(h)) src = "google_suche";
      else if (/instagram/.test(h)) src = "instagram";
      else if (/facebook|fb\./.test(h)) src = "facebook";
      else if (/bing|duckduckgo|ecosia|yahoo/.test(h)) src = "andere_suche";
      else src = "andere";
    }
    if (src === "intern") window.jwCount(["seiten_" + page]);
    else window.jwCount(["besuche", "seiten_" + page, "quelle_" + src]);
  } catch (e) {}
})();
