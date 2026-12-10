#!/usr/bin/env python3
# Veröffentlicht ~/jw/public auf Firebase Hosting über die REST-API (mit gcloud-Anmeldung)
import os, gzip, hashlib, json, subprocess, urllib.request
SITE = "ja-wort-hochzeitsplaner"
TOKEN = subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()
H = {"Authorization": "Bearer " + TOKEN, "x-goog-user-project": SITE}
API = "https://firebasehosting.googleapis.com/v1beta1/"
def call(method, url, body=None, ctype="application/json"):
    data = json.dumps(body).encode() if isinstance(body, (dict, list)) else body
    req = urllib.request.Request(url, data=data, method=method, headers={**H, "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read().decode(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:800]); raise
v = call("POST", API + "sites/" + SITE + "/versions", {"config": {"headers": [{"glob": "**/*.html", "headers": {"Cache-Control": "no-cache"}}, {"glob": "/.well-known/assetlinks.json", "headers": {"Content-Type": "application/json"}}, {"glob": "/android/**", "headers": {"Access-Control-Allow-Origin": "*", "Cache-Control": "no-cache"}}]}})["name"]
print("version", v)
root = os.path.expanduser("~/jw/public"); files = {}; blobs = {}
for dp, dn, fn in os.walk(root):
    for f in fn:
        p = os.path.join(dp, f); rel = "/" + os.path.relpath(p, root).replace(os.sep, "/")
        raw = open(p, "rb").read(); gz = gzip.compress(raw, mtime=0)
        h = hashlib.sha256(gz).hexdigest(); files[rel] = h; blobs[h] = gz
r = call("POST", API + v + ":populateFiles", {"files": files})
for h in r.get("uploadRequiredHashes", []):
    call("POST", r["uploadUrl"] + "/" + h, blobs[h], "application/octet-stream"); print("upload", h[:10])
call("PATCH", API + v + "?update_mask=status", {"status": "FINALIZED"})
rel = call("POST", API + "sites/" + SITE + "/releases?versionName=" + v, {})
print("released", rel.get("name"))
print("FERTIG_DEPLOY https://" + SITE + ".web.app")
