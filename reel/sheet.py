# Lädt Mixkit-Clips (Mixkit Stock Video Free License) und baut Kontaktbögen zur Auswahl der Szenen
import os, subprocess, urllib.request, cv2, numpy as np, sys
C = os.path.expanduser("~/reelvid/"); os.makedirs(C, exist_ok=True); OUT = os.path.expanduser("~/reels/"); os.makedirs(OUT, exist_ok=True)
IDS = sys.argv[1:] or ["51646", "51645", "51648"]
for i in IDS:
    fn = C + i + ".mp4"
    if not os.path.exists(fn):
        for q in ["1080", "720"]:
            try:
                req = urllib.request.Request(f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4", headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req) as r, open(fn, "wb") as f: f.write(r.read())
                print("ok", i, q); break
            except Exception as e: print("fail", i, q, e)
    cap = cv2.VideoCapture(fn); fps = cap.get(5); n = int(cap.get(7)); dur = n / fps; tiles = []
    t = 0.0
    while t < dur:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: break
        fr = cv2.resize(fr, (320, 180)); cv2.putText(fr, f"{t:.0f}s", (6, 24), 0, .8, (0, 255, 255), 2); tiles.append(fr); t += 2
    while len(tiles) % 6: tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[k:k + 6]) for k in range(0, len(tiles), 6)]
    cv2.imwrite(OUT + f"sheet-{i}.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80]); print("sheet", i, round(dur, 1), cap.get(3), cap.get(4))
print("FERTIG_SHEET")
