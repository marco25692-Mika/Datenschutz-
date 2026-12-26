#!/bin/bash
# Aktiviert die anonyme Anmeldung (Ohne Konto loslegen) in Firebase Authentication
P=ja-wort-hochzeitsplaner
T=$(gcloud auth print-access-token)
curl -s -X PATCH -H "Authorization: Bearer $T" -H "Content-Type: application/json" -H "X-Goog-User-Project: $P" \
  "https://identitytoolkit.googleapis.com/admin/v2/projects/$P/config?updateMask=signIn.anonymous.enabled" \
  -d '{"signIn":{"anonymous":{"enabled":true}}}' | python3 -c "import sys,json; d=json.load(sys.stdin); print('ANON', d.get('signIn',{}).get('anonymous'), d.get('error',{}).get('message',''))"
