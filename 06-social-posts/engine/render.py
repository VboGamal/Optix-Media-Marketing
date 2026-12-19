#!/usr/bin/env python3
"""Optix post renderer (v3, collage style).

Usage:  python3 render.py posts.json OUT_DIR

posts.json is a list of objects:
  {
    "id": "2026-12-20-reels",             # file name (no extension)
    "theme": "dark" | "light" | "green" | "navy",  # rotate; navy now and then to break the pattern
    "layout": "stack" | "bands" | "giant" | "split" | "versus" | "chat" | "note",
                                          # optional. default: bands for light, stack otherwise.
                                          # giant: + "giant": "15" (huge number/word behind the hero)
                                          # versus: + "versus": {"bad": "...", "good": "..."}
                                          # chat: + "chat": [{"from": "them"|"us", "text": "..."}]
                                          # note: points on a taped paper note; split: two-colour torn split
    "html": "<div style=...>",            # optional extra absolute-positioned elements for a one-off design
    "kicker": "تريند الأسبوع",             # small label, top right
    "lines": ["الريلز", "لسه **بتكسب**؟"],  # headline, one entry per line (2-3 lines, 1-3 words each)
    "headline": "...",                    # fallback when "lines" is missing (split automatically)
    "body": "نص قصير اختياري",              # optional, or:
    "points": ["نقطة 1", "نقطة 2"],         # optional, max 3
    "cta": "ابعتلنا **رسالة**",             # bottom call to action
    "hero": "megaphone.png",              # cutout in engine/assets/heroes/ (transparent PNG)
    "hero_h": 600,                        # optional hero height in px
    "hero_bleed": false,                  # optional: let the hero run off the bottom edge
    "sticker": {"big": "15", "small": "دقيقة"},  # optional torn-paper sticker on the hero
    "font_head": "Lalezar-Regular.ttf",   # optional: headline font taken from the reference (engine/assets/fonts/)
    "font_latin": "BebasNeue-Regular.ttf",# optional: numbers/Latin font taken from the reference
    "inspiration": "https://www.pinterest.com/pin/..."  # reference the layout was rebuilt from
  }
Text markup: **x** = accent word (one per post), [[x]] = English/Latin run (kept LTR).
Output: OUT_DIR/<id>.png at 1080x1350.

Design rules (see 01-brand and the post template spec): Optix colors only (#00bf63 / #0a0a0a / #ffffff),
Tajawal for Arabic, Poppins for numbers and Latin (or the reference's own font via font_head/font_latin), stacked bold headline with one accent,
one big black-and-white or black-and-green cutout hero, torn paper, tape and a few doodles.
"""
import html, json, os, random, re, shutil, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
G, K, W = "#00bf63", "#0a0a0a", "#ffffff"
N = "#1d2588"  # Optix navy blue, used now and then to break the pattern (from the published posts)
H, M, PV = 1350, 72, 96
LOGOS = {"dark": "logo-dark.png", "navy": "logo-dark.png", "light": "logo-light.png", "green": "logo-black.png"}


def span(n): return n * 56 + (n - 1) * 24


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


# ---------- text ----------
def fmt(s, accent):
    s = html.escape(s or "")
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="en">\1</span>', s)
    return re.sub(r"\*\*(.+?)\*\*", lambda m: accent(m.group(1)), s)


def auto_lines(headline):
    words = headline.split()
    n = 3 if len(words) >= 5 else 2 if len(words) >= 2 else 1
    per = -(-len(words) // n)
    return [" ".join(words[i:i + per]) for i in range(0, len(words), per)]


# ---------- collage parts ----------
def torn(w, h, fill, seed, edges="tb", amp=9, step=18):
    r = random.Random(seed)
    j = lambda: r.uniform(0, amp)
    pts = [(x, j() if "t" in edges else 0) for x in range(0, w + 1, step)]
    pts += [(w - (j() if "r" in edges else 0), y) for y in range(0, h + 1, step)]
    pts += [(x, h - (j() if "b" in edges else 0)) for x in range(w, -1, -step)]
    pts += [(j() if "l" in edges else 0, y) for y in range(h, -1, -step)]
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"
    return (f'<svg class="torn" viewBox="0 0 {w} {h}" preserveAspectRatio="none"><path d="{d}" fill="{fill}"/></svg>')


def tape(style, rot, w=130, color="rgba(255,255,255,.6)"):
    return f'<i class="tape" style="{style}; width: {w}px; background: {color}; transform: rotate({rot}deg)"></i>'


def sparkle(style, size, color, rot=0):
    return (f'<svg class="doodle" width="{size}" height="{size}" viewBox="0 0 24 24" style="{style}; transform: rotate({rot}deg)">'
            f'<path d="M12 0C13 8 16 11 24 12C16 13 13 16 12 24C11 16 8 13 0 12C8 11 11 8 12 0Z" fill="{color}"/></svg>')


def squiggle(w, color):
    n = max(2, w // 40)
    d = "M0 20 " + " ".join(f"Q {k * 40 + 20} {0 if k % 2 == 0 else 40} {k * 40 + 40} 20" for k in range(n))
    return (f'<svg class="squiggle" width="{n * 40}" height="40" viewBox="-4 -4 {n * 40 + 8} 48">'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round"/></svg>')


ARROW = '<svg width="40" height="24" viewBox="0 0 40 24" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M38 12H3M13 2L3 12l10 10"/></svg>'

THEMES = {
    #        bg  text  kicker            pts number   cta pill   cta accent arrow(border, arrow, fill)  doodles
    "dark":  dict(bg=K, fg=W, kick="pill", num=(K, G), pill=(G, K), cacc=K, arrow=(G, G, "transparent"), dots="rgba(255,255,255,.07)", spark=(W, G), outline=True),
    "navy":  dict(bg=N, fg=W, kick="pill", num=(N, G), pill=(G, K), cacc=N, arrow=(G, G, "transparent"), dots="rgba(255,255,255,.08)", spark=(W, G), outline=True),
    "green": dict(bg=G, fg=K, kick="bar", num=(G, K), pill=(K, W), cacc=G, arrow=(K, W, K), dots="rgba(10,10,10,.09)", spark=(W, K), outline=False),
    "light": dict(bg=W, fg=K, kick="bar", num=(K, G), pill=(K, W), cacc=G, arrow=(K, K, "transparent"), dots="rgba(10,10,10,.07)", spark=(K, G), outline=False),
}


def accent_for(theme, where="stack"):
    if where == "band1":
        return lambda t: f'<span class="hl" style="background: {K}; color: {G}">{t}</span>'
    if where == "band2" or theme in ("dark", "navy"):
        return lambda t: f'<span style="color: {G}">{t}</span>'
    if theme == "green":
        return lambda t: f'<span class="hl" style="background: {W}; color: {K}">{t}</span>'
    return lambda t: f'<span class="hl" style="background: {G}; color: {K}">{t}</span>'


def build(p):
    theme = p.get("theme", "dark")
    t = THEMES[theme]
    layout = p.get("layout") or ("bands" if theme == "light" else "stack")
    seed = sum(map(ord, p["id"]))
    lines = p.get("lines") or auto_lines(p.get("headline", ""))
    parts = []

    # optional reference fonts (files in engine/assets/fonts/): "font_head" for the headline,
    # giant word and bands; "font_latin" for numbers and Latin runs
    css = []
    for key, fam, sel in (("font_head", "FH", ".stack,.giant,.band"), ("font_latin", "FL", ".en,.n,.sbig,.giant")):
        if p.get(key):
            css.append(f"@font-face{{font-family:{fam};src:url(assets/fonts/{p[key]})}}"
                       f"{sel}{{font-family:{fam},T,sans-serif !important}}")
    if css:
        parts.append("<style>" + "".join(css) + "</style>")

    # header
    if t["kick"] == "pill":
        kick = f'<span class="kicker pill" style="color: {G}; border-color: {G}">{fmt(p.get("kicker"), lambda x: x)}</span>'
    else:
        bar = W if theme == "green" else G
        kick = f'<span class="kicker" style="color: {K}"><i style="background: {bar}"></i>{fmt(p.get("kicker"), lambda x: x)}</span>'
    parts.append(f'<div class="hdr">{kick if p.get("kicker") else "<span></span>"}<img class="logo" src="assets/{LOGOS[theme]}" alt=""></div>')

    # headline
    if layout == "bands" and len(lines) >= 2:
        b1 = f'<div class="band" style="transform: rotate(-2.5deg)">{torn(1000, 160, G, seed)}<span class="fit" style="color: {K}">{fmt(lines[0], accent_for(theme, "band1"))}</span>' \
             f'{tape("top: -22px; right: -12px", 36, 120, "rgba(10,10,10,.14)")}{tape("top: -26px; left: 8px", -28, 120, "rgba(10,10,10,.14)")}</div>'
        b2 = f'<div class="band" style="transform: rotate(1.5deg); margin-right: 32px">{torn(1000, 160, K, seed + 1)}<span class="fit" style="color: {W}">{fmt(" ".join(lines[1:]), accent_for(theme, "band2"))}</span></div>'
        head = f'<div class="bands">{b1}{b2}</div>'
    else:
        acc = accent_for(theme)
        rows = "".join(f'<span class="fit line">{fmt(l, acc)}</span>' for l in lines)
        head = f'<h1 class="stack" style="color: {t["fg"]}">{rows}</h1>{squiggle(240, t["fg"] if theme != "light" else G)}'

    # body / points
    pts = (p.get("points") or [])[:3]
    if pts:
        nb, nf = t["num"][1], t["num"][0]
        info = '<div class="points">' + "".join(
            f'<div class="pt"><span class="n" style="background: {nb}; color: {nf}">{i:02d}</span><span style="color: {t["fg"]}">{fmt(x, lambda s: s)}</span></div>'
            for i, x in enumerate(pts, 1)) + "</div>"
    elif p.get("body"):
        info = f'<p class="body" style="color: {t["fg"]}">{fmt(p["body"], lambda s: s)}</p>'
    else:
        info = ""
    col_style, below = "", ""
    hero_at = None  # (left, top) override for the hero
    cta_t = t

    if layout == "giant" and p.get("giant"):
        gc = {"dark": G, "navy": G, "green": K, "light": K}[theme]
        gtxt = fmt(p["giant"], lambda s: s)
        parts.append(f'<div class="giant" style="color: {gc}"><span>{gtxt}</span></div>')
        col_style = "top: 660px"
        head = head.replace('class="stack"', 'class="stack small"')
        hero_at = (56, 215)
        p = dict(p, hero_h=min(p.get("hero_h", 440), 440))

    elif layout == "split":
        y = 720
        bt = {"dark": "green", "navy": "green", "green": "navy", "light": "navy"}[theme]
        b = THEMES[bt]
        parts.append(f'<div class="splitbg" style="top: {y}px; background: {b["bg"]}">{torn(1080, 60, b["bg"], seed + 5, "t", 14)}</div>')
        if info:
            info = info.replace(f'color: {t["fg"]}', f'color: {b["fg"]}')
            nb, nf = t["num"][1], t["num"][0]
            info = info.replace(f'background: {nb}; color: {nf}', f'background: {b["num"][1]}; color: {b["num"][0]}')
            below = f'<div class="col" style="top: {y + 90}px">{info}</div>'
            info = ""
        cta_t = b
        hero_at = (40, None)  # centred on the seam below

    elif layout == "versus" and p.get("versus"):
        v = p["versus"]
        badbg, badfg = (W, K) if theme != "light" else ("#e6e6e6", K)
        goodbg, goodfg = (G, K) if theme != "green" else (K, W)
        card = lambda lbl, txt, bg, fg, ic, rot, sd: (
            f'<div class="vcard" style="transform: rotate({rot}deg)">{torn(430, 330, bg, sd, "tblr")}'
            f'<span class="vlbl" style="color: {fg}">{ic} {lbl}</span><span class="vtxt" style="color: {fg}">{fmt(txt, lambda s: s)}</span></div>')
        info = (f'<div class="versus">{card("بدل", v.get("bad", ""), badbg, badfg, "✕", -3, seed + 7)}'
                f'{card("اعمل", v.get("good", ""), goodbg, goodfg, "✓", 3, seed + 8)}</div>')
        p = dict(p, hero=None)

    elif layout == "chat" and p.get("chat"):
        us_bg, us_fg = {"dark": (G, K), "navy": (G, K), "green": (K, W), "light": (G, K)}[theme]
        th_bg, th_fg = {"dark": (W, K), "navy": (W, K), "green": (W, K), "light": ("#ececec", K)}[theme]
        bub = "".join(
            f'<div class="bub {"us" if m.get("from") == "us" else "them"}" style="background: {us_bg if m.get("from") == "us" else th_bg}; '
            f'color: {us_fg if m.get("from") == "us" else th_fg}">{fmt(m.get("text", ""), lambda s: s)}</div>'
            for m in p["chat"][:4])
        info = f'<div class="chat">{bub}</div>'

    elif layout == "note" and pts:
        nbg, nfg = (W, K) if theme != "light" else (G, K)
        rows = "".join(f'<div class="nrow"><span class="chk" style="border-color: {nfg}">✓</span><span>{fmt(x, lambda s: s)}</span></div>' for x in pts)
        info = (f'<div class="note" style="color: {nfg}">{torn(620, 100 + 92 * len(pts), nbg, seed + 9, "tblr")}{rows}'
                f'{tape("top: -22px; right: 240px", -6, 140, "rgba(255,255,255,.6)" if theme == "light" else "rgba(10,10,10,.16)")}</div>')

    parts.append(f'<div class="col" style="{col_style}">{head}{info}</div>{below}')
    if p.get("html"):
        parts.append(p["html"])  # bespoke elements for a one-off layout (absolute positioned)

    # hero
    hero = p.get("hero")
    if hero and os.path.exists(os.path.join(HERE, "assets", "heroes", hero)):
        hw0, hh0 = png_size(os.path.join(HERE, "assets", "heroes", hero))
        hh = int(p.get("hero_h", 600))
        hw = round(hh * hw0 / hh0)
        if hw > 430:
            hw, hh = 430, round(430 * hh0 / hw0)
        bottom = -40 if p.get("hero_bleed") else (PV + 110 if hh < 560 else 40)
        if hero_at and hero_at[1] is not None:
            bottom = H - hero_at[1] - hh
        elif hero_at:
            bottom = H - 720 - hh // 2
        cls = "hero outline" if t["outline"] else "hero"
        parts.append(f'<img class="{cls}" src="assets/heroes/{hero}" style="left: 40px; bottom: {bottom}px; width: {hw}px; height: {hh}px; transform: rotate({-5 if seed % 2 else 5}deg)">')
        top = H - bottom - hh
        s1, s2 = t["spark"]
        parts.append(sparkle(f"left: 44px; top: {top - 40}px", 60, s1) + sparkle(f"left: 20px; top: {top + 50}px", 28, s2, 20))
        st = p.get("sticker")
        if st:
            sfill, sfg = (W, K) if theme != "green" else (K, W)
            big_c = K if theme != "green" else G
            parts.append(
                f'<div class="sticker" style="left: {max(20, hw - 230)}px; top: {top + 10}px; transform: rotate({7 if seed % 2 else -6}deg)">'
                f'{torn(250, 150, sfill, seed + 2, "tblr")}<span class="sbig" style="color: {big_c}">{html.escape(st.get("big", ""))}</span>'
                f'<span class="ssmall" style="color: {sfg}">{html.escape(st.get("small", "")).replace(chr(10), "<br>")}</span>'
                f'{tape("top: -20px; left: 70px", -10, 100, "rgba(255,255,255,.6)" if theme != "light" else "rgba(10,10,10,.16)")}</div>')

    # CTA
    pb, pf = cta_t["pill"]
    cta = fmt(p.get("cta", ""), lambda s: f'<span style="color: {cta_t["cacc"]}">{s}</span>')
    ab, ac, af = cta_t["arrow"]
    parts.append(f'<div class="cta"><span class="pillcta" style="background: {pb}; color: {pf}">{cta}</span>'
                 f'<span class="circ" style="border-color: {ab}; background: {af}">{ARROW.format(c=ac)}</span></div>')

    return TEMPLATE.replace("{{bg}}", t["bg"]).replace("{{dots}}", t["dots"]).replace("{{body}}", "\n".join(parts))


TEMPLATE = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:T;src:url(assets/Tajawal-Medium.ttf);font-weight:500}
@font-face{font-family:T;src:url(assets/Tajawal-Bold.ttf);font-weight:700}
@font-face{font-family:T;src:url(assets/Tajawal-ExtraBold.ttf);font-weight:800}
@font-face{font-family:P;src:url(assets/Poppins-Medium.ttf);font-weight:500}
@font-face{font-family:P;src:url(assets/Poppins-SemiBold.ttf);font-weight:600}
@font-face{font-family:P;src:url(assets/Poppins-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1350px;overflow:hidden}
body{font-family:T,sans-serif;position:relative;background-color:{{bg}};
  background-image:radial-gradient({{dots}} 2px,transparent 2.6px);background-size:24px 24px}
.en,.n,.sbig{font-family:P,T,sans-serif;direction:ltr;unicode-bidi:isolate}
.hdr{position:absolute;top:96px;right:72px;left:72px;height:64px;display:flex;justify-content:space-between;align-items:center;z-index:5}
.logo{height:64px;width:auto}
.kicker{display:flex;align-items:center;gap:16px;font-weight:700;font-size:32px;line-height:1}
.kicker i{display:block;width:40px;height:6px}
.kicker.pill{border:2px solid;border-radius:999px;padding:14px 28px}
.col{position:absolute;top:208px;right:72px;width:936px;display:flex;flex-direction:column;align-items:flex-start;gap:48px;z-index:4}
.stack{font-weight:800;font-size:136px;line-height:1.16;display:flex;flex-direction:column;align-items:flex-start}
.line{display:block;white-space:nowrap}
.hl{padding:0 20px;border-radius:10px}
.squiggle{margin-top:-36px;margin-right:8px}
.bands{display:flex;flex-direction:column;align-items:flex-start;gap:20px;margin-top:16px}
.band{position:relative;display:inline-flex;padding:30px 44px;filter:drop-shadow(0 10px 18px rgba(0,0,0,.28))}
.band .fit{position:relative;font-weight:800;font-size:96px;line-height:1;white-space:nowrap}
.torn{position:absolute;inset:0;width:100%;height:100%}
.tape{position:absolute;height:44px;z-index:3;clip-path:polygon(3% 0,97% 0,100% 20%,96% 40%,100% 60%,96% 80%,100% 100%,3% 100%,0 80%,4% 60%,0 40%,4% 20%)}
.points{display:flex;flex-direction:column;gap:24px;width:500px}
.pt{display:flex;align-items:flex-start;gap:20px;font-weight:700;font-size:36px;line-height:1.35}
.pt>span:last-child{padding-top:6px}
.n{flex:none;display:flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:12px;font-weight:700;font-size:26px}
.body{width:500px;font-weight:700;font-size:34px;line-height:1.5}
.hero{position:absolute;z-index:3;object-fit:contain;filter:drop-shadow(0 28px 36px rgba(0,0,0,.35))}
.hero.outline{filter:drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 28px 36px rgba(0,0,0,.35))}
.doodle{position:absolute;z-index:4}
.sticker{position:absolute;z-index:6;width:250px;height:150px;display:flex;align-items:center;justify-content:center;gap:14px;filter:drop-shadow(0 10px 18px rgba(0,0,0,.28))}
.sbig{position:relative;font-weight:700;font-size:72px;line-height:1}
.ssmall{position:relative;font-weight:800;font-size:30px;line-height:1.1}
.stack.small{font-size:104px}
.giant{position:absolute;top:150px;left:0;right:0;text-align:center;font-family:P,T,sans-serif;font-weight:700;font-size:400px;line-height:1;letter-spacing:-12px;z-index:1;white-space:nowrap;direction:ltr}
.splitbg{position:absolute;left:0;right:0;bottom:0;z-index:0}
.splitbg .torn{position:absolute;top:-58px;left:0;width:100%;height:60px;inset:auto}
.versus{display:flex;gap:40px;margin-top:8px}
.vcard{position:relative;width:430px;height:330px;padding:44px 40px;display:flex;flex-direction:column;gap:18px;filter:drop-shadow(0 10px 18px rgba(0,0,0,.28))}
.vlbl{position:relative;font-weight:800;font-size:32px;opacity:.7}
.vtxt{position:relative;font-weight:800;font-size:44px;line-height:1.3}
.chat{display:flex;flex-direction:column;gap:18px;width:820px}
.bub{max-width:640px;padding:24px 32px;border-radius:32px;font-weight:700;font-size:36px;line-height:1.4;box-shadow:0 10px 24px rgba(0,0,0,.25)}
.bub.us{align-self:flex-start;border-bottom-right-radius:8px}
.bub.them{align-self:flex-end;border-bottom-left-radius:8px}
.note{position:relative;width:620px;padding:52px 48px;display:flex;flex-direction:column;gap:22px;transform:rotate(-2deg);filter:drop-shadow(0 12px 20px rgba(0,0,0,.3))}
.nrow{position:relative;display:flex;align-items:flex-start;gap:20px;font-weight:800;font-size:38px;line-height:1.35}
.chk{flex:none;display:flex;align-items:center;justify-content:center;width:48px;height:48px;border:4px solid;border-radius:50%;font-size:28px;margin-top:2px}
.cta{position:absolute;right:72px;bottom:96px;display:flex;align-items:center;gap:16px;z-index:5}
.pillcta{display:inline-block;font-weight:700;font-size:32px;line-height:1;border-radius:999px;padding:28px 40px;white-space:nowrap}
.circ{display:flex;align-items:center;justify-content:center;width:96px;height:96px;border:3px solid;border-radius:50%}
</style></head><body>
{{body}}
<script>
// shrink any headline line that would run past the content width (936px)
document.fonts.ready.then(() => {
  document.querySelectorAll('.stack').forEach(h => {
    let fs = 136;
    while (fs > 64 && [...h.querySelectorAll('.line')].some(l => l.scrollWidth > 936)) { fs -= 4; h.style.fontSize = fs + 'px'; }
  });
  document.querySelectorAll('.giant').forEach(g => {
    let fs = 400;
    const sp = g.querySelector('span');
    while (fs > 160 && sp.offsetWidth > 1000) { fs -= 10; g.style.fontSize = fs + 'px'; }
  });
  document.querySelectorAll('.stack.small').forEach(h => {
    let fs = 104;
    while (fs > 56 && [...h.querySelectorAll('.line')].some(l => l.scrollWidth > 936)) { fs -= 4; h.style.fontSize = fs + 'px'; }
  });
  document.querySelectorAll('.band .fit').forEach(b => {
    let fs = 96;
    while (fs > 56 && b.parentElement.offsetWidth > 936) { fs -= 4; b.style.fontSize = fs + 'px'; }
  });
});
</script>
</body></html>"""


def chrome():
    for c in (os.environ.get("CHROME"), "google-chrome", "chromium", "chromium-browser", "/opt/pw-browsers/chromium"):
        if c and (shutil.which(c) or os.path.exists(c)):
            return c
    sys.exit("No Chrome/Chromium found. Set CHROME=/path/to/chrome")


def main():
    posts = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    bin_ = chrome()
    for p in posts:
        page = os.path.join(HERE, f".tmp_{p['id']}.html")
        open(page, "w", encoding="utf-8").write(build(p))
        png = os.path.join(out, p["id"] + ".png")
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([
                bin_, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                "--hide-scrollbars", f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                "--window-size=1080,1350", "--virtual-time-budget=5000",
                f"--screenshot={png}", "file://" + page,
            ], check=True, capture_output=True)
        os.remove(page)
        print(png)


if __name__ == "__main__":
    main()
