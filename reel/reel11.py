# Ja-Wort Reel 11 – echte Antrags-Fotos im Schnee (Unsplash-Lizenz), schlicht & schnell geschnitten
# Läuft in der Cloud Shell:  python3 reel10.py [stills]
import os, sys, math, shutil, subprocess, urllib.request, urllib.parse, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.expanduser("~/reels/"); os.makedirs(OUT, exist_ok=True)
CACHE = os.path.expanduser("~/reelimg/"); os.makedirs(CACHE, exist_ok=True)
W, H, FPS, TOTAL = 1080, 1920, 30, 22.0
serif = lambda s: ImageFont.truetype(D + "/CrimsonText-SemiBoldItalic.ttf", s)
sans = lambda s, w="sb": ImageFont.truetype(D + {"sb": "/Inter-SemiBold.otf", "b": "/Inter-Bold.otf"}[w], s)
GOLD = (232, 196, 120); CREAM = (255, 246, 248); BERRY = (106, 31, 63)
rng = np.random.default_rng(5)

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def win(t, a, b, fi=.5, fo=.5): return clamp((t - a) / fi) * clamp((b - t) / fo)

# ---------- photos (Unsplash licence: free, also commercial, no attribution required) ----------
PHOTOS = {
    "ring": ("photo-1550211924-42cfe138f144", .5, .55), "sprung": ("photo-1643231285257-ff5cf9997113", .5, .5),
    "matterhorn": ("photo-1559435578-231f6137aac5", .45, .5), "huckepack": ("photo-1588887643758-5cc0fea26678", .5, .5),
    "wald": ("photo-1647921670462-07840d25cf76", .55, .5), "berge": ("photo-1523402836894-9451715e9e45", .5, .5),
}
def fetch(pid):
    fn = CACHE + "unsplash_" + pid + ".jpg"
    if not os.path.exists(fn):
        req = urllib.request.Request("https://images.unsplash.com/" + pid + "?w=2600&q=90&fm=jpg", headers={"User-Agent": "Mozilla/5.0 JaWortReel"})
        with urllib.request.urlopen(req) as r, open(fn, "wb") as f: f.write(r.read())
    return cv2.imread(fn)
OS = 1.12  # oversize for ken-burns
def cover(img, fx, fy):
    tw, th = int(W * OS), int(H * OS); h, w = img.shape[:2]; s = max(tw / w, th / h)
    img = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA); h, w = img.shape[:2]
    x0 = int(clamp(fx * w - tw / 2, 0, w - tw)); y0 = int(clamp(fy * h - th / 2, 0, h - th))
    return img[y0:y0 + th, x0:x0 + tw].copy()
P = {k: cover(fetch(t), fx, fy) for k, (t, fx, fy) in PHOTOS.items()}
def dark(img, k): return np.clip(img.astype(np.float32) * (1 - k), 0, 255).astype(np.uint8)
P["wald_bg"] = cv2.GaussianBlur(dark(P["wald"], .35), (0, 0), 10)
P["berge_bg"] = dark(P["berge"], .5)

def kb(img, p, z0=1.0, z1=1.08, dx=0, dy=0):
    z = z0 + (z1 - z0) * p; h, w = img.shape[:2]; s = z / OS
    cx, cy = w / 2 + dx * p, h / 2 + dy * p
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# hard cuts, slow push-in; first shot starts with a quick punch-in
SHOTS = [(0.0, 2.2, "ring", 1.0, 1.06, 0, 0), (2.2, 3.8, "sprung", 1.0, 1.05, 0, 0), (3.8, 5.3, "matterhorn", 1.0, 1.05, 0, 10),
         (5.3, 7.2, "huckepack", 1.0, 1.06, 0, 0), (7.2, 10.8, "wald_bg", 1.0, 1.03, 0, 0), (10.8, 13.5, "berge_bg", 1.0, 1.05, 0, 0)]
TOTAL = 13.5

# ---------- text ----------
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def to_np(L):
    a = np.asarray(L, np.uint8); return a[..., :3][..., ::-1].astype(np.float32), a[..., 3:4].astype(np.float32) / 255
def shadowed(L, k=.7):
    a = L.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * k))
    out = Image.composite(Image.new("RGBA", L.size, (16, 6, 20, 255)), Image.new("RGBA", L.size, (16, 6, 20, 0)), a); out.alpha_composite(L); return out
def ig(lines, y0=330, size=66, box=False):
    L = layer(); d = ImageDraw.Draw(L); f = sans(size, "b"); lh = int(size * (1.5 if box else 1.22))
    for i, s in enumerate(lines):
        y = y0 + i * lh
        if box:
            bb = d.textbbox((W / 2, y), s, font=f, anchor="mm"); d.rounded_rectangle([bb[0] - 22, bb[1] - 14, bb[2] + 22, bb[3] + 14], 18, fill=(255, 255, 255, 255))
            d.text((W / 2, y), s, font=f, fill=(20, 20, 20, 255), anchor="mm")
        else:
            d.text((W / 2, y), s, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return to_np(L if box else shadowed(L, .6))
T1 = ig(["POV: Er hat gefragt.", "Mitten im Schnee 💍".replace(" 💍", "")], 300, 70, box=True)
T2 = ig(["Sie hat JA gesagt"], 300, 70, box=True)
T3 = ig(["…und dann kam die Frage:", "Wie planen wir das jetzt?"], 300, 62, box=True)
T4 = ig(["Ganz einfach:", "Startklar in 3 Schritten"], 200, 62)
T5 = ig(["Alle Gäste auf einmal", "eintragen – in Sekunden"], 200, 62)
def comp(fr, lay, alpha, dy=0):
    if alpha <= 0.003: return fr
    rgb, a = lay
    if dy:
        M = np.float32([[1, 0, 0], [0, 1, dy]]); rgb = cv2.warpAffine(rgb, M, (W, H)); a = cv2.warpAffine(a, M, (W, H))[..., None]
    a = a * alpha; return fr * (1 - a) + rgb * a

# phone
SW = 600; SCALE = SW / 936.0; SHH = int(round(2026 * SCALE)); PX = (W - SW) // 2; PY = 560; BEZ = 17; RAD = 66
def phone(shot):
    sc = cv2.resize(cv2.imread(D + "/" + shot + ".png"), (SW, SHH), interpolation=cv2.INTER_AREA)
    L = layer(); sh = layer(); ImageDraw.Draw(sh).rounded_rectangle([PX - BEZ, PY - BEZ + 30, PX + SW + BEZ, PY + SHH + BEZ + 40], RAD + BEZ, fill=(10, 4, 16, 170))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(34))); d = ImageDraw.Draw(L)
    d.rounded_rectangle([PX - BEZ, PY - BEZ, PX + SW + BEZ, PY + SHH + BEZ], RAD + BEZ, fill=(24, 12, 18, 255))
    m = Image.new("L", (SW, SHH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SHH - 1], RAD, fill=255)
    L.paste(Image.fromarray(sc[..., ::-1]).convert("RGBA"), (PX, PY), m)
    ImageDraw.Draw(L).rounded_rectangle([PX + SW / 2 - 80, PY + 15, PX + SW / 2 + 80, PY + 58], 22, fill=(10, 5, 8, 255)); return to_np(L)
PH1, PH2 = phone("a_onb"), phone("b_bulk")

def end_layers():
    out = []
    L = layer(); s = 780; r = Image.new("RGBA", (s, s), (0, 0, 0, 0)); rd = ImageDraw.Draw(r); R = s * .3; w = int(s * .05)
    rd.ellipse([s * .38 - R, s * .55 - R, s * .38 + R, s * .55 + R], outline=GOLD, width=w); rd.ellipse([s * .62 - R, s * .45 - R, s * .62 + R, s * .45 + R], outline=CREAM, width=w)
    L.alpha_composite(r.resize((260, 260), Image.LANCZOS), (W // 2 - 130, 470)); out.append(to_np(shadowed(L, .5)))
    L = layer(); ImageDraw.Draw(L).text((W / 2, 880), "Ja-Wort", font=serif(210), fill=CREAM + (255,), anchor="mm"); out.append(to_np(shadowed(L)))
    L = layer(); ImageDraw.Draw(L).text((W / 2, 1030), "Frisch verlobt? Kostenlos starten", font=sans(44), fill=GOLD + (255,), anchor="mm"); out.append(to_np(shadowed(L)))
    L = layer(); dd = ImageDraw.Draw(L); dd.rounded_rectangle([W / 2 - 230, 1140, W / 2 + 230, 1250], 55, fill=CREAM + (255,))
    dd.text((W / 2, 1196), "Link in Bio", font=sans(50, "b"), fill=BERRY + (255,), anchor="mm")
    dd.text((W / 2, 1320), "iPhone-App  ·  im Browser für Android & PC", font=sans(34), fill=(250, 232, 240, 255), anchor="mm"); out.append(to_np(shadowed(L)))
    return out
END = end_layers()
def frame(t):
    for a, b_, k, z0, z1, dx, dy in SHOTS:
        if a - 1e-6 <= t < b_ or (b_ == TOTAL and t >= a):
            p = (t - a) / (b_ - a)
            if k == "ring": z0 = 1.0 + .14 * (1 - ease(t / .35))  # punch-in at the very start
            fr = kb(P[k], p, z0, z1, dx, dy).astype(np.float32); break
    if t < 2.2: fr = comp(fr, T1, 1)
    elif t < 3.8: fr = comp(fr, T2, 1)
    elif 5.3 <= t < 7.2: fr = comp(fr, T3, 1)
    if 7.2 <= t < 10.8:
        pr = ease((t - 7.2) / .45); dy = int(500 * (1 - pr))
        if t < 9.0: fr = comp(fr, PH1, 1, dy); fr = comp(fr, T4, 1)
        else: fr = comp(fr, PH2, 1, dy); fr = comp(fr, T5, 1)
    if t >= 10.8:
        for lay, a0 in zip(END, [10.8, 10.95, 11.15, 11.35]): fr = comp(fr, lay, ease((t - a0) / .35))
    return np.clip(fr, 0, 255).astype(np.uint8)

def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

if __name__ == "__main__":
    ts = [0.1, 1.2, 3.0, 4.5, 6.2, 8.0, 9.8, 12.5]; ims = [cv2.resize(frame(t), (270, 480)) for t in ts]
    cv2.imwrite(OUT + "reel11-vorschau.jpg", np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("FERTIG_STILLS", flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "stills": sys.exit()
    FF = ffmpeg(); n = int(TOTAL * FPS); tmp = OUT + "tmp.mp4"
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", D + "/track11.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 60 == 0: print("frame", i, "/", n, flush=True)
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, OUT + "JaWort-Reel-11-Antrag-Schnee.mp4"); print("FERTIG_REEL")
