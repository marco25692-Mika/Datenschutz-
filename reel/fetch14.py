# Reel 14 – sucht frei lizenzierte Fotos auf Wikimedia Commons (CC0 / Public Domain / CC BY / CC BY-SA)
# und baut einen Kontaktbogen zur Auswahl.  Cloud Shell:  python3 fetch14.py
import os, json, re, urllib.request, urllib.parse
from PIL import Image, ImageDraw
C = os.path.expanduser("~/reel14/"); os.makedirs(C, exist_ok=True)
OUT = os.path.expanduser("~/reels/"); os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "JaWortReel/1.0 (https://ja-wort-hochzeitsplaner.web.app)"}
Q = {"loc": "wedding venue castle", "loc2": "wedding barn venue", "foto": "wedding photographer camera",
     "blumen": "bridal bouquet roses", "torte": "wedding cake", "paar": "wedding couple bride groom",
     "tisch": "wedding reception table decoration", "ringe": "wedding rings"}
OK = re.compile(r"^(cc0|public domain|pd|cc by(-sa)? ?\d(\.\d)?( [a-z]+)?)$", re.I)
import time
def api(q):
    time.sleep(2)
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6", "gsrsearch": q + " filetype:bitmap",
         "gsrlimit": "40", "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": "1600"}
    r = urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p), headers=UA))
    j = json.load(r)
    if "query" not in j: print("api", q, str(j)[:200])
    pages = j.get("query", {}).get("pages", {}).values(); print(q, "->", len(pages)); return pages
strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()
meta = json.load(open(C + "credits.json")) if os.path.exists(C + "credits.json") else {}
for key, q in Q.items():
    if len([k for k in os.listdir(C) if k.startswith(key) and k[len(key):len(key)+1].isdigit()]) >= 5: print(key, "vorhanden"); continue
    n = 0
    for pg in sorted(api(q), key=lambda x: x.get("index", 0)):
        ii = (pg.get("imageinfo") or [{}])[0]; em = ii.get("extmetadata", {})
        lic = strip(em.get("LicenseShortName", {}).get("value"))
        if ii.get("mime") != "image/jpeg" or ii.get("width", 0) < 1800 or ii.get("height", 0) < 1200 or not OK.match(lic): continue
        fn = f"{key}{n:02d}.jpg"
        time.sleep(1)
        try:
            with urllib.request.urlopen(urllib.request.Request(ii["thumburl"], headers=UA)) as r, open(C + fn, "wb") as f: f.write(r.read())
        except Exception as e: print("fail", fn, e); continue
        meta[fn] = {"title": pg["title"], "lic": lic, "artist": strip(em.get("Artist", {}).get("value"))[:80], "url": ii.get("descriptionurl")}
        n += 1
        if n >= 10: break
    print(key, n)
json.dump(meta, open(C + "credits.json", "w"), ensure_ascii=False, indent=1)
# Kontaktbogen
keys = sorted(meta); TW, TH = 300, 200; cols = 10
rows = {}
for k in keys: rows.setdefault(re.sub(r"\d+\.jpg$", "", k), []).append(k)
sheet = Image.new("RGB", (cols * TW, len(rows) * (TH + 24)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
for r, (grp, fs) in enumerate(sorted(rows.items())):
    for c, fn in enumerate(fs[:cols]):
        im = Image.open(C + fn).convert("RGB"); im.thumbnail((TW, TH)); sheet.paste(im, (c * TW, r * (TH + 24) + 24))
        d.text((c * TW + 4, r * (TH + 24) + 4), fn, fill=(255, 220, 0))
sheet.save(OUT + "sheet14.jpg", quality=80)
print("FERTIG_FETCH", len(meta))
