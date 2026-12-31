# Setzt oder beendet die App-Meldung (Firestore config/meldung). Läuft in der Cloud Shell.
# Beispiele:
#   python3 meldung.py aus
#   python3 meldung.py an <id> "<titel>" "<text>" "<knopf>" premium 2027-01-05T23:00:00Z
import json, subprocess, sys, urllib.request
from datetime import datetime, timezone
P = "ja-wort-hochzeitsplaner"
URL = f"https://firestore.googleapis.com/v1/projects/{P}/databases/(default)/documents/config/meldung"
tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()
H = {"Authorization": "Bearer " + tok, "Content-Type": "application/json", "x-goog-user-project": P}
def sv(v): return {"stringValue": v}
if len(sys.argv) < 2 or sys.argv[1] not in ("an", "aus"):
    print(__doc__ or "an|aus"); sys.exit(1)
if sys.argv[1] == "aus":
    f = {"aktiv": {"booleanValue": False}}; mask = "updateMask.fieldPaths=aktiv"
else:
    _, _, mid, titel, text, knopf, ziel, *rest = sys.argv
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    f = {"aktiv": {"booleanValue": True}, "id": sv(mid), "titel": sv(titel), "text": sv(text), "knopf": sv(knopf),
         "ziel": sv(ziel), "zielgruppe": sv("ohnePremium"), "von": {"timestampValue": now}}
    if rest: f["bis"] = {"timestampValue": rest[0]}
    mask = "&".join("updateMask.fieldPaths=" + k for k in ["aktiv","id","titel","text","knopf","ziel","zielgruppe","von","bis","url"])
req = urllib.request.Request(URL + "?" + mask, data=json.dumps({"fields": f}).encode(), method="PATCH", headers=H)
with urllib.request.urlopen(req) as r: print("FERTIG_MELDUNG", r.status)
