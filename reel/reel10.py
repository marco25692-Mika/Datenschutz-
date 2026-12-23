# Ja-Wort Reel 10 – "Antrag in den Bergen" aus freien CC0-Fotos (Wikimedia Commons / Unsplash)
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

# ---------- photos (all CC0) : title, focus-x, focus-y ----------
PHOTOS = {
    "gipfel": ("Mountain High (Unsplash).jpg", .55, .5),
    "paar": ("Backlit by snow (Unsplash).jpg", .5, .55),
    "ring": ("Engagement ring on Vancouver bride (Unsplash).jpg", .30, .55),
    "glueck": ("Hugging in the winter (Unsplash).jpg", .5, .45),
    "abend": ("Mountain Sunset (Unsplash).jpg", .5, .5),
    "ende": ("Sunset over a summit in Silverthorne (Unsplash).jpg", .62, .5),
}
def fetch(title):
    fn = CACHE + title.replace(" ", "_")
    if not os.path.exists(fn):
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(title) + "?width=3200"
        req = urllib.request.Request(url, headers={"User-Agent": "JaWortReel/1.0 (haas_marco@gmx.net)"})
        with urllib.request.urlopen(req) as r, open(fn, "wb") as f: f.write(r.read())
    return cv2.imread(fn)
OS = 1.12  # oversize for ken-burns
def cover(img, fx, fy):
    tw, th = int(W * OS), int(H * OS); h, w = img.shape[:2]; s = max(tw / w, th / h)
    img = cv2.resize(img, (int(w * s + .5), int(h * s + .5)), interpolation=cv2.INTER_AREA); h, w = img.shape[:2]
    x0 = int(clamp(fx * w - tw / 2, 0, w - tw)); y0 = int(clamp(fy * h - th / 2, 0, h - th))
    return img[y0:y0 + th, x0:x0 + tw].copy()
P = {k: cover(fetch(t), fx, fy) for k, (t, fx, fy) in PHOTOS.items()}
# gentle warm/romantic grade
def grade(img, warm=1.0, dark=0.0):
    f = img.astype(np.float32)
    f[..., 2] *= 1 + .06 * warm; f[..., 0] *= 1 - .04 * warm
    return np.clip(f * (1 - dark), 0, 255).astype(np.uint8)
P = {k: grade(v) for k, v in P.items()}
P["abend_bg"] = cv2.GaussianBlur(grade(P["abend"], .5, .38), (0, 0), 9)
P["ende_bg"] = grade(P["ende"], .4, .45)

def kb(img, p, z0=1.0, z1=1.08, dx=0, dy=0):
    """ken-burns: zoom z0->z1 around centre with small pan; output W x H"""
    z = z0 + (z1 - z0) * eio(p); h, w = img.shape[:2]
    s = z / OS  # img is OS times bigger than output
    cx, cy = w / 2 + dx * eio(p), h / 2 + dy * eio(p)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# (start, end, key, z0, z1, dx, dy)
SHOTS = [(0.0, 4.4, "gipfel", 1.0, 1.10, 30, 20), (3.8, 8.8, "paar", 1.04, 1.12, 0, -20), (8.2, 11.4, "ring", 1.0, 1.09, 20, 0),
         (10.8, 13.4, "glueck", 1.02, 1.10, -20, 0), (12.8, 18.6, "abend_bg", 1.0, 1.05, 0, 0), (18.0, 22.0, "ende_bg", 1.0, 1.06, 0, -20)]
XF = .6

# ---------- text ----------
def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def to_np(L):
    a = np.asarray(L, np.uint8); return a[..., :3][..., ::-1].astype(np.float32), a[..., 3:4].astype(np.float32) / 255
def shadowed(L, k=.7):
    a = L.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * k))
    out = Image.composite(Image.new("RGBA", L.size, (16, 6, 20, 255)), Image.new("RGBA", L.size, (16, 6, 20, 0)), a); out.alpha_composite(L); return out
def head(lines, sub=None, size=130, y0=250, subcol=GOLD):
    L = layer(); dd = ImageDraw.Draw(L)
    for i, s in enumerate(lines): dd.text((W / 2, y0 + i * (size + 4)), s, font=serif(size), fill=CREAM + (255,), anchor="mm")
    if sub: dd.text((W / 2, y0 + len(lines) * (size + 4) + 16), sub, font=sans(42), fill=subcol + (255,), anchor="mm")
    return to_np(shadowed(L))
T1 = head(["Ganz oben."], "Schnee, Stille – und Herzklopfen.", 150, subcol=CREAM)
T2 = head(["Die eine Frage …"], None, 140, 1560)
def ja():
    L = layer(); ImageDraw.Draw(L).text((W / 2, 600), "JA!", font=serif(340), fill=GOLD + (255,), anchor="mm")
    g = L.filter(ImageFilter.GaussianBlur(26)); out = shadowed(L, .5); out.alpha_composite(g); out.alpha_composite(L); return to_np(out)
T3 = ja()
T3b = head(["Herzlichen", "Glückwunsch!"], None, 120, 1500)
T4 = head(["Und jetzt?"], "Startklar in 3 Schritten", 130, 190)
T5 = head(["Alle Gäste"], "auf einmal eintragen – in Sekunden", 130, 190)
def comp(fr, lay, alpha, dy=0):
    if alpha <= 0.003: return fr
    rgb, a = lay
    if dy:
        M = np.float32([[1, 0, 0], [0, 1, dy]]); rgb = cv2.warpAffine(rgb, M, (W, H)); a = cv2.warpAffine(a, M, (W, H))[..., None]
    a = a * alpha; return fr * (1 - a) + rgb * a

# hearts
def heart_sprite(sz, col):
    s = sz * 4; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = s * .26
    d.ellipse([s * .5 - 2 * r, s * .2, s * .5, s * .2 + 2 * r], fill=col); d.ellipse([s * .5, s * .2, s * .5 + 2 * r, s * .2 + 2 * r], fill=col)
    d.polygon([(s * .5 - 2 * r + s * .02, s * .2 + r * 1.25), (s * .5 + 2 * r - s * .02, s * .2 + r * 1.25), (s * .5, s * .92)], fill=col)
    a = np.asarray(im.resize((sz, sz), Image.LANCZOS)).astype(np.float32); return a[..., :3][..., ::-1], a[..., 3:4] / 255
HEARTS = [heart_sprite(z, c) for z, c in [(36, (255, 170, 190, 255)), (50, GOLD + (255,)), (28, (255, 232, 238, 255))]]
NH = 30; HX = rng.uniform(120, W - 120, NH); HT = rng.uniform(8.7, 10.8, NH); HK = rng.integers(0, 3, NH); HV = rng.uniform(170, 300, NH); HW = rng.uniform(0, 6.28, NH)
def blit(fr, spr, x, y, al):
    rgb, a = spr; h, w = a.shape[:2]; x0, y0 = int(x - w / 2), int(y - h / 2)
    if x0 < 0 or y0 < 0 or x0 + w > W or y0 + h > H: return
    a = a * al; fr[y0:y0 + h, x0:x0 + w] = fr[y0:y0 + h, x0:x0 + w] * (1 - a) + rgb * a

# snow
NF = 240; FX = rng.uniform(0, W, NF); FY = rng.uniform(0, H, NF); FZ = rng.choice([0, 1, 2], NF, p=[.5, .35, .15])
FSP = np.array([55, 100, 170])[FZ] * rng.uniform(.8, 1.2, NF); FRAD = np.array([2, 3, 5])[FZ]; FPH = rng.uniform(0, 6.28, NF); FAL = np.array([.5, .7, .85])[FZ]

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
VIG = None
def vignette():
    y, x = np.mgrid[0:H, 0:W]; d = np.hypot((x - W / 2) / (W * .75), (y - H / 2) / (H * .7))
    return (1 - np.clip(d - .45, 0, 1) * .55)[..., None].astype(np.float32)
VIG = vignette()

def frame(t):
    fr = None
    for a, b, k, z0, z1, dx, dy in SHOTS:
        if a - .001 <= t <= b:
            im = kb(P[k], (t - a) / (b - a), z0, z1, dx, dy).astype(np.float32)
            al = clamp((t - a) / XF) if a > 0 else 1.0
            fr = im if fr is None else fr * (1 - al) + im * al
    fr = fr * VIG
    for i in range(NF):
        yv = (FY[i] + FSP[i] * t) % (H + 40) - 20; xv = (FX[i] + 30 * math.sin(t * .9 + FPH[i]) * (1 + FZ[i])) % W
        c = fr[int(clamp(yv, 0, H - 1)), int(xv)]; v = FAL[i]
        cv2.circle(fr, (int(xv), int(yv)), int(FRAD[i]), tuple(float(cc * (1 - v) + 255 * v) for cc in c), -1, cv2.LINE_AA)
    fr = comp(fr, T1, win(t, .4, 4.0, .7, .4), int(-20 * ease((t - .4) / 1)))
    fr = comp(fr, T2, win(t, 4.6, 8.3, .6, .4))
    if 8.5 < t < 11.2:
        fr = comp(fr, T3, win(t, 8.5, 11.1, .3, .4), int(30 * (1 - ease((t - 8.5) / .45))))
        for i in range(NH):
            lt = t - HT[i]
            if 0 < lt < 3: blit(fr, HEARTS[HK[i]], HX[i] + 30 * math.sin(lt * 2 + HW[i]), 1700 - HV[i] * lt * 1.5, clamp(lt / .3) * clamp((3 - lt) / .8))
    fr = comp(fr, T3b, win(t, 11.0, 13.1, .4, .4))
    if 13.0 < t < 18.6:
        pr = ease((t - 13.1) / .7); dy = int(700 * (1 - pr) + 900 * eio((t - 18.0) / .6))
        if t < 15.5: fr = comp(fr, PH1, 1, dy)
        elif t < 16.1: k = clamp((t - 15.5) / .6); fr = comp(comp(fr, PH1, 1 - k, dy), PH2, k, dy)
        else: fr = comp(fr, PH2, 1, dy)
        fr = comp(fr, T4, win(t, 13.3, 15.6, .5, .3)); fr = comp(fr, T5, win(t, 15.8, 18.3, .4, .3))
    if t > 18.3:
        for lay, a0 in zip(END, [18.4, 18.7, 19.1, 19.5]): fr = comp(fr, lay, ease((t - a0) / .6), int(30 * (1 - ease((t - a0) / .6))))
    return np.clip(fr, 0, 255).astype(np.uint8)

def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

if __name__ == "__main__":
    ts = [1.5, 6.5, 9.6, 12.2, 14.5, 17, 20.8]; ims = [cv2.resize(frame(t), (270, 480)) for t in ts]
    cv2.imwrite(OUT + "reel10-vorschau.jpg", np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("FERTIG_STILLS", flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "stills": sys.exit()
    FF = ffmpeg(); n = int(TOTAL * FPS); tmp = OUT + "tmp.mp4"
    p = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", D + "/track10.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 60 == 0: print("frame", i, "/", n, flush=True)
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, OUT + "JaWort-Reel-10-Antrag-Berge.mp4"); print("FERTIG_REEL")
