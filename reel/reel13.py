# Ja-Wort Reel 13 – Weihnachten, echte Videoclips (Mixkit Stock Video Free License), Hochformat-Schnitt
# Cloud Shell:  python3 reel12.py [stills]
import os, sys, shutil, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); V = os.path.expanduser("~/reelvid/"); OUT = os.path.expanduser("~/reels/"); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
sans = lambda s, w="b": ImageFont.truetype(D + {"sb": "/Inter-SemiBold.otf", "b": "/Inter-Bold.otf"}[w], s)
serif = lambda s: ImageFont.truetype(D + "/CrimsonText-SemiBoldItalic.ttf", s)
GOLD = (232, 196, 120); CREAM = (255, 246, 248); BERRY = (106, 31, 63)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3

# (clip, src_start, src_end, crop-centre-x 0..1, text-key)
SEGS = [("46810", 1.5, 4.6, .55, [("t1", 0)], .56), ("46607", 3.6, 6.4, .45, [("t2", 0)], .6),
        ("46409", 0.5, 4.3, .42, [("t3", 0), ("t4", 1.4)], .52), ("5762", 4.0, 6.0, .33, [], None)]
APP_LEN, END_LEN = 3.2, 3.2

def cropv(fr, cx, wf=None):
    h, w = fr.shape[:2]
    if wf:
        bg = cv2.GaussianBlur(cv2.resize(cropv(fr, cx), (W // 4, H // 4)), (0, 0), 6); bg = cv2.resize(bg, (W, H)) * .55
        cw = int(wf * w); x0 = int(clamp(cx * w - cw / 2, 0, w - cw)); hh = int(round(W * h / cw))
        fg = cv2.resize(fr[:, x0:x0 + cw], (W, hh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        y0 = (H - hh) // 2 + 60; bg[y0:y0 + hh] = np.clip(fg * 1.06 + 4, 0, 255); return bg
    cw = int(h * W / H); x0 = int(clamp(cx * w - cw / 2, 0, w - cw))
    c = fr[:, x0:x0 + cw]; c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
    f = c.astype(np.float32); f[..., 2] *= 1.04; f[..., 0] *= .97          # leicht warm
    return np.clip(f * 1.06 + 4, 0, 255)

def layer(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def to_np(L):
    a = np.asarray(L, np.uint8); return a[..., :3][..., ::-1].astype(np.float32), a[..., 3:4].astype(np.float32) / 255
def shadowed(L, k=.6):
    a = L.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * k))
    o = Image.composite(Image.new("RGBA", L.size, (10, 5, 10, 255)), Image.new("RGBA", L.size, (10, 5, 10, 0)), a); o.alpha_composite(L); return o
def ig(lines, y0=300, size=66, box=True):
    L = layer(); d = ImageDraw.Draw(L); f = sans(size); lh = int(size * (1.5 if box else 1.22))
    for i, s in enumerate(lines):
        y = y0 + i * lh
        if box:
            bb = d.textbbox((W / 2, y), s, font=f, anchor="mm"); d.rounded_rectangle([bb[0] - 22, bb[1] - 14, bb[2] + 22, bb[3] + 14], 18, fill=(255, 255, 255, 255))
            d.text((W / 2, y), s, font=f, fill=(20, 20, 20, 255), anchor="mm")
        else: d.text((W / 2, y), s, font=f, fill=(255, 255, 255, 255), anchor="mm")
    return to_np(L if box else shadowed(L))
TX = {"t1": ig(["Heiligabend zu zweit …"]), "t2": ig(["Frisch verlobt?"]), "t3": ig(["Auf der Wunschliste für 2027:"], 300, 58),
      "t4": ig(["Unsere Hochzeit"], 400, 74),
      "app1": ig(["Plant sie ganz entspannt –", "mit Ja-Wort"], 200, 60, False)}
def comp(fr, lay, al=1.0, dy=0):
    if al <= .003: return fr
    rgb, a = lay
    if dy: M = np.float32([[1, 0, 0], [0, 1, dy]]); rgb = cv2.warpAffine(rgb, M, (W, H)); a = cv2.warpAffine(a, M, (W, H))[..., None]
    a = a * al; return fr * (1 - a) + rgb * a

SW = 600; SHH = int(round(2026 * SW / 936.0)); PX = (W - SW) // 2; PY = 560; BEZ = 17; RAD = 66
def phone(shot):
    sc = cv2.resize(cv2.imread(D + "/" + shot + ".png"), (SW, SHH), interpolation=cv2.INTER_AREA)
    L = layer(); sh = layer(); ImageDraw.Draw(sh).rounded_rectangle([PX - BEZ, PY - BEZ + 30, PX + SW + BEZ, PY + SHH + BEZ + 40], RAD + BEZ, fill=(10, 4, 16, 170))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(34))); d = ImageDraw.Draw(L)
    d.rounded_rectangle([PX - BEZ, PY - BEZ, PX + SW + BEZ, PY + SHH + BEZ], RAD + BEZ, fill=(24, 12, 18, 255))
    m = Image.new("L", (SW, SHH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, SW - 1, SHH - 1], RAD, fill=255)
    L.paste(Image.fromarray(sc[..., ::-1]).convert("RGBA"), (PX, PY), m)
    ImageDraw.Draw(L).rounded_rectangle([PX + SW / 2 - 80, PY + 15, PX + SW / 2 + 80, PY + 58], 22, fill=(10, 5, 8, 255)); return to_np(L)
PH = phone("a_onb")
def end_layers():
    out = []
    L = layer(); s = 780; r = Image.new("RGBA", (s, s), (0, 0, 0, 0)); rd = ImageDraw.Draw(r); R = s * .3; w = int(s * .05)
    rd.ellipse([s * .38 - R, s * .55 - R, s * .38 + R, s * .55 + R], outline=GOLD, width=w); rd.ellipse([s * .62 - R, s * .45 - R, s * .62 + R, s * .45 + R], outline=CREAM, width=w)
    L.alpha_composite(r.resize((240, 240), Image.LANCZOS), (W // 2 - 120, 520)); out.append(to_np(shadowed(L, .5)))
    L = layer(); ImageDraw.Draw(L).text((W / 2, 900), "Frohe Weihnachten", font=serif(130), fill=CREAM + (255,), anchor="mm"); out.append(to_np(shadowed(L)))
    L = layer(); ImageDraw.Draw(L).text((W / 2, 1040), "wünscht euer Ja-Wort Hochzeitsplaner", font=sans(44, "sb"), fill=GOLD + (255,), anchor="mm"); out.append(to_np(shadowed(L)))
    L = layer(); dd = ImageDraw.Draw(L); dd.rounded_rectangle([W / 2 - 230, 1150, W / 2 + 230, 1260], 55, fill=CREAM + (255,))
    dd.text((W / 2, 1206), "Link in Bio", font=sans(50), fill=BERRY + (255,), anchor="mm"); out.append(to_np(shadowed(L)))
    return out
END = end_layers()

def frames():
    """yields (t, frame) for the whole reel in order"""
    t0 = 0.0; last = None
    for clip, a, b, cx, tk, wf in SEGS:
        cap = cv2.VideoCapture(V + clip + ".mp4"); sfps = cap.get(5); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000)
        idx = int(round(a * sfps)); ok, cur = cap.read(); n = int(round((b - a) * FPS))
        for k in range(n):
            want = int(round((a + k / FPS) * sfps))
            while idx < want:
                ok2, nx = cap.read()
                if not ok2: break
                cur = nx; idx += 1
            fr = cropv(cur, cx, wf)
            for key, on in tk:
                if k / FPS >= on: fr = comp(fr, TX[key], 1.0 if on == 0 else ease((k / FPS - on) / .15))
            last = fr; yield t0 + k / FPS, fr
        t0 += n / FPS; cap.release()
    bg = cv2.GaussianBlur(last, (0, 0), 12) * .6
    n = int(APP_LEN * FPS)
    for k in range(n):
        p = ease(k / (.45 * FPS)); fr = comp(bg.copy(), PH, 1, int(500 * (1 - p))); fr = comp(fr, TX["app1"]); yield t0 + k / FPS, fr
    t0 += n / FPS; n = int(END_LEN * FPS); bg2 = bg * .7
    for k in range(n):
        fr = bg2.copy()
        for lay, a0 in zip(END, [0, .15, .35, .55]): fr = comp(fr, lay, ease((k / FPS - a0) / .35))
        yield t0 + k / FPS, fr

def ffmpeg():
    f = shutil.which("ffmpeg")
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

if __name__ == "__main__":
    total = sum(int(round((b - a) * FPS)) for _, a, b, _, _, _ in SEGS) / FPS + APP_LEN + END_LEN
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        want = [0.3, 2.5, 3.6, 5.0, 7.2, 9.2, 11.0, 13.5, 16.0]; got = []
        for t, fr in frames():
            if want and t >= want[0]: got.append(cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (270, 480))); want.pop(0)
        cv2.imwrite(OUT + "reel13-vorschau.jpg", np.hstack(got), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("FERTIG_STILLS", round(total, 1)); sys.exit()
    tmp = OUT + "tmp.mp4"
    p = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", D + "/track13.m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    try:
        for t, fr in frames(): p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    except BrokenPipeError: pass
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, OUT + "JaWort-Reel-13-Weihnachten.mp4"); print("FERTIG_REEL", round(total, 1))
