"""Carousel «5 مطبات قبل الأوردر»: a ball (the customer) on a track, one obstacle per slide.
python3 bumps.py <slide 1-7> <scale %> <samples>  ->  $WORK/bumps_<n>.png  (1080x1920; compose.py crops the 4:5 version)
The track leaves both edges at the same height, so the slides join up when you swipe."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *
n, scale, samples = map(int, sys.argv[1:4])
H = 1920
reset(1080, H, scale, samples, .55)
NAVY = "#1c2483"                             # renders as the Optix navy, #1d2588
# Yellow is the only loud colour, and only on the obstacle.
EL = math.radians(36)
Z = 122                                      # pixels per unit
cy = .55                                     # track centre below the picture centre, in units
d = 40
cam((0, -d * math.cos(EL), d * math.sin(EL)), (0, 0, 0), ortho=H / Z, sy=cy / (H / Z))
sun((.22, .5, -.8), 1.5, 4)
ground = mat(NAVY, 1)
ground.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0   # no grey sheen on the navy
quad([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], ground)
groove = mat("#c3c8ea", .6)
wh, blk, yel, gr = mat("#ffffff", .45), mat(K, .4), mat("#ffd000", .45), mat(G, .4)

TW, TH, R = 2.5, 1.15, .82                   # track width, height, groove radius


def track(x0, x1, m=wh, top=0):
    arc = [(-R * math.cos(math.pi * i / 24), TH - R * math.sin(math.pi * i / 24) * .86) for i in range(25)]
    b = .1
    prof = [(-TW / 2, .02), (-TW / 2, TH - b), (-TW / 2 + b * .3, TH - b * .3), (-TW / 2 + b, TH)] + arc + [(TW / 2 - b, TH), (TW / 2 - b * .3, TH - b * .3), (TW / 2, TH - b), (TW / 2, .02)]
    k = len(prof)
    v = [(x, y, z) for x in (x0, x1) for y, z in prof]
    f = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    o = mesh(v, f, m)
    o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(35)
    for p in o.data.polygons:
        p.use_smooth = True
    if m is wh:                              # tinted groove, so the channel reads against the white
        o.data.materials.append(groove)
        for i in range(4, 28):
            o.data.polygons[i].material_index = 1
    return o


def ball(x, z=None, mood="ok", tilt=0, y=0, look=.1):
    r = .8
    e = empty((x, y, TH - R * .86 + r if z is None else z), (0, math.radians(tilt), 0))
    sphere(r, mat(G, .28, coat=.4), parent=e)
    f = empty((0, 0, 0), (-math.radians(24), 0, 0)); f.parent = e      # face turned up to the camera
    for s in (-1, 1):
        a = s * .27 + look
        p = (r * math.sin(a) * .98, -r * math.cos(a) * .97, .16)
        sphere(.15, mat(W, .3), p, (1, .45, 1.25), parent=f)
        sphere(.085, blk, (p[0] + .035, p[1] - .055, p[2] + (.02 if mood != "sad" else -.03)), (1, .5, 1.2), parent=f)
    cx = look * r
    def pt(x_, z_): return (cx + x_, -math.sqrt(max(r * r - (cx + x_) ** 2 - z_ ** 2, 0)) - .005, z_)
    if mood == "ok":
        wire([pt(-.17, -.14), pt(-.1, -.25), pt(.1, -.25), pt(.17, -.14)], .028, blk, parent=f)
    elif mood == "sad":
        wire([pt(-.15, -.28), pt(-.08, -.18), pt(.08, -.18), pt(.15, -.28)], .028, blk, parent=f)
    else:
        sphere(.09, blk, pt(0, -.23), (1, .3, 1.25), parent=f)
    return e


def bubble(x, y, z, w, h, tex, m=wh, rot=0, tail=-1):
    e = empty((x, y, z), (0, math.radians(rot), 0))
    shape([rr(w, h, .3, tail=[(tail * .1 - .22, -h / 2), (tail * .3, -h / 2 - .38), (tail * .1 + .22, -h / 2)])], .12, .06, m, (0, 0, h / 2 + .38), (math.pi / 2, 0, 0), e)
    decal(w * .92, w * .92 * 300 / 480, mat(img=f"{WORK}/{tex}.png", alpha=True, rough=.6), (0, -.2, h / 2 + .38), e)
    return e


if n == 1:
    track(-9, -.2); track(3.3, 9)
    shape([circ(1.62)], .004, 0, mat("#02030f", 1), (1.55, -.15, .012))
    ball(.38, TH + .28, "oh", 24, look=.2)
if n == 2:
    track(-9, 9)
    ball(-2.2, mood="oh")
    # 3D question mark sitting in the groove
    e = empty((1.1, 0, .85), (0, math.radians(8), 0))
    wire([(-.95, 0, 2.35), (-.95, 0, 3.6), (0, 0, 3.75), (1.05, 0, 3.6), (1.05, 0, 2.35), (0, 0, 2.2), (0, 0, 1.75), (0, 0, 1.25)], .34, yel, parent=e)
    sphere(.42, yel, (0, 0, .42), parent=e)
if n == 3:
    track(-9, 9)
    ball(-2.3, mood="sad")
    e = empty((1.3, 0, 2.55), (-math.radians(12), 0, math.radians(-10)))
    q = (math.pi / 2, 0, 0)
    shape([circ(1.85)], .3, .1, blk, rot=q, parent=e)
    shape([circ(1.58)], .02, .01, wh, (0, -.42, 0), q, e)
    for i in range(12):
        a = math.radians(30 * i)
        box(.09 if i % 3 else .14, .05, .24 if i % 3 else .36, blk, (1.32 * math.sin(a), -.46, 1.32 * math.cos(a)), (0, a, 0), .01, parent=e)
    for L, a, wd, m in ((.85, 150, .2, blk), (1.15, 0, .15, blk), (1.2, 222, .07, yel)):
        a = math.radians(a)
        box(wd, .07, L, m, (L / 2 * math.sin(a), -.52, L / 2 * math.cos(a)), (0, a, 0), .02, parent=e)
    shape([circ(.15)], .05, .02, blk, (0, -.58, 0), q, e)
if n == 4:
    track(-9, 9)
    ball(-3.35, mood="sad", look=.2)
    for i, t in enumerate(("q1", "q2", "q3")):
        bubble(-1.2 + 2.2 * i, 0, TH - .5 + (.75 if i % 2 else 0), 2.1, 1.45, t, (wh, yel, wh)[i], (-4, 3, -3)[i])
if n == 5:
    track(-9, 9)
    ball(-2.7, mood="oh")
    e = empty((1.3, 0, TH + 1.42), (0, math.radians(7), math.radians(-14)))
    box(3.5, 2.7, 2.9, yel, parent=e, bev=.07)
    box(.62, 2.73, 2.93, blk, parent=e, bev=.05)
    box(2.5, .06, 1.12, wh, (0, -1.38, -.35), parent=e, bev=.02)
    decal(2.3, 2.3 * 300 / 700, mat(img=f"{WORK}/ship.png", alpha=True, rough=.6), (0, -1.43, -.35), e)
if n == 6:
    track(-9, 1.5)
    ball(-1.9, mood="sad")
    e = empty((2.05, -.35, 0), (0, 0, math.radians(-30)))
    for s in (-1, 1):
        box(.2, .2, 3.1, blk, (0 + s * 1.25, 0, 1.55), parent=e)
    for z in (1.75, 2.75):
        box(3.7, .24, .68, yel, (0, -.14, z), parent=e, bev=.05)
        for i in range(5):
            x = -1.5 + .75 * i
            v = [(x - .3, -.27, z - .335), (x, -.27, z - .335), (x + .3, -.27, z + .335), (x, -.27, z + .335)]
            quad(v, blk, parent=e)
    track(4.1, 9)
if n == 7:
    track(-9, -3.1); track(-3.1, -1.5, gr); track(-1.5, .3)
    ball(-.75, mood="ok", look=.2)
    e = empty((2.15, 0, 0), (0, 0, math.radians(-12)))
    bw, bd, bh = 3.0, 1.7, 3.3
    for s in (-1, 1):
        box(bw, .06, bh, wh, (0, s * bd / 2, bh / 2), parent=e, bev=.01)
        box(.06, bd, bh, wh, (s * bw / 2, 0, bh / 2), parent=e, bev=.01)
        wire([(-.6, s * bd / 2, bh - .3), (-.6, s * bd / 2, bh + 1.1), (.6, s * bd / 2, bh + 1.1), (.6, s * bd / 2, bh - .3)], .07, blk, parent=e)
    box(bw, bd, .05, wh, (0, 0, .03), parent=e, bev=0)
    decal(1.5, 1.5, mat(img=f"{WORK}/x.png", alpha=True, rough=.6), (0, -bd / 2 - .04, bh * .47), e)
lib.render(f"{WORK}/bumps_{n}.png")
