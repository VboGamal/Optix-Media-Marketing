"""Builds assets/ for the January 2027 Facebook posts.
Usage: python3 prep_assets.py DIR_WITH_MUSEUM_PHOTOS   (needs pillow, numpy, opencv-python-headless)
Photos: Cleveland Museum of Art Open Access (CC0): 1961.417, 1971.136, 1924.535, 1952.260 (saved as p_<number>.jpg).
"""
import sys, os
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1]; OUT = HERE + "/assets/"
os.makedirs(OUT, exist_ok=True)

# name: head box (x0,y0,x1,y1) and strip (y0,y1), all as fractions of the photo
CUTS = {
    "s1-wig":   ("1961.417", (.15, .13, .85, .79), (.14, .455)),
    "s2-eyes":  ("1971.136", (.05, .03, .87, .80), (.365, .535)),
    "s3-nose":  ("1924.535", (.17, .07, .82, .68), (.415, .525)),
    "s4-beard": ("1952.260", (.16, .07, .84, .90), (.635, .905)),
}

def cut(item):
    name, (num, box, (a, b)) = item
    im = cv2.imread(f"{SRC}/p_{num}.jpg"); h, w = im.shape[:2]
    sm = cv2.resize(im, (700, 700 * h // w)); sh, sw = sm.shape[:2]
    m = np.zeros((sh, sw), np.uint8)
    r = (int(box[0]*sw), int(box[1]*sh), int((box[2]-box[0])*sw), int((box[3]-box[1])*sh))
    cv2.grabCut(sm, m, r, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    m = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m[:] = 0; cv2.drawContours(m, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    m = cv2.GaussianBlur(cv2.resize(cv2.erode(m, np.ones((3, 3))), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 3)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    y0, y1 = int(a*h), int(b*h); g, m = g[y0:y1], m[y0:y1]
    xs = np.where((m > 128).any(0))[0]; g, m = g[:, xs[0]:xs[-1]+1], m[:, xs[0]:xs[-1]+1]
    lo, hi = np.percentile(g[m > 128], (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1)
    g = (np.clip(g * 1.02, 0, 1) ** .9 * 255).astype(np.uint8)
    k = 900 / g.shape[1]; sz = (900, int(g.shape[0]*k))
    g, m = (cv2.resize(x, sz, interpolation=cv2.INTER_AREA) for x in (g, m))
    cv2.imwrite(OUT + name + ".png", cv2.merge([g, g, g, m])); return name, sz

def megaphone():  # same navy as the background, only shading left
    im = cv2.imread(HERE + "/../engine/assets/heroes/megaphone.png", cv2.IMREAD_UNCHANGED).astype(float)
    L = im[..., :3].max(-1) / 255; L = cv2.GaussianBlur(L, (0, 0), 1.2)
    f = (.70 + .62 * np.clip(L, 0, 1) ** .8)[..., None]
    bg = np.array([0x88, 0x25, 0x1d], float)
    cv2.imwrite(OUT + "megaphone-navy.png", np.dstack([np.clip(bg * f + 14 * L[..., None], 0, 255), im[..., 3]]).astype(np.uint8))

if __name__ == "__main__":
    megaphone()
    with ProcessPoolExecutor(4) as ex: print(*ex.map(cut, CUTS.items()), sep="\n")
