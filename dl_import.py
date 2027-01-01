#!/usr/bin/env python3
"""Trägt recherchierte Hochzeitslocations ins Dienstleister-Verzeichnis ein (Cloud Shell, Admin-Zugang).
Quelle aller Angaben: die eigene Webseite der jeweiligen Location (Stand 30.12.2026).
Bestehende Einträge (gleiche ID) werden nicht überschrieben."""
import json, subprocess, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone

P = "ja-wort-hochzeitsplaner"
BASE = f"https://firestore.googleapis.com/v1/projects/{P}/databases/(default)/documents/dienstleister"

L = [
 dict(id="hofgut-maisenburg-hayingen", name="Hofgut Maisenburg", plz="72534", ort="Hayingen", adr="Maisenburg 1",
      webseite="https://www.maisenburg.de", instagram="@hofgutmaisenburg", email="info@maisenburg.de", telefon="07386 97700-10",
      beschreibung="Historisches Bio-Hofgut auf der Schwäbischen Alb mit Scheune, Innenhof und viel Platz im Grünen. Freie Trauung, Feier und Übernachtung im eigenen Naturhotel an einem Ort."),
 dict(id="hofgut-uhenfels-bad-urach", name="Hofgut Uhenfels", plz="72574", ort="Bad Urach", adr="Uhenfels 4",
      webseite="https://www.uhenfels.de", instagram="", email="info@uhenfels.de", telefon="07381 930942",
      beschreibung="Ruhig gelegener Bauernhof oberhalb von Bad Urach-Seeburg mit Festscheune für Feiern im ländlichen Stil, umgeben von der Natur der Schwäbischen Alb."),
 dict(id="remontedepot-heroldstatt", name="Remontedepot", plz="72535", ort="Heroldstatt", adr="Remontedepot, Breithülen",
      webseite="https://www.remontedepot.com", instagram="@remontedepot", email="info@remontedepot.com", telefon="07333 925799-63",
      beschreibung="Weitläufiges historisches Gelände auf der Schwäbischen Alb mit mehreren Räumen und Hallen – für kleine wie für sehr große Hochzeiten."),
 dict(id="weingut-steinbachhof-vaihingen", name="Weingut Steinbachhof", plz="71665", ort="Vaihingen an der Enz", adr="Hofgut Steinbachhof 1",
      webseite="https://www.steinbachhof.de", instagram="@weingutsteinbachhof", email="info@steinbachhof.de", telefon="07042 3705870",
      beschreibung="Weingut mit großem Außenbereich für Gartenhochzeiten und freie Trauungen, drinnen Platz für bis zu 350 Gäste."),
 dict(id="hofschuir-bondorf", name="Hofschuir", plz="71149", ort="Bondorf", adr="Wurmfeld 9",
      webseite="https://www.hofschuir.de", instagram="@hofschuir", email="", telefon="07457 7322815",
      beschreibung="Eventscheune auf einem Aussiedlerhof mit bis zu 150 Sitzplätzen innen, großer Terrasse und Fläche für eine freie Trauung im Freien."),
 dict(id="waldgefluester-huelben", name="Waldgeflüster Eventlocation", plz="72584", ort="Hülben", adr="Kaltentalstraße 52",
      webseite="https://www.waldgefluester-events.de", instagram="@waldgefluester_eventlocation", email="anfrage@waldgefluester-events.de", telefon="0173 6149896",
      beschreibung="Eventlocation am Waldrand auf der Schwäbischen Alb – für Hochzeiten mit freier Trauung und Feier im Grünen."),
 dict(id="scheunenwirtin-bartholomae", name="Scheunenwirtin", plz="73566", ort="Bartholomä", adr="Helmut-Ginzkey-Weg 10",
      webseite="https://www.scheunenwirtin.de", instagram="@scheunenwirtin", email="info@scheunenwirtin.de", telefon="07173 9152220",
      beschreibung="Hofgut auf der Ostalb mit Scheune, Werkstatt und großem Kuhstall als Feierräume – für Hochzeiten mit bis zu 130 Gästen."),
 dict(id="alte-weberei-reutlingen", name="Alte Weberei", plz="72766", ort="Reutlingen", adr="Neckartenzlinger Str. 110",
      webseite="https://www.alteweberei.events", instagram="@alteweberei.events", email="info@alteweberei.events", telefon="07127 7998982",
      beschreibung="Eventlocation in einer ehemaligen Weberei mit Hochzeitssuite und Außenbereich für die freie Trauung – auch für große Gesellschaften."),
 dict(id="eselsmuehle-musberg", name="Eselsmühle", plz="70771", ort="Leinfelden-Echterdingen", adr="Eselsmühle, Musberg",
      webseite="https://www.eselsmuehle.com", instagram="@eselsmuehle.70771", email="gastronomie@eselsmuehle.com", telefon="0711 7542805",
      beschreibung="Historische Mühle im Siebenmühlental bei Musberg – gefeiert wird im ausgebauten Kuhstall und in der Scheune."),
 dict(id="vonacht-schorndorf", name="VONACHT", plz="73614", ort="Schorndorf", adr="Karlsplatz 1",
      webseite="https://vonacht.de", instagram="@vonachtlocation", email="info@vonacht.de", telefon="0162 4702344",
      beschreibung="Location mit Dachterrasse in Schorndorf für standesamtliche und freie Trauungen – bis zu 100 Gäste sitzend."),
 dict(id="kuenkele-muehle-bad-urach", name="Künkele Mühle", plz="72574", ort="Bad Urach", adr="Münsinger Straße 134",
      webseite="https://www.kuenkele-muehle.de", instagram="@kuenkelemuehle", email="info@kuenkele-muehle.de", telefon="",
      beschreibung="Alte Mühle in Bad Urach als Location für Hochzeiten und Feiern."),
 dict(id="culinarium-uwe-foerster-reutlingen", kat="Catering", name="CULINARIUM by Uwe Förster", plz="72766", ort="Reutlingen", adr="Am Heilbrunnen 47",
      webseite="https://uwefoerster.de", instagram="@culinarium.uwefoerster", email="info@uwefoerster.de", telefon="0171 6876240",
      beschreibung="Restaurant, Event-Gastronomie und Catering aus Reutlingen – mit eigenem Hochzeits-Catering, vom Menü bis zum Büffet, in Reutlingen und überall, wo ihr feiert."),
]

def token():
    return subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True).strip()

def geocode(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "json", "limit": 1, "countrycodes": "de"})
    req = urllib.request.Request(url, headers={"User-Agent": "ja-wort-admin/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.load(r)
    time.sleep(1.2)
    return (float(j[0]["lat"]), float(j[0]["lon"])) if j else None

def sv(v): return {"stringValue": v}

tok = token()
now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
ok = skip = fail = 0
for e in L:
    pos = geocode(f'{e["adr"]}, {e["plz"]} {e["ort"]}') or geocode(f'{e["plz"]} {e["ort"]}')
    if not pos:
        print("KEIN ORT", e["id"]); fail += 1; continue
    f = {k: sv(e[k]) for k in ["name", "plz", "ort", "webseite", "instagram", "email", "telefon", "beschreibung"]}
    f.update(kategorie=sv(e.get("kat", "Location")), umkreis={"integerValue": "0"}, preisAb={"integerValue": "0"},
             lat={"doubleValue": pos[0]}, lng={"doubleValue": pos[1]}, aktiv={"booleanValue": True},
             anzeigeBis={"nullValue": None}, createdAt={"timestampValue": now},
             quelle=sv("selbst eingetragen (eigene Webseite)"))
    req = urllib.request.Request(f"{BASE}?documentId={e['id']}", data=json.dumps({"fields": f}).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json",
                                          "x-goog-user-project": P})
    try:
        urllib.request.urlopen(req, timeout=20); ok += 1; print("OK  ", e["id"], round(pos[0], 4), round(pos[1], 4))
    except urllib.error.HTTPError as err:
        if err.code == 409: skip += 1; print("GIBT ES SCHON", e["id"])
        else: fail += 1; print("FEHLER", e["id"], err.code, err.read()[:200])
print(f"FERTIG_IMPORT eingetragen={ok} schon_da={skip} fehler={fail}")
