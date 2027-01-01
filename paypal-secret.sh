#!/bin/bash
# Speichert den geheimen PayPal-Schlüssel sicher im Secret Manager (wird nicht angezeigt und nicht im Verlauf gespeichert).
P=ja-wort-hochzeitsplaner
gcloud services enable secretmanager.googleapis.com --project $P >/dev/null 2>&1
read -r -s -p "PayPal Secret einfügen (wird nicht angezeigt) und Enter drücken: " S; echo
if [ -z "$S" ]; then echo "Nichts eingegeben – abgebrochen."; exit 1; fi
if gcloud secrets describe paypal-secret --project $P >/dev/null 2>&1; then
  printf '%s' "$S" | gcloud secrets versions add paypal-secret --data-file=- --project $P >/dev/null
else
  printf '%s' "$S" | gcloud secrets create paypal-secret --data-file=- --replication-policy=automatic --project $P >/dev/null
fi
unset S
echo "FERTIG_SECRET – Schlüssel gespeichert."
