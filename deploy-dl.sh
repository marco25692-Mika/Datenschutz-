#!/bin/bash
# Veröffentlicht die Server-Funktion „dl“ (Dienstleister-Pakete & Bilder) in Frankfurt.
set -e
P=ja-wort-hochzeitsplaner
cd ~ && rm -rf jw && git clone -q https://github.com/marco25692-Mika/Datenschutz- jw && cd jw
mkdir -p functions/dl && cp dl-function-index.js functions/dl/index.js && cp dl-function-package.json functions/dl/package.json
gcloud services enable cloudfunctions.googleapis.com run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com --project $P
NUM=$(gcloud projects describe $P --format='value(projectNumber)')
SA="$NUM-compute@developer.gserviceaccount.com"
gcloud secrets add-iam-policy-binding paypal-secret --project $P --member="serviceAccount:$SA" --role=roles/secretmanager.secretAccessor >/dev/null
gcloud projects add-iam-policy-binding $P --member="serviceAccount:$SA" --role=roles/datastore.user --condition=None >/dev/null
gcloud projects add-iam-policy-binding $P --member="serviceAccount:$SA" --role=roles/cloudbuild.builds.builder --condition=None >/dev/null 2>&1 || true
gcloud functions deploy dl --gen2 --project $P --region=europe-west3 --runtime=nodejs20 --source=functions/dl --entry-point=dl \
  --trigger-http --allow-unauthenticated --set-secrets=PAYPAL_SECRET=paypal-secret:latest --memory=256Mi --max-instances=3 --quiet 2>&1 | tail -5
gcloud services enable cloudscheduler.googleapis.com --project $P >/dev/null
gcloud scheduler jobs describe dl-aufraeumen --location=europe-west3 --project $P >/dev/null 2>&1 || \
gcloud scheduler jobs create http dl-aufraeumen --location=europe-west3 --project $P --schedule="0 4 * * *" --time-zone="Europe/Berlin" \
  --uri="https://europe-west3-$P.cloudfunctions.net/dl" --http-method=POST --headers=Content-Type=application/json --message-body='{"aktion":"aufraeumen"}' >/dev/null
echo FERTIG_DL
