#!/usr/bin/env python3
"""Optix post renderer.

Usage:  python3 render.py posts.json OUT_DIR

posts.json is a list of objects:
  {
    "id": "2026-12-20-reels",          # file name (no extension)
    "theme": "dark" | "light" | "green",
    "kicker": "تريند الأسبوع",          # optional small label
    "headline": "الريلز لسه **بتكسب**؟", # **word** = highlighted in brand style
    "body": "نص قصير اختياري",           # optional
    "points": ["نقطة 1", "نقطة 2"],      # optional, max 4
    "cta": "ابعتلنا **رسالة**"           # bottom call to action
  }
Text markup: **x** = highlight, [[x]] = English/Latin run (kept LTR).
Output: OUT_DIR/<id>.png at 1080x1350.
"""
import html, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LOGOS = {"dark": "logo-dark.png", "light": "logo-light.png", "green": "logo-black.png"}


def fmt(s):
    s = html.escape(s or "")
    s = re.sub(r"\[\[(.+?)\]\]", r'<span class="en">\1</span>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return s.replace("\n", "<br>")


def headline_size(text, has_extra):
    n = len(re.sub(r"[\*\[\]]", "", text))
    base = 120 if n <= 22 else 104 if n <= 40 else 88 if n <= 60 else 74
    return base - (10 if has_extra else 0)


def build(p):
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    pts = p.get("points") or []
    extra = bool(p.get("body")) or bool(pts)
    rep = {
        "theme": p.get("theme", "dark"),
        "logo": LOGOS[p.get("theme", "dark")],
        "kicker_html": f'<div class="kicker">{fmt(p["kicker"])}</div>' if p.get("kicker") else "<div></div>",
        "headline": fmt(p["headline"]),
        "hsize": str(headline_size(p["headline"], extra)),
        "body_html": f'<p class="body">{fmt(p["body"])}</p>' if p.get("body") else "",
        "points_html": ('<div class="points">' + "".join(
            f'<div class="pt"><span class="n">{i+1:02d}</span><span>{fmt(t)}</span></div>'
            for i, t in enumerate(pts[:4])) + "</div>") if pts else "",
        "cta": fmt(p.get("cta", "")),
    }
    for k, v in rep.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    return tpl


def main():
    posts = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for p in posts:
        page = os.path.join(HERE, f".tmp_{p['id']}.html")
        open(page, "w", encoding="utf-8").write(build(p))
        png = os.path.join(out, p["id"] + ".png")
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([
                "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                "--hide-scrollbars", f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                "--window-size=1080,1350", "--virtual-time-budget=3000",
                f"--screenshot={png}", "file://" + page,
            ], check=True, capture_output=True)
        os.remove(page)
        print(png)


if __name__ == "__main__":
    main()
