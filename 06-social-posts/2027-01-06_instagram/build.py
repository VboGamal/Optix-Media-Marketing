#!/usr/bin/env python3
"""Two Instagram-only posters for 6 and 7 January 2027 (one-off compositions).

Usage: python3 build.py   -> writes <id>.png (1080x1350) next to this file.
Text and captions live in posts.json; the layouts are drawn here in HTML/SVG.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.normpath(os.path.join(HERE, "..", "engine"))
sys.path.insert(0, ENGINE)
from render import chrome  # noqa: E402

G, K, W, N = "#00bf63", "#0a0a0a", "#ffffff", "#1d2588"
YEL, RED = "#ffd400", "#e63323"  # one loud, pattern-breaking element per post

FONTS = f"""
@font-face{{font-family:T;src:url(file://{ENGINE}/assets/Tajawal-Medium.ttf);font-weight:500}}
@font-face{{font-family:T;src:url(file://{ENGINE}/assets/Tajawal-Bold.ttf);font-weight:700}}
@font-face{{font-family:T;src:url(file://{ENGINE}/assets/Tajawal-ExtraBold.ttf);font-weight:800}}
@font-face{{font-family:P;src:url(file://{ENGINE}/assets/Poppins-Bold.ttf);font-weight:700}}
@font-face{{font-family:P;src:url(file://{ENGINE}/assets/Poppins-SemiBold.ttf);font-weight:600}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{font-family:T,sans-serif;direction:rtl;position:relative}}
.logo{{position:absolute;top:72px;left:72px;height:64px}}
.kick{{position:absolute;top:80px;right:72px;font-weight:700;font-size:30px;padding:8px 24px;border-radius:40px}}
.en{{font-family:P;direction:ltr;unicode-bidi:isolate}}
"""


def page(body, css):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{FONTS}{css}</style></head><body>{body}</body></html>"


def returns(p):
    """Dark. A giant outlined 14 with a green U-turn arrow looping round it, one yellow return tag."""
    css = f"""
body{{background:{K};color:{W}}}
.kick{{border:2px solid rgba(255,255,255,.35);color:{W}}}
h1{{position:absolute;top:190px;right:72px;left:72px;font-weight:800;font-size:92px;line-height:1.08}}
h1 .a{{color:{G}}}
.stage{{position:absolute;top:455px;left:0;width:1080px;height:520px}}
.num{{position:absolute;left:150px;top:-40px;font-family:P;font-weight:700;font-size:560px;line-height:1;
  color:transparent;-webkit-text-stroke:5px rgba(255,255,255,.9);direction:ltr;letter-spacing:-20px}}
.arrow{{position:absolute;left:0;top:0}}
.tag{{position:absolute;right:96px;top:250px;width:250px;background:{YEL};color:{K};transform:rotate(8deg);
  border-radius:18px 18px 18px 18px;padding:34px 24px 24px;text-align:center}}
.tag:before{{content:"";position:absolute;top:14px;left:50%;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:{K}}}
.tag b{{display:block;font-family:P;font-size:84px;line-height:1}}
.tag span{{display:block;font-weight:800;font-size:34px;margin-top:4px}}
.tag i{{display:block;font-style:normal;font-weight:500;font-size:22px;margin-top:6px}}
.pts{{position:absolute;top:1000px;right:72px;left:72px;list-style:none}}
.pts li{{font-weight:700;font-size:38px;line-height:1.35;padding-right:46px;position:relative;margin-bottom:10px}}
.pts li:before{{content:"";position:absolute;right:0;top:16px;width:24px;height:24px;border-radius:50%;background:{G}}}
.foot{{position:absolute;bottom:72px;right:72px;left:72px;display:flex;justify-content:space-between;align-items:center}}
.cta{{background:{G};color:{K};font-weight:800;font-size:34px;padding:16px 34px;border-radius:50px}}
.src{{font-size:22px;color:rgba(255,255,255,.6);font-weight:500;max-width:420px;text-align:left}}
"""
    arrow = f"""<svg class="arrow" width="1080" height="520" viewBox="0 0 1080 520">
  <path d="M120 440 C 40 300, 80 60, 330 40 C 560 20, 700 60, 720 180" fill="none" stroke="{G}" stroke-width="30" stroke-linecap="round"/>
  <path d="M668 150 L722 222 L780 148" fill="none" stroke="{G}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""
    pts = "".join(f"<li>{x}</li>" for x in p["points"])
    body = f"""
<img class="logo" src="file://{ENGINE}/assets/logo-dark.png">
<div class="kick">{p['kicker']}</div>
<h1>سياسة <span class="a">الاسترجاع</span><br>مكتوبة عندك؟</h1>
<div class="stage">
  <div class="num">14</div>
  {arrow}
  <div class="tag"><b>14</b><span>يوم</span><i>من يوم الاستلام</i></div>
</div>
<ul class="pts">{pts}</ul>
<div class="foot"><div class="cta">احفظه وابعته لشريكك</div><div class="src">قانون حماية المستهلك 181 لسنة 2018<br>المادتين 17 و40</div></div>
"""
    return page(body, css)


def greeting(p):
    """Green. A 3x3 wall of identical grey greeting cards; the middle one is a real, specific post."""
    cards = []
    for i in range(9):
        if i == 4:
            cards.append(f"""<div class="c odd"><div class="rib"></div>
<div class="ph"><div class="cup"></div><div class="cup c2"></div></div>
<b>كل سنة وانتم طيبين</b><span>والتوصيل النهارده علينا</span></div>""")
        else:
            cards.append("""<div class="c"><div class="star"></div><b>كل سنة وانتم طيبين</b><span>مع تحيات الإدارة</span></div>""")
    css = f"""
body{{background:{G};color:{K}}}
.kick{{background:{K};color:{W}}}
h1{{position:absolute;top:185px;right:72px;left:72px;font-weight:800;font-size:88px;line-height:1.08}}
h1 .a{{background:{K};color:{W};padding:0 18px;border-radius:12px}}
.wall{{position:absolute;top:420px;left:150px;width:780px;display:grid;grid-template-columns:repeat(3,246px);gap:21px}}
.c{{height:176px;border-radius:20px;background:rgba(10,10,10,.12);border:2px solid rgba(10,10,10,.18);display:flex;
  flex-direction:column;align-items:center;justify-content:center;text-align:center;color:rgba(10,10,10,.45)}}
.c .star{{width:32px;height:32px;margin-bottom:8px;background:rgba(10,10,10,.3);clip-path:polygon(50% 0,61% 38%,100% 38%,68% 60%,80% 100%,50% 75%,20% 100%,32% 60%,0 38%,39% 38%)}}
.c b{{font-weight:800;font-size:24px}}
.c span{{font-weight:500;font-size:18px;margin-top:2px}}
.c.odd{{background:{W};border:none;color:{K};transform:rotate(-4deg) scale(1.45);box-shadow:0 24px 50px rgba(0,0,0,.28);
  position:relative;z-index:2;justify-content:flex-end;padding-bottom:10px}}
.c.odd b{{font-size:21px}} .c.odd span{{font-weight:700;font-size:15px;color:{K}}}
.rib{{position:absolute;top:-8px;right:20px;width:24px;height:50px;background:{RED};clip-path:polygon(0 0,100% 0,100% 100%,50% 78%,0 100%)}}
.ph{{position:absolute;top:10px;left:10px;right:10px;height:96px;border-radius:12px;background:{K};overflow:hidden}}
.cup{{position:absolute;bottom:0;left:70px;width:50px;height:64px;background:{G};border-radius:0 0 18px 18px}}
.cup:after{{content:"";position:absolute;right:-18px;top:12px;width:16px;height:26px;border:6px solid {G};border-left:none;border-radius:0 16px 16px 0}}
.cup.c2{{left:132px;height:48px;background:{W}}} .cup.c2:after{{border-color:{W}}}
.pts{{position:absolute;top:1030px;right:72px;left:72px;list-style:none}}
.pts li{{font-weight:700;font-size:36px;line-height:1.3;margin-bottom:8px;padding-right:50px;position:relative}}
.pts li span{{position:absolute;right:0;top:2px;font-family:P;font-weight:700;font-size:30px;width:38px;height:38px;border-radius:50%;
  background:{K};color:{G};text-align:center;line-height:40px}}
.foot{{position:absolute;bottom:64px;right:72px;left:72px;display:flex;justify-content:space-between;align-items:center}}
.cta{{background:{K};color:{W};font-weight:800;font-size:32px;padding:16px 34px;border-radius:50px}}
.note{{font-weight:700;font-size:24px}}
"""
    pts = "".join(f"<li><span>{i+1}</span>{x}</li>" for i, x in enumerate(p["points"]))
    body = f"""
<img class="logo" src="file://{ENGINE}/assets/logo-black.png">
<div class="kick">{p['kicker']}</div>
<h1>تهنئتك شبه<br><span class="a">كل</span> التهاني؟</h1>
<div class="wall">{''.join(cards)}</div>
<ul class="pts">{pts}</ul>
<div class="foot"><div class="cta">ابعته لصاحب مشروع</div><div class="note">واحفظه لرمضان</div></div>
"""
    return page(body, css)


BUILD = {"returns": returns, "greeting": greeting}


def main():
    posts = json.load(open(os.path.join(HERE, "posts.json"), encoding="utf-8"))
    bin_ = chrome()
    for p in posts:
        html_path = os.path.join(HERE, f".tmp_{p['id']}.html")
        open(html_path, "w", encoding="utf-8").write(BUILD[p["build"]](p))
        png = os.path.join(HERE, p["id"] + ".png")
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([bin_, "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
                            "--hide-scrollbars", f"--user-data-dir={prof}", "--force-device-scale-factor=1",
                            "--window-size=1080,1350", "--virtual-time-budget=5000",
                            f"--screenshot={png}", "file://" + html_path], check=True, capture_output=True)
        os.remove(html_path)
        print(png)


if __name__ == "__main__":
    main()
