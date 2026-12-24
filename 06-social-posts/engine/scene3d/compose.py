"""Put the headline, logo and call to action over the rendered scenes.
WORK=.work python3 compose.py OUT_DIR   (needs $WORK/s1_r.png ... s5_r.png from scenes.py)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "..", "assets")
WORK = os.path.abspath(os.environ.get("WORK", ".work"))
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)

BASE = """*{margin:0;padding:0;box-sizing:border-box}
@font-face{font-family:T;src:url(%A/Tajawal-Medium.ttf);font-weight:500}
@font-face{font-family:T;src:url(%A/Tajawal-Bold.ttf);font-weight:700}
@font-face{font-family:T;src:url(%A/Tajawal-ExtraBold.ttf);font-weight:800}
@font-face{font-family:P;src:url(%A/Poppins-Bold.ttf)}
@font-face{font-family:H;src:url(%A/fonts/%F.ttf)}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:T;direction:rtl;background:url(%W/%S_r.png) 0 0/1080px 1350px}
.logo{position:absolute;top:72px;left:72px;height:64px}
h1{position:absolute;font-family:H;font-weight:400}
p{position:absolute;font-weight:700;font-size:38px;line-height:1.45}
.src{font-weight:500;font-size:24px;line-height:1.4}
.cta{position:absolute;font-weight:800;font-size:36px;line-height:1;padding:28px 38px 24px;border-radius:999px;white-space:nowrap}
.n{font-family:P;direction:ltr;unicode-bidi:isolate}
"""
POSTS = [
 ("2027-01-03-clean-page", "s1", "Rubik-Black", "logo-dark.png", False, """
  <h1 style="right:72px;top:446px;font-size:146px;line-height:1.12;color:#fff">ابدأ السنة<br>بصفحة<br>نضيفة</h1>
  <p style="right:72px;bottom:72px;color:#fff;width:520px">امسح دول من صفحتك قبل أول بوست في 2027</p>
  <span class="cta" style="left:72px;bottom:78px;background:#fff;color:#0a0a0a">احفظ البوست وابدأ</span>"""),
 ("2026-12-27-wrong-post", "s2", "Alexandria-Black", "logo-light.png", False, """
  <h1 style="right:72px;top:160px;font-size:136px;line-height:1.32;color:#0a0a0a">البوست ده<br>غلطة</h1>
  <p style="right:72px;top:528px;color:#0a0a0a;width:640px">كان لازم يبقى كاروسيل. على انستجرام بيجيب <span class="n">3.4x</span> تفاعل الصورة الواحدة.</p>
  <p class="src" style="left:72px;bottom:92px;color:#0a0a0a">المصدر: تقرير <span class="n" style="font-size:22px">Metricool 2027</span></p>
  <span class="cta" style="right:72px;bottom:72px;background:#0a0a0a;color:#fff">ابعته للي بيصمملك</span>"""),
 ("2026-12-29-bad-comment", "s3", "Cairo-Black", "logo-dark.png", False, """
  <h1 style="right:72px;bottom:64px;font-size:60px;line-height:1.3;color:#fff">رد جاهز.<br>انسخه قبل ما تحتاجه</h1>
  <span class="cta" style="left:72px;bottom:84px;background:#fff;color:#0a0a0a">احفظ البوست</span>"""),
 ("2027-01-04-missing-pin", "s4", "Changa-ExtraBold", "logo-black.png", False, """
  <h1 style="right:72px;top:160px;font-size:120px;line-height:1.12;white-space:nowrap;color:#0a0a0a">محلك فاتح<br><span style="color:#fff">ومش ع الخريطة</span></h1>
  <p style="right:72px;bottom:72px;color:#0a0a0a;width:500px;font-size:34px;line-height:1.4">طلبات الاتجاهات من جوجل<br>زادت <span class="n">23%</span> في 2026
   <span class="src" style="display:block;margin-top:4px">المصدر: تقرير <span class="n" style="font-size:22px">Metricool 2027</span></span></p>
  <span class="cta" style="left:72px;bottom:96px;background:#0a0a0a;color:#fff">ضيف محلك ببلاش</span>"""),
 ("2027-01-05-big-shadow", "s5", "BalooBhaijaan2-ExtraBold", "logo-light.png", False, """
  <h1 style="right:72px;top:196px;font-size:136px;line-height:1.02;color:#0a0a0a">مشروعك<br>صغير؟<br>خلّيه يبان<br><span style="display:inline-block;background:#00bf63;padding:0 26px;margin-right:-26px;border-radius:14px;line-height:1.12;margin-top:14px">كبير</span></h1>
  <p style="right:72px;top:836px;color:#0a0a0a;width:400px;font-size:40px">نفس اللوجو<br>نفس الألوان<br>نفس طريقة الرد<br>في كل مكان</p>
  <span class="cta" style="right:72px;bottom:72px;background:#0a0a0a;color:#fff">اكتب «صفحتي» في كومنت</span>"""),
]
for pid, scene, font, logo, white, body in POSTS:
    css = BASE.replace("%A", A).replace("%F", font).replace("%W", WORK).replace("%S", scene)
    inv = ' style="filter:invert(1) brightness(2)"' if white else ""
    page = os.path.join(WORK, pid + ".html")
    open(page, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="ar"><meta charset="utf-8"><style>{css}</style><img class="logo" src="{A}/{logo}"{inv}>{body}')
    subprocess.run([sys.executable, os.path.join(HERE, "shot.py"), page, os.path.join(OUT, pid + ".png"), "1080", "1350"], check=True)
