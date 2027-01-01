# Ändert einzelne Felder von Dienstleister-Einträgen (Cloud Shell, Admin).
import json, subprocess, urllib.request
P = "ja-wort-hochzeitsplaner"
AENDERUNGEN = {
    "hofschuir-bondorf": {"beschreibung": "Eventscheune auf einem Aussiedlerhof mit bis zu 150 Sitzplätzen innen, großer Terrasse und Fläche für eine freie Trauung im Freien."},
}
tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
for doc, felder in AENDERUNGEN.items():
    url = f"https://firestore.googleapis.com/v1/projects/{P}/databases/(default)/documents/dienstleister/{doc}?" + "&".join("updateMask.fieldPaths=" + k for k in felder)
    body = {"fields": {k: {"stringValue": v} for k, v in felder.items()}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="PATCH",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json", "x-goog-user-project": P})
    with urllib.request.urlopen(req) as r: print("OK", doc, r.status)
print("FERTIG_FIX")
