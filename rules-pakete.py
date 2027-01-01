# Ergänzt die Firestore-Regeln um Dienstleister-Pakete: /dl_bilder (öffentlich lesbar), /dl_private und /dl_bestellungen (nur Betreiber).
# Läuft in der Cloud Shell; sichert die alten Regeln vorher in ~/firestore-rules-backup-<zeit>.txt
import json, subprocess, time, urllib.request, sys

P = "ja-wort-hochzeitsplaner"
TOK = subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json", "x-goog-user-project": P}
B = "https://firebaserules.googleapis.com/v1/projects/" + P

def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, headers=H, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print("FEHLER", e.code, e.read().decode()[:800]); sys.exit(1)

rel = call("GET", B + "/releases/cloud.firestore")
rs = call("GET", "https://firebaserules.googleapis.com/v1/" + rel["rulesetName"])
f = rs["source"]["files"][0]; src = f["content"]
bk = "/home/" + subprocess.check_output(["whoami"]).decode().strip() + "/firestore-rules-backup-%d.txt" % int(time.time())
open(bk, "w").write(src); print("Backup:", bk)
if "match /dl_bilder/" in src:
    print("Paket-Regeln sind schon drin – nichts zu tun. FERTIG_RULES"); sys.exit(0)
if "function jwAdmin()" not in src:
    print("jwAdmin fehlt – abgebrochen"); sys.exit(1)

BLOCK = """
    // Dienstleister-Bilder (nur mit bezahltem Paket, geschrieben von der Server-Funktion): jeder darf lesen
    match /dl_bilder/{id} {
      allow read: if true;
      allow write: if jwAdmin();
    }
    // Zugangs-Links und Bestellungen der Dienstleister: nur der Betreiber
    match /dl_private/{id} {
      allow read: if jwAdmin();
    }
    match /dl_bestellungen/{id} {
      allow read: if jwAdmin();
    }
"""
# vor der vorletzten schließenden Klammer (Ende von "match /databases/{database}/documents") einfügen
i = src.rstrip().rfind("}")
j = src.rstrip()[:i].rstrip().rfind("}")
new = src[:j] + BLOCK.lstrip("\n").replace("\n    ", "\n    ") + "  " + src[j:]
f2 = {"name": f["name"], "content": new}
created = call("POST", B + "/rulesets", {"source": {"files": [f2]}})
print("Neues Regelwerk:", created["name"])
call("PATCH", B + "/releases/cloud.firestore", {"release": {"name": "projects/%s/releases/cloud.firestore" % P, "rulesetName": created["name"]}})
print("Regeln veröffentlicht. FERTIG_RULES")
