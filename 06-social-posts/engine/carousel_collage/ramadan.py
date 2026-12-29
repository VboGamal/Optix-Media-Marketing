"""«رمضان بعد شهر»: one night sky and one line of street decorations running through all slides.
python3 ramadan.py CAROUSEL_JSON OUT_DIR"""
import json, math, os, random, sys
from concurrent.futures import ThreadPoolExecutor
from common import *
SKY = NIGHT


def moon(name, k=None, waning=False, tilt=0):
    """Yellow moon (the one loud color). k = lit fraction; None = full. Northern hemisphere: waxing is lit on the right."""
    out = f"{WORK}/moon_{name}.png"
    if os.path.exists(out): return out
    S = 1000
    g = np.asarray(Image.open(f"{ASSETS}/heroes/moon.png").convert("L").resize((S, S), 1)).astype(np.float32) / 255
    y, x = np.mgrid[0:S, 0:S].astype(np.float32); x = (x - S / 2) / (S / 2 - 6); y = (y - S / 2) / (S / 2 - 6); r = np.hypot(x, y)
    disc = np.clip((1 - r) * (S / 2) / 2, 0, 1)
    v = np.clip((g - .12) / .72, 0, 1) ** .8
    a, b, c = np.array([176, 112, 0.]), np.array([255, 190, 26.]), np.array([255, 236, 160.])
    t = v[..., None]; col = np.where(t < .55, a + (b - a) * t / .55, b + (c - b) * (t - .55) / .45)
    lit = np.ones_like(x)
    if k is not None:
        q = math.radians(tilt); u = x * math.cos(q) + y * math.sin(q); w = -x * math.sin(q) + y * math.cos(q)
        if waning: u = -u
        term = (1 - 2 * k) * np.sqrt(np.clip(1 - w * w, 0, 1))
        lit = np.clip((u - term) / .035 + .5, 0, 1)
    dark = np.array([30, 40, 72.]) * (.55 + .7 * v[..., None])
    rgb = col * lit[..., None] + dark * (1 - lit[..., None])
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), disc * 255]).astype("uint8"), "RGBA").save(out)
    return out


def strip(n, H, y0):
    """Two strings of paper flags over the whole 1080*n strip, so every swipe continues the same line."""
    r = random.Random(3); T = 1080 * n; o = ""
    for i in range(70 * n // 3):
        o += f'<circle cx="{r.uniform(0, T):.0f}" cy="{r.uniform(0, H * .55):.0f}" r="{r.choice([1.6, 2.2, 3])}" fill="#fff" opacity="{r.uniform(.25, .8):.2f}"/>'
    for off, sag, dy, cols, sz in ((-540, 120, 0, [W, G, "#3f4bd0", W, "#3f4bd0", G], 60), (0, 150, 46, [G, W, "#3f4bd0"], 46)):
        x = off
        while x < T:
            if sz < 50 and x == 0:   # the cover headline sits here
                x += 1080; continue
            pts = []
            for j in range(41):
                t = j / 40; pts.append((x + 1080 * t, y0 + dy + sag * 4 * t * (1 - t)))
            o += '<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="3"/>'
            m = round(1080 / (sz * 1.5))
            for j in range(m):
                t = (j + .5) / m; a = x + 1080 * t; b = y0 + dy + sag * 4 * t * (1 - t); ang = math.degrees(math.atan(sag * 4 * (1 - 2 * t) / 1080)) + r.uniform(-7, 7)
                c = cols[j % len(cols)]; s = sz
                holes = "".join(f'<circle cx="{hx}" cy="{hy}" r="{s * .075:.1f}" fill="{SKY}"/>' for hx, hy in ((-s * .17, s * .3), (s * .17, s * .3), (0, s * .62)))
                shape = f'M{-s / 2} 0H{s / 2}V{s * .95}L{s / 4} {s * .72}L0 {s * 1.05}L{-s / 4} {s * .72}L{-s / 2} {s * .95}Z' if sz > 50 else f'M{-s / 2} 0H{s / 2}L0 {s * 1.15}Z'
                o += f'<g transform="translate({a:.1f} {b:.1f}) rotate({ang:.1f})"><path d="{shape}" fill="{c}"/>{holes}<path d="M{-s / 2} 0H{s / 2}V6H{-s / 2}Z" fill="#000" opacity=".22"/></g>'
            x += 1080
    return o


def torn(n, y, H, seed, amp=15):
    r = random.Random(seed); p = [(0, y)]; x = 0; v = 0
    while x < 1080 * n:
        x += r.uniform(9, 24); v = max(-amp, min(amp, v + r.uniform(-7, 7))); p.append((x, y + v + 14 * math.sin(x / 260)))
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in p) + f" {1080 * n + 50},{H} 0,{H}"


def slide(d, i, n, size):
    z = SIZE[size]; tall = size == "tiktok"; H = z["h"]; L, R = z["left"], z["right"]; iw = 1080 - L - R
    py = 905 if tall else 700; by = z["top"] + 84
    ox = (i - 1) * 1080; pap = paper("pave", 1080, 1130, 11)
    b = [base(z, K, SKY)]
    b.append(f'<div class="a" style="inset:0;background:radial-gradient(1000px 760px at 50% {py - 330}px,#1d2588 0,#141b5a 45%,{SKY} 100%)"></div>')
    svg = lambda inner: f'<svg class="a" style="left:0;top:0" width="1080" height="{H}" viewBox="{ox} 0 1080 {H}">{inner}</svg>'
    m = d["moon"]; ms = m["s"] * (1.12 if tall else 1); mx = m["x"] - (39 if tall else 0); my = m["y"] + (75 if tall else -72)
    glow = m.get("glow", .45)
    b.append(f'<div class="a" style="left:{mx - ms:.0f}px;top:{my - ms:.0f}px;width:{2 * ms:.0f}px;height:{2 * ms:.0f}px;background:radial-gradient(circle,rgba(255,190,26,{glow}) 22%,transparent 62%)"></div>')
    b.append(f'<img class="a" src="{moon(f"m{i}", m.get("k"), m.get("waning", False), m.get("tilt", 0))}" style="left:{mx - ms / 2:.0f}px;top:{my - ms / 2:.0f}px;width:{ms:.0f}px">')
    b.append(svg(strip(n, H, by)))
    if d["type"] == "cover":
        b.append(f'<div class="a h" style="left:{L}px;width:{iw}px;top:{my - (190 if tall else 200):.0f}px;text-align:center;line-height:1.16;color:{K}">'
                 + "".join(f'<div style="font-size:{s}px;white-space:nowrap">{l}</div>' for l, s in d["lines"]) + "</div>")
    if "img" in d:
        g = d["img"]; k = 1.03 if tall else 1; hh = g["h"] * k
        b.append(f'<img class="a sh" src="{sticker(g["name"])}" style="height:{hh:.0f}px;left:{g["x"] - (39 if tall else 0):.0f}px;top:{py - hh + g.get("sink", 40):.0f}px;transform:rotate({g.get("r", 0)}deg)">')
    # torn paper ground: a darker torn layer, then the white sheet
    b.append(svg(f'<polygon points="{torn(n, py - 14, H, 21)}" fill="{G}"/><defs><pattern id="p" patternUnits="userSpaceOnUse" x="{ox}" y="{py - 40}" width="1080" height="1130"><image href="{pap}" width="1080" height="1130"/></pattern>'
                 f'<filter id="s"><feDropShadow dx="0" dy="-5" stdDeviation="7" flood-opacity=".4"/></filter></defs><polygon points="{torn(n, py + 14, H, 8)}" fill="url(#p)" filter="url(#s)"/>'))
    acc = f"background:{G};padding:0 18px;border-radius:12px"
    t = f'<div class="a" style="right:{R}px;left:{L}px;top:{py + 52}px">'
    if d.get("week"):
        t += f'<div style="display:flex;gap:16px;align-items:center;margin-bottom:12px"><span style="background:{K};color:{W};font-weight:800;font-size:37px;line-height:1;padding:17px 26px 10px;border-radius:99px">{d["week"]}</span><span style="font-size:37px;font-weight:800;padding-top:7px">{d["dates"]}</span></div>'
    if d.get("title"):
        t += f'<div class="h" data-w="{iw}" style="font-size:{d.get("fs", 96)}px;line-height:1.25;white-space:nowrap;width:max-content">{fmt(d["title"], acc)}</div>'
    t += f'<p style="font-size:{d.get("ts", 43)}px;line-height:1.36;margin-top:{20 if d.get("week") else 34}px">{fmt(d["text"], acc)}</p>'
    if d.get("done"):
        t += f'<div style="margin-top:14px;border:4px dashed {K};border-radius:18px;padding:17px 24px 9px;font-size:39px;line-height:1.3;font-weight:800;width:max-content;max-width:100%"><span style="{acc}">تخرج منه بـ</span> {d["done"]}</div>'
    b.append(t + "</div>")
    b.append(f'<img class="a logo" src="{ASSETS}/logo-dark.png">')
    if d.get("kicker"):
        b.append(f'<div class="a" style="right:{R}px;top:{z["top"]}px;height:64px;display:flex;align-items:center;border:4px solid {W};border-radius:32px;padding:6px 28px 0;font-size:34px;font-weight:800;color:{W}">{d["kicker"]}</div>')
    b.append(footer(i, n, K, W, d.get("cta")))
    return wrap(b, H)


if __name__ == "__main__":
    spec, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
    paper("pave", 1080, 1130, 11); S = spec["slides"]
    for i, s in enumerate(S, 1):
        m = s["moon"]; moon(f"m{i}", m.get("k"), m.get("waning", False), m.get("tilt", 0))
        if "img" in s: sticker(s["img"]["name"])
    def go(j):
        s, i, k = j; os.makedirs(f"{out}/{k}", exist_ok=True)
        shoot(slide(s, i, len(S), k), os.path.abspath(f"{out}/{k}/{spec['id']}-{i:02d}.png"), 1080, SIZE[k]["h"])
    list(ThreadPoolExecutor(4).map(go, [(s, i, k) for i, s in enumerate(S, 1) for k in SIZE]))
