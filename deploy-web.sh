#!/bin/bash
# Baut die Seite für Firebase Hosting (ja-wort-hochzeitsplaner.web.app) und veröffentlicht sie
set -e
cd ~ && rm -rf jw && git clone -q https://github.com/marco25692-Mika/Datenschutz- jw && cd jw
mkdir -p public/.well-known
cp app/index.html app/manifest.json app/icon.svg karte.html einladung.html public/
cp hochzeitsplaner-datenschutz.html public/datenschutz.html
cp hochzeitsplaner-support.html public/hilfe.html
if [ -f well-known/assetlinks.json ]; then cp well-known/assetlinks.json public/.well-known/assetlinks.json; fi
python3 make-icons.py public
sed -i -e 's#href="app/?code=#href="/?code=#g' -e "s#'app/?code=' + raw#'/?code=' + raw#" -e 's#href="app/"#href="/"#g' \
  -e 's#marco25692-mika.github.io/Datenschutz-/app#ja-wort-hochzeitsplaner.web.app#g' \
  -e 's#hochzeitsplaner-datenschutz.html#datenschutz.html#g' -e 's#hochzeitsplaner-support.html#hilfe.html#g' public/*.html
echo '{"hosting":{"public":"public"}}' > firebase.json
ls -la public public/.well-known
curl -sL https://raw.githubusercontent.com/marco25692-Mika/Datenschutz-/main/deploy-web.py | python3
