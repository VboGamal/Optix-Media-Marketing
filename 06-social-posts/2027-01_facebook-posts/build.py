"""Renders the four January 2027 Facebook posts (1080x1350). Usage: python3 build.py [id-part ...]"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); A = "../engine/assets/"
CSS = f"""
@font-face{{font-family:T;src:url({A}Tajawal-Medium.ttf);font-weight:500}}@font-face{{font-family:T;src:url({A}Tajawal-Bold.ttf);font-weight:700}}
@font-face{{font-family:T;src:url({A}Tajawal-ExtraBold.ttf);font-weight:800}}@font-face{{font-family:P;src:url({A}Poppins-Bold.ttf)}}
""" + "".join(f"@font-face{{font-family:{k};src:url({A}fonts/{v}.ttf)}}" for k, v in dict(Cairo="Cairo-Black", Rubik="Rubik-Black", Alex="Alexandria-Black", Changa="Changa-ExtraBold").items()) + """
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1350px;overflow:hidden}
body{position:relative;font-family:T;font-weight:700}body>*,.a{position:absolute}
.logo{top:72px;left:72px;height:64px;z-index:9}.en{font-family:P,T;direction:ltr;unicode-bidi:isolate}
.cta{right:72px;bottom:72px;border-radius:99px;padding:28px 44px 24px;font-size:36px;font-weight:800;line-height:1.1;white-space:nowrap;z-index:9}
"""
def logo(k): return f'<img class="logo" src="{A}logo-{k}.png">'

def dig(ch, x, y, s, r, c="#fff"):
    return f'<div class="dg" style="left:{x}px;top:{y}px;font-size:{s}px;color:{c};transform:rotate({r}deg)">{ch}</div>'

POSTS = {
"2027-01-01-made-up-study": f"""<style>body{{background:#00bf63;color:#0a0a0a}}.dg{{font-family:Rubik;line-height:.75;direction:ltr}}
.card{{left:72px;right:72px;top:396px;background:#fff;border-radius:36px;padding:44px 52px 40px;box-shadow:0 30px 60px rgba(0,60,30,.35);transform:rotate(-2deg);z-index:5}}
.h{{display:flex;align-items:center;gap:22px;font-size:32px;font-weight:800;line-height:1.25}}.h small{{display:block;font-size:27px;font-weight:500;opacity:.65}}
.av{{width:84px;height:84px;border-radius:50%;background:#0a0a0a;color:#00bf63;font:60px/84px Rubik;text-align:center}}
.t{{font-size:54px;font-weight:800;line-height:1.32;margin-top:28px}}.t b{{display:inline-block;background:#00bf63;padding:8px 16px 0;border-radius:12px;line-height:1.1}}.f{{font-size:28px;font-weight:500;margin-top:22px;opacity:.7}}</style>
{logo('black')}{dig(2,-50,150,560,-12)}{dig(0,520,-60,600,14)}{dig(2,-20,930,560,10)}{dig(7,560,905,600,-8,'#1d2588')}
<div class="card"><div class="h"><div class="av">%</div><div>دراسة عاجلة<small>لسه مألفينها دلوقتي</small></div></div>
<div class="t"><b><span class="en">100%</span></b> من الصفحات اللي هتفضل تنزّل بوستات بعد <span class="en">15</span> يناير، هتسبق اللي زهقت ووقفت.</div><div class="f">حجم العينة: إحنا وواحد صاحبنا</div></div>
<div class="cta" style="background:#0a0a0a;color:#fff">عايز تكمّل؟ ابعتلنا «<span class="en">2027</span>»</div>""",

"2027-01-06-invisible-post": f"""<style>body{{background:radial-gradient(circle at 40% 35%,#212a96,#1d2588 45%,#192078)}}
.m{{left:70px;top:170px;width:760px;transform:rotate(-4deg);filter:drop-shadow(30px 44px 34px rgba(6,8,50,.55))}}
.s{{font-family:Cairo;font-size:112px;line-height:1;padding:12px 34px 34px;white-space:nowrap;z-index:4}}</style>
{logo('dark')}<img class="m" src="assets/megaphone-navy.png">
<div class="s" style="right:72px;top:716px;background:#0a0a0a;color:#fff">بوستك أهو.</div>
<div class="s" style="right:72px;top:878px;background:#00bf63;color:#0a0a0a">شايفه؟</div>
<div style="right:72px;top:1062px;color:#fff;font-size:60px;font-weight:800;line-height:1.3">ولا عميلك.</div>
<div style="left:72px;bottom:72px;background:#fff;color:#0a0a0a;border-radius:99px;padding:28px 44px 24px;font-size:36px;font-weight:800;line-height:1.1">ابعتلنا صفحتك نقولك ليه</div>""",

"2027-01-07-page-faces": f"""<style>body{{background:#f1f1ee;color:#0a0a0a}}
.st{{filter:drop-shadow(0 14px 14px rgba(0,0,0,.22))}}.l{{font-size:36px;font-weight:800;line-height:1.2;white-space:nowrap}}.l small{{display:block;font-size:29px;font-weight:500;opacity:.7}}
.ln{{height:3px;background:#0a0a0a}}.y{{background:#ffd400;mix-blend-mode:multiply;-webkit-mask:url(assets/s2-eyes.png) 0 0/100% 100%}}</style>
{logo('light')}
<div style="right:72px;top:180px;font-family:Alex;font-size:100px;line-height:1.22;text-align:right">صفحتك<br>بكام شخصية؟</div>
<div class="a" style="left:0;top:470px;width:1080px;height:760px">
<img class="a st" style="left:120px;top:0;width:500px" src="assets/s1-wig.png">
<img class="a st" style="left:56px;top:268px;width:540px;filter:brightness(1.45) contrast(1.05)" src="assets/s2-eyes.png"><i class="a y" style="left:56px;top:268px;width:540px;height:142px"></i>
<img class="a st" style="left:150px;top:416px;width:470px" src="assets/s3-nose.png">
<img class="a st" style="left:84px;top:554px;width:470px" src="assets/s4-beard.png">
<div class="a ln" style="left:640px;width:70px;top:150px"></div><div class="a l" style="right:72px;top:112px">إنستجرام<small>رسمي ووقور</small></div>
<div class="a ln" style="left:640px;width:70px;top:338px"></div><div class="a l" style="right:72px;top:300px">فيسبوك<small>خصم! خصم! خصم!</small></div>
<div class="a ln" style="left:640px;width:70px;top:482px"></div><div class="a l" style="right:72px;top:444px">تيك توك<small>إفيهات وبس</small></div>
<div class="a ln" style="left:640px;width:70px;top:624px"></div><div class="a l" style="right:72px;top:586px">واتساب<small>«تمام يا فندم»</small></div></div>
<div class="cta" style="background:#00bf63;color:#0a0a0a">ابعتلنا صفحتك نوحّدها</div>""",

"2027-01-10-auto-reply": f"""<style>body{{background:#0a0a0a;color:#fff}}.tr{{left:72px;top:500px;width:936px;height:390px;border-radius:200px;background:#2b2b2e;box-shadow:inset 0 14px 34px rgba(0,0,0,.6)}}
.k{{left:30px;top:30px;width:330px;height:330px;border-radius:50%;background:#ffd400;box-shadow:0 0 90px rgba(255,212,0,.28)}}.k i{{position:absolute;border-radius:50%;background:#e6b800}}
.b{{right:72px;top:236px;background:#fff;color:#0a0a0a;border-radius:44px 44px 10px 44px;padding:32px 44px 24px;font-size:54px;font-weight:800;line-height:1.1}}</style>
{logo('dark')}<div class="b">السلام عليكم، ده متاح؟</div><div style="right:84px;top:366px;font-size:30px;color:#b5b5b5"><span class="en">2:14</span> بالليل · محدش رد</div>
<div class="tr"><div class="a k"><i style="left:80px;top:70px;width:74px;height:74px"></i><i style="left:196px;top:150px;width:50px;height:50px"></i><i style="left:104px;top:206px;width:92px;height:92px"></i></div>
<div class="a" style="right:84px;top:96px;font-size:44px;line-height:1.2;text-align:right;color:#c9c9c9">الرد التلقائي<div style="font-family:Changa;font-size:128px;line-height:1.1;color:#fff">مقفول</div></div></div>
<div style="right:72px;top:918px;font-family:Changa;font-size:92px;line-height:1.22;text-align:right">عميلك صاحي.<br>صفحتك نايمة.</div>
<div class="cta" style="background:#00bf63;color:#0a0a0a">ابعتلنا «رد» نظبطهولك</div>""",
}

def shot(k):
    page = f"{HERE}/.tmp_{k}.html"
    open(page, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><style>{CSS}</style><body>{POSTS[k]}</body></html>')
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([os.environ.get("CHROME", "/opt/pw-browsers/chromium"), "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
            f"--user-data-dir={t}", "--window-size=1080,1350", "--virtual-time-budget=4000", f"--screenshot={HERE}/{k}.png", "file://" + page], check=True, capture_output=True, timeout=60)
    os.remove(page); return k

ks = [k for k in POSTS if not sys.argv[1:] or any(a in k for a in sys.argv[1:])]
with ThreadPoolExecutor(4) as ex: print(*ex.map(shot, ks), sep="\n")
