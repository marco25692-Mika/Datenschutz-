# Ja-Wort Reel 14 – „Dienstleister finden“ – Bild-Slideshow aus frei lizenzierten Commons-Fotos + eigene Musik (track14)
# Cloud Shell:  python3 reel14.py loc=loc03 foto=foto01 blumen=blumen02 torte=torte00 paar=paar04 [stills]
import os, sys, json, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get("REEL14_SRC", os.path.expanduser("~/reel14/"))
OUT = os.environ.get("REEL14_OUT", os.path.expanduser("~/reels/")); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
sans = lambda s: ImageFont.truetype(D + "/Inter-Bold.otf", s); semi = lambda s: ImageFont.truetype(D + "/Inter-SemiBold.otf", s)
serif = lambda s: ImageFont.truetype(D + "/CrimsonText-SemiBoldItalic.ttf", s)
GOLD = (232, 196, 120); CREAM = (255, 246, 248); BERRY = (106, 31, 63)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3

args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
PICK = {k: args.get(k, k + "00") for k in ["loc", "foto", "blumen", "torte", "paar"]}
SCENES = [("loc", ["Die Traum-Location?"]), ("foto", ["Der perfekte Fotograf?"]), ("blumen", ["Blumen, die begeistern?"]),
          ("torte", ["Und die Torte?"]), ("paar", ["Findet alles in eurer Nähe –", "mit Ja-Wort"])]
SEG, XF, END = 2.8, 0.4, 3.6

def load(key):
    im = Image.open(SRC + PICK[key] + ".jpg").convert("RGB"); w, h = im.size
    s = max(W * 1.12 / w, H * 1.12 / h); im = im.resize((int(w * s + 1), int(h * s + 1)), Image.LANCZOS)
    a = np.asarray(im, np.float32); return np.clip(a * 1.04 + 3, 0, 255)
def kenburns(a, p, zin=True):
    h, w = a.shape[:2]; z = 1 + .08 * (p if zin else 1 - p)
    cw, ch = int(w / z * (W * 1.0 / (W * 1.12)) * 1.12 / 1.12), 0
    sc = max(W / w, H / h) * z; cw = int(W / sc); ch = int(H / sc)
    x0 = (w - cw) // 2; y0 = (h - ch) // 2
    return np.asarray(Image.fromarray(a[y0:y0 + ch, x0:x0 + cw].astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)

def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def to_np(L): a = np.asarray(L, np.float32); return a[..., :3], a[..., 3:4] / 255
def shadowed(L, k=.65):
    al = L.split()[3].filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * k))
    o = Image.composite(Image.new("RGBA", L.size, (12, 4, 10, 255)), Image.new("RGBA", L.size, (12, 4, 10, 0)), al); o.alpha_composite(L); return o
def caption(lines):
    L = layer(); d = ImageDraw.Draw(L); y = 360
    for i, s in enumerate(lines):
        last = len(lines) > 1 and i == len(lines) - 1
        f = serif(118) if last else sans(70); d.text((W / 2, y), s, font=f, fill=(GOLD if last else CREAM) + (255,), anchor="mm"); y += 130
    return to_np(shadowed(L))
def grad():
    g = np.zeros((H, W, 1), np.float32); ys = np.arange(H)[:, None, None] / H
    return np.clip(.62 - ys * 1.6, 0, .62) + np.clip((ys - .8) * 2, 0, .4)
GR = grad()
def comp(fr, lay, al):
    if al <= .003: return fr
    rgb, a = lay; a = a * al; return fr * (1 - a) + rgb * a

def end_layers():
    out = []
    L = layer(); s = 700; r = Image.new("RGBA", (s, s), (0, 0, 0, 0)); rd = ImageDraw.Draw(r); R = s * .3; w = int(s * .05)
    rd.ellipse([s * .38 - R, s * .55 - R, s * .38 + R, s * .55 + R], outline=GOLD, width=w); rd.ellipse([s * .62 - R, s * .45 - R, s * .62 + R, s * .45 + R], outline=CREAM, width=w)
    L.alpha_composite(r.resize((220, 220), Image.LANCZOS), (W // 2 - 110, 470)); out.append(to_np(L))
    L = layer(); d = ImageDraw.Draw(L); d.text((W / 2, 820), "Dienstleister", font=serif(140), fill=CREAM + (255,), anchor="mm")
    d.text((W / 2, 960), "in eurer Nähe finden", font=serif(104), fill=CREAM + (255,), anchor="mm"); out.append(to_np(L))
    L = layer(); d = ImageDraw.Draw(L)
    for i, t in enumerate(["Locations · Fotografen · Floristik", "Torten · DJs · Trauredner & mehr"]):
        d.text((W / 2, 1110 + i * 62), t, font=semi(40), fill=GOLD + (255,), anchor="mm")
    out.append(to_np(L))
    L = layer(); d = ImageDraw.Draw(L); d.rounded_rectangle([W / 2 - 250, 1300, W / 2 + 250, 1410], 55, fill=CREAM + (255,))
    d.text((W / 2, 1356), "Link in Bio", font=sans(50), fill=BERRY + (255,), anchor="mm")
    d.text((W / 2, 1490), "Ja-Wort Hochzeitsplaner · iPhone & Browser", font=semi(34), fill=CREAM + (230,), anchor="mm"); out.append(to_np(L))
    return out

def frames():
    imgs = [load(k) for k, _ in SCENES]; caps = [caption(t) for _, t in SCENES]; endl = end_layers()
    n = int(SEG * FPS); nx = int(XF * FPS); t = 0
    bg_end = np.zeros((H, W, 3), np.float32) + np.array(BERRY, np.float32)
    for i in range(len(SCENES)):
        for k in range(n):
            p = k / (n + nx); fr = kenburns(imgs[i], p, i % 2 == 0); fr = fr * (1 - GR * .9)
            if k >= n - nx:   # Überblendung zur nächsten Szene / zum Schluss
                q = (k - (n - nx)) / nx
                nxt = bg_end if i == len(SCENES) - 1 else kenburns(imgs[i + 1], 0, (i + 1) % 2 == 0) * (1 - GR * .9)
                fr = fr * (1 - q) + nxt * q
            ca = ease(k / (.35 * FPS)) * (1 - clamp((k - (n - nx)) / nx))
            if i == len(SCENES) - 1 and len(SCENES[i][1]) > 1:
                rgb, a = caps[i]; fr = comp(fr, caps[i], ca)
            else: fr = comp(fr, caps[i], ca)
            yield t, fr; t += 1 / FPS
    m = int(END * FPS)
    for k in range(m):
        fr = bg_end.copy()
        for lay, a0 in zip(endl, [0, .15, .4, .7]): fr = comp(fr, lay, ease((k / FPS - a0) / .4))
        yield t, fr; t += 1 / FPS

def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

if __name__ == "__main__":
    total = len(SCENES) * SEG + END
    if "stills" in sys.argv:
        want = [0.6, 3.4, 6.2, 9.0, 11.8, 15.2, 16.8]; got = []
        for t, fr in frames():
            if want and t >= want[0]: got.append(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((270, 480))); want.pop(0)
        sheet = Image.new("RGB", (270 * len(got), 480)); [sheet.paste(g, (i * 270, 0)) for i, g in enumerate(got)]
        sheet.save(OUT + "reel14-vorschau.jpg", quality=88); print("FERTIG_STILLS", round(total, 1)); sys.exit()
    tmp = OUT + "tmp14.mp4"
    p = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", D + "/track14.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-af", f"afade=t=out:st={total - 1.5}:d=1.5", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for t, fr in frames(): p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0:
        os.replace(tmp, OUT + "JaWort-Reel-14-Dienstleister.mp4")
        cr = json.load(open(SRC + "credits.json")) if os.path.exists(SRC + "credits.json") else {}
        with open(OUT + "JaWort-Reel-14-Bildnachweise.txt", "w") as f:
            for k in PICK.values():
                c = cr.get(k + ".jpg", {}); f.write(f"{c.get('title', k)} – {c.get('artist', '')} – {c.get('lic', '')} – {c.get('url', '')}\n")
        print("FERTIG_REEL", round(total, 1))
