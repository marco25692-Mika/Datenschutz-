# Erzeugt aus web/index.html die Fassung für die Android-App (Capacitor) und packt android-assets.zip neu.
# Android: alles frei (kein PayPal), kein Google-Login (geht im WebView nicht), kein App-Store-Hinweis, Links absolut.
import re, zipfile, shutil, os
D = os.path.dirname(os.path.abspath(__file__)); SITE = "https://ja-wort-hochzeitsplaner.web.app"
s = open(D + "/web/index.html", encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
rep('const APPLE_WEB = false;', 'const APPLE_WEB = false; const IS_APP = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform()) || (location.protocol === "https:" && location.hostname === "localhost");')
s = re.sub(r'const PAYPAL_CLIENT_ID = "[^"]*";', 'const PAYPAL_CLIENT_ID = "";', s, count=1)
rep('  <button class="gbtn" data-act="secureGoogle">${IC.google} Mit Google sichern</button>', '  ${IS_APP ? "" : `<button class="gbtn" data-act="secureGoogle">${IC.google} Mit Google sichern</button>`}')
rep('  <button class="gbtn" data-act="login" data-k="google">${IC.google} Mit Google anmelden</button>', '  ${IS_APP ? "" : `<button class="gbtn" data-act="login" data-k="google">${IC.google} Mit Google anmelden</button>`}')
rep('Auch als App für iPhone: <a href="${STORE_URL}" target="_blank" rel="noopener">im App Store</a><br>', '${IS_APP ? "" : `Auch als App für iPhone: <a href="${STORE_URL}" target="_blank" rel="noopener">im App Store</a><br>`}')
s = s.replace('<script src="/zaehler.js"', '<script src="' + SITE + '/zaehler.js"')
s = re.sub(r'href="/?((?:agb|datenschutz|impressum|hilfe|fuer-dienstleister|konto-loeschen)\.html[^"]*)"', lambda m: 'href="' + SITE + '/' + m.group(1) + '"', s)
assert 'PAYPAL_CLIENT_ID = "";' in s
tmp = "/tmp/android-assets"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
with zipfile.ZipFile(D + "/android-assets.zip") as z: z.extractall(tmp)
open(tmp + "/www/index.html", "w", encoding="utf-8").write(s)
with zipfile.ZipFile(D + "/android-assets.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(tmp):
        for f in files:
            p = os.path.join(root, f); z.write(p, os.path.relpath(p, tmp))
print("ok", len(s))
