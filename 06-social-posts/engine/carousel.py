#!/usr/bin/env python3
"""Optix carousel renderer (Instagram 4:5 + TikTok photo mode 9:16).

Usage:  python3 carousel.py carousel.json OUT_DIR

carousel.json:
  {
    "id": "2026-12-25-bekam",                 # file prefix
    "date": "2026-12-25",
    "inspiration": "https://www.pinterest.com/pin/...",
    "slides": [ {slide}, ... ],               # 5 to 10 slides
    "caption_ig": "...", "caption_tt": "...", "hashtags": "..."
  }

Slide fields:
  "type": "cover" | "step" | "cta"
  "theme": "dark" | "navy" | "light" | "green"
  "kicker": small label (cover / cta)
  "lines": ["سطر", "**كلمة ملونة**"]       stacked headline, one accent word per slide
  "sub": short line under the headline
  "num": "01", "label": "الغلطة"          step number and its pill (step)
  "title": "..."                           step headline (step)
  "formula": "بطّل تعمل __X__ لو عايز __Y__"  fill-in template, __x__ = blank (step)
  "chat": [{"from": "them"|"us", "text": "...", "who": "اسم"}]  comment thread (step / cover)
  "example": "..."                         example line under the formula (step)
  "verdict": "bad" | "good"                stamps the chat with ✕ or ✓ (step)
  "note": "..."                            small line at the bottom of the content
  "visual": "comment" | "clock"            drawn cover visual
  "cta": "..."                             CTA pill (cta slide)
Markup: **x** accent, [[x]] Latin/number run kept LTR.

Every slide is rendered twice: OUT_DIR/ig/<id>-NN.png (1080x1350) and OUT_DIR/tiktok/<id>-NN.png
(1080x1920, with TikTok's caption and button areas kept clear).
Colors: Optix only (#00bf63 / #0a0a0a / #ffffff, navy #1d2588). Fonts: Tajawal + Poppins.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
G, K, W, N = "#00bf63", "#0a0a0a", "#ffffff", "#1d2588"

SIZES = {
    # name: (height, top, bottom, right, left) safe area
    "ig": (1350, 96, 96, 72, 72),
    # TikTok photo mode: the caption, music and buttons cover the bottom ~420px and the right ~140px
    "tiktok": (1920, 200, 440, 150, 72),
}

THEMES = {
    "dark":  dict(bg=K, fg=W, acc=G, soft="rgba(255,255,255,.72)", line="rgba(255,255,255,.22)", logo="logo-dark.png", dots="rgba(255,255,255,.07)"),
    "navy":  dict(bg=N, fg=W, acc=G, soft="rgba(255,255,255,.78)", line="rgba(255,255,255,.28)", logo="logo-dark.png", dots="rgba(255,255,255,.08)"),
    "light": dict(bg=W, fg=K, acc=G, soft="rgba(10,10,10,.72)", line="rgba(10,10,10,.18)", logo="logo-light.png", dots="rgba(10,10,10,.07)"),
    "green": dict(bg=G, fg=K, acc=W, soft="rgba(10,10,10,.78)", line="rgba(10,10,10,.25)", logo="logo-black.png", dots="rgba(10,10,10,.09)"),
}


def fmt(s, theme):
    t = THEMES[theme]
    s = html.escape(s or "")
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="en">\1</span>', s)
    s = re.sub(r"__(.+?)__", r'<span class="blank">\1</span>', s)
    if theme == "light":   # green text on white fails contrast: green becomes a fill
        acc = lambda m: f'<span class="hl" style="background:{G};color:{K}">{m.group(1)}</span>'
    elif theme == "green":
        acc = lambda m: f'<span class="hl" style="background:{K};color:{W}">{m.group(1)}</span>'
    else:
        acc = lambda m: f'<span style="color:{G}">{m.group(1)}</span>'
    s = re.sub(r"\*\*(.+?)\*\*", acc, s)
    return s.replace("\n", "<br>")


ARROW = '<svg width="40" height="24" viewBox="0 0 40 24" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><path d="M38 12H3M13 2L3 12l10 10"/></svg>'


def chat_html(chat, theme, verdict=None):
    t = THEMES[theme]
    us_bg, us_fg = (K, W) if theme == "green" else (G, K)
    th_bg, th_fg = ("#efefef", K) if theme == "light" else (W, K)
    rows = []
    for m in chat:
        us = m.get("from") == "us"
        who = m.get("who") or ("Optix" if us else "عميل")
        av = f'<span class="av" style="background:{us_bg if us else t["fg"]};color:{us_fg if us else t["bg"]}">{html.escape(who[0])}</span>'
        bub = (f'<div class="bub" style="background:{us_bg if us else th_bg};color:{us_fg if us else th_fg}">'
               f'<b>{html.escape(who)}</b>{fmt(m.get("text", ""), "dark" if not us else theme)}</div>')
        rows.append(f'<div class="crow {"us" if us else "them"}">{av}{bub}</div>')
    stamp = ""
    if verdict:
        bad = verdict == "bad"
        sb, sf = ((W if theme != "light" else K), (K if theme != "light" else W)) if bad else ((G if theme != "green" else K), (K if theme != "green" else W))
        stamp = f'<span class="stamp" style="background:{sb};color:{sf}">{"✕" if bad else "✓"}</span>'
    return f'<div class="chat">{"".join(rows)}{stamp}</div>'


def visual(kind, theme):
    t = THEMES[theme]
    if kind == "comment":
        # a giant comment bubble with the one word every seller gets: "بكام؟"
        return (f'<div class="vis-comment"><div class="vbub" style="background:{W};color:{K}">'
                f'<span class="vav" style="background:{K};color:{W}">م</span><span class="vtxt">بكام؟</span>'
                f'<span class="vmeta">منذ ٢ دقيقة · رد · <span style="color:{G}">♥</span> ١٢</span></div>'
                f'<div class="vbub2" style="background:{G};color:{K}">السعر في الخاص</div>'
                f'<div class="vx" style="background:{W};color:{K}">✕</div></div>')
    if kind == "clock":
        # a stopwatch ring frozen at 3 seconds (all SVG, so it scales to the space left on the slide)
        r, c = 230, 2 * 3.14159 * 230
        return (f'<svg class="vis-clock" viewBox="0 0 560 600" preserveAspectRatio="xMinYMax meet">'
                f'<g transform="rotate(-6 280 300)">'
                f'<rect x="250" y="8" width="60" height="34" rx="10" fill="{t["fg"]}"/>'
                f'<circle cx="280" cy="300" r="{r}" fill="none" stroke="{t["line"]}" stroke-width="34"/>'
                f'<circle cx="280" cy="300" r="{r}" fill="none" stroke="{G}" stroke-width="34" stroke-linecap="round" '
                f'stroke-dasharray="{c * 0.05:.0f} {c:.0f}" transform="rotate(-90 280 300)"/>'
                f'<text x="280" y="395" text-anchor="middle" font-family="P" font-weight="700" font-size="290" fill="{t["fg"]}">3</text>'
                f'<rect x="185" y="430" width="190" height="70" rx="35" fill="{G}"/>'
                f'<text x="280" y="479" text-anchor="middle" font-family="T" font-weight="800" font-size="40" fill="{K}">ثواني</text>'
                f'</g></svg>')
    return ""


def build(slide, i, total, size, bridge):
    theme = slide.get("theme", "dark")
    t = THEMES[theme]
    H, top, bottom, right, left = SIZES[size]
    tall = size == "tiktok"
    typ = slide.get("type", "step")
    parts = []

    # header: kicker or step pill on the right, logo (cover / cta) or counter (steps) on the left
    if typ == "step":
        pill = f'<span class="kick" style="background:{t["acc"] if theme != "light" else K};color:{K if theme != "light" else W}">{fmt(slide.get("label"), theme)}</span>'
        leftside = f'<span class="counter" style="color:{t["fg"]}">{i:02d}<em style="color:{t["soft"]}">/{total:02d}</em></span>'
    else:
        kc = G if theme in ("dark", "navy") else K
        pill = f'<span class="kick outline" style="color:{kc};border-color:{kc}">{fmt(slide.get("kicker"), theme)}</span>' if slide.get("kicker") else "<span></span>"
        leftside = f'<img class="logo" src="assets/{t["logo"]}" alt="">'
    parts.append(f'<div class="hdr">{pill}{leftside}</div>')

    body = []
    if typ == "cover":
        rows = "".join(f'<span class="line">{fmt(l, theme)}</span>' for l in slide.get("lines", []))
        body.append(f'<h1 class="stack" style="color:{t["fg"]}">{rows}</h1>')
        if slide.get("sub"):
            body.append(f'<p class="sub" style="color:{t["soft"]}">{fmt(slide["sub"], theme)}</p>')
        side = " side" if slide.get("visual") == "clock" else ""   # the clock sits beside a narrow sub line
        body.append(f'<div class="visbox{side}">{visual(slide.get("visual"), theme)}</div>')
    elif typ == "step":
        if slide.get("num"):
            body.append(f'<div class="bignum" style="color:{t["acc"] if theme in ("dark", "navy") else K}">{html.escape(slide["num"])}</div>')
        body.append(f'<h2 class="title" style="color:{t["fg"]}">{fmt(slide.get("title"), theme)}</h2>')
        if slide.get("formula"):
            fb = {"dark": W, "navy": W, "light": K, "green": K}[theme]
            ff = {"dark": K, "navy": K, "light": W, "green": W}[theme]
            body.append(f'<div class="formula" style="background:{fb};color:{ff}"><span class="flbl">الصيغة</span>{fmt(slide["formula"], "dark" if fb == W else "light")}</div>')
        if slide.get("example"):
            body.append(f'<div class="example" style="color:{t["fg"]};border-color:{G if theme != "green" else K}"><span class="elbl" style="color:{t["soft"]}">مثال</span>{fmt(slide["example"], theme)}</div>')
        if slide.get("chat"):
            body.append(chat_html(slide["chat"], theme, slide.get("verdict")))
        if slide.get("note"):
            body.append(f'<p class="note" style="color:{t["soft"]}">{fmt(slide["note"], theme)}</p>')
    else:  # cta
        rows = "".join(f'<span class="line">{fmt(l, theme)}</span>' for l in slide.get("lines", []))
        body.append(f'<h1 class="stack" style="color:{t["fg"]}">{rows}</h1>')
        if slide.get("sub"):
            body.append(f'<p class="sub" style="color:{t["soft"]}">{fmt(slide["sub"], theme)}</p>')
        if slide.get("chat"):
            body.append(chat_html(slide["chat"], theme))
    parts.append(f'<main class="body {typ}">{"".join(body)}</main>')

    # footer: swipe + progress, or the single CTA on the last slide
    seg = "".join(f'<i style="background:{t["fg"] if k == i else t["line"]};width:{36 if k == i else 14}px"></i>' for k in range(1, total + 1))
    if typ == "cta":
        pb, pf = (K, W) if theme in ("green", "light") else (G, K)
        foot = (f'<span class="pillcta" style="background:{pb};color:{pf}">{fmt(slide.get("cta"), "dark" if pb == K else theme)}</span>'
                f'<span class="prog">{seg}</span>')
    else:
        ab = t["acc"] if theme != "light" else K
        foot = (f'<span class="swipe" style="color:{t["fg"]}"><span class="circ" style="border-color:{ab}">{ARROW.format(c=ab)}</span>اسحب</span>'
                f'<span class="prog">{seg}</span>')
    parts.append(f'<footer class="ftr">{foot}</footer>')

    # cliffhanger: a green half-disc on the right edge continues on the left edge of the next slide
    by = H - bottom - 330
    if bridge[1]:
        parts.append(f'<span class="bridge" style="right:-70px;top:{by}px;background:{bridge[1]}"></span>')
    if bridge[0]:
        parts.append(f'<span class="bridge" style="left:-70px;top:{by}px;background:{bridge[0]}"></span>')

    css = (TEMPLATE_CSS.replace("{{H}}", str(H)).replace("{{TOP}}", str(top)).replace("{{BOTTOM}}", str(bottom))
           .replace("{{RIGHT}}", str(right)).replace("{{LEFT}}", str(left)).replace("{{bg}}", t["bg"]).replace("{{dots}}", t["dots"])
           .replace("{{K}}", "1.12" if tall else "1"))
    return (f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body class="{size}">{"".join(parts)}{FIT_JS}</body></html>')


TEMPLATE_CSS = """
@font-face{font-family:T;src:url(assets/Tajawal-Medium.ttf);font-weight:500}
@font-face{font-family:T;src:url(assets/Tajawal-Bold.ttf);font-weight:700}
@font-face{font-family:T;src:url(assets/Tajawal-ExtraBold.ttf);font-weight:800}
@font-face{font-family:P;src:url(assets/Poppins-SemiBold.ttf);font-weight:600}
@font-face{font-family:P;src:url(assets/Poppins-Bold.ttf);font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:{{H}}px;overflow:hidden}
body{--k:{{K}};font-family:T,sans-serif;position:relative;background-color:{{bg}};
  background-image:radial-gradient({{dots}} 2px,transparent 2.6px);background-size:24px 24px}
.en,.counter,.bignum,.ck-n{font-family:P,T,sans-serif;direction:ltr;unicode-bidi:isolate}
.hdr{position:absolute;top:{{TOP}}px;right:{{RIGHT}}px;left:{{LEFT}}px;height:64px;display:flex;justify-content:space-between;align-items:center;z-index:5}
.logo{height:64px}
.kick{font-weight:700;font-size:32px;line-height:1;border-radius:999px;padding:16px 30px}
.kick.outline{border:2px solid;padding:14px 28px}
.counter{font-weight:700;font-size:40px}
.counter em{font-style:normal;font-weight:600;font-size:28px}
.body{position:absolute;top:calc({{TOP}}px + 112px);bottom:calc({{BOTTOM}}px + 140px);right:{{RIGHT}}px;left:{{LEFT}}px;
  display:flex;flex-direction:column;align-items:flex-start;gap:calc(36px * var(--k));z-index:4}
.stack{font-weight:800;font-size:calc(124px * var(--k));line-height:1.18;display:flex;flex-direction:column;align-items:flex-start}
.line{display:block;white-space:nowrap}
.hl{padding:0 18px;border-radius:12px;display:inline-block;line-height:1.15}
.sub{font-weight:700;font-size:calc(40px * var(--k));line-height:1.5;max-width:800px}
.visbox{flex:1;align-self:stretch;position:relative;min-height:0}
.visbox.side{position:absolute;left:-20px;bottom:0;width:560px;height:600px}
.tiktok .body.step{justify-content:center}
.cover:has(.side) .sub{max-width:400px}
.bignum{font-weight:700;font-size:calc(190px * var(--k));line-height:.9;letter-spacing:-4px;margin-bottom:-8px}
.title{font-weight:800;font-size:calc(84px * var(--k));line-height:1.25;max-width:900px}
.formula{position:relative;align-self:stretch;border-radius:28px;padding:60px 48px 44px;font-weight:800;font-size:calc(56px * var(--k));line-height:1.5;transform:rotate(-1.2deg);box-shadow:0 14px 30px rgba(0,0,0,.25)}
.flbl{position:absolute;top:-22px;right:36px;background:#00bf63;color:#0a0a0a;font-size:26px;font-weight:700;padding:10px 22px;border-radius:999px;line-height:1}
.blank{display:inline-block;border-bottom:5px dashed currentColor;padding:0 10px;line-height:1.2;opacity:.9}
.example{border-right:8px solid;padding:6px 28px 6px 0;font-weight:700;font-size:calc(44px * var(--k));line-height:1.5;max-width:900px}
.elbl{display:block;font-size:26px;font-weight:700;margin-bottom:6px}
.note{font-weight:700;font-size:calc(38px * var(--k));line-height:1.5;max-width:880px}
.chat{position:relative;align-self:stretch;display:flex;flex-direction:column;gap:26px;margin:12px 0}
.crow{display:flex;align-items:flex-start;gap:18px}
.crow.us{padding-right:84px}
.av{flex:none;width:66px;height:66px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px}
.bub{border-radius:30px;border-top-right-radius:8px;padding:22px 34px 26px;font-weight:700;font-size:calc(44px * var(--k));line-height:1.45;max-width:760px;box-shadow:0 10px 24px rgba(0,0,0,.2)}
.bub b{display:block;font-size:26px;font-weight:800;opacity:.65;margin-bottom:4px}
.stamp{position:absolute;left:10px;top:-20px;width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:60px;font-weight:800;transform:rotate(-10deg);box-shadow:0 10px 24px rgba(0,0,0,.3)}
.ftr{position:absolute;right:{{RIGHT}}px;left:{{LEFT}}px;bottom:{{BOTTOM}}px;height:96px;display:flex;justify-content:space-between;align-items:center;z-index:5}
.swipe{display:flex;align-items:center;gap:20px;font-weight:700;font-size:32px}
.circ{display:flex;align-items:center;justify-content:center;width:96px;height:96px;border:3px solid;border-radius:50%}
.prog{display:flex;gap:8px;direction:ltr}
.prog i{display:block;height:8px;border-radius:4px}
.pillcta{font-weight:800;font-size:34px;line-height:1;border-radius:999px;padding:30px 44px;white-space:nowrap}
.bridge{position:absolute;width:140px;height:140px;border-radius:50%;z-index:2}
/* cover visuals */
.vis-comment{position:absolute;inset:0}
.vbub{position:absolute;left:0;bottom:70px;width:720px;border-radius:44px;border-bottom-left-radius:10px;padding:40px 48px 34px;display:grid;grid-template-columns:auto 1fr;column-gap:30px;align-items:center;transform:rotate(-4deg);box-shadow:0 24px 50px rgba(0,0,0,.35)}
.vav{grid-row:span 2;width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:800}
.vtxt{font-size:150px;font-weight:800;line-height:1.05}
.vmeta{font-size:26px;font-weight:700;opacity:.55}
.vbub2{position:absolute;right:30px;bottom:0;border-radius:999px;padding:22px 40px;font-size:36px;font-weight:800;transform:rotate(5deg);box-shadow:0 16px 30px rgba(0,0,0,.3)}
.vx{position:absolute;right:0;bottom:56px;width:76px;height:76px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800;transform:translate(30%,0);box-shadow:0 8px 18px rgba(0,0,0,.3)}
.vis-clock{position:absolute;left:-10px;bottom:0;height:100%;max-height:600px;width:auto;max-width:560px}
"""

FIT_JS = """<script>
document.fonts.ready.then(() => {
  const maxW = document.querySelector('.body').clientWidth;
  document.querySelectorAll('.stack').forEach(h => {
    let fs = parseFloat(getComputedStyle(h).fontSize);
    while (fs > 60 && [...h.querySelectorAll('.line')].some(l => l.scrollWidth > maxW)) { fs -= 4; h.style.fontSize = fs + 'px'; }
  });
  const b = document.querySelector('.body');
  // shrink everything a little if the content runs past its box (absolute-positioned visuals don't count)
  const over = () => { const l = b.lastElementChild; return l && l.offsetTop + l.offsetHeight > b.clientHeight + 2; };
  let guard = 0;
  while (over() && guard++ < 20) {
    const k = parseFloat(getComputedStyle(document.body).getPropertyValue('--k'));
    document.body.style.setProperty('--k', (k - 0.03).toFixed(2));
  }
  if (over()) document.title = 'OVERFLOW';
  const side = b.querySelector('.visbox.side'), st = b.querySelector('.stack');
  if (side && st) side.style.height = Math.min(600, b.clientHeight - st.offsetTop - st.offsetHeight - 50) + 'px';
});
</script>"""


def disc_color(a, b):
    """Colour of the half-disc shared by two neighbouring slides: visible on both backgrounds."""
    bgs = {THEMES[a.get("theme", "dark")]["bg"], THEMES[b.get("theme", "dark")]["bg"]}
    return next(c for c in (G, W, K) if c not in bgs)


def chrome():
    for c in (os.environ.get("CHROME"), "google-chrome", "chromium", "chromium-browser", "/opt/pw-browsers/chromium"):
        if c and (shutil.which(c) or os.path.exists(c)):
            return c
    sys.exit("No Chrome/Chromium found. Set CHROME=/path/to/chrome")


def main():
    c = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2])
    slides = c["slides"]
    total = len(slides)
    bin_ = chrome()
    for size in SIZES:
        os.makedirs(os.path.join(out, size), exist_ok=True)
        for i, s in enumerate(slides, 1):
            prev_b = disc_color(slides[i - 2], s) if i > 1 else None
            next_b = disc_color(s, slides[i]) if i < total else None
            page_html = build(s, i, total, size, (prev_b, next_b))
            page = os.path.join(HERE, f".tmp_{c['id']}_{i}.html")
            open(page, "w", encoding="utf-8").write(page_html)
            png = os.path.join(out, size, f"{c['id']}-{i:02d}.png")
            with tempfile.TemporaryDirectory() as prof:
                subprocess.run([bin_, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                                "--hide-scrollbars", f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                                f"--window-size=1080,{SIZES[size][0]}", "--virtual-time-budget=5000",
                                f"--screenshot={png}", "file://" + page], check=True, capture_output=True)
            os.remove(page)
            print(png)


if __name__ == "__main__":
    main()
