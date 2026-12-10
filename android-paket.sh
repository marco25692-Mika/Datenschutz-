#!/bin/bash
# Holt das PWABuilder-Android-Paket (AAB + Signierschlüssel) nach ~/jawort-android (bleibt privat in der Cloud Shell)
set -e
ID="googleplaypackagejob%3Aja-wort-hochzeitsplaner.web.app%3A44ff3157-d05e-4089-9b5c-5e34f7d4e1c3"
curl -sf -H "Authorization: Bearer $1" "https://pwabuilder-cloudapk.azurewebsites.net/downloadPackageZip?id=$ID" -o ~/jawort-android.zip
rm -rf ~/jawort-android && mkdir -p ~/jawort-android && cd ~/jawort-android && unzip -oq ~/jawort-android.zip
ls -la ~/jawort-android
echo FERTIG_ANDROID
