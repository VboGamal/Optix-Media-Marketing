"""Flat textures (Arabic lettering, scribbles) that scenes.py maps onto the 3D objects. Written to $WORK."""
import os,random,math,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,"..","assets")
WORK=os.path.abspath(os.environ.get("WORK",".work")); os.makedirs(WORK,exist_ok=True)
FILES=dict(PlaypenSansArabic="PlaypenSansArabic-ExtraBold",Alexandria="Alexandria-Black",Cairo="Cairo-Black",BalooBhaijaan2="BalooBhaijaan2-ExtraBold",Rubik="Rubik-Black",Changa="Changa-ExtraBold")
def F(*n): return "".join(f"@font-face{{font-family:{x};src:url({A}/fonts/{FILES[x]}.ttf)}}" for x in n)
def shot(name,html,w,h,t=False):
    open(f"{WORK}/{name}.html","w").write("<!DOCTYPE html><meta charset=utf-8><style>*{margin:0;box-sizing:border-box}"+html)
    subprocess.run(["python3",os.path.join(HERE,"shot.py"),f"{WORK}/{name}.html",f"{WORK}/{name}.png",str(w),str(h)]+(["t"] if t else []),check=True)
# S1 chalk floor 2160x2700
r=random.Random(7); W,H=2160,2700
def scribble(x0,y0,x1,y1,n,amp):
    # back and forth loops
    p=[];x,y=x0,y0
    for i in range(n):
        t=i/n
        cx=x0+(x1-x0)*t+r.gauss(0,amp*.5); cy=y0+(y1-y0)*t
        a=r.uniform(0,6.28)
        p.append((cx+math.cos(a)*amp*r.uniform(.5,1.5),cy+math.sin(a)*amp*r.uniform(.5,1.2)))
    d=f"M{p[0][0]:.0f} {p[0][1]:.0f}"
    for i in range(1,len(p)-1):
        mx,my=(p[i][0]+p[i+1][0])/2,(p[i][1]+p[i+1][1])/2
        d+=f"Q{p[i][0]:.0f} {p[i][1]:.0f} {mx:.0f} {my:.0f}"
    return d
S=[]
for y in range(420,2560,120):
    for k in range(3):
        S.append(f'<path d="{scribble(-80,y+r.randint(-60,60),W+80,y+r.randint(-60,60),46,150)}" stroke-width="{r.choice([5,6,7,9])}" opacity="{r.uniform(.45,.95):.2f}"/>')
words=[("عرض رمضان 2025",1540,690,-4),("رقم قديم",520,650,5),("لينك مش شغال",1520,2085,3),("خصم خلص",560,2090,-6)]
tx="".join(f'<g transform="translate({x} {y}) rotate({a})"><text text-anchor="middle" font-size="128" stroke="#1b2ce0" stroke-width="46" paint-order="stroke" stroke-linejoin="round" fill="#fff">{t}</text><path d="M-{len(t)*31} -34 L{len(t)*31} -52" stroke="#fff" stroke-width="10"/></g>' for t,x,y,a in words)
r2=random.Random(3)
def band():
    top=[(x,880+r2.uniform(-26,26)) for x in range(300,2200,40)]; bot=[(x,1896+r2.uniform(-26,26)) for x in range(2200,300,-40)]
    return "M"+" L".join(f"{x} {y:.0f}" for x,y in top+bot)+"Z"
shot("s1",F("PlaypenSansArabic")+f"""body{{background:#1b2ce0;width:{W}px;height:{H}px}}svg{{display:block}}text{{font-family:PlaypenSansArabic;direction:rtl}}</style>
<svg width={W} height={H}><defs><filter id=c x=-5% y=-5% width=110% height=110%><feTurbulence baseFrequency=.35 numOctaves=2 seed=4 /><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 -5 3.4"/><feComposite in=SourceGraphic operator=in /></filter>
<linearGradient id=g x1=0 y1=0 x2=0 y2=1><stop offset=.10 stop-color=#000 /><stop offset=.2 stop-color=#fff /><stop offset=.79 stop-color=#fff /><stop offset=.86 stop-color=#000 /></linearGradient>
<mask id=m><rect width={W} height={H} fill=url(#g) /><path d="{band()}" fill=#000 /></mask>
<mask id=b><path d="{band()}" fill=#fff /></mask></defs>
<g mask=url(#m)><g filter=url(#c) fill=none stroke=#fff stroke-linecap=round>{''.join(S)}</g><g filter=url(#c) fill=none>{tx}</g></g>
<g mask=url(#b) opacity=.07 fill=none stroke=#fff>{''.join(S)}</g></svg>""",W,H)
# S2 panels 7 x (600x750)
P=[("#0a0a0a","#fff","اسحب"),("#fff","#0a0a0a","كمان"),("#0a0a0a","#fff","شوية"),("#fff","#0a0a0a","وكمان"),("#0a0a0a","#fff","قرّبت"),("#00bf63","#0a0a0a","3.4<i>x</i>")]
shot("s2",F("Alexandria")+f"""body{{width:3600px;height:750px;display:flex;direction:ltr;font-family:Alexandria}}div{{width:600px;height:750px;display:flex;align-items:center;justify-content:center;font-size:150px;position:relative}}i{{font-style:normal;font-size:.7em}}b{{position:absolute;bottom:44px;left:0;right:0;display:flex;gap:16px;justify-content:center;direction:rtl}}s{{width:20px;height:20px;border-radius:50%;background:currentColor;opacity:.3}}s.o{{opacity:1}}</style>"""+"".join(f'<div style="background:{b};color:{f};{"font-size:215px;letter-spacing:-8px" if i==5 else ""}">{t}<b>{"".join(f"<s class={chr(111) if j==i else chr(120)}></s>" for j in range(6))}</b></div>' for i,(b,f,t) in list(enumerate(P))[::-1]),3600,750)

shot("s3",F("Cairo")+"""body{width:1200px;height:1700px;font-family:Cairo;direction:rtl;text-align:center;color:#0a0a0a;position:relative}div{position:absolute;left:0;right:0;white-space:nowrap}</style><div style="top:20px;font-size:118px;line-height:1.2">في حالة<br><span style="font-size:176px;line-height:1.1">كومنت وحش</span></div><div style="bottom:30px;font-size:172px;line-height:1.2">اكسر الزجاج</div>""",1200,1700,True)
shot("s3b",F("Cairo")+"""body{width:1200px;height:760px;font-family:Cairo;direction:rtl;color:#0a0a0a;font-size:124px;line-height:1.42;display:flex;align-items:center;justify-content:center;text-align:center}</style><div>حقك علينا.<br>ابعتلنا رقم الأوردر<br>وهنحلها النهارده</div>""",1200,760,True)
shot("s5s",F("BalooBhaijaan2")+"""body{width:900px;height:220px;background:#0a0a0a;color:#fff;font-family:BalooBhaijaan2;font-size:170px;line-height:220px;text-align:center}</style>محلك""",900,220)
shot("x",f"""body{{width:400px;height:400px;overflow:hidden}}img{{position:absolute;height:540px;left:-1047px;top:5px}}</style><img src="{A}/logo-black.png">""",400,400,True)
