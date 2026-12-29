"""«مرتجعات 2026»: a return receipt, one marketing habit per slide.   python3 returns.py CAROUSEL_JSON OUT_DIR"""
import json, os, random, sys
from concurrent.futures import ThreadPoolExecutor
from common import *
RED = "#e8261c"   # the one loud color: only the «مرتجع» stamp and the strike-through


def zig(w, h, top=True, bottom=True, t=27, d=17):
    n = round(w / t); s = w / n; p = []
    p += [(i * s / 2, d if i % 2 == 0 else 0) for i in range(2 * n + 1)] if top else [(0, 0), (w, 0)]
    p += [(w - i * s / 2, h - (d if i % 2 == 0 else 0)) for i in range(2 * n + 1)] if bottom else [(w, h), (0, h)]
    return "polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in p) + ")"


def stamp(size, rot, style):
    return f"""<svg class="a" style="{style};transform:rotate({rot}deg);mix-blend-mode:multiply" width="{size}" height="{size * .42:.0f}" viewBox="0 0 500 210">
<defs><filter id="r" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="7" result="d"/>
<feTurbulence type="fractalNoise" baseFrequency=".22" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -7 5.2"/><feComposite in="d" operator="in"/></filter></defs>
<g filter="url(#r)" stroke="{RED}" fill="none"><rect x="12" y="12" width="476" height="186" rx="20" stroke-width="15"/><rect x="32" y="32" width="436" height="146" rx="10" stroke-width="4"/>
<text x="250" y="140" text-anchor="middle" font-family="H" font-size="106" fill="{RED}" stroke="none">مرتجع</text></g></svg>"""


def barcode(w, h, seed=7):
    r = random.Random(seed); x = 0; o = ""
    while x < w - 8:
        b = r.choice([3, 3, 5, 8]); o += f'<rect x="{x}" width="{b}" height="{h}" fill="{K}"/>'; x += b + r.choice([3, 4, 7])
    return f'<svg width="{w}" height="{h}">{o}</svg>'


DASH = f'<div style="border-top:5px dashed rgba(10,10,10,.55);margin:{{}}px 0"></div>'


def slide(d, i, n, size):
    z = SIZE[size]; tall = size == "tiktok"; H = z["h"]
    x0, x1 = z["left"] - (10 if tall else 18), 1080 - z["right"] + (10 if tall else 18)
    w = x1 - x0; pad = 52; iw = w - 2 * pad
    pap = paper("receipt", 1000, 1400, 5)
    dots = "background-image:radial-gradient(rgba(255,255,255,.10) 2.4px,transparent 2.6px);background-size:22px 22px"
    b = [base(z, W, N), f'<div class="a" style="inset:0;{dots}"></div>']
    logo = f'<img class="a logo" src="{ASSETS}/logo-dark.png">'
    t = d["type"]
    if t == "cover":
        bot = H - z["bottom"] - 100
        rh = bot
        b.append(f'<div class="a sh" style="left:{x0}px;top:-30px;transform:rotate(-2.2deg)"><div style="width:{w}px;height:{rh}px;clip-path:{zig(w, rh, top=False)};background:url({pap}) center/cover;color:{K};padding:{z["top"] + 40}px {pad}px 0">'
                 f'<div style="display:flex;justify-content:space-between;align-items:center"><span class="j" style="font-size:54px">{d["kicker"]}</span><img src="{ASSETS}/logo-light.png" style="height:64px"></div>{DASH.format(24)}'
                 f'<div class="h" style="line-height:1.22;margin-top:14px">' + "".join(f'<div data-w="{iw}" style="position:relative;z-index:{9 - k};font-size:{s}px;white-space:nowrap;width:max-content">{fmt(l, f"background:{G};padding:0 22px;border-radius:12px")}</div>' for k, (l, s) in enumerate(d["lines"])) +
                 f'</div><p style="font-size:44px;line-height:1.35;margin-top:22px">{fmt(d["sub"], "")}</p></div></div>')
        cw = 700 if not tall else 740
        b.append(f'<img class="a sh" src="{sticker("sleeping-cat")}" style="width:{cw}px;left:{x0 - 20}px;top:{bot - cw * .63 + 6:.0f}px;transform:rotate(-2deg)">')
        b.append(stamp(400, -14, f"right:{1080 - x1 + 10}px;top:{bot - cw * .63 - (60 if tall else 34):.0f}px"))
    else:
        top = z["top"] + 92; bot = H - z["bottom"] - 96; rh = bot - top
        rot = d.get("rot", 1.4)
        if t == "item":
            nm = "".join(f'<div style="position:relative;width:max-content"><span data-w="{iw}" style="font-size:{d.get("fs", 100)}px;white-space:nowrap;display:block">{l}</span></div>' for l in d["name"])
            inner = (f'<div class="j" style="display:flex;justify-content:space-between;font-size:46px;line-height:1"><span>صنف {d["num"]} من 5</span><span style="direction:ltr">31/12/2026</span></div>{DASH.format(18)}'
                     f'<div class="h" style="line-height:1.24">{nm}</div>')
            low = (f'{DASH.format(0)}<div style="display:flex;gap:26px;margin:20px 0 22px;align-items:baseline"><span class="j" style="font-size:42px;white-space:nowrap;flex:none">سبب الإرجاع</span><span style="font-size:41px;line-height:1.32">{d["why"]}</span></div>'
                   f'<div style="background:{G};border-radius:20px;padding:24px 30px 16px;display:flex;gap:26px;align-items:center"><span class="j" style="font-size:46px;flex:none;font-weight:900">البديل</span><span style="font-size:42px;line-height:1.3;font-weight:800">{fmt(d["swap"], "")}</span></div>')
            body = f'{inner}<div style="position:absolute;left:{pad}px;right:{pad}px;bottom:52px">{low}</div>'
        else:
            rows = "".join(f'<div style="display:flex;align-items:center;gap:20px;font-size:43px;font-weight:800;line-height:1;margin:{27 if tall else 23}px 0"><span style="width:44px;height:44px;border:5px solid {K};border-radius:8px;flex:none;margin-top:-8px"></span><span>{r}</span><span style="flex:1;border-bottom:4px dotted rgba(10,10,10,.5);height:20px"></span><span class="j" style="font-size:42px;color:{RED};font-weight:900">مرتجع</span></div>' for r in d["rows"])
            body = (f'<div class="h" style="line-height:1.2">' + "".join(f'<div data-w="{iw}" style="font-size:{s}px;white-space:nowrap;width:max-content">{fmt(l, f"background:{G};padding:0 20px;border-radius:12px")}</div>' for l, s in d["lines"]) + f'</div>{DASH.format(22)}{rows}{DASH.format(22)}'
                    f'<div style="font-size:54px;font-weight:800;line-height:1.35">{fmt(d["ask"], "")}</div>'
                    f'<div style="position:absolute;left:{pad}px;right:{pad}px;bottom:46px;display:flex;flex-direction:column;align-items:center;gap:4px">{barcode(iw, 84)}<span class="j" style="font-size:40px;letter-spacing:8px;direction:ltr">OPTIX 2027</span></div>')
        b.append(f'<div class="a sh" style="left:{x0}px;top:{top}px;transform:rotate({rot}deg)"><div style="position:relative;width:{w}px;height:{rh}px;clip-path:{zig(w, rh)};background:url({pap}) {d.get("num", 3) * 20}% 40%/cover;color:{K};padding:50px {pad}px 0">{body}</div></div>')
        b.append(logo)
        if t == "item":
            m = d["img"]; k = 1
            b.append(f'<img class="a sh" src="{sticker(m["name"])}" style="height:{m["h"] * k:.0f}px;left:{m["x"] - (20 if tall else 0)}px;top:{top + m["y"] + (40 if tall else 0):.0f}px;transform:rotate({m.get("r", 0)}deg)">')
            s = d["stamp"]
            b.append(stamp(390, s["r"], f'left:{s["x"] - (40 if tall else 0)}px;top:{top + s["y"] + (25 if tall else 0):.0f}px'))
    b.append(footer(i, n, W, N, d.get("cta")))
    return wrap(b, H)


if __name__ == "__main__":
    spec, out = json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2]
    for x in ("receipt",): paper(x, 1000, 1400, 5)
    for s in spec["slides"]: "img" in s and sticker(s["img"]["name"])
    sticker("sleeping-cat")
    jobs = [(s, i, k) for i, s in enumerate(spec["slides"], 1) for k in SIZE]
    def go(j):
        s, i, k = j; os.makedirs(f"{out}/{k}", exist_ok=True)
        shoot(slide(s, i, len(spec["slides"]), k), os.path.abspath(f"{out}/{k}/{spec['id']}-{i:02d}.png"), 1080, SIZE[k]["h"])
    list(ThreadPoolExecutor(4).map(go, jobs))
