#!/bin/bash
# Baut die Seite für Firebase Hosting (ja-wort-hochzeitsplaner.web.app) und veröffentlicht sie
set -e
cd ~ && rm -rf jw && git clone -q https://github.com/marco25692-Mika/Datenschutz- jw && cd jw
mkdir -p public/.well-known
cp web/index.html app/manifest.json app/icon.svg karte.html einladung.html konto-loeschen.html public/
cp web/agb.html web/impressum.html web/fuer-dienstleister.html web/dl-admin.html web/bilder.html public/
cp web/sitzplan-hochzeit.html web/hochzeit-checkliste.html web/verlobt-was-jetzt.html web/robots.txt web/sitemap.xml web/google31fee5f1e5ef306c.html web/zaehler.js web/zahlen.html public/
cp hochzeitsplaner-datenschutz.html public/datenschutz.html
cp hochzeitsplaner-support.html public/hilfe.html
if [ -f well-known/assetlinks.json ]; then cp well-known/assetlinks.json public/.well-known/assetlinks.json; fi
python3 make-icons.py public
if [ -d ~/reels ]; then mkdir -p public/r; cp ~/reels/*.mp4 ~/reels/*.jpg public/r/ 2>/dev/null || true; fi
mkdir -p public/android
for f in ~/jawort-android/*.aab; do if [ -f "$f" ]; then cp "$f" public/android/JaWort-Hochzeitsplaner.aab; fi; done
sed -i -e 's#href="app/?code=#href="/?code=#g' -e "s#'app/?code=' + raw#'/?code=' + raw#" -e 's#href="app/"#href="/"#g' \
-e 's#marco25692-mika.github.io/Datenschutz-/app#ja-wort-hochzeitsplaner.web.app#g' \
-e 's#hochzeitsplaner-datenschutz.html#datenschutz.html#g' -e 's#hochzeitsplaner-support.html#hilfe.html#g' public/*.html
echo '{"hosting":{"public":"public"}}' > firebase.json
ls -la public public/.well-known
python3 ~/jw/deploy-web.py
