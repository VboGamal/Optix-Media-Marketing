"""Pictures for the carousel «صوّر منتجك بموبايلك»: the same mug shot badly and well.
python3 mug.py <shot> <scale %> <samples>  ->  $WORK/mug_<shot>.png   (shots are listed in SHOTS)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *
shot, scale, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SHOTS = "good flash window messy plain high level detail use cover".split()
assert shot in SHOTS
size = (1080, 1920) if shot == "cover" else (640, 860)     # compose.py crops the 4:5 cover from the tall one
world = {"flash": .03, "window": .5, "messy": .55, "high": .5, "use": .35, "detail": .4}.get(shot, .5)
reset(*size, scale, samples, world, (1, .93, .84) if shot == "messy" else (1, 1, 1))
wh, blk = mat("#f6f3ee", .35), mat(K, .4)
green = mat("#00a354", .22, coat=.7)


def mug(loc=(0, 0, 0), rot=-35, coffee=True):
    e = empty(loc, (0, 0, math.radians(rot)))
    out = [(1e-3, .0), (.72, .0), (.82, .03), (.9, .12), (.93, .3), (.95, 1.0), (.95, 1.98), (.94, 2.05), (.9, 2.08)]
    inn = [(.9, 2.08), (.86, 2.05), (.85, 1.98), (.84, .4), (.7, .2), (1e-3, .18)]
    lathe(out, green, parent=e)
    lathe(inn, wh, parent=e)
    if coffee:
        lathe([(.848, 1.72), (1e-3, 1.72)], mat("#3a1c0c", .12), parent=e)
    wire([(.88, 0, 1.68), (1.2, 0, 1.78), (1.62, 0, 1.62), (1.66, 0, 1.05), (1.5, 0, .5), (1.15, 0, .42), (.88, 0, .5)], .12, green, parent=e)
    return e


def cyc(col, back=5, rough=.9):
    m = mat(col, rough)
    prof = [(-30, 0)] + [(back - 2 + 2 * math.sin(math.radians(a)), 2 - 2 * math.cos(math.radians(a))) for a in range(0, 91, 6)] + [(back, 40)]
    v, f = [], []
    for y, z in prof:
        v += [(-40, y, z), (40, y, z)]
    for i in range(len(prof) - 1):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    mesh(v, f, m, smooth=True)


def podium(m, z=.5, r=1.75):
    lathe([(1e-3, 0), (r, 0), (r, z - .06), (r - .02, z - .02), (r - .06, z), (1e-3, z)], m)


def beans(pts):
    m = mat("#4a2512", .35)
    for i, (x, y) in enumerate(pts):
        sphere(.13, m, (x, y, .09), (1.35, .95, .72), (0, 0, i * 1.3))


if shot == "good":                       # clean lens
    cyc("#1b2280"); podium(mat("#f4f4f2", .7)); mug((0, 0, .5))
    area((-6, -4, 8), (0, 0, 1), 3, 900); cam((0, -11, 3.6), (.12, 0, 1.45), 62)
if shot in ("flash", "window"):
    cyc("#ffdca6", 1.9 if shot == "flash" else 5)
    mug((0, 0, 0))
    cam((0, -11, 3.2), (.12, 0, 1.15), 64)
    if shot == "flash":
        area((.35, -10.6, 4.0), (0, 0, 1), .12, 900)
    else:                                # sun through a window frame
        sun((.8, .42, -.62), 2.6, 1.0, (1, .93, .8))
        fr = empty((-5.1, -2.7, 5.1), (0, 0, math.radians(-62)))
        for x in (-1.75, 1.35):
            box(.2, .1, 9, blk, (x, 0, 0), bev=0, parent=fr)
        for z in (-2.6, 1.7):
            box(3.4, .1, .22, blk, (0, 0, z), bev=0, parent=fr)
        for s in (-1, 1):
            box(6, .1, 14, blk, (s * 4.7, 0, 0), bev=0, parent=fr)
        for o in fr.children:
            o.visible_camera = o.visible_glossy = False
        area((-7, -3, 4), (0, 0, 1), 3, 200, (1, .96, .9))
if shot == "messy":
    cyc("#b9a88e", 6); mug((0, 0, 0))
    r = random.Random(3)
    cols = ["#d23b2f", "#2f62c9", "#e9b51f", "#7d4bb3", "#e8e4da", "#1f8f8a", "#c97a3a", "#33363d"]
    for i in range(17):
        x, y = -4.2 + (i % 9) * 1.03 + r.uniform(-.2, .2), 2.0 + (i // 9) * 1.5 + r.uniform(-.3, .3)
        h = r.uniform(1.0, 3.6); m = mat(cols[(i * 5 + i // 9) % 8], .4)
        if i % 3 == 0:
            lathe([(1e-3, 0), (.42, 0), (.42, h * .7), (.17, h * .85), (.17, h), (1e-3, h)], m, (x, y, 0))
        else:
            box(r.uniform(.6, 1.1), .7, h, m, (x, y, h / 2), (0, 0, r.uniform(-.5, .5)))
    wire([(-3.6, -1.6, .06), (-2, -2.3, .06), (-1.1, -1.3, .06), (.4, -2.4, .06), (1.6, -1.5, .06), (3.6, -2.2, .06)], .06, blk)
    box(1.1, .75, .3, mat("#d23b2f", .4), (-1.75, -.5, .15), (0, 0, .5)); box(.9, 1.3, .08, mat("#e8e4da", .8), (1.75, -1.0, .04), (0, 0, -.4), bev=.01)
    lathe([(1e-3, 0), (.3, 0), (.36, .9), (.33, .9), (.28, .05), (1e-3, .05)], mat("#2f62c9", .4), (-1.55, .7, 0))
    area((3, -3, 9), (0, 0, 0), 3, 550, (1, .9, .75)); cam((0, -11, 3.6), (.12, 0, 1.35), 56)
if shot == "plain":
    cyc("#ececea"); mug((0, 0, 0)); area((-6, -4, 8), (0, 0, 1), 3, 900); cam((0, -11, 3.2), (.12, 0, 1.15), 62)
if shot in ("high", "level"):
    cyc("#1c1c1e", 5 if shot == "level" else 9); mug((0, 0, 0))
    area((-6, -4, 8), (0, 0, 1), 3, 900)
    if shot == "high":
        cam((.4, -2.0, 5.4), (.1, .1, .7), 26)
    else:
        cam((0, -12, 1.9), (.12, 0, 1.1), 66)
if shot == "detail":
    cyc("#ececea"); mug((0, 0, 0), -25); area((-6, -5, 7), (0, 0, 1), 2.5, 850); cam((3.0, -5.6, 2.6), (1.15, -.35, 1.2), 74)
if shot == "use":                        # on a breakfast table
    quad([(-30, -30, 0), (30, -30, 0), (30, 4, 0), (-30, 4, 0)], mat("#b9713a", .5)); quad([(-30, 4, 0), (30, 4, 0), (30, 4, 30), (-30, 4, 30)], mat("#f3e7d3", .9))
    box(3.5, 2.5, .3, mat("#1d2588", .6), (.25, .15, .15), (0, 0, .25), .04); box(3.4, 2.4, .2, wh, (.27, .13, .12), (0, 0, .25), .01)
    mug((.1, .1, .3), -35)
    lathe([(1e-3, 0), (.9, 0), (1.25, .12), (1.25, .16), (.9, .06), (1e-3, .06)], wh, (-1.75, -1.35, 0))
    for i, (x, y) in enumerate(((-1.95, -1.3), (-1.5, -1.45), (-1.7, -1.05))):
        lathe([(1e-3, 0), (.36, 0), (.4, .06), (.38, .15), (.3, .19), (1e-3, .2)], mat("#c98a45", .7), (x, y, .07 + .13 * (i == 2)))
    beans([(1.5, -1.6), (1.85, -1.35), (1.3, -1.95), (2.05, -1.85), (1.7, -2.1)])
    sun((.7, .5, -.6), 2.6, 2, (1, .92, .78)); cam((0, -11, 5.4), (0, -.1, 1.0), 60)
if shot == "cover":             # the real mug next to a phone that shows a bad photo of it
    cyc("#f2f2f0", 7)
    podium(mat("#141414", .5), .5, 1.95)
    for o in [lib.C.objects[-1]]:
        o.location = (-2.45, 0, 0)
    mug((-2.45, 0, .5), -42).scale = (1.32,) * 3
    e = empty((2.25, -.6, 2.62), (math.radians(-9), 0, math.radians(-9)))
    e.scale = (.89,) * 3
    q = (math.pi / 2, 0, 0)
    shape([rr(3.0, 5.7, .42)], .1, .06, blk, rot=q, parent=e)
    decal(2.84, 5.5, mat(img=f"{WORK}/screen.png", alpha=True, emit=1), (0, -.175, 0), e)
    area((-7, -6, 9), (0, 0, 1), 3, 1500); area((8, -6, 5), (2, 0, 2), 4, 250)
    hgt = 19.2
    cam((0, -24, 6.2), (0, 0, 2.5), lens=30 * 24.3 / (hgt * .95), sy=.0204)
lib.render(f"{WORK}/mug_{shot}.png")
