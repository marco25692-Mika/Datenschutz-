# Korrigiert die Beschreibung in einem offenen Dienstleister-Antrag (Cloud Shell, Admin).
import json, subprocess, urllib.request
P = "ja-wort-hochzeitsplaner"
SUCHE = "Hanna Hochzeitsplanung"
NEU = "Weddingplanerin in Südtirol: Tagesbetreuung am Hochzeitstag, Locationscouting, neutrale Begleitung bei der Brautkleidsuche und Teilplanungen."
tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
H = {"Authorization": "Bearer " + tok, "Content-Type": "application/json", "x-goog-user-project": P}
base = f"https://firestore.googleapis.com/v1/projects/{P}/databases/(default)/documents/"
with urllib.request.urlopen(urllib.request.Request(base + "dienstleister_antraege?pageSize=300", headers=H)) as r:
    docs = json.load(r).get("documents", [])
treffer = [d for d in docs if SUCHE.lower() in d["fields"].get("name", {}).get("stringValue", "").lower()]
for d in treffer:
    url = "https://firestore.googleapis.com/v1/" + d["name"] + "?updateMask.fieldPaths=beschreibung"
    body = {"fields": {"beschreibung": {"stringValue": NEU}}}
    with urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), method="PATCH", headers=H)) as r:
        print("OK", d["name"].split("/")[-1], r.status)
print("FERTIG_ANTRAG", len(treffer))
