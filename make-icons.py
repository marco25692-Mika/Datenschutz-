#!/usr/bin/env python3
# Erzeugt die App-Icons (PNG) ohne Zusatzpakete: Ringe in Gold und Weiß auf Beere
import sys, zlib, struct, math, os

def png(path, w, h, rows):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(data)

def icon(size, scale):
    # scale: Anteil der Ringe (kleiner für maskable, damit nichts abgeschnitten wird)
    inner, outer = (0x93, 0x33, 0x56), (0x6a, 0x1f, 0x3f)
    gold, cream = (0xd8, 0xb4, 0x6a), (0xfd, 0xf0, 0xf3)
    c = size / 2; k = size / 512 * scale
    rings = [((c + (201 - 256) * k, c + (279 - 260) * k), gold), ((c + (311 - 256) * k, c + (240 - 260) * k), cream)]
    R, half = 128 * k, 9 * k
    rows = []
    for y in range(size):
        row = []
        for x in range(size):
            d = min(1, math.hypot(x - size * 0.48, y - size * 0.46) / (size * 0.7))
            col = [inner[i] + (outer[i] - inner[i]) * d for i in range(3)]
            for (rx, ry), rc in rings:
                dist = abs(math.hypot(x + 0.5 - rx, y + 0.5 - ry) - R)
                a = max(0.0, min(1.0, half + 0.5 - dist))
                if a > 0: col = [col[i] * (1 - a) + rc[i] * a for i in range(3)]
            row += [int(round(v)) for v in col]
        rows.append(row)
    return rows

out = sys.argv[1] if len(sys.argv) > 1 else "."
for name, size, scale in [("icon-192.png", 192, 1.0), ("icon-512.png", 512, 1.0), ("icon-maskable-512.png", 512, 0.78)]:
    png(os.path.join(out, name), size, size, icon(size, scale))
    print("icon", name)
