"""Text, logo and photo layouts over the renders, for both carousels in both sizes.
WORK=.work python3 compose.py CAROUSEL_JSON OUT_DIR"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageEnhance, ImageFilter
from page import ASSETS, WORK, shoot

SIZE = {"ig": dict(h=1350, top=72, right=72, left=72, bottom=56),
        "tiktok": dict(h=1920, top=200, right=150, left=72, bottom=440)}   # TikTok's caption and buttons stay clear


def fmt(s, acc):
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="n">\1</span>', s)
    return re.sub(r"\*\*(.+?)\*\*", rf'<span style="{acc}">\1</span>', s).replace("\n", "<br>")


def photos():
    """The «before» lens photo is the good one seen through a greasy lens; the cover's phone shows the messy shot."""
    im = Image.open(f"{WORK}/mug_good.png").convert("RGB")
    k = im.width / 640
    soft = im.filter(ImageFilter.GaussianBlur(9 * k))
    veil = Image.blend(ImageEnhance.Contrast(soft).enhance(.62), Image.new("RGB", im.size, "#efe9e0"), .3)
    Image.blend(veil, im.filter(ImageFilter.GaussianBlur(3 * k)), .25).save(f"{WORK}/mug_haze.png")
    m = Image.open(f"{WORK}/mug_messy.png").convert("RGB").filter(ImageFilter.GaussianBlur(1.6 * k))
    ImageEnhance.Brightness(m).enhance(.8).save(f"{WORK}/mug_bad.png")
    shoot(f"""<style>*{{margin:0;box-sizing:border-box}}body{{background:#0a0a0a;width:568px;height:1100px;position:relative;overflow:hidden}}
      .p{{position:absolute;top:130px;left:0;width:568px;height:763px;background:url({WORK}/mug_bad.png) center/cover}}
      i{{position:absolute;background:rgba(255,255,255,.45)}}
      .s{{position:absolute;left:224px;top:938px;width:120px;height:120px;border-radius:50%;background:#ff6a00;border:9px solid #0a0a0a;outline:7px solid #fff}}
      .x{{position:absolute;left:214px;top:44px;width:140px;height:42px;border-radius:21px;background:#1c1c1c}}</style>
      <div class="p"></div><i style="left:189px;top:130px;width:2px;height:763px"></i><i style="left:379px;top:130px;width:2px;height:763px"></i>
      <i style="top:384px;left:0;height:2px;width:568px"></i><i style="top:638px;left:0;height:2px;width:568px"></i><div class="s"></div><div class="x"></div>""", f"{WORK}/screen.png", 568, 1100)


def base(z, fg, font, bg):
    return f"""<style>*{{margin:0;padding:0;box-sizing:border-box}}
@font-face{{font-family:T;src:url({ASSETS}/Tajawal-Bold.ttf);font-weight:700}}@font-face{{font-family:T;src:url({ASSETS}/Tajawal-ExtraBold.ttf);font-weight:800}}
@font-face{{font-family:P;src:url({ASSETS}/Poppins-Bold.ttf)}}@font-face{{font-family:H;src:url({ASSETS}/fonts/{font}.ttf)}}
body{{width:1080px;height:{z['h']}px;overflow:hidden;position:relative;font-family:T;color:{fg};background:{bg}}}
.a{{position:absolute}}.n{{font-family:P;direction:ltr;unicode-bidi:isolate}}
.logo{{left:{z['left']}px;top:{z['top']}px;height:64px}}
.kick{{right:{z['right']}px;top:{z['top']}px;height:64px;display:flex;align-items:center;padding:6px 30px 0;border-radius:32px;font-weight:800;font-size:34px}}
h1{{font-family:H;font-weight:400;right:{z['right']}px;white-space:nowrap}}
.ftr{{right:{z['right']}px;left:{z['left']}px;bottom:{z['bottom']}px;height:72px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:32px}}
.sw{{display:flex;align-items:center;gap:18px}}.c{{width:72px;height:72px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.pr{{display:flex;gap:8px;direction:ltr}}.pr i{{height:8px;border-radius:4px;background:{fg}}}
.pill{{font-weight:800;font-size:36px;line-height:1;padding:24px 36px 18px;border-radius:999px;white-space:nowrap}}</style>
<script>document.fonts.ready.then(()=>document.querySelectorAll('[data-w]').forEach(h=>{{let f=parseFloat(getComputedStyle(h).fontSize);while(h.offsetWidth>+h.dataset.w&&f>40){{f-=2;h.style.fontSize=f+'px'}}}}))</script>"""


def arrow(c, s=36):
    return f'<svg width="{s}" height="{s * .6}" viewBox="0 0 40 24" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M38 12H3M13 2L3 12l10 10"/></svg>'


def footer(i, n, fg, bg, pill=None):
    seg = "".join(f'<i style="width:{36 if k == i else 14}px;opacity:{1 if k == i else .4}"></i>' for k in range(1, n + 1))
    a = f'<span class="pill" style="background:{fg};color:{bg}">{pill}</span>' if pill else f'<span class="sw"><span class="c" style="background:{fg}">{arrow(bg)}</span>اسحب</span>'
    return f'<div class="a ftr">{a}<span class="pr">{seg}</span></div>'


def bumps(s, i, n, size):
    z = SIZE[size]; ig = size == "ig"; w = 1080 - z["right"] - z["left"]
    f = lambda t: fmt(t, "color:#00bf63")
    o = base(z, "#fff", "Alexandria-Black", f"#1d2588 url({WORK}/bumps_{i}.png) 0 {-120 if ig else 0}px/1080px 1920px")
    o += f'<img class="a logo" src="{ASSETS}/logo-dark.png">'
    o += f'<span class="a kick" style="background:#fff;color:#0a0a0a">{fmt(s["kicker"], "")}</span>'
    big = s["type"] != "step"
    o += f'<h1 class="a" data-w="{w}" style="top:{z["top"] + (96 if ig else 104)}px;font-size:{s.get("fs", 142 if s["type"] == "cover" else 104)}px;line-height:1.24">{f(s["title"])}</h1>'
    by = z["bottom"] + 72 + 24
    if s["type"] == "step":
        src = f'<div style="font-weight:700;font-size:25px;line-height:1.4;opacity:.75;margin-top:6px">{f(s["source"])}</div>' if s.get("source") else ""
        o += (f'<div class="a" style="right:{z["right"]}px;left:{z["left"]}px;bottom:{by}px;background:#fff;color:#0a0a0a;border-radius:28px;padding:26px 32px 20px;display:flex;gap:26px;align-items:center">'
              f'<span style="flex:none;background:#00bf63;border-radius:16px;font-weight:800;font-size:36px;line-height:1;padding:22px 22px 15px">الحل</span>'
              f'<div style="font-weight:800;font-size:39px;line-height:1.38">{f(s["text"])}{src}</div></div>')
    else:
        o += f'<p class="a" style="right:{z["right"]}px;left:{z["left"]}px;bottom:{by}px;font-weight:800;font-size:50px;line-height:1.4">{f(s["text"])}</p>'
    return o + footer(i, n, "#fff", "#1d2588", s.get("cta"))


def mug(s, i, n, size):
    z = SIZE[size]; ig = size == "ig"; w = 1080 - z["right"] - z["left"]; O = "#ff6a00"      # orange is the one loud colour, only on the arrow and the cover's shutter button
    f = lambda t: fmt(t, "background:linear-gradient(transparent 46%,#00bf63 46%,#00bf63 72%,transparent 72%);padding:0 10px;margin:0 -10px")
    bg = f"#f7f7f5 url({WORK}/mug_cover.png) 0 {-183 if ig else 0}px/1080px 1920px" if s["type"] == "cover" else "#f7f7f5"
    o = base(z, "#0a0a0a", "Lalezar-Regular", bg)
    o += f'<img class="a logo" src="{ASSETS}/logo-light.png"><span class="a kick" style="background:#0a0a0a;color:#fff">{fmt(s["kicker"], "")}</span>'
    top = z["top"] + (84 if ig else 96)
    o += f'<h1 class="a" data-w="{w}" style="top:{top}px;font-size:{182 if s["type"] == "cover" else 146}px;line-height:{1 if s["type"] == "cover" else 1.08}">{f(s["title"])}</h1>'
    by = z["bottom"] + 72 + 24
    if s.get("text"):
        o += f'<p class="a" style="right:{z["right"]}px;width:{w}px;bottom:{by}px;font-weight:800;font-size:42px;line-height:1.38">{f(s["text"])}</p>'
    y0 = top + 186                                       # photos start here
    W2 = 512 if ig else 470; H2 = round(W2 * 860 / 640); W1 = w - W2 - 24; H1 = round(W1 * 860 / 640)
    if not ig: y0 += 40
    ph = lambda img, x, y, ww, hh, tag, bad=False, rot=0: (
        f'<div class="a" style="right:{x}px;top:{y}px;width:{ww}px;height:{hh}px;border-radius:26px;background:url({WORK}/mug_{img}.png) center/cover;border:10px solid #fff;transform:rotate({rot}deg);box-shadow:0 16px 34px rgba(10,10,10,.22)">'
        f'<span class="a" style="bottom:16px;right:16px;font-weight:800;font-size:30px;line-height:1;padding:14px 20px 9px;border-radius:999px;background:{"#0a0a0a" if bad else "#00bf63"};color:{"#fff" if bad else "#0a0a0a"}">{tag}</span></div>')
    if s["type"] == "pair":
        o += f'<span class="a n" style="right:{z["right"]}px;top:{y0 - 22}px;font-size:{H2 - H1 + 10}px;line-height:1;letter-spacing:-6px;color:#0a0a0a">{s["num"]}</span>'
        o += ph(s["bad"], z["right"], y0 + H2 - H1, W1, H1, "✕ قبل", True, 2.5) + ph(s["good"], z["right"] + W1 + 24, y0, W2, H2, "✓ بعد")
        o += f'<span class="a c" style="right:{z["right"] + W1 + 12 - 48}px;top:{y0 + H2 - H1 // 2 - 48}px;width:96px;height:96px;background:{O};border:6px solid #fff">{arrow("#0a0a0a", 40)}</span>'
    if s["type"] == "three":
        hh = (H2 - 22) // 2
        o += ph("use", z["right"] + W1 + 24, y0, W2, H2, s["tags"][2]) + ph("plain", z["right"], y0, W1, hh, s["tags"][0]) + ph("detail", z["right"], y0 + hh + 22, W1, hh, s["tags"][1])
    if s["type"] == "list":
        rows = "".join(f'<div style="display:flex;align-items:center;gap:26px;padding:19px 0 15px;border-top:{"3px dashed rgba(10,10,10,.2)" if k else "0"}"><span style="flex:none;width:58px;height:58px;border-radius:14px;background:#00bf63;display:flex;align-items:center;justify-content:center"><svg width="34" height="28" viewBox="0 0 34 28" fill="none" stroke="#0a0a0a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14l9 9L30 4"/></svg></span>{t}</div>' for k, t in enumerate(s["items"]))
        yl = top + 340
        o += f'<div class="a" style="right:{z["right"]}px;top:{yl}px;width:{w - 210}px;background:#fff;border-radius:30px;padding:26px 40px;font-weight:800;font-size:42px;line-height:1.3;transform:rotate(1.2deg);box-shadow:0 18px 36px rgba(10,10,10,.22)">{rows}</div>'
        o += ph("good", 1080 - z["left"] - 330, yl + 250, 330, 443, "✓ جاهزة", False, -6)
    return o + footer(i, n, "#0a0a0a", "#fff", s.get("cta"))


if __name__ == "__main__":
    c = json.load(open(sys.argv[1], encoding="utf-8")); out = os.path.abspath(sys.argv[2])
    if c["template"] == "mug":
        photos()
    jobs = []
    for size in SIZE:
        os.makedirs(f"{out}/{size}", exist_ok=True)
        for i, s in enumerate(c["slides"], 1):
            jobs.append((globals()[c["template"]](s, i, len(c["slides"]), size), f"{out}/{size}/{c['id']}-{i:02d}.png", 1080, SIZE[size]["h"]))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda j: shoot(*j), jobs))
