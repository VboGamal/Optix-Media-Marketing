"""Shared pieces for the paper/collage carousels: textures, stickers, safe areas, footer."""
import os, random, re, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "carousel3d"))
from page import ASSETS, WORK, shoot  # noqa: E402
G, K, W, N, NIGHT = "#00bf63", "#0a0a0a", "#ffffff", "#1d2588", "#0b1121"
SIZE = {"ig": dict(h=1350, top=64, right=72, left=72, bottom=52),
        "tiktok": dict(h=1920, top=190, right=150, left=72, bottom=440)}   # TikTok's caption and buttons stay clear
os.makedirs(WORK, exist_ok=True)


def sticker(name, border=9):
    """Cutout with a white scissor-cut edge."""
    out = f"{WORK}/st_{name}.png"
    if not os.path.exists(out):
        im = Image.open(f"{ASSETS}/heroes/{name}.png").convert("RGBA")
        p = border + 4
        c = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p))
        c.paste(im, (p, p))
        a = c.getchannel("A").point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(2 * border + 1)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: max(0, min(255, (v - 100) * 5)))
        b = Image.new("RGBA", c.size, (255, 255, 255, 0)); b.putalpha(a)
        w = Image.new("RGBA", c.size, (255, 255, 255, 255)); w.putalpha(a)
        Image.alpha_composite(w, c).save(out)
    return out


def paper(name, w, h, seed, creases=16, depth=13):
    """Crumpled white paper."""
    out = f"{WORK}/{name}.png"
    if not os.path.exists(out):
        r = np.random.default_rng(seed)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        s = np.zeros((h, w), np.float32)
        for _ in range(creases):
            t = r.uniform(0, np.pi); d = (x - r.uniform(0, w)) * np.cos(t) + (y - r.uniform(0, h)) * np.sin(t)
            s += r.uniform(.4, 1) * np.where(d > 0, np.exp(-d / r.uniform(60, 240)), -np.exp(d / r.uniform(60, 240)))
        g = np.asarray(Image.fromarray(r.normal(0, 1, (h // 3 + 1, w // 3 + 1)).astype(np.float32)).resize((w, h), 2))
        v = np.clip(246 + s * depth / 2 + g * 2.2 + r.normal(0, 1.6, (h, w)), 196, 255)
        Image.fromarray(np.stack([v, v, v * .985], -1).astype("uint8")).save(out)
    return out


def fmt(s, acc):
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="n">\1</span>', s)
    return re.sub(r"\*\*(.+?)\*\*", rf'<span style="{acc}">\1</span>', s).replace("\n", "<br>")


def base(z, fg, bg):
    f = f"{ASSETS}/fonts"
    hj = "".join(f"@font-face{{font-family:J;font-weight:{w};src:url({f}/handjet-{s}-{w}-normal.woff2);unicode-range:{u}}}"
                 for w in (700, 900) for s, u in (("arabic", "U+0600-06FF,U+FB50-FEFF"), ("latin", "U+0000-00FF,U+2000-206F")))
    return f"""<style>*{{margin:0;padding:0;box-sizing:border-box}}{hj}
@font-face{{font-family:T;src:url({ASSETS}/Tajawal-Bold.ttf);font-weight:700}}@font-face{{font-family:T;src:url({ASSETS}/Tajawal-ExtraBold.ttf);font-weight:800}}
@font-face{{font-family:P;src:url({ASSETS}/Poppins-Bold.ttf)}}@font-face{{font-family:H;src:url({f}/Alexandria-Black.ttf)}}
body{{width:1080px;height:{z['h']}px;overflow:hidden;position:relative;font-family:T;font-weight:700;color:{fg};background:{bg}}}
.a{{position:absolute}}.n{{font-family:P;direction:ltr;unicode-bidi:isolate}}.h{{font-family:H;font-weight:400}}.j{{font-family:J;font-weight:700}}
.logo{{left:{z['left']}px;top:{z['top']}px;height:64px}}
.ftr{{right:{z['right']}px;left:{z['left']}px;bottom:{z['bottom']}px;height:72px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:34px}}
.sw{{display:flex;align-items:center;gap:18px}}.c{{width:72px;height:72px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.pr{{display:flex;gap:8px}}.pr i{{height:8px;border-radius:4px;background:currentColor}}
.sh{{filter:drop-shadow(0 14px 16px rgba(0,0,0,.32))}}</style>
<script>document.fonts.ready.then(()=>document.querySelectorAll('[data-w]').forEach(h=>{{let f=parseFloat(getComputedStyle(h).fontSize);while(h.offsetWidth>+h.dataset.w&&f>40){{f-=2;h.style.fontSize=f+'px'}}}}))</script>"""


def footer(i, n, fg, bg, cta=None, dir_="rtl"):
    seg = "".join(f'<i style="width:{36 if k == i else 14}px;opacity:{1 if k == i else .35}"></i>' for k in range(1, n + 1))
    ar = f'<svg width="36" height="22" viewBox="0 0 40 24" fill="none" stroke="{bg}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M38 12H3M13 2L3 12l10 10"/></svg>'
    a = (f'<span style="background:{fg};color:{bg};padding:22px 38px 14px;border-radius:99px;font-size:36px;line-height:1">{cta}</span>' if cta
         else f'<span class="sw"><span class="c" style="background:{fg}">{ar}</span>اسحب</span>')
    return f'<div class="a ftr" style="color:{fg}">{a}<span class="pr" style="direction:ltr">{seg}</span></div>'


def wrap(b, H):
    """b[0] is the style block; everything else is clipped to the slide so nothing can shift the RTL page."""
    return b[0] + f'<div class="a" style="left:0;top:0;width:1080px;height:{H}px;overflow:hidden">' + "".join(b[1:]) + "</div>"
